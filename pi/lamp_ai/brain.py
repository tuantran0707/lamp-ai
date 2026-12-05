"""Lamp-AI brain service: wires vision rules, lamp, voice, chat and the web UIs together.

Run:  python -m lamp_ai.brain [--config /etc/lamp-ai/lamp-ai.toml]
"""
from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import logging
import signal
import time
from pathlib import Path

from aiohttp import web

from . import commands, phrases
from .config import load_config, section
from .lamp import LampBridge
from .llm import ChatAgent
from .rules import Event, RuleEngine, merge_stats
from .speech import STT, TTS, Player, make_beep
from .store import Store, today
from .voice import VoiceService
from .web import make_app

log = logging.getLogger("brain")
VIEWERS_FILE = Path("/run/lamp-ai/viewers.json")
EVENT_EXPR = {"posture": "concerned", "phone": "concerned", "break": "happy", "praise": "happy",
              "returned": "happy", "greet": "happy", "dark": "speaking", "calibrated": "happy",
              "calibration_failed": "concerned"}
ALERT_KINDS = {"posture", "phone", "break", "praise", "greet", "dark", "returned"}


class Brain:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        g = section(cfg, "general")
        self.name = g.get("lamp_name", "Lumi")
        self.store = Store(Path(g.get("data_dir", "/var/lib/lamp-ai")))
        settings = self.store.settings()
        self.rules_cfg = {**section(cfg, "rules"), **settings.get("rules", {})}
        self.engine = RuleEngine(self.rules_cfg, settings.get("baseline"))
        self.today = today()
        self.engine.stats = merge_stats(self.store.stats(self.today))
        self.lamp_cfg = {**section(cfg, "lamp"), **settings.get("lamp", {})}
        self.lamp = LampBridge(self.lamp_cfg, self._on_lamp_change)
        vcfg = {**section(cfg, "voice"), **settings.get("voice", {})}
        self.tts = TTS(vcfg, self.store.dir / "tts_cache")
        self._interrupted = False
        self.player = Player(vcfg)
        self.voice = VoiceService(vcfg, self)
        self.stt = STT(vcfg, lambda: self.voice.model)
        self.llm_cfg = {**section(cfg, "llm"), **settings.get("llm", {})}
        self.agent = ChatAgent(self.llm_cfg, self.store, self, self.name)
        self.clients: dict = {}  # websocket -> is_parent
        self.speech_lock = asyncio.Lock()
        self.speaking = False
        self.face = "idle"
        self.study_since: float | None = None
        self.vision_t = 0.0
        self.vision_fps = 0.0
        self.watchers = 0
        self._last_vision_push = 0.0
        self._last_snapshot_key = None
        self.beep = make_beep(self.store.dir / "tts_cache" / "_beep.wav")
        self._tasks: list[asyncio.Task] = []

    # ---- lifecycle -------------------------------------------------------
    async def start(self) -> None:
        await self.lamp.start()
        await self.voice.start()
        self._tasks.append(asyncio.create_task(self._housekeeping()))
        self.restart_prewarm()
        log.info("brain started (llm=%s, tts=%s, stt=%s)", self.agent.available, self.tts.provider, self.stt.provider)

    async def shutdown(self) -> None:
        for t in [*self._tasks, getattr(self, "_prewarm_task", None)]:
            if t:
                t.cancel()
        self.store.save_stats(self.engine.stats, self.today)
        await self.agent.end_session()
        self.lamp.stop()

    async def _housekeeping(self) -> None:
        last_save = time.time()
        vision_online = False
        while True:
            await asyncio.sleep(2)
            try:
                now = time.time()
                online = self.vision_online()
                if online != vision_online:
                    vision_online = online
                    await self.broadcast_state()
                calib = self.engine.calib
                if calib is not None and now > calib["until"] + 5:  # no camera data arrived
                    self.engine.calib = None
                    self._spawn(self.handle_event(Event("calibration_failed")))
                w = self._read_watchers()
                if w != self.watchers:
                    self.watchers = w
                    await self.lamp.indicator("watching", w > 0)
                    await self.broadcast_state()
                if today() != self.today:  # midnight rollover
                    self.store.save_stats(self.engine.stats, self.today)
                    self.today = today()
                    self.engine.stats = merge_stats(None)
                if now - last_save > 60:
                    last_save = now
                    self.store.save_stats(self.engine.stats, self.today)
                    self.store.prune_tts_cache()
                    await self.agent.maybe_end_session()
            except Exception:
                log.exception("housekeeping")

    @staticmethod
    def _read_watchers() -> int:
        try:
            return int(json.loads(VIEWERS_FILE.read_text()).get("count", 0))
        except Exception:
            return 0

    # ---- state / broadcast ------------------------------------------------
    def child_name(self) -> str:
        return self.store.child_name()

    def vision_online(self) -> bool:
        return time.time() - self.vision_t < 5

    def today_summary(self) -> dict:
        st = self.engine.stats
        return {"study_min": int(st["study_s"] // 60), "phone_min": round(st["phone_s"] / 60, 1),
                "posture_alerts": sum(v for k, v in st["alerts"].items() if k not in ("phone", "break")),
                "phone_alerts": st["alerts"].get("phone", 0), "chat_turns": st.get("chat_turns", 0),
                "praise": st.get("praise", 0), "sessions": st.get("sessions", 0)}

    def state(self) -> dict:
        snap = self.engine.snapshot
        return {
            "name": self.name, "child": self.child_name(), "face": self.face, "speaking": self.speaking,
            "study": self.engine.study, "study_since": self.study_since,
            "lamp": self.lamp.state, "study_light": self.study_light(), "voice": self.voice.status, "listening": self.voice.state == "listening",
            "vision": {"online": self.vision_online(), "fps": self.vision_fps,
                       "present": snap["present"], "calibrating": self.engine.calib is not None,
                       "has_baseline": snap["has_baseline"], "flags": snap["flags"], "phone": snap["phone"]},
            "watchers": self.watchers, "llm": self.agent.available, "tts": self.tts.provider,
            "stt": self.stt.provider, "today": self.today_summary(),
        }

    async def broadcast(self, msg: dict, parent_only: bool = False) -> None:
        data = json.dumps(msg, ensure_ascii=False)
        for ws, is_parent in list(self.clients.items()):
            if parent_only and not is_parent:
                continue
            try:
                await ws.send_str(data)
            except Exception:
                self.clients.pop(ws, None)

    async def broadcast_state(self) -> None:
        await self.broadcast({"type": "state", "state": self.state()})

    def _spawn(self, coro) -> None:
        t = asyncio.create_task(coro)
        t.add_done_callback(lambda task: task.cancelled() or task.exception() and
                            log.error("task failed", exc_info=task.exception()))

    # ---- callbacks from components ----------------------------------------
    def _on_lamp_change(self, state: dict) -> None:
        self._spawn(self.broadcast_state())

    def on_voice_status(self, status: str) -> None:
        log.info("voice status: %s", status)
        self._spawn(self.broadcast_state())

    def on_listening(self) -> None:
        self._spawn(self._listening_feedback())

    async def _listening_feedback(self) -> None:
        await self.set_face("listening")
        if self.player.available:
            await self.player.play(self.beep)

    def on_thinking(self) -> None:
        self._spawn(self.set_face("thinking"))

    async def set_face(self, expr: str) -> None:
        self.face = expr
        await self.broadcast_state()

    # ---- vision -----------------------------------------------------------
    async def on_vision(self, sample: dict) -> None:
        now = time.time()
        self.vision_t = now
        self.vision_fps = sample.get("fps", 0)
        for ev in self.engine.update(sample, now):
            self._spawn(self.handle_event(ev))
        snap = self.engine.snapshot
        key = (snap["present"], tuple(snap["flags"]), snap["phone"], snap["calibrating"])
        if key != self._last_snapshot_key:
            self._last_snapshot_key = key
            await self.broadcast_state()
        if now - self._last_vision_push >= 0.4:
            self._last_vision_push = now
            await self.broadcast({"type": "vision", **snap, "kp": sample.get("kp"),
                                  "phones": sample.get("phones"), "frame": sample.get("frame"),
                                  "fps": sample.get("fps")}, parent_only=True)

    async def handle_event(self, ev) -> None:
        self.store.log_event(ev.kind, ev.data)
        await self.broadcast({"type": "event", "kind": ev.kind, "data": ev.data, "t": time.time()})
        kind, name = ev.kind, self.child_name()
        if kind == "calibrated":
            self.store.update_settings(baseline=ev.data["baseline"])
        elif kind == "left":
            await self.set_face("sleepy")
            return
        elif kind == "dark":
            lamp = self.lamp.state
            if not self.lamp_cfg.get("auto_light", True) or (lamp["power"] and lamp["brightness"] >= 90):
                return
            await self.lamp.set(power=True, brightness=min(100, max(lamp["brightness"] + 25, 70)), src="auto")
        key = f"posture.{ev.data.get('type')}" if kind == "posture" else kind
        text = phrases.pick(key, name, **{k: v for k, v in ev.data.items() if k != "type"})
        if not text:
            return
        if kind in ALERT_KINDS and self.speaking:
            return  # never queue alerts behind ongoing speech
        await self.say(text, expr=EVENT_EXPR.get(kind, "speaking"))

    # ---- speech -------------------------------------------------------------
    async def say(self, text: str, expr: str = "speaking", after: str = "idle") -> None:
        async with self.speech_lock:
            self.speaking = self.voice.speaking = True
            self.face = expr
            await self.broadcast({"type": "caption", "who": "lumi", "text": text})
            await self.broadcast_state()
            self._interrupted = False
            pending: asyncio.Task | None = None
            try:
                parts = self.tts.split(text) or [text]
                # pipeline: synthesise sentence i+1 while sentence i is playing
                pending = asyncio.create_task(self.tts.synth(parts[0]))
                for i in range(len(parts)):
                    wav = await pending
                    pending = asyncio.create_task(self.tts.synth(parts[i + 1])) if i + 1 < len(parts) else None
                    if self._interrupted:
                        break
                    if wav and self.player.available:
                        await self.player.play(wav)
                    else:
                        await asyncio.sleep(min(8.0, 1.0 + len(parts[i]) * 0.05))
                    if self._interrupted:
                        break
            except Exception:
                log.exception("say failed")
            finally:
                if pending and not pending.done():
                    pending.cancel()
                self.speaking = self.voice.speaking = False
                away = self.engine.study and self.vision_online() and not self.engine.snapshot["present"]
                self.face = "sleepy" if away else after
                await self.broadcast_state()

    def stop_speaking(self) -> None:
        self._interrupted = True
        self.player.stop()

    def restart_prewarm(self) -> None:
        old = getattr(self, "_prewarm_task", None)
        if old and not old.done():
            old.cancel()
        self._prewarm_task = asyncio.create_task(self._prewarm_tts())

    async def _prewarm_tts(self) -> None:
        """Load the neural voice, then pre-render every fixed phrase in the background so
        reminders play instantly (each sentence takes several seconds to synthesise on a Pi 4)."""
        try:
            await self.tts.warmup()
            if self.tts.provider != "piper":
                return
            await asyncio.sleep(3)  # let a "Nghe thử" right after a settings change go first
            name = self.store.profile().get("name") or "bạn"
            todo: list[str] = []
            for key, options in phrases.PHRASES.items():
                for opt in options:
                    if "{" in opt.replace("{name}", ""):
                        continue  # contains a number/text filled in at run time
                    for part in self.tts.split(opt.replace("{name}", name)):
                        if part not in todo and not self.tts.cached(part):
                            todo.append(part)
            if todo:
                log.info("pre-rendering %d phrases with %s", len(todo), self.tts.provider)
            for part in todo:
                while self.speaking:
                    await asyncio.sleep(1)
                await self.tts.synth(part)
            if todo:
                log.info("phrase pre-rendering done")
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("tts prewarm failed")

    # ---- utterances & commands ----------------------------------------------
    async def on_heard(self, text: str | None) -> None:
        if not text:
            await self.say(phrases.pick("not_heard"), expr="concerned")
            return
        await self.handle_utterance(text, source="voice")

    async def handle_utterance(self, text: str, source: str = "screen") -> str:
        text = (text or "").strip()[:500]
        if not text:
            return ""
        await self.broadcast({"type": "caption", "who": "child", "text": text})
        _, rest = commands.strip_wake(text, self.voice.wakes)
        cmd = commands.match_command(rest or text)
        if cmd:
            return await self.exec_command(cmd[1], heard=text)
        await self.set_face("thinking")
        ctx = self.context()
        reply, expr = await self.agent.chat(text, ctx)
        self.engine.stats["chat_turns"] = self.engine.stats.get("chat_turns", 0) + 1
        await self.say(reply, expr=expr)
        return reply

    # ---- lamp ---------------------------------------------------------------
    def study_light(self) -> dict:
        """The light recommended for studying: neutral colour, 60% (configurable in [lamp])."""
        mode = self.lamp_cfg.get("study_mode", "neutral")
        return {"mode": mode if mode in ("warm", "neutral", "cool") else "neutral",
                "brightness": max(1, min(100, int(self.lamp_cfg.get("study_brightness", 60))))}

    def study_light_settings(self) -> dict:
        light = self.study_light()
        return {"study_mode": light["mode"], "study_brightness": light["brightness"]}

    async def set_lamp(self, power=None, brightness=None, mode=None, src: str = "app") -> dict:
        """Every lamp request goes through here: a plain "turn on" from off comes up as the study light."""
        if power is True and brightness is None and mode is None and not self.lamp.state["power"]:
            light = self.study_light()
            brightness, mode = light["brightness"], light["mode"]
        return await self.lamp.set(power=power, brightness=brightness, mode=mode, src=src)

    async def exec_command(self, action: dict, heard: str = "") -> str:
        log.info("command %s (%r)", action, heard)
        reply = phrases.pick("lamp_ok")
        if "lamp" in action:
            await self.set_lamp(**action["lamp"], src="voice")
        elif "lamp_preset" in action:
            light = self.study_light()
            await self.lamp.set(power=True, **light, src="voice")
            reply = phrases.pick("lamp_study", brightness=light["brightness"],
                                 light={"warm": "vàng", "cool": "trắng"}.get(light["mode"], "trung tính"))
        elif "lamp_delta" in action:
            await self.lamp.adjust(int(action["lamp_delta"]))
        elif "study" in action:
            await self.set_study(bool(action["study"]))
            return ""
        elif "time" in action:
            now = dt.datetime.now()
            reply = f"Bây giờ là {now.hour} giờ {now.minute} phút."
        elif "stop" in action:
            self.stop_speaking()
            await self.set_face("idle")
            return ""
        elif "calibrate" in action:
            await self.calibrate()
            return ""
        await self.say(reply, expr="happy")
        return reply

    def context(self) -> dict:
        return {"study": self.engine.study,
                "study_min": int((time.time() - self.study_since) // 60) if self.study_since else 0,
                "today_study_min": int(self.engine.stats["study_s"] // 60),
                "chat_turns_today": self.engine.stats.get("chat_turns", 0),
                "lamp": self.lamp.state}

    async def call_tool(self, name: str, args: dict) -> str:
        if name == "set_lamp":
            st = await self.set_lamp(power=args.get("power"), brightness=args.get("brightness"),
                                     mode=args.get("mode"), src="ai")
            return json.dumps({"ok": True, "power": st["power"], "brightness": st["brightness"],
                               "mode": st["mode"]})
        if name == "set_study_mode":
            await self.set_study(bool(args.get("on")), announce=False)
            return json.dumps({"ok": True, "study": self.engine.study})
        if name == "get_study_stats":
            return json.dumps(self.today_summary(), ensure_ascii=False)
        return json.dumps({"ok": False, "error": "unknown tool"})

    # ---- study mode ---------------------------------------------------------
    async def set_study(self, on: bool, announce: bool = True) -> None:
        if on == self.engine.study:
            return
        now, name = time.time(), self.child_name()
        if on:
            self.engine.set_study(True, now)
            self.study_since = now
            if self.lamp_cfg.get("study_light_on_start", True):
                await self.lamp.set(power=True, **self.study_light(), src="study")
            self.store.log_event("study_start")
            await self.broadcast_state()
            if announce:
                await self.say(phrases.pick("study_start", name), expr="happy")
            if self.engine.c.get("calibrate_on_study_start", True):
                self.engine.start_calibration(time.time())
                await self.broadcast_state()
        else:
            minutes = int((now - self.study_since) // 60) if self.study_since else 0
            self.engine.set_study(False, now)
            self.study_since = None
            self.store.log_event("study_end", {"minutes": minutes})
            self.store.save_stats(self.engine.stats, self.today)
            await self.broadcast_state()
            if announce:
                await self.say(phrases.pick("study_end", name, minutes=minutes), expr="happy")

    async def calibrate(self, announce: bool = True) -> None:
        if announce:
            await self.say(phrases.pick("calibrate"), expr="listening")
        self.engine.start_calibration(time.time())
        await self.broadcast_state()

    # ---- UI messages ----------------------------------------------------------
    async def on_ui_message(self, data: dict) -> None:
        typ = data.get("type")
        if typ == "lamp":
            await self.set_lamp(power=data.get("power"), brightness=data.get("brightness"),
                                mode=data.get("mode"), src="screen")
        elif typ == "lamp_preset":
            await self.lamp.set(power=True, **self.study_light(), src="screen")
        elif typ == "lamp_delta":
            await self.lamp.adjust(int(data.get("delta", 0)))
        elif typ == "study":
            self._spawn(self.set_study(bool(data.get("on"))))
        elif typ == "talk":
            if not self.voice.start_listening():
                await self.broadcast({"type": "toast", "text": "Chưa có micro: hãy dùng bàn phím nhé"})
        elif typ == "chat":
            self._spawn(self.handle_utterance(str(data.get("text", "")), source="screen"))
        elif typ == "stop":
            self.stop_speaking()
        elif typ == "calibrate":
            self._spawn(self.calibrate())
        elif typ == "poke":
            if not self.speaking:
                self._spawn(self._poke())

    async def _poke(self) -> None:
        await self.set_face("happy")
        await asyncio.sleep(1.5)
        if not self.speaking:
            await self.set_face("idle")

    # ---- parent features -------------------------------------------------------
    def apply_settings(self, rules: dict | None = None, lamp: dict | None = None, llm: dict | None = None,
                       voice: dict | None = None) -> dict:
        s = self.store.update_settings(**{k: v for k, v in (("rules", rules), ("lamp", lamp), ("llm", llm),
                                                              ("voice", voice)) if v})
        if voice:
            self.tts.update(**voice)
            self.restart_prewarm()  # re-render cached phrases with the new voice settings
        if rules:
            self.engine.update_config(rules)
        if lamp:
            self.lamp_cfg.update(lamp)
        if llm:
            self.llm_cfg.update(llm)
            self.agent.c.update(llm)
        return s


async def run(cfg: dict) -> None:
    brain = Brain(cfg)
    app = make_app(brain, cfg)
    runner = web.AppRunner(app, access_log=None)
    await runner.setup()
    wcfg = section(cfg, "web")
    site = web.TCPSite(runner, wcfg.get("host", "0.0.0.0"), int(wcfg.get("port", 8080)))
    await site.start()
    log.info("web UI on http://%s:%s", wcfg.get("host", "0.0.0.0"), wcfg.get("port", 8080))
    await brain.start()
    stop = asyncio.Event()
    loop = asyncio.get_running_loop()
    for sig in (signal.SIGTERM, signal.SIGINT):
        try:
            loop.add_signal_handler(sig, stop.set)
        except (NotImplementedError, AttributeError):
            pass
    try:
        await stop.wait()
    finally:
        await brain.shutdown()
        await runner.cleanup()


def main() -> None:
    ap = argparse.ArgumentParser(description="Lamp-AI brain service")
    ap.add_argument("--config")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    try:
        asyncio.run(run(load_config(args.config)))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
