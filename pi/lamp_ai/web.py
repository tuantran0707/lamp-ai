"""HTTP + WebSocket API for the 5" screen UI, the parent dashboard and the camera service.

Access rules:
  /screen/, /static/        open (the screen UI runs on the Pi itself)
  /ws                       open from localhost; needs parent login from other devices
  /parent/, /api/parent/*   parent login (HTTP Basic, PARENT_PASSWORD in secrets.env)
  /api/internal/*           localhost only (camera service -> brain)
"""
from __future__ import annotations

import base64
import hmac
import json
import logging
import os
import time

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


def make_app(brain, cfg: dict) -> web.Application:
    wcfg = cfg.get("web", {})
    user = wcfg.get("parent_user", "parent")
    password = os.environ.get("PARENT_PASSWORD", "")
    web_root = ROOT_DIR / "web"

    def is_local(req) -> bool:
        return (req.remote or "") in LOCAL

    def authed(req) -> bool:
        h = req.headers.get("Authorization", "")
        if not password or not h.startswith("Basic "):
            return False
        try:
            u, _, p = base64.b64decode(h[6:]).decode("utf-8").partition(":")
        except Exception:
            return False
        return hmac.compare_digest(u, user) and hmac.compare_digest(p, password)

    @web.middleware
    async def auth_mw(req, handler):
        path = req.path
        if path.startswith("/api/internal") and not is_local(req):
            raise web.HTTPForbidden(text="local only")
        needs = path.startswith("/parent") or path.startswith("/api/parent") or (path == "/ws" and not is_local(req))
        if needs and not authed(req):
            if not password:
                return web.Response(status=503, text="PARENT_PASSWORD chưa được đặt trong /etc/lamp-ai/secrets.env")
            return web.Response(status=401, text="Cần đăng nhập",
                                headers={"WWW-Authenticate": 'Basic realm="Lamp-AI", charset="UTF-8"'})
        resp = await handler(req)
        if path.startswith("/static/") or path in ("/screen/", "/parent/"):
            resp.headers["Cache-Control"] = "no-cache"
        return resp

    app = web.Application(middlewares=[auth_mw], client_max_size=4 * 1024 * 1024)
    r = app.router

    async def index(_):
        raise web.HTTPFound("/screen/")

    async def screen(_):
        return web.FileResponse(web_root / "screen" / "index.html")

    async def parent(_):
        return web.FileResponse(web_root / "parent" / "index.html")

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
            "lamp": {"auto_light": bool(brain.lamp_cfg.get("auto_light", True))},
            "llm": {"daily_turn_limit": int(brain.llm_cfg.get("daily_turn_limit", 80)),
                    "model": brain.agent.model},
            "baseline": brain.engine.baseline,
        })

    async def put_settings(req):
        data = await req.json()
        rules = {k: type(DEFAULT_RULES[k])(v) for k, v in (data.get("rules") or {}).items()
                 if k in EDITABLE_RULES}
        lamp = {"auto_light": bool(data["lamp"]["auto_light"])} if "lamp" in data else None
        llm = ({"daily_turn_limit": int(data["llm"]["daily_turn_limit"])}
               if data.get("llm", {}).get("daily_turn_limit") is not None else None)
        brain.apply_settings(rules=rules or None, lamp=lamp, llm=llm)
        return await get_settings(req)

    async def p_say(req):
        text = str((await req.json()).get("text", "")).strip()[:300]
        if text:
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
    r.add_get("/parent/", parent)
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
