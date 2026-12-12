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
from .cloud import ParentCloud
from .config import ROOT_DIR, load_config, section
from .english import English
from .lamp import LampBridge, LampCommandError
from .llm import ChatAgent
from .media import KIND_LABEL, AudioPlayer, Library
from .pomodoro import Pomodoro, study_plan
from .rules import Event, RuleEngine, merge_stats
from .speech import STT, TTS, Player, make_tones
from .store import Store, today
from .timetable import question_day, timetable_reply
from .voice import VoiceService
from .volume import SpeakerVolume
from .web import make_app

log = logging.getLogger("brain")
VIEWERS_FILE = Path("/run/lamp-ai/viewers.json")
EVENT_EXPR = {"posture": "concerned", "phone": "concerned", "break": "happy", "praise": "happy",
              "returned": "happy", "greet": "happy", "dark": "speaking", "calibrated": "happy",
              "calibration_failed": "concerned", "calibration_retry": "speaking"}
ALERT_KINDS = {"posture", "phone", "break", "praise", "greet", "dark", "returned"}
FUN_DEFAULTS = {"allow_in_study": False, "daily_limit_min": 45, "volume": 70}
SCREEN_FUN = {"games", "videos"}         # count towards the daily entertainment limit
STUDY_BLOCKED = {"games", "videos", "books"}
LEARNING_VIDEO_APPS = {"skills", "reading", "science"}
SFX = {"correct": [(660, 90), (880, 140)], "wrong": [(240, 120), (200, 180)],
       "win": [(523, 110), (659, 110), (784, 110), (1047, 260)], "flip": [(900, 40)]}


class Brain:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        g = section(cfg, "general")
        self.name = g.get("lamp_name", "Lumi")
        self.store = Store(Path(g.get("data_dir", "/var/lib/lamp-ai")))
        settings = self.store.settings()
        self.rules_cfg = {**section(cfg, "rules"), **settings.get("rules", {})}
        self.engine = RuleEngine(self.rules_cfg, settings.get("baseline"))
        self.pomodoro = Pomodoro(settings.get("pomodoro"))
        self.engine.c["pomodoro"] = True
        self.cloud = ParentCloud(self, section(cfg, "cloud"))
        self.today = today()
        self.engine.stats = merge_stats(self.store.stats(self.today))
        self.lamp_cfg = {**section(cfg, "lamp"), **settings.get("lamp", {})}
        self.lamp = LampBridge(self.lamp_cfg, self._on_lamp_change)
        vcfg = {**section(cfg, "voice"), **settings.get("voice", {})}
        self.tts = TTS(vcfg, self.store.dir / "tts_cache")
        self._interrupted = False
        self._speech_pending: asyncio.Task | None = None
        self.player = Player(vcfg)
        self.speaker = SpeakerVolume()
        self.voice = VoiceService(vcfg, self)
        self.stt = STT(vcfg, lambda: self.voice.model)
        self.llm_cfg = {**section(cfg, "llm"), **settings.get("llm", {})}
        self.agent = ChatAgent(self.llm_cfg, self.store, self, self.name)
        self.clients: dict = {}  # websocket -> is_parent
        self.speech_lock = asyncio.Lock()
        self._lamp_feedback_lock = asyncio.Lock()
        self.lamp_feedback: dict | None = None
        self._feedback_clear: asyncio.TimerHandle | None = None
        self._feedback_owner: object | None = None
        self.lamp_reply_playing = False
        self.speaking = False
        self.speech_preparing = False
        self.face = "idle"
        self.study_since: float | None = None
        self.vision_t = 0.0
        self.vision_fps = 0.0
        self.watchers = 0
        self._last_vision_push = 0.0
        self._last_snapshot_key = None
        cues = self.store.dir / "tts_cache"
        # Rising "ting-ting": speak now. Soft falling "tick": Lumi has the sentence, stop talking.
        self.listen_cue = make_tones(cues / "_listen_start.wav", [(784, 70), (1175, 120)], amp=15000)
        self.done_cue = make_tones(cues / "_listen_done.wav", [(1047, 55), (784, 85)], amp=10000)
        self._tasks: list[asyncio.Task] = []
        # entertainment & learning: audiobooks, music, videos, English words and games
        self.fun_cfg = {**FUN_DEFAULTS, **section(cfg, "fun"), **settings.get("fun", {})}
        mcfg = section(cfg, "media")
        self.library = Library(Path(mcfg.get("bundled_dir", ROOT_DIR / "media")), self.store.dir / "media",
                               self.store.dir / "media_cache")
        self.library.voice_tag = self._book_voice_tag()
        self.audio = AudioPlayer(self.player.device, lambda: self._spawn(self.broadcast_state()))
        self.audio.volume = int(self.fun_cfg.get("volume", 70))
        self.english = English(self.store.dir)
        self.sfx_player = Player(vcfg)
        self.sfx = {k: make_tones(self.store.dir / "tts_cache" / f"_sfx_{k}.wav", v) for k, v in SFX.items()}
        self.screen_app: str | None = None   # what the screen shows: words | games | videos | books | music
        self.video: dict | None = None       # {"id", "title", "playing"} reported by the screen
        self._listen_hold = False
        self._video_paused_for_voice = False
        self._fun_tick = time.time()

    # ---- lifecycle -------------------------------------------------------
    async def start(self) -> None:
        await self.lamp.start()
        await self.voice.start()
        self._tasks.append(asyncio.create_task(self._housekeeping()))
        if self.cloud.origin:
            self._tasks.append(asyncio.create_task(self.cloud.run()))
        self.restart_prewarm()
        log.info("brain started (llm=%s, tts=%s, stt=%s)", self.agent.available, self.tts.provider, self.stt.provider)

    async def shutdown(self) -> None:
        if self._feedback_clear is not None:
            self._feedback_clear.cancel()
        for t in [*self._tasks, getattr(self, "_prewarm_task", None)]:
            if t:
                t.cancel()
        self.store.save_stats(self.engine.stats, self.today)
        await self.audio.stop()
        await self.agent.end_session()
        self.lamp.stop()

    async def _housekeeping(self) -> None:
        last_save = time.time()
        last_volume_check = 0.0
        vision_online = False
        while True:
            await asyncio.sleep(2)
            try:
                now = time.time()
                await self._advance_study()
                if now - last_volume_check >= 6:
                    last_volume_check = now
                    previous = self.speaker.volume
                    if await self.speaker.refresh() != previous:
                        await self.broadcast_state()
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
                await self._fun_housekeeping(now)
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
            "name": self.name, "child": self.child_name(),
            "face": "listening" if self.voice.listening else self.face, "speaking": self.speaking,
            "speech_preparing": self.speech_preparing,
            "speaker_volume": self.speaker.volume,
            "study": self.engine.study, "study_since": self.study_since,
            "pomodoro": self.pomodoro.state(),
            "lamp": {**self.lamp.state, "simulated": self.lamp_cfg.get("port") == "sim"},
            "study_light": self.study_light(),
            "voice": self.voice.status, "listening": self.voice.listening,
            "voice_phase": self.voice.phase, "lamp_feedback": self.lamp_feedback,
            "lamp_reply_playing": self.lamp_reply_playing,
            "vision": {"online": self.vision_online(), "fps": self.vision_fps,
                       "present": snap["present"], "calibrating": self.engine.calib is not None,
                       "has_baseline": snap["has_baseline"], "flags": snap["flags"], "phone": snap["phone"]},
            "watchers": self.watchers, "llm": self.agent.available, "tts": self.tts.provider,
            "stt": self.stt.provider, "today": self.today_summary(),
            "media": self.audio.state(), "video": self.video, "app": self.screen_app, "fun": self.fun_status(),
            "english": {"learned": self.english.summary()["learned"], "total": len(self.english.words),
                        "voice": self.tts.en_provider()},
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

    def on_listening(self, requested_at: float, cue: bool = True) -> None:
        if self.lamp_feedback and self.lamp_feedback["phase"] != "working":
            self.lamp_feedback = None
        self._spawn(self._listening_feedback(requested_at, cue))

    def on_voice_level(self, info: dict) -> None:
        self._spawn(self.broadcast({"type": "voice_level", **info}))

    def on_capture_end(self, heard: bool) -> None:
        if heard and self.player.available:
            self._spawn(self._play_cue(self.done_cue))

    async def _play_cue(self, path) -> None:
        async with self.speech_lock:
            await self.player.play(path)

    def on_wake_preview(self) -> None:
        self._spawn(self.broadcast_state())

    def on_voice_activity(self) -> None:
        self._spawn(self.broadcast_state())

    async def _listening_feedback(self, requested_at: float, cue: bool = True) -> None:
        try:
            await self.broadcast_state()
            if not self._listen_hold:          # music and videos make way while the child talks
                self._listen_hold = True
                await self.audio.hold()
                if self.video and self.video.get("playing"):
                    self._video_paused_for_voice = True
                    await self.broadcast({"type": "media_cmd", "action": "pause"})
            played = False
            if cue and self.player.available:
                async with self.speech_lock:
                    if self.voice.listening and self.voice.listen_started == requested_at:
                        await self.player.play(self.listen_cue)
                        played = True
        finally:
            self.voice.begin_capture(requested_at, settle=played)

    def on_listen_done(self) -> None:
        self._spawn(self._end_listen_hold())

    async def _end_listen_hold(self) -> None:
        await self.broadcast_state()
        if self._listen_hold:
            self._listen_hold = False
            await self.audio.release()
        if self._video_paused_for_voice:
            self._video_paused_for_voice = False
            if self.video and (self.screen_app == "videos" or self.screen_app in LEARNING_VIDEO_APPS):
                await self.broadcast({"type": "media_cmd", "action": "resume"})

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
            try:
                await self.lamp.set(power=True, brightness=min(100, max(lamp["brightness"] + 25, 70)),
                                    mode=None if lamp["power"] else self.study_light()["mode"], src="auto")
            except LampCommandError as exc:
                log.warning("automatic lamp command not confirmed: %s", exc)
        key = f"posture.{ev.data.get('type')}" if kind == "posture" else kind
        if kind == "calibration_failed" and ev.data.get("problem"):
            key = "calibration_crooked"
        if kind == "posture" and f"{key}.{ev.data.get('side')}" in phrases.PHRASES:
            key = f"{key}.{ev.data['side']}"  # say which shoulder is lower
        text = phrases.pick(key, name, **{k: v for k, v in ev.data.items() if k not in ("type", "side")})
        if not text:
            return
        if kind in ALERT_KINDS and self.speech_lock.locked():
            return  # never queue alerts behind ongoing speech
        await self.say(text, expr=EVENT_EXPR.get(kind, "speaking"))

    # ---- speech -------------------------------------------------------------
    async def say(self, text, expr: str = "speaking", after: str = "idle", caption: bool = True,
                  on_playback=None) -> None:
        """Speak Vietnamese text, or a list of (lang, text) parts such as [("en", "apple"), ("vi", "quả táo")]."""
        if isinstance(text, str):
            chunks = [("vi", text)]
        else:
            chunks = [(lang if lang in ("vi", "en") else "vi", str(s)) for lang, s in text if str(s).strip()]
        chunks = [(lang, s.strip()) for lang, s in chunks if s.strip()]
        if not chunks:
            return
        shown = " ".join(s for _, s in chunks)
        async with self.speech_lock:
            self._interrupted = False
            self.speech_preparing = True
            self.face = "thinking"
            pending: asyncio.Task | None = None
            held_audio = False
            started = False

            async def playback_started() -> None:
                nonlocal started
                if self._interrupted:
                    self.player.stop()
                    return
                if started:
                    return
                started = True
                self.speech_preparing = False
                self.speaking = self.voice.speaking = True
                self.face = expr
                if on_playback is not None:
                    await on_playback()
                else:
                    await self.broadcast_state()
                if caption:
                    await self.broadcast({"type": "caption", "who": "lumi", "text": shown})

            try:
                await self.broadcast_state()
                if self._interrupted:
                    return
                parts = [(lang, p) for lang, s in chunks for p in ((self.tts.split(s) or [s]) if lang == "vi" else [s])]
                # pipeline: synthesise sentence i+1 while sentence i is playing
                pending = asyncio.create_task(self.tts.synth(parts[0][1], parts[0][0]))
                for i in range(len(parts)):
                    self._speech_pending = pending
                    wav = await pending
                    pending = (asyncio.create_task(self.tts.synth(parts[i + 1][1], parts[i + 1][0]))
                               if i + 1 < len(parts) else None)
                    self._speech_pending = pending
                    if self._interrupted:
                        break
                    if wav and self.player.available:
                        if not held_audio:
                            held_audio = True
                            self.voice.speaking = True
                            await self.audio.hold()
                            if self._interrupted:
                                break
                        await self.player.play(wav, on_start=playback_started if not started else None)
                    if self._interrupted:
                        break
                if not started and not self._interrupted and caption:
                    await self.broadcast({"type": "caption", "who": "lumi", "text": shown})
            except asyncio.CancelledError:
                if not self._interrupted or asyncio.current_task().cancelling():
                    raise
            except Exception:
                log.exception("say failed")
            finally:
                if pending and not pending.done():
                    pending.cancel()
                self._speech_pending = None
                if held_audio:
                    await self.audio.release()
                self.speech_preparing = False
                self.speaking = self.voice.speaking = False
                away = self.engine.study and self.vision_online() and not self.engine.snapshot["present"]
                self.face = "sleepy" if away else after
                await self.broadcast_state()

    def stop_speaking(self) -> None:
        self._interrupted = True
        if self._speech_pending is not None:
            self._speech_pending.cancel()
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
            todo = [p for text in phrases.LAMP_FEEDBACK.values() for p in self.tts.split(text)
                    if not self.tts.cached(p)]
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
                await self._wait_quiet()
                await self.tts.synth(part)
            if todo:
                log.info("phrase pre-rendering done")
            await self._prewarm_learning()
        except asyncio.CancelledError:
            raise
        except Exception:
            log.exception("tts prewarm failed")

    async def _prewarm_learning(self) -> None:
        """English words (both voices) first, then the bundled stories as audiobooks."""
        todo = []
        for w in self.english.words:
            for lang, s in (("en", w["en"]), ("vi", w["vi"]), ("en", w["ex"])):
                if not self.tts.cached(s, lang):
                    todo.append((lang, s))
        if todo:
            log.info("pre-rendering %d English word sounds", len(todo))
        for lang, s in todo:
            await self._wait_quiet()
            await self.tts.synth(s, lang)
        for item in self.library.items("books"):
            if item["story"] and not self.library.book_ready(item):
                await self.library.render_book(item, self.tts, self.tts.split, pause=self._wait_quiet)
                await self.broadcast_state()

    async def _wait_quiet(self) -> None:
        while (self.speech_lock.locked() or self.voice.listening or self.voice.state == "busy"
               or (self.lamp_feedback or {}).get("phase") == "working"):
            await asyncio.sleep(1)

    def _book_voice_tag(self) -> str:
        t = self.tts
        return f"{t.cache_path('').stem}|{t.cache_path('', 'en').stem}"

    # ---- utterances & commands ----------------------------------------------
    async def on_heard(self, text: str | None) -> None:
        if not text:
            await self.say(phrases.pick("not_heard"), expr="concerned")
            return
        await self.handle_utterance(text, source="voice")

    async def on_unclear_power(self) -> str:
        reply = phrases.LAMP_FEEDBACK["unclear_power"]
        await self.say(reply, expr="concerned")
        return reply

    async def handle_utterance(self, text: str, source: str = "screen") -> str:
        text = (text or "").strip()[:500]
        if not text:
            return ""
        await self.broadcast({"type": "caption", "who": "child", "text": text})
        _, rest = commands.strip_wake(text, self.voice.wakes)
        day = question_day(rest or text)
        if day is not None:
            return await self.exec_command({"timetable": day}, source=source)
        match = commands.match_spoken_command if source == "voice" else commands.match_command
        cmd = match(rest or text)
        if cmd:
            return await self.exec_command(cmd[1], heard=rest or text, source=source)
        await self.set_face("thinking")
        ctx = self.context()
        reply, expr = await self.agent.chat(text, ctx)
        self.engine.stats["chat_turns"] = self.engine.stats.get("chat_turns", 0) + 1
        self.store.log_event("conversation")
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

    async def set_lamp(self, power=None, brightness=None, mode=None, src: str = "app",
                       require_hardware: bool = False) -> dict:
        """Every lamp request goes through here: a plain "turn on" from off comes up as the study light."""
        if power is True and brightness is None and mode is None and not self.lamp.state["power"]:
            light = self.study_light()
            brightness, mode = light["brightness"], light["mode"]
        return await self.lamp.set(power=power, brightness=brightness, mode=mode, src=src,
                                   require_hardware=require_hardware)

    async def adjust_lamp(self, delta: int, src: str = "app", require_hardware: bool = False) -> dict:
        """Brighter / dimmer. From off, "brighter" turns on the study light instead of a dim cool white."""
        if not self.lamp.state["power"]:
            if delta <= 0:
                return dict(self.lamp.state)
            return await self.set_lamp(power=True, src=src, require_hardware=require_hardware)
        return await self.lamp.adjust(delta, src=src, require_hardware=require_hardware)

    def _clear_lamp_feedback(self) -> None:
        self.lamp_feedback = None
        self._spawn(self.broadcast_state())

    async def run_lamp_command(self, action: dict, src: str, announce: bool = True, strict: bool = False) -> str:
        if self._lamp_feedback_lock.locked():
            # The lamp is still pressing out the previous request (touchsim can take ~10 s). Queuing this
            # one would replay it long after the child has moved on, so it is refused instead.
            log.info("lamp command refused while busy src=%s action=%s", src, action)
            text = phrases.LAMP_FEEDBACK["busy"]
            if strict:
                raise LampCommandError("busy")
            if src == "screen":
                await self.broadcast({"type": "toast", "text": text, "ok": False})
            elif announce:
                await self.say(text, expr="concerned", caption=False)
            return text
        owner = object()
        async with self._lamp_feedback_lock:   # held only while the lamp itself is changing
            if self._feedback_clear is not None:
                self._feedback_clear.cancel()
                self._feedback_clear = None
            self._feedback_owner = owner
            self.lamp_reply_playing = False
            started = time.monotonic()
            before = dict(self.lamp.state)
            target = action.get("lamp", {})
            delta = action.get("lamp_delta")
            working = "Đang chỉnh đèn…"
            if delta:
                working = "Đang tăng độ sáng…" if delta > 0 else "Đang giảm độ sáng…"
            elif "lamp_preset" in action:
                working = "Đang bật đèn học…"
            elif target.get("power") is False:
                working = "Đang tắt đèn…"
            elif target.get("power") is True:
                working = "Đang bật đèn…"
            if announce and self.speech_lock.locked():
                self.stop_speaking()   # including the spoken reply of the previous lamp command
            self.lamp_feedback = {"phase": "working", "text": working}
            await self.broadcast_state()
            ok = False
            try:
                if not before["connected"] and self.lamp_cfg.get("port") != "sim":
                    raise LampCommandError("disconnected")
                if delta is not None:
                    result = await self.adjust_lamp(delta, src=src, require_hardware=True)
                else:
                    if "lamp_preset" in action:
                        target = {"power": True, **self.study_light()}
                    result = await self.set_lamp(**target, src=src, require_hardware=True)
                if not result["connected"]:
                    key = "simulated"
                elif "lamp_preset" in action:
                    key = "study"
                elif not result["power"]:
                    key = "already_off" if not before["power"] else "off"
                elif not before["power"]:
                    key = "on"
                elif result["brightness"] != before["brightness"] and (delta is not None or "brightness" in target):
                    key = "brighter" if result["brightness"] > before["brightness"] else "dimmer"
                elif target.get("mode"):
                    key = result["mode"]
                elif "brightness" in target or delta:
                    key = "unchanged"
                else:
                    key = "already_on"
                ok = True
            except LampCommandError as exc:
                log.warning("lamp command not confirmed: %s", exc)
                key = "disconnected" if str(exc) == "disconnected" else "unconfirmed"
            confirmed = time.monotonic()
            text = phrases.LAMP_FEEDBACK[key]
            log.info("lamp feedback src=%s result=%s action_ms=%.0f", src, key, (confirmed - started) * 1000)
            self.lamp_feedback = {"phase": "done" if ok else "error", "text": text}
            await self.broadcast_state()

        # Speak outside the lock: the next command may start right away and cuts this reply short.
        async def playback_started() -> None:
            if self._feedback_owner is not owner:
                return
            self.lamp_reply_playing = True
            log.info("lamp reply playback src=%s after_result_ms=%.0f", src,
                     (time.monotonic() - confirmed) * 1000)
            await self.broadcast_state()

        try:
            if announce:
                await self.say(text, expr="happy" if ok else "concerned", caption=False,
                               on_playback=playback_started)
        finally:
            if self._feedback_owner is owner:
                self.lamp_reply_playing = False
                self._feedback_clear = asyncio.get_running_loop().call_later(4, self._clear_lamp_feedback)
                await self.broadcast_state()
        if strict and not ok:
            raise LampCommandError(key)
        return text

    async def exec_command(self, action: dict, heard: str = "", source: str = "voice") -> str:
        if "timetable" in action:
            reply = timetable_reply(self.store.settings().get("timetable", []), action["timetable"])
            self.store.log_event("timetable_question")
            await self.say(reply, expr="happy")
            return reply
        log.info("command %s (%r)", action, heard)
        reply = phrases.pick("lamp_ok")
        if (source == "voice" and commands.normalize(heard) == "bật đèn"
                and action.get("lamp") == {"power": True}
                and self.lamp.state["connected"] and self.lamp.state["power"]):
            reply = phrases.LAMP_FEEDBACK["already_on_try_off"]
            await self.say(reply)
            return reply
        if any(key in action for key in ("lamp", "lamp_preset", "lamp_delta")):
            return await self.run_lamp_command(action, src=source)
        if "study" in action:
            await self.set_study(bool(action["study"]))
            return ""
        elif "time" in action:
            now = dt.datetime.now()
            reply = f"Bây giờ là {now.hour} giờ {now.minute} phút."
        elif "stop" in action:
            self.stop_speaking()
            await self.audio.pause()
            if self.video and self.video.get("playing"):
                self._video_paused_for_voice = False
                await self.broadcast({"type": "media_cmd", "action": "pause"})
            await self.set_face("idle")
            return ""
        elif "media" in action:
            return await self.open_media(action["media"])
        elif "app" in action:
            return await self.open_app(action["app"])
        elif "media_ctl" in action:
            await self.media_control(action["media_ctl"])
            return ""
        elif "media_vol" in action:
            await self.set_media_volume(self.audio.volume + int(action["media_vol"]))
            reply = phrases.pick("media_volume", volume=self.audio.volume)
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
            try:
                st = await self.set_lamp(power=args.get("power"), brightness=args.get("brightness"),
                                         mode=args.get("mode"), src="ai", require_hardware=True)
            except LampCommandError:
                return json.dumps({"ok": False, "error": "lamp state unconfirmed"})
            return json.dumps({"ok": True, "power": st["power"], "brightness": st["brightness"],
                               "mode": st["mode"]})
        if name == "set_study_mode":
            ended = await self.set_study(bool(args.get("on")), announce=False)
            # Ending: tell Claude how much of the plan was done so its reply follows the same rule
            # (<30 % ask why, 30-60 % encourage, 60-90 % nearly there, >=90 % praise).
            return json.dumps({"ok": True, "study": self.engine.study, **ended})
        if name == "get_study_stats":
            return json.dumps(self.today_summary(), ensure_ascii=False)
        return json.dumps({"ok": False, "error": "unknown tool"})

    # ---- study mode ---------------------------------------------------------
    async def _advance_study(self) -> None:
        phase = self.pomodoro.tick(time.monotonic())
        if phase is None:
            return
        if phase == "complete":
            await self.set_study(False, complete=True)
            return
        self.engine.set_study_rest(phase == "rest")
        self.store.log_event("pomodoro_" + phase)
        await self.broadcast_state()
        message = ("Đến giờ nghỉ rồi. Mình đứng dậy và nhìn ra xa một chút nhé!"
                   if phase == "rest" else "Hết giờ nghỉ rồi. Mình học tiếp nhé!")
        self._spawn(self.say(message, expr="happy"))

    async def set_study(self, on: bool, announce: bool = True, complete: bool = False) -> dict:
        """Start or end a session. Ending returns {"minutes", "percent"} of the planned focus time."""
        if on == self.engine.study:
            return {}
        now, name = time.time(), self.child_name()
        if on:
            self.engine.set_study(True, now)
            self.pomodoro.start(time.monotonic())
            self.study_since = now
            if self.lamp_cfg.get("study_light_on_start", True):
                try:
                    await self.lamp.set(power=True, **self.study_light(), src="study")
                except LampCommandError as exc:
                    log.warning("study lamp command not confirmed: %s", exc)
            self.store.log_event("study_start")
            await self.broadcast_state()
            if announce:
                await self.say(phrases.pick("study_start", name), expr="happy")
            if self.engine.study and self.study_since == now and self.engine.c.get("calibrate_on_study_start", True):
                self.engine.start_calibration(time.time())
                await self.broadcast_state()
        else:
            minutes = int((now - self.study_since) // 60) if self.study_since else 0
            percent = 100 if complete else self.pomodoro.progress(time.monotonic())
            self.engine.set_study(False, now)
            self.pomodoro.stop()
            self.study_since = None
            self.store.log_event("study_end", {"minutes": minutes, "percent": percent})
            self.store.save_stats(self.engine.stats, self.today)
            await self.broadcast_state()
            if announce:
                key = phrases.study_end_key(percent)
                await self.say(phrases.pick(key, name, minutes=minutes, percent=percent),
                               expr="concerned" if key == "study_end.early" else "happy")
            return {"minutes": minutes, "percent": percent}
        return {}

    async def calibrate(self, announce: bool = True) -> None:
        if announce:
            await self.say(phrases.pick("calibrate"), expr="listening")
        self.engine.start_calibration(time.time())
        await self.broadcast_state()

    # ---- entertainment & learning -------------------------------------------------
    def fun_status(self) -> dict:
        used = int(self.engine.stats.get("fun_s", 0) // 60)
        limit = int(self.fun_cfg.get("daily_limit_min", 45) or 0)
        study_block = self.engine.study and not self.engine.study_rest and not self.fun_cfg.get("allow_in_study", False)
        over = bool(limit) and used >= limit
        return {"used_min": used, "limit_min": limit, "study_block": study_block, "over_limit": over,
                "volume": self.audio.volume,
                "blocked": sorted(STUDY_BLOCKED if study_block else (SCREEN_FUN if over else set()))}

    def fun_block_reason(self, what: str) -> str | None:
        st = self.fun_status()
        if what in st["blocked"]:
            label = {"games": "chơi trò chơi", "videos": "xem video", "books": "nghe truyện"}.get(what, "giải trí")
            if st["study_block"]:
                return phrases.pick("fun_study", self.child_name(), what=label)
            return phrases.pick("fun_limit", self.child_name(), minutes=st["used_min"])
        return None

    async def _fun_housekeeping(self, now: float) -> None:
        dt_s, self._fun_tick = min(10.0, now - self._fun_tick), now
        watching = bool(self.video and self.video.get("playing") and not self.video.get("educational"))
        if not (self.screen_app == "games" or watching):
            return
        before = self.fun_status()["over_limit"]
        self.engine.stats["fun_s"] = self.engine.stats.get("fun_s", 0) + dt_s
        st = self.fun_status()
        if st["over_limit"] and not before or st["study_block"]:
            await self.broadcast({"type": "app", "open": None})
            self.screen_app, self.video = None, None
            self._spawn(self.say(phrases.pick("fun_limit", self.child_name(), minutes=st["used_min"])
                                 if not st["study_block"] else
                                 phrases.pick("fun_study", self.child_name(), what="giải trí"), expr="concerned"))
            await self.broadcast_state()

    def on_screen_gone(self) -> None:
        """No screen is connected: stop counting game / video time for it."""
        if self.screen_app or self.video:
            self.screen_app, self.video = None, None
            self._spawn(self.broadcast_state())

    def _playable(self, item: dict) -> dict:
        return {**item, "duration": self.library.duration(item)}

    async def play_item(self, item_id: str, start: float = 0.0) -> str:
        item = self.library.get(item_id)
        if not item or item["kind"] == "videos":
            return "Không tìm thấy nội dung này"
        reason = self.fun_block_reason(item["kind"])
        if reason:
            await self.say(reason, expr="concerned")
            return reason
        if self.video:
            await self.broadcast({"type": "media_cmd", "action": "stop"})
            self.video = None
        if item["story"]:
            if not self.library.book_ready(item):
                self._spawn(self.say(phrases.pick("media_book_wait"), expr="thinking"))
            path = await self.library.render_book(item, self.tts, self.tts.split)
            if not path:
                return "Chưa đọc được truyện này"
            await self.audio.play(self._playable(item), path, playlist=[])
        else:
            same = [self._playable(i) for i in self.library.items(item["kind"]) if not i["story"]]
            await self.audio.play(self._playable(item), item["file"], playlist=same, start=start)
        self.store.log_event("media", {"kind": item["kind"], "title": item["title"]})
        return ""

    async def open_media(self, kind: str) -> str:
        what = KIND_LABEL.get(kind, kind)
        reason = self.fun_block_reason(kind)
        if reason:
            await self.say(reason, expr="concerned")
            return reason
        items = self.library.items(kind)
        if not items:
            await self.say(phrases.pick("media_empty", what=what), expr="concerned")
            return ""
        await self.broadcast({"type": "app", "open": kind})
        if kind == "videos":
            reply = phrases.pick("media_video")
            await self.say(reply, expr="happy")
            return reply
        if kind == "books":
            ready = [i for i in items if not i["story"] or self.library.book_ready(i)]
            recent = {e.get("data", {}).get("title") for e in self.store.read_log("events")[-30:]
                      if e.get("kind") == "media"}
            pick = next((i for i in ready if i["title"] not in recent), (ready or items)[0])
            reply = phrases.pick("media_book", title=pick["title"])
        else:
            import random
            pick = random.choice(items)
            reply = phrases.pick("media_music", title=pick["title"])
        await self.say(reply, expr="happy")
        await self.play_item(pick["id"])
        return reply

    async def open_app(self, app: str | None) -> str:
        if app in ("words", "games"):
            reason = self.fun_block_reason(app)
            if reason:
                await self.say(reason, expr="concerned")
                return reason
        await self.broadcast({"type": "app", "open": app})
        reply = phrases.pick(f"app_{app}") if app else ""
        if reply:
            await self.say(reply, expr="happy")
        return reply

    async def media_control(self, action: str, pos: float | None = None) -> None:
        if self.audio.item is None and self.video:
            await self.broadcast({"type": "media_cmd", "action": action})
            return
        if action == "pause":
            await self.audio.pause()
        elif action == "resume":
            await self.audio.resume()
        elif action == "stop":
            await self.audio.stop()
            if self.video:
                await self.broadcast({"type": "media_cmd", "action": "stop"})
        elif action in ("next", "prev"):
            await self.audio.next(1 if action == "next" else -1)
        elif action == "seek" and pos is not None:
            await self.audio.seek(float(pos))

    async def set_media_volume(self, volume: int) -> None:
        volume = max(0, min(100, int(volume)))
        await self.audio.set_volume(volume)
        self.fun_cfg["volume"] = volume
        self.store.update_settings(fun={**self.store.settings().get("fun", {}), "volume": volume})
        await self.broadcast({"type": "media_cmd", "action": "volume", "volume": volume})

    async def play_sfx(self, name: str) -> None:
        path = self.sfx.get(name)
        if path and self.sfx_player.available and not self.speech_lock.locked() and not self.audio.playing:
            await self.sfx_player.play(path)

    async def on_game_result(self, data: dict) -> None:
        res = self.english.game_result(str(data.get("game", "")), int(data.get("score", 0)),
                                       int(data.get("total", 0)), list(data.get("right") or [])[:60],
                                       list(data.get("wrong") or [])[:60], int(data.get("seconds", 0)))
        self.store.log_event("game", {"game": data.get("game"), "score": data.get("score"),
                                      "total": data.get("total"), **res})
        await self.broadcast({"type": "game_saved", **res})
        if res.get("record"):
            await self.set_face("surprised")
            self._spawn(self._face_later("idle", 2.5))
        await self.broadcast_state()

    async def _face_later(self, expr: str, delay: float) -> None:
        await asyncio.sleep(delay)
        if not self.speech_lock.locked():
            await self.set_face(expr)

    # ---- UI messages ----------------------------------------------------------
    async def on_ui_message(self, data: dict) -> None:
        if data.get("type") == "speaker_volume":
            delta = data.get("delta")
            if type(delta) is int and delta in (-5, 5):
                confirmed = await self.speaker.adjust(delta)
                await self.broadcast_state()
                text = f"Âm lượng loa {self.speaker.volume}%" if confirmed else "Chưa chỉnh được âm lượng loa"
                await self.broadcast({"type": "toast", "text": text, "ok": confirmed})
            return
        typ = data.get("type")
        if typ == "lamp":
            target = {key: data[key] for key in ("power", "brightness", "mode") if data.get(key) is not None}
            if target:
                await self.run_lamp_command({"lamp": target}, src="screen",
                                            announce=not data.get("silent", False))
        elif typ == "lamp_preset":
            await self.run_lamp_command({"lamp_preset": "study"}, src="screen")
        elif typ == "lamp_delta":
            await self.run_lamp_command({"lamp_delta": int(data.get("delta", 0))}, src="screen")
        elif typ == "study":
            if data.get("on") and data.get("plan") is not None and not self.engine.study:
                try:   # the child picked a session on the screen: it becomes the saved plan too
                    self.pomodoro.plan = study_plan(data["plan"])
                except ValueError:
                    await self.broadcast({"type": "toast", "text": "Phiên học không hợp lệ", "ok": False})
                    return
                self.store.update_settings(pomodoro=self.pomodoro.plan)
            self._spawn(self.set_study(bool(data.get("on"))))
        elif typ == "talk":
            log.info("listen: talk button on the screen")
            if not self.voice.start_listening():
                await self.broadcast({"type": "toast", "text": "Chưa có micro: hãy dùng bàn phím nhé"})
        elif typ == "chat":
            self._spawn(self.handle_utterance(str(data.get("text", "")), source="screen"))
        elif typ == "stop":
            self.stop_speaking()
        elif typ == "calibrate":
            self._spawn(self.calibrate())
        elif typ == "poke":
            if not self.speech_lock.locked():
                self._spawn(self._poke())
        elif typ == "media_play":
            self._spawn(self.play_item(str(data.get("id", "")), float(data.get("start", 0) or 0)))
        elif typ == "media_ctl":
            await self.media_control(str(data.get("action", "")), data.get("pos"))
        elif typ == "media_volume":
            volume = self.audio.volume + int(data["delta"]) if "delta" in data else int(data.get("volume", self.audio.volume))
            await self.set_media_volume(volume)
        elif typ == "app":
            app = data.get("app")
            app = app if app in {"words", "games", "videos", "books", "music"} | LEARNING_VIDEO_APPS else None
            if app in STUDY_BLOCKED | SCREEN_FUN and (reason := self.fun_block_reason(app)):
                self._spawn(self.say(reason, expr="concerned"))   # the screen keeps it locked
                app = None
            if app != self.screen_app:
                self.video = None
            self.screen_app = app
            await self.broadcast_state()
        elif typ == "video":
            if data.get("id"):
                playing = bool(data.get("playing"))
                if playing and self.audio.playing:
                    await self.audio.pause()    # the speaker can only take one of them
                self.video = {"id": str(data["id"]), "title": str(data.get("title", ""))[:120], "playing": playing,
                              "educational": self.screen_app in LEARNING_VIDEO_APPS and data.get("educational") is True}
                if playing:
                    self.store.log_event("media", {"kind": "videos", "title": self.video["title"]})
            else:
                self.video = None
            await self.broadcast_state()
        elif typ == "speak":
            parts = [(p[0], str(p[1])[:200]) for p in (data.get("parts") or [])[:6]
                     if isinstance(p, (list, tuple)) and len(p) == 2]
            if parts:
                if data.get("interrupt"):
                    self.stop_speaking()
                self._spawn(self.say(parts, expr="speaking", caption=bool(data.get("caption", True))))
        elif typ == "sfx":
            self._spawn(self.play_sfx(str(data.get("name", ""))))
        elif typ == "word_seen":
            self.english.seen(str(data.get("id", "")))
        elif typ == "word_learned":
            self.english.mark_learned(str(data.get("id", "")), bool(data.get("on", True)))
            await self.broadcast_state()
        elif typ == "game_result":
            await self.on_game_result(data)

    async def _poke(self) -> None:
        import random
        await self.set_face(random.choice(("happy", "happy", "surprised")))
        await asyncio.sleep(1.5)
        if not self.speech_lock.locked():
            await self.set_face("idle")

    # ---- parent features -------------------------------------------------------
    def apply_settings(self, rules: dict | None = None, lamp: dict | None = None, llm: dict | None = None,
                       voice: dict | None = None, fun: dict | None = None) -> dict:
        if fun:
            fun = {**self.store.settings().get("fun", {}), **fun}
        s = self.store.update_settings(**{k: v for k, v in (("rules", rules), ("lamp", lamp), ("llm", llm),
                                                              ("voice", voice), ("fun", fun)) if v})
        if fun:
            self.fun_cfg.update(fun)
            if "volume" in fun:
                self._spawn(self.audio.set_volume(int(fun["volume"])))
            self._spawn(self.broadcast_state())
        if voice:
            self.tts.update(**voice)
            self.library.voice_tag = self._book_voice_tag()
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
