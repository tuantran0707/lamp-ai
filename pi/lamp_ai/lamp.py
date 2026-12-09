"""ESP32 lamp bridge: newline-delimited JSON over USB serial, with a built-in simulator.

Protocol (one JSON object per line, 115200 baud):
  Pi -> ESP32: {"cmd":"ping"} | {"cmd":"get"} | {"cmd":"set","power":true,"bright":70,"mode":"warm"}
               {"cmd":"indicator","name":"watching","on":true} | {"cmd":"sync"}
  ESP32 -> Pi: {"evt":"hello","fw":"1.0","driver":"pwm"} | {"evt":"pong"}
               {"evt":"state","power":true,"bright":70,"mode":"warm","src":"touch","estimated":false}

Until an ESP32 answers on a serial port, the lamp runs in simulator mode so the rest of
the system (UI, voice, LLM tools) keeps working.
"""
from __future__ import annotations

import asyncio
import glob
import json
import logging
import os
import threading
import time

log = logging.getLogger("lamp")
MODES = ("warm", "neutral", "cool")
PING_AFTER_S = 10    # the firmware only talks on changes: ping it when the line has been quiet this long
SILENT_LIMIT_S = 30  # no byte at all for this long (e.g. a stalled USB read): reopen the port


class LampCommandError(Exception):
    """The bridge could not confirm the requested state."""


class LampBridge:
    def __init__(self, cfg: dict, on_change):
        self.cfg = cfg
        self.on_change = on_change
        self.state = {"connected": False, "port": None, "power": True, "brightness": 60,
                      "mode": "neutral", "driver": None, "estimated": False, "fw": None, "src": "init"}
        self._ser = None
        self._command_lock = asyncio.Lock()
        self._idle = asyncio.Event()
        self._idle.set()
        self._result: asyncio.Future | None = None
        self._readback: asyncio.Future | None = None
        self._accepted = False
        self._needs_readback = False
        self._wlock = threading.Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._stop = threading.Event()
        self._bad_until: dict[str, float] = {}
        self._known = False  # True once the ESP32 has reported a real state in this process

    # ---- lifecycle -------------------------------------------------------
    async def start(self) -> None:
        self._loop = asyncio.get_running_loop()
        if self.cfg.get("port", "auto") == "sim":
            log.info("lamp: simulator mode (port = sim)")
            return
        threading.Thread(target=self._serial_thread, daemon=True, name="lamp-serial").start()

    def stop(self) -> None:
        self._stop.set()

    # ---- public API (async, called from the event loop) ------------------
    async def set(self, power=None, brightness=None, mode=None, src: str = "app",
                  require_hardware: bool = False, delta: int | None = None) -> dict:
        async with self._command_lock:
            if delta is not None:
                brightness = (self.state["brightness"] if self.state["power"] else 0) + delta
            return await self._set(power, brightness, mode, src, require_hardware)

    async def _set(self, power, brightness, mode, src: str, require_hardware: bool) -> dict:
        upd: dict = {}
        if brightness is not None or mode in MODES:
            if brightness is not None:
                upd["brightness"] = max(1, min(100, int(brightness)))
            if power is None:
                power = True  # changing brightness or colour turns the lamp on, as tapping it does
        if power is not None:
            upd["power"] = bool(power)
        if mode in MODES:
            upd["mode"] = mode
        if not upd:
            return dict(self.state)
        if self._ser is None or not self.state["connected"]:
            if require_hardware and self.cfg.get("port") != "sim":
                raise LampCommandError("disconnected")
            self.state.update(upd, src=src)
            self._notify()
            return dict(self.state)

        payload = {"cmd": "set", **{("bright" if k == "brightness" else k): v for k, v in upd.items()}}
        loop = asyncio.get_running_loop()
        try:
            async with asyncio.timeout(14):
                if self._needs_readback:
                    self._readback = loop.create_future()
                    if not await asyncio.to_thread(self._send, {"cmd": "get"}):
                        raise LampCommandError("serial write")
                    if not await self._readback:
                        raise LampCommandError("disconnected")
                    self._needs_readback = False
                await self._idle.wait()
                self._result = loop.create_future()
                self._accepted = False
                self._needs_readback = True
                if not await asyncio.to_thread(self._send, payload):
                    raise LampCommandError("serial write")
                confirmed = await self._result
                if confirmed is None:
                    raise LampCommandError("disconnected")
                self._needs_readback = False
                if any(confirmed[key] != value for key, value in upd.items()):
                    raise LampCommandError("unexpected lamp state")
                return confirmed
        except TimeoutError as exc:
            self._needs_readback = True
            raise LampCommandError("confirmation timed out") from exc
        finally:
            self._result = self._readback = None

    async def adjust(self, delta: int, src: str = "app", require_hardware: bool = False) -> dict:
        return await self.set(power=True, delta=delta, src=src, require_hardware=require_hardware)

    async def indicator(self, name: str, on: bool) -> None:
        if self._ser is not None:
            await asyncio.to_thread(self._send, {"cmd": "indicator", "name": name, "on": bool(on)})

    # ---- serial thread ---------------------------------------------------
    def _candidates(self) -> list[str]:
        p = self.cfg.get("port", "auto")
        if p != "auto":
            return [p]
        return sorted(glob.glob("/dev/ttyUSB*")) + sorted(glob.glob("/dev/ttyACM*"))

    def _serial_thread(self) -> None:
        try:
            import serial  # pyserial
        except ImportError:
            log.warning("pyserial not installed: lamp stays in simulator mode")
            return
        while not self._stop.is_set():
            now = time.time()
            port = next((p for p in self._candidates()
                         if os.path.exists(p) and self._bad_until.get(p, 0) < now), None)
            if not port:
                time.sleep(3)
                continue
            try:
                ser = serial.Serial(port, int(self.cfg.get("baud", 115200)), timeout=0.5, write_timeout=1)
            except Exception as e:  # busy / permission
                log.debug("cannot open %s: %s", port, e)
                self._bad_until[port] = now + 30
                continue
            if not self._handshake(ser):
                log.info("%s: no Lamp-AI firmware answered, ignoring it for 60s", port)
                ser.close()
                self._bad_until[port] = time.time() + 60
                continue
            log.info("ESP32 lamp connected on %s", port)
            self._ser = ser
            self._post(self._set_conn, True, port)
            self._send({"cmd": "get"})
            try:
                last_rx = last_ping = time.monotonic()
                while not self._stop.is_set():
                    line = ser.readline()
                    now = time.monotonic()
                    if line:
                        last_rx = now
                        self._handle_line(line)
                        continue
                    if now - last_rx > SILENT_LIMIT_S:
                        raise TimeoutError(f"no data from the ESP32 for {SILENT_LIMIT_S} s")
                    if now - last_rx > PING_AFTER_S and now - last_ping > PING_AFTER_S / 2:
                        last_ping = now
                        self._send({"cmd": "ping"})
            except Exception as e:
                log.warning("lamp serial error: %s", e)
            finally:
                self._ser = None
                try:
                    ser.close()
                except Exception:
                    pass
                self._post(self._set_conn, False, None)
            time.sleep(2)

    def _handshake(self, ser) -> bool:
        deadline = time.time() + 6  # ESP32 resets when the port opens
        last_ping = 0.0
        while time.time() < deadline:
            if time.time() - last_ping > 1.0:
                try:
                    ser.write(b'{"cmd":"ping"}\n')
                except Exception:
                    return False
                last_ping = time.time()
            line = ser.readline()
            msg = self._parse(line)
            if msg and msg.get("evt") in ("hello", "pong", "state"):
                self._post(self._apply_msg, msg)
                return True
        return False

    def _send(self, obj: dict) -> bool:
        ser = self._ser
        if ser is None:
            return False
        with self._wlock:
            if ser is not self._ser:
                return False
            try:
                ser.write((json.dumps(obj) + "\n").encode())
                return True
            except Exception as e:
                log.warning("lamp write failed: %s", e)
                return False

    def _send_when_open(self, obj: dict) -> None:
        """Send once the port is in use again (a restart is often seen during the handshake)."""
        deadline = time.time() + 5
        while time.time() < deadline and not self._stop.is_set():
            if self._ser is not None and self._send(obj):
                return
            time.sleep(0.1)
        log.warning("could not restore the lamp estimate after an ESP32 restart")

    @staticmethod
    def _parse(line: bytes) -> dict | None:
        try:
            s = line.decode(errors="ignore").strip()
            return json.loads(s) if s.startswith("{") else None
        except ValueError:
            return None

    def _handle_line(self, line: bytes) -> None:
        msg = self._parse(line)
        if msg:
            self._post(self._apply_msg, msg)

    # ---- state updates (run in the event loop) ---------------------------
    def _post(self, fn, *args) -> None:
        if self._loop is not None:
            self._loop.call_soon_threadsafe(fn, *args)

    def _set_conn(self, connected: bool, port) -> None:
        self.state.update(connected=connected, port=port)
        self._idle.set()
        self._needs_readback = connected
        if not connected:
            if self._result is not None and not self._result.done():
                self._result.set_result(None)
            if self._readback is not None and not self._readback.done():
                self._readback.set_result(False)
        self._notify()

    def _apply_msg(self, msg: dict) -> None:
        evt = msg.get("evt")
        if evt in ("hello", "pong"):
            if evt == "pong" and self.state["fw"] == msg.get("fw") and self.state["driver"] == msg.get("driver"):
                return  # keep-alive answer, nothing changed
            self.state.update(fw=msg.get("fw"), driver=msg.get("driver"))
        elif evt == "state" and msg.get("src") == "boot" and self._known:
            # The ESP32 restarted (USB re-plug, brown-out) but the lamp kept its own 12 V supply and its
            # state. The firmware's fresh estimate ("off") is wrong, so hand it the last known state.
            log.warning("ESP32 restarted: restoring lamp estimate power=%s bright=%s mode=%s",
                        self.state["power"], self.state["brightness"], self.state["mode"])
            restore = {"cmd": "assume", "power": self.state["power"], "bright": self.state["brightness"],
                       "mode": self.state["mode"]}
            threading.Thread(target=self._send_when_open, args=(restore,), daemon=True).start()
            return
        elif evt == "state":
            upd = {}
            if "power" in msg:
                upd["power"] = bool(msg["power"])
            if "bright" in msg:
                upd["brightness"] = int(msg["bright"])
            if msg.get("mode") in MODES:
                upd["mode"] = msg["mode"]
            upd["estimated"] = bool(msg.get("estimated", False))
            upd["src"] = msg.get("src", "esp32")
            if upd["src"] in ("touch", "boot", "assume"):
                log.info("lamp state from %s: power=%s bright=%s mode=%s", upd["src"], upd.get("power"),
                         upd.get("brightness"), upd.get("mode"))
            if upd["src"] != "boot":
                self._known = True
            busy = bool(msg.get("busy"))
            if busy:
                self._idle.clear()
            else:
                self._idle.set()
                self.state.update(upd)
            source = upd["src"]
            if source == "get" and self._readback is not None and not self._readback.done():
                self._readback.set_result(True)
            if self._result is not None and not self._result.done():
                if source == "pi":
                    self._accepted = True
                if self._accepted and not busy and source in ("pi", "done"):
                    if {"power", "brightness", "mode"} <= upd.keys():
                        self._result.set_result(dict(self.state))
        elif evt == "log":
            log.info("esp32: %s", msg.get("msg"))
            return
        else:
            return
        self._notify()

    def _notify(self) -> None:
        try:
            self.on_change(dict(self.state))
        except Exception:
            log.exception("lamp on_change failed")
