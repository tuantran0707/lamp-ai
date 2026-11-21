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
            "web": {"parent_user": "parent"}, "lamp": {"port": "sim"},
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
        assert (await client.get("/parent/")).status == 401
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
        r = await client.post("/api/parent/memories", json={"text": "Thích khủng long"}, headers=AUTH)
        assert (await r.json())["notes"][0]["text"] == "Thích khủng long"
        r = await client.delete("/api/parent/memories/0", headers=AUTH)
        assert (await r.json())["notes"] == []
        r = await client.put("/api/parent/settings", json={"rules": {"posture_bad_seconds": 30},
                                                            "lamp": {"auto_light": False}}, headers=AUTH)
        s = await r.json()
        assert s["rules"]["posture_bad_seconds"] == 30 and s["lamp"]["auto_light"] is False
        assert brain.engine.c["posture_bad_seconds"] == 30

        r = await client.get("/api/parent/overview", headers=AUTH)
        assert (await r.json())["state"]["child"] == "Bin"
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
