"""HTTP + WebSocket API for the 5" screen UI, the parent dashboard and the camera service.

Access rules:
  /screen/, /static/        open (the screen UI runs on the Pi itself)
  /parent/login, /api/login open (login page; failed attempts are rate limited per IP)
  /ws                       open from localhost; needs parent login from other devices
  /parent/, /api/parent/*   parent login: session cookie from the login page, or HTTP Basic
                            (PARENT_PASSWORD in secrets.env; changing it signs everyone out)
  /api/internal/*           localhost only (camera service -> brain)
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import logging
import os
import time

import aiohttp
from aiohttp import WSMsgType, web

from .config import ROOT_DIR
from .rules import DEFAULT_RULES
from .store import DEFAULT_PROFILE, PROFILE_LABELS

log = logging.getLogger("web")
LOCAL = {"127.0.0.1", "::1", "localhost"}
EDITABLE_RULES = ("posture_bad_seconds", "posture_cooldown_s", "alert_gap_s", "too_close_ratio",
                  "head_down_ratio", "head_tilt_deg", "shoulder_tilt_deg", "phone_seconds",
                  "phone_cooldown_s", "absent_seconds", "break_after_min", "praise_after_min",
                  "dark_luma", "calibrate_on_study_start")
SESSION_COOKIE = "lumi_session"
LOGIN_MAX_FAILS = 5          # per IP ...
LOGIN_WINDOW_S = 300         # ... within 5 minutes


def make_app(brain, cfg: dict) -> web.Application:
    wcfg = cfg.get("web", {})
    user = wcfg.get("parent_user", "parent")
    password = os.environ.get("PARENT_PASSWORD", "")
    web_root = ROOT_DIR / "web"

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
                        await brain.on_ui_message(data)
                    except Exception:
                        log.exception("ui message %s", data)
        finally:
            brain.clients.pop(ws, None)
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
        prof = brain.store.save_profile({k: data.get(k, "") for k in DEFAULT_PROFILE})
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
                 for k in ("volume_boost_db", "speed", "pitch") if v.get(k) is not None} or None
        brain.apply_settings(rules=rules or None, lamp=lamp, llm=llm, voice=voice)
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
    r.add_static("/static/", web_root)
    return app
