"""Audio helpers: ALSA device detection, TTS (Azure / espeak-ng), STT (Azure / Vosk), playback."""
from __future__ import annotations

import asyncio
import base64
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
import threading
import time
import urllib.request
import wave
from pathlib import Path
from xml.sax.saxutils import escape

log = logging.getLogger("speech")
RESPEAKER_RE = re.compile(r"respeaker|xvf|xu316|seeed|\blite\b", re.I)
PIPER_MODELS_DIR = Path("/opt/lamp-ai/models/piper")
GEMINI_VOICE_STYLE = (
    "Vietnamese (Vietnam), in a warm, relaxed, everyday conversational voice. "
    "Pause naturally between thoughts. Keep the delivery clear and understated, like a helpful tutor."
)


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


def desktop_audio_env() -> dict:
    """Environment that reaches the desktop session's PipeWire (the service runs as the same user)."""
    env = dict(os.environ)
    run = Path(f"/run/user/{os.getuid()}") if hasattr(os, "getuid") else None
    if run and run.exists():
        env.setdefault("XDG_RUNTIME_DIR", str(run))
    return env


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


LOUDER_VERSION = 2   # part of the TTS cache key: bump when the processing below changes


def _speech_eq(x, rate: int, cut_hz: float = 250.0, presence_db: float = 5.0):
    """Zero-phase EQ for a small speaker, done in one FFT (no scipy on the Pi): a 4th-order
    high-pass at cut_hz (bass a 2 W speaker cannot play only eats amplifier headroom and
    rattles) and a one-octave presence lift around 3 kHz, where consonants live."""
    import numpy as np
    n = len(x)
    size = 1 << max(10, int(np.ceil(np.log2(n + rate // 10))))   # padded: no wrap-around
    f = np.fft.rfftfreq(size, 1 / rate)
    r = (f / cut_hz) ** 4
    g = np.sqrt(r / (1 + r))
    g *= 10 ** (presence_db * np.exp(-0.5 * (np.log2(np.maximum(f, 1) / 3000) / 0.6) ** 2) / 20)
    return np.fft.irfft(np.fft.rfft(x, size) * g, size)[:n].astype(np.float32)


def _compress(x, rate: int, threshold_db: float, ratio: float = 4.0):
    """Feed-forward compressor on a 2 ms peak envelope (attack ~1 ms, release ~80 ms).
    Gain changes smoothly between blocks, so it lifts quiet syllables without squaring off
    the waveform the way per-sample clipping does (that is what sounds harsh / "rè")."""
    import numpy as np
    blk = max(16, rate // 500)
    nb = -(-len(x) // blk)
    pad = np.zeros(nb * blk, np.float32)
    pad[:len(x)] = np.abs(x)
    peak = pad.reshape(nb, blk).max(axis=1)
    env = np.empty(nb, np.float32)
    rel = float(np.exp(-blk / (0.08 * rate)))
    e = 0.0
    for i, p in enumerate(peak):                       # one step per 2 ms block: cheap
        e = p if p > e else e * rel + p * (1 - rel)
        env[i] = e
    lvl = 20 * np.log10(np.maximum(env, 1e-5))
    gain_db = -np.maximum(0.0, lvl - threshold_db) * (1 - 1 / ratio)
    centres = (np.arange(nb) + 0.5) * blk
    g = 10 ** (np.interp(np.arange(len(x)), centres, gain_db) / 20)
    return (x * g).astype(np.float32)


def louder(data: bytes, gain_db: float, *, presence_db: float = 5.0) -> bytes:
    """Make speech loud and clear on a small speaker (ReSpeaker Lite has no hardware volume):
    EQ for the speaker (cut bass, lift presence), compress by gain_db so quiet syllables come
    up, then normalise with a gentle limiter on the last few peaks."""
    if gain_db <= 0 or not data:
        return data
    try:
        import numpy as np
        with wave.open(io.BytesIO(data)) as w:
            params = w.getparams()
            frames = w.readframes(w.getnframes())
        if params.sampwidth != 2 or not frames:
            return data
        x = np.frombuffer(frames, dtype="<i2").astype(np.float32) / 32768.0
        if params.nchannels > 1:
            x = x.reshape(-1, params.nchannels).mean(axis=1)
        rate = params.framerate
        y = _speech_eq(x - x.mean(), rate, presence_db=presence_db)
        y /= max(1e-4, float(np.abs(y).max()))
        y = _compress(y, rate, threshold_db=-1.5 * min(gain_db, 18))
        y /= max(1e-4, float(np.percentile(np.abs(y), 99.9)))   # the rarest peaks go to the limiter
        y = np.tanh(1.2 * y) / np.tanh(1.2) * 0.97
        y = np.clip(y, -0.97, 0.97)
        fade = min(len(y) // 2, int(params.framerate * 0.005))   # avoid clicks at the edges
        if fade:
            ramp = np.linspace(0, 1, fade, dtype=np.float32)
            y[:fade] *= ramp
            y[-fade:] *= ramp[::-1]
        out = io.BytesIO()
        with wave.open(out, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(params.framerate)
            w.writeframes((y * 32767).astype("<i2").tobytes())
        return out.getvalue()
    except Exception as e:  # never lose speech because of the boost
        log.warning("volume boost failed: %s", e)
        return data


def retune(data: bytes, factor: float) -> bytes:
    """Raise pitch by `factor` by relabelling the sample rate (the player resamples).
    The caller slows synthesis by the same factor, so speaking speed is unchanged."""
    if abs(factor - 1.0) < 0.005 or not data:
        return data
    with wave.open(io.BytesIO(data)) as w:
        params = w.getparams()
        frames = w.readframes(w.getnframes())
    out = io.BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(params.nchannels)
        w.setsampwidth(params.sampwidth)
        w.setframerate(int(round(params.framerate * factor)))
        w.writeframes(frames)
    return out.getvalue()


SENTENCE_RE = re.compile(r"(?<=[.!?…;])\s+|\n+")


def split_sentences(text: str, min_len: int = 28, max_len: int = 180) -> list[str]:
    """Split text into speakable chunks so playback can start after the first sentence.
    Very short sentences are merged with the next one (fewer gaps), very long ones split at commas."""
    parts: list[str] = []
    for s in SENTENCE_RE.split(text.strip()):
        s = s.strip()
        while len(s) > max_len and "," in s[:max_len]:
            cut = s.rfind(",", 0, max_len) + 1
            parts.append(s[:cut].strip())
            s = s[cut:].strip()
        if s:
            parts.append(s)
    merged: list[str] = []
    for s in parts:
        if merged and len(merged[-1]) < min_len:
            merged[-1] = f"{merged[-1]} {s}"
        else:
            merged.append(s)
    return merged


def make_beep(path: Path, freq: float = 880.0, ms: int = 120, rate: int = 16000) -> Path:
    if not path.exists():
        n = int(rate * ms / 1000)
        frames = b"".join(
            struct.pack("<h", int(22000 * math.sin(2 * math.pi * freq * i / rate) * min(1, i / 200, (n - i) / 200)))
            for i in range(n))
        path.write_bytes(make_wav(frames, rate))
    return path


def make_tones(path: Path, notes: list[tuple[float, int]], rate: int = 22050) -> Path:
    """Short game sounds (correct / wrong / win): soft sine notes with a gentle fade each."""
    if not path.exists():
        frames = []
        for freq, ms in notes:
            n = int(rate * ms / 1000)
            fade = max(1, min(n // 3, int(rate * 0.012)))
            frames.extend(struct.pack("<h", int(20000 * math.sin(2 * math.pi * freq * i / rate)
                                                * min(1, i / fade, (n - i) / fade))) for i in range(n))
        path.write_bytes(make_wav(b"".join(frames), rate))
    return path


# ---- TTS -------------------------------------------------------------------
class TTS:
    """Text to speech. Providers: azure (most natural, online, needs key) > piper (offline neural,
    runs on the Pi) > espeak-ng (robotic fallback). Results are cached per sentence."""

    def __init__(self, cfg: dict, cache_dir: Path):
        self.cfg = cfg
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.azure_voices = {
            "female": cfg.get("azure_voice", "vi-VN-HoaiMyNeural"),
            "male": cfg.get("azure_voice_male", "vi-VN-NamMinhNeural"),
        }
        self.gemini_key = os.environ.get("LUMI_GEMINI_TTS_KEY", "")
        self.gemini_model = cfg.get("gemini_tts_model", "gemini-3.8-flash-lite-tts")
        self.gemini_voices = {
            "female": cfg.get("gemini_voice_female", "Kore"),
            "male": cfg.get("gemini_voice_male", "Charon"),
        }
        self._gemini_retry_at = 0.0
        self.key = os.environ.get("AZURE_SPEECH_KEY", "")
        self.region = os.environ.get("AZURE_SPEECH_REGION", "southeastasia")
        self.espeak = shutil.which("espeak-ng")
        updated_female = PIPER_MODELS_DIR / "vi_VN-altotram-medium.onnx"
        female = Path(cfg.get("piper_model", updated_female))
        # Installed config files keep their original values across updates.
        if (female == PIPER_MODELS_DIR / "vi_VN-vais1000-medium.onnx"
                and updated_female.is_file() and updated_female.with_suffix(".onnx.json").is_file()):
            female = updated_female
        self.piper_models = {
            "female": female,
            "male": Path(cfg.get("piper_model_male", PIPER_MODELS_DIR / "vi_VN-diemdam-medium.onnx")),
        }
        # English voice for vocabulary and games (Piper, offline); espeak-ng en-us as fallback
        self.piper_model_en = Path(cfg.get("piper_model_en", "/opt/lamp-ai/models/piper/en_US-lessac-medium.onnx"))
        self.en_speed = max(60, min(120, int(cfg.get("en_speed", 85))))   # slower for learners
        self._piper = {}
        self._load_lock = threading.Lock()
        self._synth_lock = threading.Lock()
        self.gain_db, self.speed, self.pitch, self.expressive = 12.0, 100, 100, 1.0
        self.voice_style = "male"
        self.update(voice_style=cfg.get("voice_style"), volume_boost_db=cfg.get("volume_boost_db", 12), speed=cfg.get("speed", 100),
                    pitch=cfg.get("pitch", 100), expressive=cfg.get("expressive", 1.0))
    @property
    def voice(self) -> str:
        return self.azure_voices[self.voice_style]

    @property
    def piper_model(self) -> Path:
        return self.piper_models[self.voice_style]

    @property
    def provider(self) -> str | None:
        want = self.cfg.get("tts", "auto")
        if want == "gemini" and self.gemini_key:
            return "gemini"
        if want in ("auto", "azure") and self.key:
            return "azure"
        if want in ("auto", "piper", "gemini") and self.piper_available():
            return "piper"
        if want in ("auto", "azure", "piper", "espeak", "gemini") and self.espeak:
            return "espeak"
        return None

    # ---- settings ---------------------------------------------------------
    def update(self, volume_boost_db=None, speed=None, pitch=None, expressive=None, voice_style=None) -> None:
        if voice_style in ("female", "male"):
            self.voice_style = voice_style
        if volume_boost_db is not None:
            self.gain_db = max(0.0, min(18.0, float(volume_boost_db)))
        if speed is not None:
            self.speed = max(70, min(140, int(speed)))
        if pitch is not None:
            self.pitch = max(90, min(125, int(pitch)))
        if expressive is not None:
            self.expressive = max(0.3, min(1.5, float(expressive)))

    @property
    def rate(self) -> str:  # Azure prosody rate
        return f"{self.speed - 100:+d}%"

    def settings(self) -> dict:
        return {"volume_boost_db": self.gain_db, "speed": self.speed, "pitch": self.pitch,
                "provider": self.provider, "piper": self.piper_available(), "voice_style": self.voice_style}

    # ---- piper ------------------------------------------------------------
    def piper_available(self, lang: str = "vi") -> bool:
        import importlib.util
        model = self.piper_model_en if lang == "en" else self.piper_model
        return (model.is_file() and Path(f"{model}.json").is_file()
                and importlib.util.find_spec("piper") is not None)

    def en_provider(self) -> str | None:
        return "piper" if self.piper_available("en") else ("espeak" if self.espeak else None)

    def _piper_voice(self, lang: str = "vi", model: Path | None = None):
        model = model or (self.piper_model_en if lang == "en" else self.piper_model)
        with self._load_lock:
            if model not in self._piper:
                from piper import PiperVoice
                t0 = time.time()
                threads = int(self.cfg.get("piper_threads", 2))
                if threads > 0:
                    import onnxruntime as ort
                    from piper.config import PiperConfig

                    with Path(f"{model}.json").open(encoding="utf-8") as config_file:
                        config = PiperConfig.from_dict(json.load(config_file))
                    options = ort.SessionOptions()
                    options.intra_op_num_threads = threads
                    options.inter_op_num_threads = 1
                    options.add_session_config_entry("session.intra_op.allow_spinning", "0")
                    session = ort.InferenceSession(str(model), sess_options=options,
                                                   providers=["CPUExecutionProvider"])
                    voice = PiperVoice(session=session, config=config)
                else:
                    voice = PiperVoice.load(str(model))
                if lang == "vi":
                    # Keep only the selected Vietnamese model loaded on the Pi.
                    for old in set(self.piper_models.values()) - {model}:
                        self._piper.pop(old, None)
                self._piper[model] = voice
                log.info("piper voice %s loaded in %.1fs (%s threads)", model.name,
                         time.time() - t0, threads or "all")
            return self._piper[model]

    async def warmup(self) -> None:
        """Load the neural voice in the background so the first sentence is not delayed by ~7 s."""
        if self.provider in ("piper", "azure", "gemini") and self.piper_available():
            await asyncio.to_thread(self._piper_voice)

    def _piper_synth_en(self, text: str) -> bytes:
        from piper import SynthesisConfig
        voice = self._piper_voice("en")
        cfg = SynthesisConfig(length_scale=round(100 / self.en_speed, 3), noise_scale=0.6, noise_w_scale=0.8)
        buf = io.BytesIO()
        with self._synth_lock, wave.open(buf, "wb") as wf:
            voice.synthesize_wav(text, wf, syn_config=cfg)
        return buf.getvalue()

    def _piper_synth(self, text: str, model: Path | None = None) -> bytes:
        from piper import SynthesisConfig
        voice = self._piper_voice(model=model)
        factor = self.pitch / 100
        # Short replies benefit from a little breathing room. Keep longer speech flowing.
        cadence = 1.0 if len(text.split()) <= 8 else 0.94
        cfg = SynthesisConfig(length_scale=round(cadence * factor * 100 / self.speed, 3),
                              noise_scale=float(self.cfg.get("piper_noise_scale", 0.75)),
                              noise_w_scale=self.expressive)
        buf = io.BytesIO()
        with self._synth_lock, wave.open(buf, "wb") as wf:
            voice.synthesize_wav(text, wf, syn_config=cfg)
        return retune(buf.getvalue(), factor)

    # ---- synth --------------------------------------------------------------
    def split(self, text: str) -> list[str]:
        return split_sentences(text or "")

    def cache_path(self, text: str, lang: str = "vi", provider: str | None = None) -> Path:
        if lang == "en":
            tag = f"en|{self.en_provider()}|{self.piper_model_en.name}|{self.en_speed}|{self.gain_db}|v{LOUDER_VERSION}"
        else:
            provider = provider or self.provider
            tag = (f"{provider}|{self.voice}|{self.piper_model.name}|{self.speed}|{self.pitch}|"
                   f"{self.voice_style}|{self.expressive}|{self.gain_db}|vi3|v{LOUDER_VERSION}")
            if provider == "gemini":
                tag += f"|{self.gemini_model}|{self.gemini_voices[self.voice_style]}|{GEMINI_VOICE_STYLE}"
        return self.cache_dir / (hashlib.sha1(f"{tag}|{text}".encode()).hexdigest()[:24] + ".wav")

    def cached(self, text: str, lang: str = "vi") -> bool:
        return self._has_audio(self.cache_path((text or "").strip(), lang))

    @staticmethod
    def _has_audio(path: Path) -> bool:
        try:
            with wave.open(str(path), "rb") as wav:
                return wav.getnframes() > 0 and bool(wav.readframes(1))
        except (FileNotFoundError, EOFError, wave.Error):
            return False

    async def synth(self, text: str, lang: str = "vi") -> Path | None:
        text = (text or "").strip()
        if lang == "en":
            return await self._synth_en(text)
        provider, azure_voice, model = self.provider, self.voice, self.piper_model
        has_piper = self.piper_available()
        if not provider or not text:
            return None
        path = self.cache_path(text)
        if self._has_audio(path):
            os.utime(path)
            return path
        data = None
        if provider == "gemini":
            local_provider = "piper" if has_piper else "espeak"
            local_path = self.cache_path(text, provider=local_provider)
            if time.monotonic() >= self._gemini_retry_at:
                try:
                    data = await asyncio.wait_for(
                        asyncio.to_thread(self._gemini, text, self.gemini_voices[self.voice_style]), timeout=5)
                except (TimeoutError, OSError, ValueError) as e:
                    self._gemini_retry_at = time.monotonic() + 20
                    log.warning("Gemini TTS failed (%s), using the local voice", type(e).__name__)
            if data is None:
                provider, path = local_provider, local_path
                if self._has_audio(path):
                    return path
        if provider == "azure":
            try:
                data = await asyncio.to_thread(self._azure, text, azure_voice)
            except Exception as e:
                log.warning("Azure TTS failed (%s), falling back", e)
        if data is None and provider in ("azure", "piper") and has_piper:
            try:
                data = await asyncio.to_thread(self._piper_synth, text, model)
            except Exception as e:
                log.warning("Piper TTS failed (%s), falling back to espeak", e)
        if data is None and self.espeak:
            data = await asyncio.to_thread(self._espeak, text)
        if not data:
            return None
        tmp = path.with_suffix(".part")
        tmp.write_bytes(await asyncio.to_thread(louder, data, self.gain_db, presence_db=2.5))
        tmp.replace(path)
        return path

    async def _synth_en(self, text: str) -> Path | None:
        provider = self.en_provider()
        if not provider or not text:
            return None
        path = self.cache_path(text, "en")
        if self._has_audio(path):
            os.utime(path)
            return path
        data = None
        if provider == "piper":
            try:
                data = await asyncio.to_thread(self._piper_synth_en, text)
            except Exception as e:
                log.warning("Piper English TTS failed (%s), falling back to espeak", e)
        if data is None and self.espeak:
            data = await asyncio.to_thread(self._espeak, text, "en-us")
        if not data:
            return None
        tmp = path.with_suffix(".part")
        tmp.write_bytes(await asyncio.to_thread(louder, data, self.gain_db))
        tmp.replace(path)
        return path

    def _azure(self, text: str, voice: str | None = None) -> bytes:
        pitch = f"{self.pitch - 100:+d}%"
        ssml = (f"<speak version='1.0' xml:lang='vi-VN'><voice name='{voice or self.voice}'>"
                f"<prosody rate='{self.rate}' pitch='{pitch}'>{escape(text)}</prosody></voice></speak>")
        req = urllib.request.Request(
            f"https://{self.region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=ssml.encode("utf-8"),
            headers={"Ocp-Apim-Subscription-Key": self.key,
                     "Content-Type": "application/ssml+xml",
                     "X-Microsoft-OutputFormat": "riff-24khz-16bit-mono-pcm",
                     "User-Agent": "lamp-ai"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read()

    def _gemini(self, text: str, voice: str) -> bytes:
        payload = {
            "model": self.gemini_model,
            "input": [{"type": "user_input", "content": [{
                "type": "text", "text": text,
                "annotations": [{"type": "speech_metadata", "style": GEMINI_VOICE_STYLE}],
            }]}],
            "response_format": {"type": "audio", "mime_type": "audio/wav"},
            "generation_config": {"speech_config": [{"voice": voice}]},
            "store": False,
        }
        req = urllib.request.Request(
            "https://generativelanguage.googleapis.com/v1beta/interactions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"x-goog-api-key": self.gemini_key, "Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=4) as response:
            result = json.load(response)
        for step in reversed(result.get("steps") or []):
            if step.get("type") != "model_output":
                continue
            for part in reversed(step.get("content") or []):
                if part.get("type") == "audio" and part.get("data"):
                    raw = base64.b64decode(part["data"], validate=True)
                    try:
                        with wave.open(io.BytesIO(raw), "rb") as audio:
                            if audio.getnframes() and audio.readframes(1):
                                return raw
                    except (EOFError, wave.Error):
                        pass
        raise ValueError("Gemini did not return playable WAV audio")

    def _espeak(self, text: str, voice: str = "vi") -> bytes:
        r = subprocess.run([self.espeak, "-v", voice, "-s", str(int(155 * self.speed / 100)),
                            "-p", str(int(60 * self.pitch / 100)), "-a", "180", "--stdout", text],
                           capture_output=True, timeout=30)
        return r.stdout if r.returncode == 0 else b""


# ---- STT -------------------------------------------------------------------
def vosk_result(rec, pcm: bytes) -> dict:
    """Keep the committed portion as well as anything still buffered by the decoder."""
    results = [json.loads(rec.Result())] if rec.AcceptWaveform(pcm) else []
    results.append(json.loads(rec.FinalResult()))
    return {"text": " ".join(r.get("text", "") for r in results).strip(),
            "result": [word for r in results for word in r.get("result", [])]}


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
                text = await asyncio.to_thread(self._azure, pcm, rate)
                if text:
                    return text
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
        return vosk_result(rec, pcm)["text"]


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

    async def play(self, path: Path, on_start=None) -> None:
        if not self.available:
            return
        dev = await asyncio.to_thread(self.device)
        rc, err = await self._aplay(dev, path, on_start=on_start)
        if rc not in (0, -15) and dev != "default" and "busy" in err.lower():
            # the screen is playing a video through PipeWire, which holds the speaker:
            # play through PipeWire too (it mixes both) instead of losing the sentence
            rc, err = await self._aplay("default", path, desktop_audio_env(), on_start=on_start)
        if rc not in (0, -15):
            log.warning("aplay (%s) failed: %s", dev, err.strip())
            self._dev = None

    async def _aplay(self, dev: str, path: Path, env: dict | None = None, on_start=None) -> tuple[int, str]:
        args = ["aplay", "-q"] + (["-D", dev] if dev != "default" else []) + [str(path)]
        if dev == "pipewire" and shutil.which("pw-play"):
            args = ["pw-play", "--latency", "50ms", str(path)]
            env = desktop_audio_env()
        proc = await asyncio.create_subprocess_exec(
            *args, stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.PIPE, env=env)
        self.proc = proc
        try:
            if on_start is not None and proc.returncode is None:
                # Let an immediate ALSA-open failure exit before reporting playback.
                await asyncio.sleep(0.02)
                if proc.returncode is None:
                    await on_start()
            _, err = await proc.communicate()
            return proc.returncode, err.decode(errors="ignore")
        except asyncio.CancelledError:
            self.stop()
            await proc.wait()
            raise
        finally:
            if self.proc is proc:
                self.proc = None

    def stop(self) -> None:
        if self.proc and self.proc.returncode is None:
            try:
                self.proc.terminate()
            except ProcessLookupError:
                pass
