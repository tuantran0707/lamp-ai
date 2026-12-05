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


class LampBridge:
    def __init__(self, cfg: dict, on_change):
        self.cfg = cfg
        self.on_change = on_change
        self.state = {"connected": False, "port": None, "power": True, "brightness": 60,
                      "mode": "neutral", "driver": None, "estimated": False, "fw": None, "src": "init"}
        self._ser = None
        # Flow control: firmware that reports "busy" is pressing out a command for seconds (touchsim);
        # commands arriving meanwhile are merged into one and sent when it reports it is done.
        self._flow = False
        self._busy_until = 0.0
        self._pending: dict | None = None
        self._wlock = threading.Lock()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._stop = threading.Event()
        self._bad_until: dict[str, float] = {}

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
    async def set(self, power=None, brightness=None, mode=None, src: str = "app") -> dict:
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
            return self.state
        self.state.update(upd, src=src)
        self._notify()
        if self._ser is not None:
            payload = {"cmd": "set"}
            if "power" in upd:
                payload["power"] = upd["power"]
            if "brightness" in upd:
                payload["bright"] = upd["brightness"]
            if "mode" in upd:
                payload["mode"] = upd["mode"]
            if self._flow and time.time() < self._busy_until:
                self._pending = {**(self._pending or {}), **payload}  # latest wish wins
            else:
                await asyncio.to_thread(self._send_cmd, payload)
        return self.state

    def _send_cmd(self, payload: dict) -> None:
        if self._flow:
            self._busy_until = time.time() + 20  # until the ESP32 says it is done (or 20 s, if it never does)
        self._send(payload)

    def _flush_pending(self) -> None:
        if self._pending and self._ser is not None:
            payload, self._pending = self._pending, None
            threading.Thread(target=self._send_cmd, args=(payload,), daemon=True).start()
            self._busy_until = time.time() + 20

    async def adjust(self, delta: int) -> dict:
        base = self.state["brightness"] if self.state["power"] else 0
        return await self.set(power=True, brightness=base + delta)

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
                ser = serial.Serial(port, int(self.cfg.get("baud", 115200)), timeout=0.5)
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
                while not self._stop.is_set():
                    line = ser.readline()
                    if line:
                        self._handle_line(line)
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

    def _send(self, obj: dict) -> None:
        ser = self._ser
        if ser is None:
            return
        with self._wlock:
            try:
                ser.write((json.dumps(obj) + "\n").encode())
            except Exception as e:
                log.warning("lamp write failed: %s", e)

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
        self._busy_until, self._pending = 0.0, None
        self._notify()

    def _apply_msg(self, msg: dict) -> None:
        evt = msg.get("evt")
        if evt == "hello":
            self.state.update(fw=msg.get("fw"), driver=msg.get("driver"))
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
            if self._pending:
                # a newer wish is queued and already shown: don't flash back to the one still running
                upd = {k: upd[k] for k in ("estimated",)}
            if "busy" in msg:
                self._flow = True
                if msg["busy"]:
                    self._busy_until = time.time() + 20
                else:
                    self._busy_until = 0.0
                    self._flush_pending()
            self.state.update(upd)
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
