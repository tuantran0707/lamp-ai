"""Gate 30 ms microphone frames locally. Only Azure recognizes words."""
import asyncio
import logging
import time
from collections import deque

from . import commands

log = logging.getLogger("voice")


class AzureWake:
    def __init__(self, voice):
        import webrtcvad
        self.voice = voice
        self.vad = webrtcvad.Vad(2)
        self.task = None
        self.retry_at = 0.0
        self.errors = 0
        self.generation = 0
        self.reset()

    def reset(self):
        self.generation += 1
        self.pre = deque(maxlen=12)
        self.frames = []
        self.hits = self.quiet = 0

    def feed(self, pcm, rms, speech=True):
        if time.monotonic() < self.retry_at:
            return
        data = pcm.tobytes()
        active = self.vad.is_speech(data, 16000) and speech and rms > max(180, self.voice.noise * 1.35)
        if not self.frames:
            self.pre.append(data)
            self.hits = self.hits + 1 if active else 0
            if self.hits >= 3:
                self.frames = list(self.pre)
                self.pre.clear()
            return
        self.frames.append(data)
        self.hits += int(active)
        self.quiet = 0 if active else self.quiet + 1
        if self.quiet < 14 and len(self.frames) < 300:
            return
        # One outstanding request at most. Never queue ambient conversations.
        if self.hits >= 7 and (self.task is None or self.task.done()):
            self.task = asyncio.create_task(self.check(b"".join(self.frames), self.generation))
        self.frames = []
        self.hits = self.quiet = 0

    def failed(self, exc):
        self.errors += 1
        delay = min(60, 2 ** min(6, self.errors))
        self.retry_at = time.monotonic() + delay
        self.voice._set_status("ready_no_wake")
        log.warning("Azure Speech unavailable (%s, HTTP %s), retry in %ds",
                    type(exc).__name__, getattr(exc, "code", "-"), delay)

    def connected(self):
        self.errors = 0
        self.retry_at = 0.0
        self.voice._set_status("ready")

    async def check(self, audio, generation):
        v = self.voice
        try:
            text = await asyncio.wait_for(v.brain.stt.transcribe(audio, 16000), 6)
        except Exception as exc:
            if generation == self.generation and v.ready:
                self.failed(exc)
            return
        if generation != self.generation or v.state != "idle" or not v.ready:
            return
        self.connected()
        matched, rest = commands.strip_wake(text, v.wakes)
        # Azure's isolated variants can only open the mic, never execute a command.
        isolated = "lu mi ơi" in v.wakes and commands.normalize(text) in {"lumier", "lumia"}
        if not matched and not isolated:
            return
        log.info("Azure wake accepted")
        if not matched or not rest:
            v.start_listening()
            return
        self.reset()
        v.state = "busy"
        try:
            v.brain.stop_speaking()
            v.brain.on_thinking()
            await v.brain.on_heard(rest)
        except Exception:
            log.exception("Azure voice command failed")
        finally:
            v.state = "idle"
            v.brain.on_listen_done()
