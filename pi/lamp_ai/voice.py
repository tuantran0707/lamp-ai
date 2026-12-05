"""Microphone pipeline.

idle      : Vosk with a small grammar listens for the wake phrase ("lu mi ơi"), optionally
            followed by an offline command ("lu mi ơi bật đèn").
listening : after the wake phrase (or the talk button), record one utterance (energy VAD).
busy      : offline command grammar first; otherwise cloud/offline STT -> brain (chat).

Without hardware echo cancellation the mic is ignored while Lumi speaks (half duplex).
With the ReSpeaker Lite (hardware_aec = true) the wake phrase can interrupt Lumi.
The service keeps polling for a microphone, so plugging one in later just works.
"""
from __future__ import annotations

import asyncio
import json
import logging
import os
import time

import numpy as np

from . import commands
from .speech import pick_input

log = logging.getLogger("voice")
RATE = 16000
FRAME = 480  # 30 ms


class VoiceService:
    def __init__(self, cfg: dict, brain):
        self.c = cfg
        self.brain = brain
        self.vosk = None
        self.model = None
        self.wakes: list[str] = list(cfg.get("wake_phrases", []))
        self.wake_grammar = self.cmd_grammar = None
        self.wake_rec = None
        self.status = "starting"   # starting | disabled | no_mic | ready | ready_no_wake
        self.state = "idle"        # idle | listening | busy
        self.speaking = False      # set by the brain during playback
        self.noise = 300.0
        self.buf: list[np.ndarray] = []
        self.listen_started = 0.0
        self.voice_started: float | None = None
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
        self.model = vosk.Model(path)
        self.wakes = [w for w in self.c.get("wake_phrases", []) if self._in_vocab(w)]
        missing = set(self.c.get("wake_phrases", [])) - set(self.wakes)
        if missing:
            log.warning("wake phrases not in Vosk vocabulary (ignored): %s", ", ".join(missing))
        cmds = [p for p in commands.all_phrases() if self._in_vocab(p)]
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
        await asyncio.to_thread(self._load_vosk)
        while True:
            sel = await asyncio.to_thread(pick_input, self.c)
            if not sel:
                self._set_status("no_mic")
                await asyncio.sleep(10)
                continue
            try:
                await self._capture(*sel)
            except Exception:
                log.exception("microphone capture failed")
            self._set_status("no_mic")
            await asyncio.sleep(5)

    async def _capture(self, dev: str, ch: int, idx: int) -> None:
        proc = await asyncio.create_subprocess_exec(
            "arecord", "-q", "-D", dev, "-f", "S16_LE", "-r", str(RATE), "-c", str(ch), "-t", "raw",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        log.info("microphone %s (%d ch, using ch %d)", dev, ch, idx)
        self._new_wake_rec()
        self._set_status("ready" if self.wake_rec else "ready_no_wake")
        nbytes = FRAME * 2 * ch
        try:
            while True:
                data = await proc.stdout.readexactly(nbytes)
                pcm = np.frombuffer(data, dtype=np.int16)
                if ch > 1:
                    pcm = pcm.reshape(-1, ch)[:, min(idx, ch - 1)]
                self._on_frame(pcm)
        except asyncio.IncompleteReadError:
            err = (await proc.stderr.read()).decode(errors="ignore").strip()
            log.warning("arecord stopped: %s", err or "no data")
        finally:
            if proc.returncode is None:
                proc.kill()
                await proc.wait()

    def _on_frame(self, pcm: np.ndarray) -> None:
        rms = float(np.sqrt(np.mean(pcm.astype(np.float32) ** 2))) + 1e-6
        now = time.monotonic()
        if self.state == "idle":
            if self.speaking and not self.c.get("hardware_aec", False):
                return
            if not self.speaking:
                self.noise = 0.98 * self.noise + 0.02 * min(rms, self.noise * 3)
            if self.wake_rec is not None and self.wake_rec.AcceptWaveform(pcm.tobytes()):
                self._on_wake_result(json.loads(self.wake_rec.Result()))
        elif self.state == "listening":
            if now - self.listen_started < 0.3:  # skip the beep
                return
            self.buf.append(pcm.copy())
            if rms > max(self.noise * 3.0, 400.0):
                if self.voice_started is None:
                    self.voice_started = now
                self.last_voice = now
            total = now - self.listen_started
            if self.voice_started is None:
                if total > float(self.c.get("listen_timeout_s", 6)):
                    self._finish(no_speech=True)
            elif now - self.last_voice > 0.9 or total > float(self.c.get("max_utterance_s", 12)):
                self._finish()

    def _on_wake_result(self, res: dict) -> None:
        text = res.get("text", "").strip()
        if not text or text == "[unk]":
            return
        words = res.get("result", [])
        conf = sum(w.get("conf", 0) for w in words) / len(words) if words else 0.0
        had, rest = commands.strip_wake(text, self.wakes)
        if not had or conf < float(self.c.get("wake_min_conf", 0.6)):
            log.debug("ignored %r (conf %.2f)", text, conf)
            return
        log.info("wake: %r (conf %.2f)", text, conf)
        if rest and conf >= float(self.c.get("command_min_conf", 0.75)):
            cmd = commands.match_command(rest)
            if cmd:
                self.brain.stop_speaking()
                asyncio.create_task(self.brain.exec_command(cmd[1], heard=rest))
                return
        self.start_listening()

    # ---- listening -------------------------------------------------------
    def start_listening(self) -> bool:
        if self.state != "idle" or not self.ready:
            return False
        self.brain.stop_speaking()
        self.state = "listening"
        self.buf = []
        self.listen_started = time.monotonic()
        self.voice_started = None
        self.brain.on_listening()
        return True

    def _finish(self, no_speech: bool = False) -> None:
        audio = np.concatenate(self.buf) if self.buf else np.zeros(0, np.int16)
        self.buf = []
        self.state = "busy"
        asyncio.create_task(self._process(audio, no_speech))

    async def _process(self, audio: np.ndarray, no_speech: bool) -> None:
        try:
            if no_speech or len(audio) < RATE * 0.3:
                await self.brain.on_heard(None)
                return
            pcm = audio.tobytes()
            if self.model is not None:
                cmd_text = await asyncio.to_thread(self._recognize_command, pcm)
                cmd = commands.match_command(cmd_text) if cmd_text else None
                if cmd:
                    await self.brain.exec_command(cmd[1], heard=cmd_text)
                    return
            self.brain.on_thinking()
            text = await self.brain.stt.transcribe(pcm, RATE)
            await self.brain.on_heard(text)
        except Exception:
            log.exception("processing utterance failed")
        finally:
            self.state = "idle"
            if self.wake_rec is not None:
                self.wake_rec.Reset()
            self.brain.on_listen_done()

    def _recognize_command(self, pcm: bytes) -> str | None:
        rec = self.vosk.KaldiRecognizer(self.model, RATE, self.cmd_grammar)
        rec.SetWords(True)
        rec.AcceptWaveform(pcm)
        res = json.loads(rec.FinalResult())
        text, words = res.get("text", "").strip(), res.get("result", [])
        if not text or "[unk]" in text or not words:
            return None
        conf = sum(w.get("conf", 0) for w in words) / len(words)
        return text if conf >= float(self.c.get("command_min_conf", 0.75)) else None
