"""Microphone pipeline.

idle      : Azure mode sends speech segments for wake detection. Legacy mode uses Vosk.
listening : after the wake phrase (or the talk button), record one utterance (energy VAD).
busy      : Azure mode sends the utterance straight to cloud STT.

Without hardware echo cancellation the mic is ignored while Lumi speaks (half duplex).
With the ReSpeaker Lite (hardware_aec = true) the wake phrase can interrupt Lumi.
The service keeps polling for a microphone, so plugging one in later just works.
"""
from __future__ import annotations

import asyncio
import json
import logging
import math
import os
import time
from collections import deque

import numpy as np

from . import commands
from .fan_filter import FanFilter
from .speech import pick_input, vosk_result

log = logging.getLogger("voice")
RATE = 16000
FRAME = 480  # 30 ms
LEVEL_EVERY_S = 0.1        # how often the screen gets the live microphone level
IDLE_KEEP_S = 8.0          # audio kept while idle, so "lu mi ơi <question>" in one breath is not lost
WAKE_LEAD_S = 1.5          # the wake phrase starts this long before Vosk first hypothesises it
QUIET_PEAK_DB = 14.0       # speech peaking below this (dB over the noise floor) is too soft
NOISY_FLOOR = 1000.0       # rms of the room noise above which recognition suffers
CUE_SETTLE_S = 0.2         # let the "ting" and its room echo die out before recording
SHORT_SPEECH_S = 1.0       # after only a word or two, a pause usually means the child is still thinking


class VoiceService:
    def __init__(self, cfg: dict, brain):
        self.c = cfg
        self.brain = brain
        self.vosk = None
        self.model = None
        self.cloud_wake = None
        self.fan_filter = FanFilter() if cfg.get("fan_filter", False) else None
        self.wakes: list[str] = list(cfg.get("wake_phrases", []))
        self.wake_grammar = self.cmd_grammar = None
        self.wake_rec = None
        self._wake_lock = asyncio.Lock()
        self._partial_frames = 0
        self._partial_wake = ""
        self._stable_wake = ""
        self._partial_power: bool | None = None
        self._stable_power: set[bool] = set()
        self.wake_preview = False
        self.status = "starting"   # starting | disabled | no_mic | ready | ready_no_wake
        self.state = "idle"        # idle | listening | busy
        self.speaking = False      # set by the brain during playback
        self.noise = 300.0
        self.buf: list[np.ndarray] = []
        self._pre_roll: deque[np.ndarray] = deque(maxlen=8)  # 240 ms before speech starts
        self._idle_audio: deque[tuple[float, np.ndarray]] = deque(maxlen=int(IDLE_KEEP_S * RATE / FRAME))
        self._wake_seen_at: float | None = None
        self._level_t = 0.0
        self._peak_db = 0.0
        self._speech_level = 0.0
        self._settle_until = 0.0
        self._voiced_frames = 0
        self.listen_started = 0.0
        self.capture_ready = False
        self.voice_started: float | None = None
        self.voice_active = False
        self.last_voice = 0.0
        self._task: asyncio.Task | None = None

    # ---- lifecycle -------------------------------------------------------
    async def start(self) -> None:
        if not self.c.get("enabled", True):
            self._set_status("disabled")
            return
        self._task = asyncio.create_task(self._run())

    def _set_status(self, s: str) -> None:
        if s != self.status:
            self.status = s
            self.brain.on_voice_status(s)

    @property
    def ready(self) -> bool:
        return self.status.startswith("ready")

    @property
    def listening(self) -> bool:
        return self.state == "listening" or self.wake_preview

    @property
    def phase(self) -> str:
        if self.state == "listening":
            if not self.capture_ready:
                return "arming"
            if self.voice_active:
                return "recording"
            return "pause" if self.voice_started is not None else "listening"
        if self.state == "busy":
            return "processing"
        return "wake" if self.wake_preview else "idle"

    def _set_wake_preview(self, active: bool) -> None:
        if self.wake_preview != active:
            self.wake_preview = active
            self.brain.on_wake_preview()

    # ---- vosk ------------------------------------------------------------
    def _load_vosk(self) -> None:
        path = self.c.get("vosk_model", "")
        try:
            import vosk
        except ImportError:
            log.warning("vosk not installed: no wake word / offline commands")
            return
        if not path or not os.path.isdir(path):
            log.warning("Vosk model not found at %s", path)
            return
        vosk.SetLogLevel(-1)
        self.vosk = vosk
        try:
            self.model = vosk.Model(path)
        except Exception:
            log.exception("could not load Vosk model at %s", path)
            return
        self.wakes = [w for w in self.c.get("wake_phrases", []) if self._in_vocab(w)]
        missing = set(self.c.get("wake_phrases", [])) - set(self.wakes)
        if missing:
            log.warning("wake phrases not in Vosk vocabulary (ignored): %s", ", ".join(missing))
        from .timetable import QUESTIONS
        candidates = commands.all_phrases() + [phrase for group, _ in QUESTIONS for phrase in group]
        cmds = [p for p in candidates if self._in_vocab(p)]
        self.wake_grammar = json.dumps(self.wakes + [f"{w} {p}" for w in self.wakes for p in cmds] + ["[unk]"],
                                       ensure_ascii=False)
        self.cmd_grammar = json.dumps(cmds + ["[unk]"], ensure_ascii=False)
        log.info("Vosk ready: wake=%s, %d commands", self.wakes, len(cmds))

    def _in_vocab(self, phrase: str) -> bool:
        try:
            return all(self.model.find_word(w) != -1 for w in phrase.split())
        except AttributeError:
            return True

    def _new_wake_rec(self) -> None:
        self.wake_rec = None
        if self.model is not None and self.wakes:
            self.wake_rec = self.vosk.KaldiRecognizer(self.model, RATE, self.wake_grammar)
            self.wake_rec.SetWords(True)

    # ---- capture loop ----------------------------------------------------
    async def _run(self) -> None:
        if self.c.get("stt") == "azure":
            if not self.brain.stt.provider:
                self._set_status("disabled")
                return
            from .azure_wake import AzureWake
            self.cloud_wake = AzureWake(self)
            log.info("Azure Speech active for wake and commands")
        else:
            await asyncio.to_thread(self._load_vosk)
        failures = 0
        while True:
            sel = await asyncio.to_thread(pick_input, self.c)
            if not sel:
                self._set_status("no_mic")
                await asyncio.sleep(2)
                continue
            opened = time.monotonic()
            try:
                await self._capture(*sel)
            except Exception:
                log.exception("microphone capture failed")
            # Reopening a USB microphone that keeps failing every second for hours (seen with the
            # ReSpeaker: thousands of "Unable to install hw params") hammers its firmware. Back off.
            failures = failures + 1 if time.monotonic() - opened < 10 else 0
            retry = 1 if failures < 3 else min(30, 2 ** (failures - 1))
            if failures in (3, 8):
                log.warning("microphone failed %d times in a row: retrying every %d s", failures, retry)
            self._partial_wake = self._stable_wake = ""
            self._partial_power = None
            self._stable_power.clear()
            self._set_wake_preview(False)
            self._set_status("no_mic")
            if self.state == "listening":
                self.buf.clear()
                self.state = "idle"
                self.brain.on_listen_done()
            await asyncio.sleep(retry)

    async def _capture(self, dev: str, ch: int, idx: int) -> None:
        proc = await asyncio.create_subprocess_exec(
            "arecord", "-q", "-D", dev, "-f", "S16_LE", "-r", str(RATE), "-c", str(ch), "-t", "raw",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        log.info("microphone %s (%d ch, using ch %d)", dev, ch, idx)
        nbytes = FRAME * 2 * ch
        try:
            async with self._wake_lock:
                await asyncio.to_thread(self._new_wake_rec)
            if self.cloud_wake:
                self.cloud_wake.reset()
            if self.fan_filter:
                self.fan_filter = FanFilter()
                self.noise = 300.0
            self._set_status("ready" if self.wake_rec or self.cloud_wake else "ready_no_wake")
            while True:
                data = await proc.stdout.readexactly(nbytes)
                pcm = np.frombuffer(data, dtype=np.int16)
                if ch > 1:
                    pcm = pcm.reshape(-1, ch)[:, min(idx, ch - 1)]
                await self._on_frame(pcm)
        except asyncio.IncompleteReadError:
            err = (await proc.stderr.read()).decode(errors="ignore").strip()
            log.warning("arecord stopped: %s", err or "no data")
        finally:
            if proc.returncode is None:
                proc.kill()
                await proc.wait()

    async def _on_frame(self, pcm: np.ndarray) -> None:
        if self.fan_filter:
            pcm = self.fan_filter.process(pcm)
        speech = not self.fan_filter or self.fan_filter.speech
        rms = float(np.std(pcm, dtype=np.float32))  # exclude DC offset from the noise estimate
        now = time.monotonic()
        if self.state == "idle":
            if self.speaking and not self.c.get("hardware_aec", False):
                if self.cloud_wake:
                    self.cloud_wake.reset()
                return
            if not self.speaking:
                alpha = 0.02 if rms < self.noise * 1.8 else 0.005
                self.noise = max(60.0, self.noise + alpha * (min(rms, self.noise * 3) - self.noise))
                self._idle_audio.append((now, pcm.copy()))
            if self.cloud_wake:
                self.cloud_wake.feed(pcm, rms, speech)
            elif self.wake_rec is not None:
                listen_started = self.listen_started
                async with self._wake_lock:
                    result = await asyncio.to_thread(self._decode_wake, pcm.tobytes())
                if result is not None and self.state == "idle" and self.listen_started == listen_started:
                    self._on_wake_result(result)
        elif self.state == "listening":
            if not self.capture_ready or now < self._settle_until:
                return
            db = 20 * math.log10(max(rms, 1.0) / self.noise)
            if self.voice_started is not None:
                self._peak_db = max(self._peak_db, db)
            if now - self._level_t >= LEVEL_EVERY_S:
                self._level_t = now
                self.brain.on_voice_level(self._level_info(db, now))
            if self.voice_started is None:
                self._pre_roll.append(pcm.copy())
                onset = speech and rms > max(self.noise * 2.5, 300)
                self._voiced_frames = self._voiced_frames + 1 if onset else 0
                if self._voiced_frames >= 2:
                    self.buf.extend(self._pre_roll)
                    self._pre_roll.clear()
                    self.voice_started = now
                    self._speech_level = rms
                    self._voiced_frames = 0
                    self.voice_active = True
                    self.last_voice = now
                    self.brain.on_voice_activity()
            else:
                self.buf.append(pcm.copy())
                continuing = speech and rms > max(self.noise * 1.65, 220)
                if self.fan_filter:
                    # Ignore isolated bursts and background gain rising after speech.
                    # Follow sustained quieter speech without chasing an isolated peak.
                    continuing = continuing and rms > min(self._speech_level * 0.18, self.noise * 9)
                    self._voiced_frames = self._voiced_frames + 1 if continuing else 0
                    continuing = self._voiced_frames >= 3
                    if continuing:
                        alpha = 0.28 if rms > self._speech_level else 0.04
                        self._speech_level += alpha * (rms - self._speech_level)
                if continuing:
                    self.last_voice = now
                    if not self.voice_active:
                        self.voice_active = True
                        self.brain.on_voice_activity()
                elif self.voice_active and now - self.last_voice >= 0.32:
                    self.voice_active = False
                    self.brain.on_voice_activity()
            total = now - self.listen_started
            if self.voice_started is None:
                if total > float(self.c.get("listen_timeout_s", 6)):
                    self._finish(no_speech=True)
            elif now - self.last_voice > self._end_silence() or total > float(self.c.get("max_utterance_s", 12)):
                self._finish()

    def _end_silence(self) -> float:
        """Silence that ends the sentence: longer right after the first words, when children pause to think."""
        base = float(self.c.get("end_silence_s", 1.0))
        if self.voice_started is not None and self.last_voice - self.voice_started < SHORT_SPEECH_S:
            return max(base, float(self.c.get("end_silence_short_s", 1.6)))
        return base

    def _level_info(self, db: float, now: float) -> dict:
        """Live feedback for the screen: loudness 0..1, a hint when the take may be poor, time left."""
        if self.voice_started is None:
            total = float(self.c.get("listen_timeout_s", 6))
        else:
            total = float(self.c.get("max_utterance_s", 12))
        hint = ""
        if self.noise >= NOISY_FLOOR:
            hint = "noisy"
        elif self.voice_started is not None and now - self.voice_started > 1.0 and self._peak_db < QUIET_PEAK_DB:
            hint = "quiet"
        info = {"level": round(min(1.0, max(0.0, db / 30)), 2), "hint": hint,
                "left": round(max(0.0, total - (now - self.listen_started)), 1), "total": total}
        if self.voice_started is not None and not self.voice_active:
            gap = self._end_silence()  # paused: show how long until the sentence is sent
            info.update(gap_left=round(max(0.0, gap - (now - self.last_voice)), 2), gap_total=gap)
        return info

    def _utterance_audio(self, wake_seen_at: float | None) -> list[np.ndarray] | None:
        """Audio of the utterance that held the wake phrase (and the words right after it)."""
        start = (wake_seen_at - WAKE_LEAD_S) if wake_seen_at is not None else time.monotonic() - 5.0
        frames = [frame for t, frame in self._idle_audio if t >= start]
        return frames if len(frames) * FRAME >= RATE * 0.4 else None

    def _decode_wake(self, pcm: bytes) -> dict | None:
        if self.wake_rec.AcceptWaveform(pcm):
            return json.loads(self.wake_rec.Result())
        self._partial_frames += 1
        if self._partial_frames >= 4:  # Check the partial transcript every 120 ms.
            self._partial_frames = 0
            return json.loads(self.wake_rec.PartialResult())
        return None

    def _on_wake_result(self, res: dict) -> None:
        if "partial" in res:
            text = commands.normalize(res["partial"])
            wake = next((w for w in self.wakes if text == w or text.startswith(w + " ")), "")
            if not wake:
                self._wake_seen_at = None
            elif self._wake_seen_at is None:
                self._wake_seen_at = time.monotonic()
            # Two consecutive hypotheses show the UI early. Only a final result can run a command.
            if wake and wake == self._partial_wake:
                self._stable_wake = wake
            self._set_wake_preview(bool(wake and wake == self._stable_wake))
            self._partial_wake = wake
            candidate = commands.POWER_PHRASES.get(text[len(wake):].strip()) if wake else None
            if candidate is not None and candidate == self._partial_power:
                self._stable_power.add(candidate)
            self._partial_power = candidate
            return
        stable_wake = self._stable_wake
        stable_power = self._stable_power.copy()
        wake_seen_at, self._wake_seen_at = self._wake_seen_at, None
        self._partial_wake = self._stable_wake = ""
        self._partial_power = None
        self._stable_power.clear()
        self._set_wake_preview(False)
        text = res.get("text", "").strip()
        if not text or text == "[unk]":
            return
        words = res.get("result", [])
        had, rest = commands.strip_wake(text, self.wakes)
        wake_min_conf = float(self.c.get("wake_min_conf", 0.8))
        if not had:
            for wake in self.wakes:
                short, _, last = wake.rpartition(" ")
                # Vosk may drop "ơi" from the final transcript, but only a "lu mi ơi" already heard in
                # the live partials counts: "lu mi" alone must never wake Lumi.
                if last != "ơi" or wake != stable_wake:
                    continue
                shortened, power_phrase = commands.strip_wake(text, [short])
                if shortened and power_phrase in commands.POWER_PHRASES:
                    had, rest = True, power_phrase
                    break
        # Judge the wake phrase by its own weakest word: an average over the whole transcript let
        # music or chatter through (e.g. "đèn ơi lịch nhạc theo" at 0.60 opened the mic mid-session).
        n_rest = len(rest.split()) if had and rest else 0
        wake_words = words[:len(words) - n_rest] if n_rest else words
        conf = min((w.get("conf", 0) for w in wake_words), default=0.0)
        if not had and conf >= wake_min_conf and stable_wake == commands.normalize(text) + " ơi":
            # Vosk can drop the final syllable when it commits a short, isolated wake phrase.
            # The earlier full match may open the mic, but cannot authorize an ESP32 command.
            log.info("wake: %r (final transcript %r, conf %.2f)", stable_wake, text, conf)
            self.start_listening()
            return
        if not had or conf < wake_min_conf:
            log.debug("ignored %r (conf %.2f)", text, conf)
            return
        log.info("wake: %r (conf %.2f)", text, conf)
        power = commands.POWER_PHRASES.get(rest)
        if power is not None and (not self._power_verb_is_clear(rest, words) or (not power) in stable_power):
            log.info("ambiguous power command: %r", rest)
            self.brain.stop_speaking()
            asyncio.create_task(self.brain.on_unclear_power())
            return
        rest_words = words[-len(rest.split()):] if rest else []
        command_conf = sum(w.get("conf", 0) for w in rest_words) / len(rest_words) if rest_words else 0.0
        if rest and "[unk]" not in text and command_conf >= float(self.c.get("command_min_conf", 0.75)):
            cmd = commands.match_spoken_command(rest)
            if cmd:
                self.brain.stop_speaking()
                asyncio.create_task(self.brain.exec_command(cmd[1], heard=rest))
                return
        # Words after the wake phrase ("lu mi ơi, hôm nay mình buồn quá"): keep what was already said
        # and go on recording, instead of beeping and making the child repeat the whole sentence.
        self.start_listening(prefill=self._utterance_audio(wake_seen_at) if rest else None)

    # ---- listening -------------------------------------------------------
    def start_listening(self, prefill: list[np.ndarray] | None = None) -> bool:
        """Open the mic for one utterance. With ``prefill`` the child is mid-sentence: no prompt tone,
        recording continues at once and ends after the usual pause."""
        if self.state != "idle" or not self.ready:
            return False
        self.brain.stop_speaking()
        self.state = "listening"
        if self.cloud_wake:
            self.cloud_wake.reset()
        self._partial_wake = self._stable_wake = ""
        self._wake_seen_at = None
        self._set_wake_preview(False)
        self.buf = list(prefill or [])
        self._idle_audio.clear()
        self._pre_roll.clear()
        self._voiced_frames = 0
        self._peak_db = 0.0
        self.listen_started = time.monotonic()
        self.capture_ready = bool(prefill)
        # A prefilled take already holds the spoken sentence: count it, so the usual pause ends it.
        self.voice_started = self.listen_started - len(prefill) * FRAME / RATE if prefill else None
        self.last_voice = self.listen_started
        self.voice_active = False
        if prefill:
            self._peak_db = QUIET_PEAK_DB  # the wake phrase itself was heard clearly
            self.brain.on_listening(self.listen_started, cue=False)
        else:
            self.brain.on_listening(self.listen_started)
        return True

    def begin_capture(self, requested_at: float, settle: bool = False) -> None:
        if self.state == "listening" and self.listen_started == requested_at:
            now = time.monotonic()
            if not self.capture_ready:  # a prefilled capture is already running: keep its clock
                self.listen_started = now
                self._settle_until = now + CUE_SETTLE_S if settle else 0.0
            self.capture_ready = True
            self.brain.on_voice_activity()

    def _finish(self, no_speech: bool = False) -> None:
        audio = np.concatenate(self.buf) if self.buf else np.zeros(0, np.int16)
        self.buf = []
        self.state = "busy"
        log.info("utterance %.1fs, peak %.0f dB over noise %.0f%s", len(audio) / RATE, self._peak_db,
                 self.noise, " (no speech)" if no_speech else "")
        self.brain.on_capture_end(heard=not no_speech and len(audio) >= RATE * 0.3)
        self.brain.on_voice_activity()
        asyncio.create_task(self._process(audio, no_speech))

    async def _process(self, audio: np.ndarray, no_speech: bool) -> None:
        try:
            if no_speech or len(audio) < RATE * 0.3:
                await self.brain.on_heard(None)
                return
            pcm = audio.tobytes()
            if self.model is not None:
                cmd_text, unclear_power = await asyncio.to_thread(self._recognize_command, pcm)
                if unclear_power:
                    await self.brain.on_unclear_power()
                    return
                cmd = commands.match_spoken_command(cmd_text) if cmd_text else None
                if cmd:
                    log.info("voice command after speech ms=%.0f", (time.monotonic() - self.last_voice) * 1000)
                    await self.brain.exec_command(cmd[1], heard=cmd_text)
                    return
            self.brain.on_thinking()
            started = time.monotonic()
            try:
                text = await self.brain.stt.transcribe(pcm, RATE)
            except Exception as exc:
                if not self.cloud_wake:
                    raise
                self.cloud_wake.failed(exc)
                await self.brain.say("Mình chưa kết nối được với Azure Speech. Bạn thử lại nhé.", expr="concerned")
                return
            if self.cloud_wake:
                self.cloud_wake.connected()
                log.info("Azure STT completed in %.2fs", time.monotonic() - started)
            await self.brain.on_heard(text)
        except Exception:
            log.exception("processing utterance failed")
        finally:
            async with self._wake_lock:
                if self.wake_rec is not None:
                    await asyncio.to_thread(self.wake_rec.Reset)
                self.state = "idle"
            self.brain.on_listen_done()

    def _power_verb_is_clear(self, text: str, words: list[dict]) -> bool:
        # Wake words with high confidence must not mask an unsure bật/tắt/mở.
        tokens = text.split()
        if commands.POWER_VERBS.isdisjoint(tokens):
            return True  # Exact study-light aliases such as "đèn học" have no verb.
        verbs = [w.get("conf", 0.0) for w in words[-len(tokens):]
                 if w.get("word") in commands.POWER_VERBS]
        return bool(verbs) and min(verbs) >= float(self.c.get("command_min_conf", 0.75))

    def _recognize_command(self, pcm: bytes) -> tuple[str | None, bool]:
        rec = self.vosk.KaldiRecognizer(self.model, RATE, self.cmd_grammar)
        rec.SetWords(True)
        res = vosk_result(rec, pcm)
        text, words = res.get("text", "").strip(), res.get("result", [])
        if not text or "[unk]" in text or not words:
            return None, False
        conf = sum(w.get("conf", 0) for w in words) / len(words)
        if text in commands.POWER_PHRASES and not self._power_verb_is_clear(text, words):
            return None, True
        return (text if conf >= float(self.c.get("command_min_conf", 0.75)) else None), False
