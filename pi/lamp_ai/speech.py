"""Audio helpers: ALSA device detection, TTS (Azure / espeak-ng), STT (Azure / Vosk), playback."""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import logging
import math
import os
import re
import shutil
import struct
import subprocess
import time
import urllib.request
import wave
from pathlib import Path
from xml.sax.saxutils import escape

log = logging.getLogger("speech")
RESPEAKER_RE = re.compile(r"respeaker|xvf|xu316|seeed|\blite\b", re.I)


# ---- device detection ------------------------------------------------------
def list_cards(kind: str = "capture") -> list[dict]:
    tool = "arecord" if kind == "capture" else "aplay"
    if not shutil.which(tool):
        return []
    try:
        out = subprocess.run([tool, "-l"], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        return []
    return [{"index": int(m[1]), "id": m[2], "name": m[3], "device": int(m[4])}
            for m in re.finditer(r"^card (\d+): (\S+) \[(.*?)\], device (\d+):", out, re.M)]


def pick_input(cfg: dict) -> tuple[str, int, int] | None:
    """Return (alsa_device, channels, channel_index) or None when there is no microphone."""
    cards = list_cards("capture")
    if not cards:
        return None
    dev = cfg.get("input_device", "auto")
    if dev and dev != "auto":
        return dev, int(cfg.get("input_channels", 1)), int(cfg.get("input_channel_index", 0))
    for c in cards:
        if RESPEAKER_RE.search(f"{c['id']} {c['name']}"):
            # ReSpeaker Lite (USB firmware): channel 0 = processed audio (AEC + noise suppression)
            return f"plughw:CARD={c['id']},DEV={c['device']}", 2, 0
    c = cards[0]
    return f"plughw:CARD={c['id']},DEV={c['device']}", 1, 0


def pick_output(cfg: dict) -> str:
    dev = cfg.get("output_device", "auto")
    if dev and dev != "auto":
        return dev
    cards = list_cards("playback")
    for c in cards:
        if RESPEAKER_RE.search(f"{c['id']} {c['name']}"):
            return f"plughw:CARD={c['id']},DEV={c['device']}"
    for c in cards:
        if c["id"].lower() == "headphones":
            return f"plughw:CARD={c['id']},DEV={c['device']}"
    return "default"


def has_input() -> bool:
    return bool(list_cards("capture"))


# ---- wav helpers -----------------------------------------------------------
def make_wav(pcm: bytes, rate: int = 16000, channels: int = 1) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


def make_beep(path: Path, freq: float = 880.0, ms: int = 120, rate: int = 16000) -> Path:
    if not path.exists():
        n = int(rate * ms / 1000)
        frames = b"".join(
            struct.pack("<h", int(9000 * math.sin(2 * math.pi * freq * i / rate) * min(1, i / 200, (n - i) / 200)))
            for i in range(n))
        path.write_bytes(make_wav(frames, rate))
    return path


# ---- TTS -------------------------------------------------------------------
class TTS:
    def __init__(self, cfg: dict, cache_dir: Path):
        self.cfg = cfg
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.voice = cfg.get("azure_voice", "vi-VN-HoaiMyNeural")
        self.rate = cfg.get("speech_rate", "+0%")
        self.key = os.environ.get("AZURE_SPEECH_KEY", "")
        self.region = os.environ.get("AZURE_SPEECH_REGION", "southeastasia")
        self.espeak = shutil.which("espeak-ng")
        want = cfg.get("tts", "auto")
        if want in ("auto", "azure") and self.key:
            self.provider = "azure"
        elif want in ("auto", "azure", "espeak") and self.espeak:
            self.provider = "espeak"
        else:
            self.provider = None

    async def synth(self, text: str) -> Path | None:
        text = (text or "").strip()
        if not self.provider or not text:
            return None
        h = hashlib.sha1(f"{self.provider}|{self.voice}|{self.rate}|{text}".encode()).hexdigest()[:24]
        path = self.cache_dir / f"{h}.wav"
        if path.exists():
            os.utime(path)
            return path
        data = None
        if self.provider == "azure":
            try:
                data = await asyncio.to_thread(self._azure, text)
            except Exception as e:
                log.warning("Azure TTS failed (%s), falling back to espeak", e)
        if data is None and self.espeak:
            data = await asyncio.to_thread(self._espeak, text)
        if not data:
            return None
        path.write_bytes(data)
        return path

    def _azure(self, text: str) -> bytes:
        ssml = (f"<speak version='1.0' xml:lang='vi-VN'><voice name='{self.voice}'>"
                f"<prosody rate='{self.rate}'>{escape(text)}</prosody></voice></speak>")
        req = urllib.request.Request(
            f"https://{self.region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=ssml.encode("utf-8"),
            headers={"Ocp-Apim-Subscription-Key": self.key,
                     "Content-Type": "application/ssml+xml",
                     "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm",
                     "User-Agent": "lamp-ai"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read()

    def _espeak(self, text: str) -> bytes:
        r = subprocess.run([self.espeak, "-v", "vi", "-s", "155", "-p", "60", "--stdout", text],
                           capture_output=True, timeout=30)
        return r.stdout if r.returncode == 0 else b""


# ---- STT -------------------------------------------------------------------
class STT:
    def __init__(self, cfg: dict, vosk_model_getter):
        self.key = os.environ.get("AZURE_SPEECH_KEY", "")
        self.region = os.environ.get("AZURE_SPEECH_REGION", "southeastasia")
        self.get_vosk = vosk_model_getter
        want = cfg.get("stt", "auto")
        if want in ("auto", "azure") and self.key:
            self.provider = "azure"
        else:
            import importlib.util
            self.provider = "vosk" if importlib.util.find_spec("vosk") else None

    async def transcribe(self, pcm: bytes, rate: int = 16000) -> str:
        if self.provider == "azure":
            try:
                return await asyncio.to_thread(self._azure, pcm, rate)
            except Exception as e:
                log.warning("Azure STT failed (%s), trying Vosk", e)
        if self.get_vosk() is not None:
            return await asyncio.to_thread(self._vosk, pcm, rate)
        return ""

    def _azure(self, pcm: bytes, rate: int) -> str:
        url = (f"https://{self.region}.stt.speech.microsoft.com/speech/recognition/conversation/"
               f"cognitiveservices/v1?language=vi-VN&format=simple")
        req = urllib.request.Request(url, data=make_wav(pcm, rate), headers={
            "Ocp-Apim-Subscription-Key": self.key,
            "Content-Type": f"audio/wav; codecs=audio/pcm; samplerate={rate}",
            "Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            res = json.loads(r.read().decode("utf-8"))
        return res.get("DisplayText", "").strip() if res.get("RecognitionStatus") == "Success" else ""

    def _vosk(self, pcm: bytes, rate: int) -> str:
        import vosk
        rec = vosk.KaldiRecognizer(self.get_vosk(), rate)
        rec.AcceptWaveform(pcm)
        return json.loads(rec.FinalResult()).get("text", "").strip()


# ---- playback --------------------------------------------------------------
class Player:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.proc: asyncio.subprocess.Process | None = None
        self._dev: str | None = None
        self._dev_t = 0.0

    @property
    def available(self) -> bool:
        return shutil.which("aplay") is not None

    def device(self) -> str:
        if self._dev is None or time.time() - self._dev_t > 30:
            self._dev, self._dev_t = pick_output(self.cfg), time.time()
        return self._dev

    async def play(self, path: Path) -> None:
        if not self.available:
            return
        dev = self.device()
        args = ["aplay", "-q"] + (["-D", dev] if dev != "default" else []) + [str(path)]
        self.proc = await asyncio.create_subprocess_exec(
            *args, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE)
        _, err = await self.proc.communicate()
        if self.proc.returncode not in (0, -15):
            log.warning("aplay (%s) failed: %s", dev, err.decode(errors="ignore").strip())
            self._dev = None
        self.proc = None

    def stop(self) -> None:
        if self.proc and self.proc.returncode is None:
            self.proc.terminate()
