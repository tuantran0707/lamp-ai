"""HTTP + WebSocket API for the 5" screen UI, the parent dashboard and the camera service.

Access rules:
  /screen/, /static/        open (the screen UI runs on the Pi itself)
  /parent/login, /api/login open (login page; failed attempts are rate limited per IP)
  /ws                       open from localhost; needs parent login from other devices
  /parent/, /api/parent/*   parent login: session cookie from the login page, or HTTP Basic
                            (PARENT_PASSWORD in secrets.env; changing it signs everyone out)
  /api/internal/*           localhost only (camera service -> brain)
  /api/media, /api/english, /media/*   open (library listing, video files and thumbnails for the screen)
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import re
import time

import aiohttp
from aiohttp import WSMsgType, web
from .cloud import cloud_origin

from .config import ROOT_DIR
from .rules import DEFAULT_RULES
from .store import DEFAULT_PROFILE, PROFILE_LABELS

log = logging.getLogger("web")
LOCAL = {"127.0.0.1", "::1", "localhost"}
EDITABLE_RULES = ("posture_bad_seconds", "posture_cooldown_s", "alert_gap_s", "too_close_ratio",
                  "head_down_ratio", "head_tilt_deg", "shoulder_tilt_deg", "phone_seconds",
                  "phone_cooldown_s", "absent_seconds", "break_after_min", "praise_after_min",
                  "dark_luma", "calibrate_on_study_start", "break_repeat_min", "praise_cooldown_min",
                  "dark_seconds", "dark_cooldown_min", "greet_after_absent_min")
SESSION_COOKIE = "lumi_session"
MAX_UPLOAD = 1024 * 1024 * 1024   # 1 GB per file
LOGIN_MAX_FAILS = 5          # per IP ...
LOGIN_WINDOW_S = 300         # ... within 5 minutes


def make_app(brain, cfg: dict) -> web.Application:
    wcfg = cfg.get("web", {})
    user = wcfg.get("parent_user", "parent")
    password = os.environ.get("PARENT_PASSWORD", "")
    web_root = ROOT_DIR / "web"
    online_parent = cloud_origin(cfg.get("cloud", {}))
    legacy_parent = wcfg.get("legacy_parent", False) and not online_parent and (web_root / "parent").is_dir()

    def is_local(req) -> bool:
        return (req.remote or "") in LOCAL

    session_key = hashlib.sha256(f"lamp-ai|{user}|{password}".encode()).digest()
    login_fails: dict[str, list[float]] = {}

    def sign(exp: int) -> str:
        return f"{exp}.{hmac.new(session_key, str(exp).encode(), hashlib.sha256).hexdigest()[:40]}"

    def session_ok(req) -> bool:
        tok = req.cookies.get(SESSION_COOKIE, "")
        exp, _, _ = tok.partition(".")
        return bool(password) and exp.isdigit() and int(exp) > time.time() and hmac.compare_digest(tok, sign(int(exp)))

    def basic_ok(req) -> bool:
        h = req.headers.get("Authorization", "")
        if not password or not h.startswith("Basic "):
            return False
        try:
            u, _, p = base64.b64decode(h[6:]).decode("utf-8").partition(":")
        except Exception:
            return False
        return hmac.compare_digest(u, user) and hmac.compare_digest(p, password)

    def authed(req) -> bool:
        return session_ok(req) or basic_ok(req)

    @web.middleware
    async def auth_mw(req, handler):
        path = req.path
        if not legacy_parent:
            if path in ("/parent", "/parent/", "/parent/login") and online_parent:
                raise web.HTTPFound(online_parent)
            if (path.startswith(("/parent", "/api/parent", "/static/parent/")) or path == "/api/login"):
                raise web.HTTPNotFound()
            if path == "/ws" and (not is_local(req) or req.query.get("role") == "parent"):
                raise web.HTTPForbidden()
        if path.startswith("/api/internal") and not is_local(req):
            raise web.HTTPForbidden(text="local only")
        public = path in ("/parent/login", "/api/login")
        needs = not public and (path.startswith("/parent") or path.startswith("/api/parent")
                                or (path == "/ws" and not is_local(req)))
        if needs and not authed(req):
            if not password:
                return web.Response(status=503, text="PARENT_PASSWORD chưa được đặt trong /etc/lamp-ai/secrets.env")
            if path.startswith("/parent") and req.method == "GET":
                raise web.HTTPFound("/parent/login")
            return web.json_response({"error": "login required"}, status=401)
        resp = await handler(req)
        if path.startswith("/static/") or path in ("/screen/", "/parent/", "/parent/login"):
            resp.headers["Cache-Control"] = "no-cache"
        return resp

    app = web.Application(middlewares=[auth_mw], client_max_size=4 * 1024 * 1024)
    r = app.router

    async def index(_):
        raise web.HTTPFound("/screen/")

    async def screen(_):
        return web.FileResponse(web_root / "screen" / "index.html")

    async def parent(req):
        if req.path == "/parent":
            raise web.HTTPFound("/parent/")
        return web.FileResponse(web_root / "parent" / "index.html")

    async def login_page(req):
        if authed(req):
            raise web.HTTPFound("/parent/")
        return web.FileResponse(web_root / "parent" / "login.html")

    async def login(req):
        ip = req.remote or "?"
        now = time.time()
        fails = [t for t in login_fails.get(ip, []) if now - t < LOGIN_WINDOW_S]
        login_fails[ip] = fails
        if len(fails) >= LOGIN_MAX_FAILS:
            wait = int(LOGIN_WINDOW_S - (now - fails[0])) + 1
            return web.json_response({"ok": False, "error": f"Sai quá nhiều lần. Thử lại sau {wait} giây."}, status=429)
        try:
            data = await req.json()
        except ValueError:
            data = {}
        given = str(data.get("password", ""))
        if not password or not hmac.compare_digest(given, password):
            fails.append(now)
            log.warning("parent login failed from %s", ip)
            return web.json_response({"ok": False, "error": "Mật khẩu chưa đúng."}, status=401)
        login_fails.pop(ip, None)
        remember = bool(data.get("remember"))
        max_age = 30 * 86400 if remember else 12 * 3600
        resp = web.json_response({"ok": True})
        resp.set_cookie(SESSION_COOKIE, sign(int(now + max_age)), max_age=max_age if remember else None,
                        httponly=True, samesite="Lax", path="/")
        log.info("parent login from %s", ip)
        return resp

    async def logout(_):
        resp = web.json_response({"ok": True})
        resp.del_cookie(SESSION_COOKIE, path="/")
        return resp

    async def whep(req):
        """WebRTC (WHEP) signalling proxy to MediaMTX so the dashboard can play the camera inline
        without a second login. Media itself flows directly between the browser and MediaMTX."""
        offer = await req.text()
        if not offer.startswith("v=0"):
            raise web.HTTPBadRequest(text="expected an SDP offer")
        url = f"http://127.0.0.1:{int(wcfg.get('stream_port', 8889))}/cam/whep"
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as s:
                async with s.post(url, data=offer, headers={"Content-Type": "application/sdp"}) as r:
                    body = await r.text()
                    if r.status != 201:
                        return web.Response(status=502, text=f"stream {r.status}: {body[:200]}")
                    return web.Response(status=201, text=body, content_type="application/sdp")
        except (aiohttp.ClientError, TimeoutError) as e:
            return web.Response(status=502, text=f"stream unavailable: {e}")

    async def ws_handler(req):
        ws = web.WebSocketResponse(heartbeat=20)
        await ws.prepare(req)
        brain.clients[ws] = req.query.get("role") == "parent"
        await ws.send_str(json.dumps({"type": "state", "state": brain.state()}, ensure_ascii=False))
        try:
            async for msg in ws:
                if msg.type == WSMsgType.TEXT:
                    try:
                        data = json.loads(msg.data)
                    except ValueError:
                        continue
                    try:
                        if data.get("type") in ("lamp", "lamp_delta", "lamp_preset"):
                            brain._spawn(brain.on_ui_message(data))
                        else:
                            await brain.on_ui_message(data)
                    except Exception:
                        log.exception("ui message %s", data)
        finally:
            brain.clients.pop(ws, None)
            if not any(not parent for parent in brain.clients.values()):
                brain.on_screen_gone()   # the screen closed or reloaded: nothing is open on it any more
        return ws

    async def vision_in(req):
        await brain.on_vision(await req.json())
        return web.Response(status=204)

    # ---- parent API ----------------------------------------------------
    async def overview(_):
        return web.json_response({
            "state": brain.state(),
            "events": brain.store.read_log("events")[-60:],
            "stream": {"port": int(wcfg.get("stream_port", 8889)), "path": "cam"},
        })

    async def stats(req):
        days = max(1, min(31, int(req.query.get("days", 7))))
        rows = brain.store.stats_range(days)
        rows[-1]["stats"] = brain.engine.stats  # live numbers for today
        return web.json_response(rows)

    async def logs(req):
        kind = req.match_info["kind"]
        if kind not in ("chat", "events"):
            raise web.HTTPNotFound()
        return web.json_response({"dates": brain.store.log_dates(kind)[:60],
                                  "items": brain.store.read_log(kind, req.query.get("date"))})

    async def get_profile(_):
        return web.json_response({"profile": brain.store.profile(), "labels": PROFILE_LABELS})

    async def put_profile(req):
        data = await req.json()
        if not isinstance(data, dict):
            raise web.HTTPBadRequest(text="invalid profile")
        if req.method == "PATCH":
            data = {**brain.store.profile(), **data}
        prof = brain.store.save_profile(data)
        await brain.agent.end_session()  # new info is used from the next session
        await brain.broadcast_state()
        return web.json_response({"profile": prof})

    async def get_persona(_):
        return web.json_response({"text": brain.store.persona()})

    async def put_persona(req):
        data = await req.json()
        if data.get("reset"):
            brain.store.reset_persona()
        else:
            brain.store.save_persona(str(data.get("text", "")))
        await brain.agent.end_session()
        return web.json_response({"text": brain.store.persona()})

    async def get_memories(_):
        return web.json_response(brain.store.memories())

    async def add_memory(req):
        brain.store.add_notes([str((await req.json()).get("text", ""))])
        return web.json_response(brain.store.memories())

    async def del_memory(req):
        brain.store.delete_note(int(req.match_info["idx"]))
        return web.json_response(brain.store.memories())

    async def clear_memories(_):
        brain.store.clear_memories()
        return web.json_response(brain.store.memories())

    async def get_settings(_):
        return web.json_response({
            "rules": {k: brain.engine.c.get(k, DEFAULT_RULES.get(k)) for k in EDITABLE_RULES},
            "lamp": {"auto_light": bool(brain.lamp_cfg.get("auto_light", True)),
                     "study_light_on_start": bool(brain.lamp_cfg.get("study_light_on_start", True)),
                     **brain.study_light_settings()},
            "llm": {"daily_turn_limit": int(brain.llm_cfg.get("daily_turn_limit", 80)),
                    "model": brain.agent.model},
            "voice": brain.tts.settings(),
            "fun": {"allow_in_study": bool(brain.fun_cfg.get("allow_in_study", False)),
                    "daily_limit_min": int(brain.fun_cfg.get("daily_limit_min", 45) or 0),
                    "volume": int(brain.fun_cfg.get("volume", 70))},
            "baseline": brain.engine.baseline,
        })

    async def put_settings(req):
        data = await req.json()
        rules = {k: type(DEFAULT_RULES[k])(v) for k, v in (data.get("rules") or {}).items()
                 if k in EDITABLE_RULES}
        lamp = None
        if isinstance(data.get("lamp"), dict):
            d = data["lamp"]
            lamp = {k: bool(d[k]) for k in ("auto_light", "study_light_on_start") if k in d}
            if d.get("study_mode") in ("warm", "neutral", "cool"):
                lamp["study_mode"] = d["study_mode"]
            if d.get("study_brightness") is not None:
                lamp["study_brightness"] = max(1, min(100, int(d["study_brightness"])))
            lamp = lamp or None
        llm = ({"daily_turn_limit": int(data["llm"]["daily_turn_limit"])}
               if data.get("llm", {}).get("daily_turn_limit") is not None else None)
        v = data.get("voice") or {}
        voice = {k: float(v[k]) if k == "volume_boost_db" else int(v[k])
                 for k in ("volume_boost_db", "speed", "pitch") if v.get(k) is not None}
        if v.get("voice_style") in ("female", "male"):
            voice["voice_style"] = v["voice_style"]
        f = data.get("fun") if isinstance(data.get("fun"), dict) else {}
        fun = {}
        if "allow_in_study" in f:
            fun["allow_in_study"] = bool(f["allow_in_study"])
        if f.get("daily_limit_min") is not None:
            fun["daily_limit_min"] = max(0, min(600, int(f["daily_limit_min"])))
        if f.get("volume") is not None:
            fun["volume"] = max(0, min(100, int(f["volume"])))
        brain.apply_settings(rules=rules or None, lamp=lamp, llm=llm, voice=voice or None, fun=fun or None)
        return await get_settings(req)

    async def p_say(req):
        data = await req.json()
        text = str(data.get("text", "")).strip()[:300]
        if text and data.get("test"):  # "Nghe thử" in voice settings: speak as-is, not logged
            brain._spawn(brain.say(text, expr="happy"))
        elif text:
            brain._spawn(brain.say(f"Bố mẹ nhắn cho bạn nè: {text}", expr="happy"))
            brain.store.log_event("parent_message", {"text": text})
        return web.json_response({"ok": bool(text)})

    async def p_chat(req):
        data = await req.json()
        text = str(data.get("text", "")).strip()[:500]
        if not text:
            return web.json_response({"reply": ""})
        if data.get("speak"):
            reply = await brain.handle_utterance(text, source="parent")
        else:
            reply, _ = await brain.agent.chat(text, brain.context())
        return web.json_response({"reply": reply})

    async def p_action(req):
        data = await req.json()
        await brain.on_ui_message(data)
        return web.json_response({"ok": True, "state": brain.state()})

    # ---- entertainment & learning ------------------------------------------
    def media_item(req, kind: str | None = None):
        item = brain.library.get(req.match_info["id"])
        if not item or (kind and item["kind"] != kind):
            raise web.HTTPNotFound()
        return item

    async def media_list(_):
        return web.json_response({**brain.library.listing(), "playing": brain.audio.state()})

    async def learning_catalog(req):
        if not is_local(req):
            raise web.HTTPForbidden()
        try:
            catalog = json.loads((brain.store.dir / "learning" / "catalog.json").read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            catalog = {}
        return web.json_response({"subjects": catalog, "timetable": brain.store.settings().get("timetable", [])})

    async def learning_file(req):
        if not is_local(req):
            raise web.HTTPForbidden()
        name = req.match_info["name"]
        if not re.fullmatch(r"(?:math|literature|skills|reading|science|timetable)-[0-9]+\.(?:webp|mp4)", name):
            raise web.HTTPNotFound()
        path = brain.store.dir / "learning" / name
        if not path.is_file():
            raise web.HTTPNotFound()
        return web.FileResponse(path)

    async def media_file(req):
        return web.FileResponse(media_item(req)["file"])

    async def media_thumb(req):
        path = await brain.library.thumb(media_item(req, "videos"))
        if not path:
            raise web.HTTPNotFound()
        return web.FileResponse(path, headers={"Cache-Control": "max-age=86400"})

    async def media_book(req):
        item = media_item(req, "books")
        if not item["story"]:
            return web.json_response({"id": item["id"], "title": item["title"], "paragraphs": [], "marks": []})
        return web.json_response(brain.library.book_text(item))

    async def english_data(_):
        return web.json_response(brain.english.public())

    async def p_fun(_):
        return web.json_response({"english": brain.english.summary(), "fun": brain.fun_status(),
                                  "library": brain.library.listing()})

    async def p_media_upload(req):
        kind = req.match_info["kind"]
        reader = await req.multipart()
        saved = []
        while (part := await reader.next()) is not None:
            if not part.filename:
                continue
            try:
                dst = brain.library.user_path(kind, part.filename)
            except ValueError as e:
                return web.json_response({"ok": False, "error": str(e)}, status=400)
            tmp, size = dst.with_name(dst.name + ".part"), 0
            with open(tmp, "wb") as fh:
                while chunk := await part.read_chunk(1 << 20):
                    size += len(chunk)
                    if size > MAX_UPLOAD:
                        fh.close()
                        tmp.unlink(missing_ok=True)
                        return web.json_response({"ok": False, "error": "File quá lớn (tối đa 1 GB)"}, status=413)
                    fh.write(chunk)
            tmp.replace(dst)
            saved.append(dst.name)
        brain.library.scan()
        await brain.broadcast({"type": "library"})
        return web.json_response({"ok": bool(saved), "saved": saved, "library": brain.library.listing()})

    async def p_media_delete(req):
        ok = brain.library.delete(req.match_info["id"])
        await brain.broadcast({"type": "library"})
        return web.json_response({"ok": ok, "library": brain.library.listing()}, status=200 if ok else 404)

    r.add_get("/", index)
    r.add_get("/screen/", screen)
    r.add_get("/parent", parent)
    r.add_get("/parent/", parent)
    r.add_get("/parent/login", login_page)
    r.add_post("/api/login", login)
    r.add_post("/api/parent/logout", logout)
    r.add_post("/api/parent/whep", whep)
    r.add_get("/ws", ws_handler)
    r.add_post("/api/internal/vision", vision_in)
    r.add_get("/api/parent/overview", overview)
    r.add_get("/api/parent/stats", stats)
    r.add_get("/api/parent/logs/{kind}", logs)
    r.add_get("/api/parent/profile", get_profile)
    r.add_put("/api/parent/profile", put_profile)
    r.add_patch("/api/parent/profile", put_profile)
    r.add_get("/api/parent/persona", get_persona)
    r.add_put("/api/parent/persona", put_persona)
    r.add_get("/api/parent/memories", get_memories)
    r.add_post("/api/parent/memories", add_memory)
    r.add_delete("/api/parent/memories/{idx}", del_memory)
    r.add_delete("/api/parent/memories", clear_memories)
    r.add_get("/api/parent/settings", get_settings)
    r.add_put("/api/parent/settings", put_settings)
    r.add_post("/api/parent/say", p_say)
    r.add_post("/api/parent/chat", p_chat)
    r.add_post("/api/parent/action", p_action)
    r.add_get("/api/media", media_list)
    r.add_get("/api/learning", learning_catalog)
    r.add_get("/learning/file/{name}", learning_file)
    r.add_get("/api/media/book/{id}", media_book)
    r.add_get("/media/file/{id}", media_file)
    r.add_get("/media/thumb/{id}.jpg", media_thumb)
    r.add_get("/api/english", english_data)
    r.add_get("/api/parent/fun", p_fun)
    r.add_post("/api/parent/media/{kind}", p_media_upload)
    r.add_delete("/api/parent/media/{id}", p_media_delete)
    for dirname in ("screen", "fonts", "parent") if legacy_parent else ("screen", "fonts"):
        r.add_static(f"/static/{dirname}/", web_root / dirname)
    return app
