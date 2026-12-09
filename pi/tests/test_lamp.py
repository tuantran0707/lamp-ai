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


@pytest.mark.asyncio
async def test_esp32_restart_gets_last_known_state_back(monkeypatch):
    lamp, sent = connected_bridge(monkeypatch)
    lamp._send_when_open = lambda obj: lamp._send(obj)
    monkeypatch.setattr("lamp_ai.lamp.threading.Thread",
                        lambda target, args, daemon: type("T", (), {"start": lambda self: target(*args)})())
    lamp._apply_msg(state("get", power=True, bright=80))
    lamp._apply_msg(state("boot", power=False, bright=60))
    assert lamp.state["power"] is True and lamp.state["brightness"] == 80
    assert await asyncio.wait_for(sent.get(), 1) == {"cmd": "assume", "power": True, "bright": 80, "mode": "neutral"}


@pytest.mark.asyncio
async def test_boot_state_is_accepted_before_anything_is_known(monkeypatch):
    lamp, sent = connected_bridge(monkeypatch)
    lamp._apply_msg(state("boot", power=False, bright=60))
    assert lamp.state["power"] is False
    assert sent.empty()
