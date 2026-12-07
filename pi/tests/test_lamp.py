import asyncio

import pytest

from lamp_ai.lamp import LampBridge, LampCommandError


def state(src, *, power=True, bright=60, busy=False):
    return {"evt": "state", "src": src, "power": power, "bright": bright,
            "mode": "neutral", "estimated": True, "busy": busy}


def connected_bridge(monkeypatch):
    lamp = LampBridge({}, lambda _: None)
    lamp._ser = object()
    lamp.state["connected"] = True
    loop = asyncio.get_running_loop()
    sent = asyncio.Queue()

    def send(payload):
        loop.call_soon_threadsafe(sent.put_nowait, payload)
        return True

    monkeypatch.setattr(lamp, "_send", send)
    return lamp, sent


@pytest.mark.asyncio
async def test_touchsim_only_confirms_when_firmware_finishes(monkeypatch):
    lamp, sent = connected_bridge(monkeypatch)
    first = asyncio.create_task(lamp.adjust(-20))
    assert await asyncio.wait_for(sent.get(), 1) == {"cmd": "set", "power": True, "bright": 40}
    lamp._apply_msg(state("pi", bright=40, busy=True))
    second = asyncio.create_task(lamp.adjust(10))
    await asyncio.sleep(0)
    assert not first.done()
    assert sent.empty()
    assert lamp.state["brightness"] == 60
    lamp._apply_msg(state("done", bright=40))
    assert (await first)["brightness"] == 40
    assert await asyncio.wait_for(sent.get(), 1) == {"cmd": "set", "power": True, "bright": 50}
    lamp._apply_msg(state("pi", bright=50))
    assert (await second)["brightness"] == 50


@pytest.mark.asyncio
async def test_firmware_must_report_requested_state(monkeypatch):
    lamp, sent = connected_bridge(monkeypatch)
    operation = asyncio.create_task(lamp.set(power=False))
    await asyncio.wait_for(sent.get(), 1)
    lamp._apply_msg(state("done", power=False))
    await asyncio.sleep(0)
    assert not operation.done()
    lamp._apply_msg(state("pi", power=True))
    with pytest.raises(LampCommandError, match="unexpected lamp state"):
        await operation


@pytest.mark.asyncio
async def test_disconnect_resolves_without_confirming_success(monkeypatch):
    lamp, sent = connected_bridge(monkeypatch)
    operation = asyncio.create_task(lamp.set(power=False, require_hardware=True))
    await asyncio.wait_for(sent.get(), 1)
    lamp._apply_msg(state("pi", power=False, busy=True))
    lamp._ser = None
    lamp._set_conn(False, None)
    with pytest.raises(LampCommandError, match="disconnected"):
        await operation
    assert lamp.state["power"] is True
