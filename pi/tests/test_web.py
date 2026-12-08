"""End-to-end test of the brain web API (no camera, mic, ESP32 or API keys needed)."""
import asyncio
import base64
import os

import pytest
from aiohttp.test_utils import TestClient, TestServer

os.environ.pop("ANTHROPIC_API_KEY", None)
os.environ.pop("AZURE_SPEECH_KEY", None)
os.environ["PARENT_PASSWORD"] = "test-pass"

from lamp_ai.brain import Brain  # noqa: E402
from lamp_ai.web import make_app  # noqa: E402
from test_rules import FRAME, person  # noqa: E402

AUTH = {"Authorization": "Basic " + base64.b64encode(b"parent:test-pass").decode()}


def make_cfg(tmp_path):
    return {"general": {"data_dir": str(tmp_path), "lamp_name": "Lumi"},
            "web": {"parent_user": "parent", "legacy_parent": True}, "lamp": {"port": "sim"},
            "voice": {"enabled": False}, "llm": {"model": "claude-opus-5-5"}, "rules": {}}


async def _run(tmp_path):
    brain = Brain(make_cfg(tmp_path))
    client = TestClient(TestServer(make_app(brain, make_cfg(tmp_path))))
    await client.start_server()
    await brain.start()
    try:
        r = await client.get("/screen/")
        assert r.status == 200 and "Lumi" in await r.text()
        assert (await client.get("/static/screen/face.js")).status == 200
        r = await client.get("/parent/", allow_redirects=False)
        assert r.status == 302 and r.headers["Location"] == "/parent/login"
        assert (await client.get("/parent/", headers=AUTH)).status == 200

        ws = await client.ws_connect("/ws")
        first = await ws.receive_json()
        assert first["type"] == "state" and first["state"]["lamp"]["brightness"] == 60

        await ws.send_json({"type": "lamp", "brightness": 80, "mode": "cool"})
        for _ in range(10):
            msg = await ws.receive_json(timeout=2)
            if msg["type"] == "state" and msg["state"]["lamp"]["brightness"] == 80:
                break
        assert brain.lamp.state["mode"] == "cool"

        # vision samples from the camera service
        for i in range(8):
            r = await client.post("/api/internal/vision", json={"frame": FRAME, "kp": person(), "luma": 100})
            assert r.status == 204
        assert brain.engine.snapshot["present"]

        # text chat without an API key -> friendly offline answer, offline command still works
        reply = await brain.handle_utterance("tắt đèn")
        assert brain.lamp.state["power"] is False and reply
        r = await client.post("/api/parent/chat", json={"text": "Lumi ơi kể chuyện đi"}, headers=AUTH)
        assert "trò chuyện" in (await r.json())["reply"]

        # profile / memories / settings
        r = await client.put("/api/parent/profile", json={"name": "Bin", "age": "9"}, headers=AUTH)
        assert (await r.json())["profile"]["name"] == "Bin"
        r = await client.patch("/api/parent/profile", json={"name": "An"}, headers=AUTH)
        prof = (await r.json())["profile"]
        assert (prof["name"], prof["age"]) == ("An", "9")
        r = await client.post("/api/parent/memories", json={"text": "Thích khủng long"}, headers=AUTH)
        assert (await r.json())["notes"][0]["text"] == "Thích khủng long"
        r = await client.delete("/api/parent/memories/0", headers=AUTH)
        assert (await r.json())["notes"] == []
        r = await client.put("/api/parent/settings", json={"rules": {"posture_bad_seconds": 30},
                                                            "lamp": {"auto_light": False}}, headers=AUTH)
        s = await r.json()
        assert s["rules"]["posture_bad_seconds"] == 30 and s["lamp"]["auto_light"] is False
        assert s["lamp"]["study_light_on_start"] is True
        assert s["lamp"]["study_mode"] == "neutral" and s["lamp"]["study_brightness"] == 60
        assert brain.engine.c["posture_bad_seconds"] == 30

        r = await client.get("/api/parent/overview", headers=AUTH)
        assert (await r.json())["state"]["child"] == "An"
        r = await client.get("/api/parent/stats?days=3", headers=AUTH)
        assert len(await r.json()) == 3
        r = await client.get("/api/parent/logs/events", headers=AUTH)
        assert r.status == 200 and "items" in await r.json()

        # study mode via websocket starts calibration
        await ws.send_json({"type": "study", "on": True})
        await asyncio.sleep(0.5)
        assert brain.engine.study
        await ws.close()
    finally:
        await brain.shutdown()
        await client.close()


def test_web_end_to_end(tmp_path):
    asyncio.run(_run(tmp_path))


async def _run_login(tmp_path):
    cfg = make_cfg(tmp_path)
    cfg["web"]["stream_port"] = 9  # nothing listens there -> WHEP proxy must answer 502
    brain = Brain(cfg)
    client = TestClient(TestServer(make_app(brain, cfg)))
    await client.start_server()
    try:
        r = await client.get("/parent", allow_redirects=False)
        assert r.status == 302 and r.headers["Location"] == "/parent/login"
        r = await client.get("/parent/login")
        assert r.status == 200 and "Đăng nhập" in await r.text()
        r = await client.get("/api/parent/overview")
        assert r.status == 401 and (await r.json())["error"] == "login required"

        r = await client.post("/api/login", json={"password": "wrong"})
        assert r.status == 401 and not (await r.json())["ok"]
        r = await client.post("/api/login", json={"password": "test-pass", "remember": True})
        assert r.status == 200 and (await r.json())["ok"]
        assert "lumi_session" in r.cookies and r.cookies["lumi_session"]["httponly"]
        assert (await client.get("/parent/")).status == 200
        assert (await client.get("/api/parent/overview")).status == 200
        r = await client.get("/parent/login", allow_redirects=False)
        assert r.status == 302 and r.headers["Location"] == "/parent/"

        r = await client.post("/api/parent/whep", data="v=0\r\n", headers={"Content-Type": "application/sdp"})
        assert r.status == 502
        r = await client.post("/api/parent/whep", data="hello")
        assert r.status == 400

        r = await client.post("/api/parent/logout")
        assert r.status == 200
        assert (await client.get("/parent/", allow_redirects=False)).status == 302
        forged = {"Cookie": "lumi_session=9999999999.0123456789abcdef0123456789abcdef01234567"}
        assert (await client.get("/api/parent/overview", headers=forged)).status == 401

        # five wrong passwords (the counter was reset by the good login above) lock this IP out,
        # even for the right password
        for _ in range(5):
            assert (await client.post("/api/login", json={"password": "nope"})).status == 401
        r = await client.post("/api/login", json={"password": "test-pass"})
        assert r.status == 429 and "giây" in (await r.json())["error"]
    finally:
        await brain.shutdown()
        await client.close()


def test_parent_login(tmp_path):
    asyncio.run(_run_login(tmp_path))


async def _run_study_light(tmp_path):
    brain = Brain(make_cfg(tmp_path))
    client = TestClient(TestServer(make_app(brain, make_cfg(tmp_path))))
    await client.start_server()
    await brain.start()
    try:
        # turning on from off (voice or screen power button) comes up in the study light
        await brain.lamp.set(power=False, brightness=20, mode="warm")
        await brain.handle_utterance("bật đèn")
        st = brain.lamp.state
        assert st["power"] is True and st["mode"] == "neutral" and st["brightness"] == 60

        # an explicit colour still wins; the "Đèn học" screen button brings the preset back
        await brain.on_ui_message({"type": "lamp", "mode": "cool"})
        assert brain.lamp.state["mode"] == "cool"
        await brain.on_ui_message({"type": "lamp_preset"})
        assert brain.lamp.state["mode"] == "neutral" and brain.lamp.state["brightness"] == 60

        # parent changes the preset; starting a study session applies it
        r = await client.put("/api/parent/settings", json={"lamp": {"study_mode": "warm", "study_brightness": 140}},
                             headers=AUTH)
        s = await r.json()
        assert s["lamp"]["study_mode"] == "warm" and s["lamp"]["study_brightness"] == 100
        await brain.lamp.set(power=False)
        await brain.set_study(True)
        st = brain.lamp.state
        assert st["power"] is True and st["mode"] == "warm" and st["brightness"] == 100
        await brain.set_study(False)

        # switched off in settings: starting study leaves the lamp alone
        await client.put("/api/parent/settings", json={"lamp": {"study_light_on_start": False}}, headers=AUTH)
        await brain.lamp.set(power=False)
        await brain.set_study(True)
        assert brain.lamp.state["power"] is False
        await brain.set_study(False)
    finally:
        await brain.shutdown()
        await client.close()


def test_study_light(tmp_path):
    asyncio.run(_run_study_light(tmp_path))
