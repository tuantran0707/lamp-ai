"""Audiobooks, music and videos: the library on disk, audiobook rendering and the audio player.

Library layout (each kind is read from the bundled folder and from the parent's upload folder):
  <bundled>/books   *.txt stories (read aloud by Lumi) and audio files
  <bundled>/music   audio files                    <data_dir>/media/{books,music,videos}
  <bundled>/videos  video files (played on the screen, not by this player)
An optional catalog.json in a folder gives titles and credits:
  {"file.ogg": {"title": "...", "author": "...", "license": "CC BY 4.0", "source": "https://..."}}

Stories are plain text: the first "# " line is the title, blank lines split paragraphs and
[[English words]] are read with the English voice. They are rendered once to a WAV (cached)
with the time each sentence starts, so the screen can highlight the sentence being read.

Audio (music, audiobooks) plays through ffmpeg -> aplay on the same speaker as Lumi's voice,
so it pauses while Lumi talks or listens and resumes afterwards.
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import logging
import os
import re
import shutil
import time
import wave
from pathlib import Path

log = logging.getLogger("media")

KINDS = ("books", "music", "videos")
AUDIO_EXT = {".mp3", ".ogg", ".oga", ".opus", ".flac", ".wav", ".m4a", ".aac"}
VIDEO_EXT = {".webm", ".mp4", ".mkv", ".ogv", ".mov", ".m4v"}
BOOK_RATE = 24000
EN_MARK = re.compile(r"\[\[(.+?)\]\]")
KIND_LABEL = {"books": "sách nói", "music": "nhạc", "videos": "video"}


def plain(text: str) -> str:
    """Story text as shown on screen: [[apple]] -> apple."""
    return EN_MARK.sub(r"\1", text)


def segments(sentence: str) -> list[tuple[str, str]]:
    """'Táo là [[apple]].' -> [('vi', 'Táo là'), ('en', 'apple'), ('vi', '.')] without empty bits."""
    out, pos = [], 0
    for m in EN_MARK.finditer(sentence):
        if sentence[pos:m.start()].strip(" "):
            out.append(("vi", sentence[pos:m.start()].strip()))
        out.append(("en", m.group(1).strip()))
        pos = m.end()
    if sentence[pos:].strip():
        out.append(("vi", sentence[pos:].strip()))
    return [(lang, t) for lang, t in out if re.search(r"\w", t)]


def parse_story(text: str) -> tuple[str, list[str]]:
    lines = text.replace("\r\n", "\n").strip().split("\n")
    title = ""
    if lines and lines[0].startswith("#"):
        title = lines.pop(0).lstrip("#").strip()
    paras = [" ".join(p.split()) for p in "\n".join(lines).split("\n\n")]
    return title, [p for p in paras if p]


def nice_title(path: Path) -> str:
    stem = re.sub(r"^\d+[-_ .]+", "", path.stem)
    return re.sub(r"[-_]+", " ", stem).strip().capitalize() or path.stem


def _read_wav_mono(path: Path):
    import numpy as np
    with wave.open(str(path)) as w:
        rate, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32)
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    if rate != BOOK_RATE and len(x):
        n = int(len(x) * BOOK_RATE / rate)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    return x


class Library:
    def __init__(self, bundled: Path, user: Path, cache: Path):
        self.bundled, self.user, self.cache = Path(bundled), Path(user), Path(cache)
        self.voice_tag = ""
        for k in KINDS:
            (self.user / k).mkdir(parents=True, exist_ok=True)
        (self.cache / "thumbs").mkdir(parents=True, exist_ok=True)
        (self.cache / "books").mkdir(parents=True, exist_ok=True)
        self._items: dict[str, dict] = {}
        self._scan_t = 0.0
        self._durations: dict = self._load_json(self.cache / "durations.json", {})
        self._rendering: dict[str, float] = {}     # book id -> progress 0..1

    @staticmethod
    def _load_json(p: Path, default):
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            return default

    # ---- scanning --------------------------------------------------------
    def items(self, kind: str | None = None, rescan: bool = False) -> list[dict]:
        if rescan or time.time() - self._scan_t > 30:
            self.scan()
        out = [i for i in self._items.values() if kind is None or i["kind"] == kind]
        return sorted(out, key=lambda i: (i["source"] != "bundled", i["file"].name.lower()))

    def get(self, item_id: str) -> dict | None:
        if item_id not in self._items:
            self.scan()
        return self._items.get(item_id)

    def scan(self) -> None:
        items = {}
        for source, root in (("bundled", self.bundled), ("user", self.user)):
            for kind in KINDS:
                d = root / kind
                if not d.is_dir():
                    continue
                catalog = self._load_json(d / "catalog.json", {})
                for f in sorted(d.iterdir()):
                    ext = f.suffix.lower()
                    ok = ((kind == "videos" and ext in VIDEO_EXT) or (kind != "videos" and ext in AUDIO_EXT)
                          or (kind == "books" and ext == ".txt"))
                    if not ok or not f.is_file() or f.name.startswith("."):
                        continue
                    meta = catalog.get(f.name, {})
                    iid = hashlib.sha1(f"{source}/{kind}/{f.name}".encode()).hexdigest()[:12]
                    item = {"id": iid, "kind": kind, "source": source, "file": f, "story": ext == ".txt",
                            "title": meta.get("title") or nice_title(f), "author": meta.get("author", ""),
                            "license": meta.get("license", ""), "url": meta.get("source", ""),
                            "size": f.stat().st_size}
                    if item["story"]:
                        try:
                            title, paras = parse_story(f.read_text(encoding="utf-8"))
                        except (OSError, UnicodeDecodeError):
                            continue
                        item["title"] = meta.get("title") or title or item["title"]
                        item["author"] = item["author"] or "Lumi kể"
                        item["words"] = sum(len(p.split()) for p in paras)
                    items[iid] = item
        self._items = items
        self._scan_t = time.time()

    def public(self, item: dict) -> dict:
        d = {k: v for k, v in item.items() if k != "file"}
        d["duration"] = self.duration(item)
        if item["kind"] == "videos":
            d["src"] = f"/media/file/{item['id']}"
            d["thumb"] = f"/media/thumb/{item['id']}.jpg"
        if item["story"]:
            d["ready"] = self.book_ready(item)
            d["progress"] = self._rendering.get(item["id"])
        return d

    def listing(self) -> dict:
        return {k: [self.public(i) for i in self.items(k)] for k in KINDS}

    # ---- durations & thumbnails -------------------------------------------
    def duration(self, item: dict) -> float | None:
        if item["story"]:
            meta = self._load_json(self.book_paths(item)[1], None)
            return meta["duration"] if meta else round(item.get("words", 0) / 2.4)   # ~145 words/min
        key = f"{item['file']}|{item['size']}"
        if key not in self._durations:
            self._durations[key] = probe_duration(item["file"])
            try:
                (self.cache / "durations.json").write_text(json.dumps(self._durations), encoding="utf-8")
            except OSError:
                pass
        return self._durations[key]

    async def thumb(self, item: dict) -> Path | None:
        out = self.cache / "thumbs" / f"{item['id']}.jpg"
        if out.exists():
            return out
        if not shutil.which("ffmpeg"):
            return None
        dur = self.duration(item) or 10
        proc = await asyncio.create_subprocess_exec(
            "ffmpeg", "-nostdin", "-loglevel", "error", "-ss", str(min(8.0, dur / 3)), "-i", str(item["file"]),
            "-frames:v", "1", "-vf", "scale=320:-2", "-y", str(out),
            stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
        await proc.wait()
        return out if out.exists() else None

    # ---- audiobooks from stories ------------------------------------------
    def book_paths(self, item: dict) -> tuple[Path, Path]:
        text = item["file"].read_bytes() if item["file"].exists() else b""
        h = hashlib.sha1(text + item["id"].encode() + self.voice_tag.encode()).hexdigest()[:12]
        base = self.cache / "books" / f"{item['id']}-{h}"
        return base.with_suffix(".wav"), base.with_suffix(".json")

    def book_ready(self, item: dict) -> bool:
        wav, meta = self.book_paths(item)
        return wav.exists() and meta.exists()

    def book_text(self, item: dict) -> dict:
        title, paras = parse_story(item["file"].read_text(encoding="utf-8"))
        meta = self._load_json(self.book_paths(item)[1], None)
        return {"id": item["id"], "title": item["title"], "paragraphs": [plain(p) for p in paras],
                "marks": meta["marks"] if meta else [], "ready": meta is not None}

    async def render_book(self, item: dict, tts, split, pause=None) -> Path | None:
        """Render a story to one WAV with Lumi's voice (+ English voice for [[words]]).
        `pause` is an optional coroutine factory awaited between sentences (e.g. wait while Lumi talks)."""
        import numpy as np
        voice_tag = self.voice_tag
        wav, meta_path = self.book_paths(item)
        if wav.exists() and meta_path.exists():
            return wav
        _, paras = parse_story(item["file"].read_text(encoding="utf-8"))
        sentences = [(pi, s) for pi, p in enumerate(paras) for s in (split(p) or [p])]
        chunks, marks, t = [], [], 0.0
        gap_s, gap_p = np.zeros(int(BOOK_RATE * 0.35), np.float32), np.zeros(int(BOOK_RATE * 0.8), np.float32)
        last_para = 0
        try:
            for n, (pi, sentence) in enumerate(sentences):
                self._rendering[item["id"]] = n / max(1, len(sentences))
                if pause:
                    await pause()
                if voice_tag != self.voice_tag:
                    return None
                if chunks:
                    gap = gap_p if pi != last_para else gap_s
                    chunks.append(gap)
                    t += len(gap) / BOOK_RATE
                last_para = pi
                marks.append([round(t, 2), pi, plain(sentence)])
                for lang, part in segments(sentence):
                    path = await tts.synth(part, lang)
                    if path:
                        x = await asyncio.to_thread(_read_wav_mono, path)
                        chunks.append(x)
                        t += len(x) / BOOK_RATE
            if not chunks or voice_tag != self.voice_tag:
                return None
            y = np.concatenate(chunks)
            buf = io.BytesIO()
            with wave.open(buf, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(BOOK_RATE)
                w.writeframes(np.clip(y, -32768, 32767).astype("<i2").tobytes())
            tmp = wav.with_suffix(".part")
            tmp.write_bytes(buf.getvalue())
            tmp.replace(wav)
            meta_path.write_text(json.dumps({"duration": round(t, 1), "marks": marks}, ensure_ascii=False),
                                 encoding="utf-8")
            for old in (self.cache / "books").glob(f"{item['id']}-*"):   # earlier renders of this story
                if old not in (wav, meta_path):
                    old.unlink(missing_ok=True)
            log.info("rendered story %r (%.0fs)", item["title"], t)
            return wav
        finally:
            self._rendering.pop(item["id"], None)

    # ---- uploads -----------------------------------------------------------
    def user_path(self, kind: str, filename: str) -> Path:
        from urllib.parse import unquote
        name = re.sub(r"[^\w.\- ]+", "_", Path(unquote(filename).replace("\\", "/")).name).strip(" .") or "file"
        ext = Path(name).suffix.lower()
        allowed = VIDEO_EXT if kind == "videos" else AUDIO_EXT | ({".txt"} if kind == "books" else set())
        if kind not in KINDS or ext not in allowed:
            raise ValueError("Định dạng file không được hỗ trợ")
        return self.user / kind / name

    def delete(self, item_id: str) -> bool:
        item = self.get(item_id)
        if not item or item["source"] != "user":
            return False
        item["file"].unlink(missing_ok=True)
        (self.cache / "thumbs" / f"{item_id}.jpg").unlink(missing_ok=True)
        self.scan()
        return True


def probe_duration(path: Path) -> float | None:
    if path.suffix.lower() == ".wav":
        try:
            with wave.open(str(path)) as w:
                return round(w.getnframes() / w.getframerate(), 1)
        except Exception:
            pass
    if not shutil.which("ffprobe"):
        return None
    import subprocess
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                              "default=nw=1:nk=1", str(path)], capture_output=True, text=True, timeout=20).stdout
        return round(float(out.strip()), 1)
    except (ValueError, subprocess.SubprocessError, OSError):
        return None


class AudioPlayer:
    """Plays one audio file at a time (ffmpeg decode -> aplay), with a playlist.
    Pause stops the processes and remembers the position; resume starts again from there."""

    def __init__(self, device_getter, on_change):
        self.device = device_getter
        self.on_change = on_change
        self.item: dict | None = None
        self.path: Path | None = None
        self.playlist: list[dict] = []
        self.index = 0
        self.offset = 0.0
        self.started = 0.0
        self.paused = False
        self.volume = 70
        self._procs: list[asyncio.subprocess.Process] = []
        self._watch: asyncio.Task | None = None
        self._holds = 0
        self._held_playing = False
        self._gen = 0

    @property
    def available(self) -> bool:
        return bool(shutil.which("ffmpeg") and shutil.which("aplay"))

    @property
    def playing(self) -> bool:
        return self.item is not None and not self.paused

    def position(self) -> float:
        if self.item is None:
            return 0.0
        return self.offset + (0.0 if self.paused or not self._procs else time.time() - self.started)

    def state(self) -> dict | None:
        if self.item is None:
            return None
        return {"id": self.item["id"], "kind": self.item["kind"], "title": self.item["title"],
                "story": self.item.get("story", False), "paused": self.paused, "held": self._holds > 0,
                "pos": round(self.position(), 1), "duration": self.item.get("duration"),
                "index": self.index, "count": len(self.playlist), "volume": self.volume, "t": time.time()}

    async def play(self, item: dict, path: Path, playlist: list[dict] | None = None, start: float = 0.0) -> None:
        await self._kill()
        self.item, self.path = item, path
        if playlist is not None:
            self.playlist = playlist
            self.index = next((i for i, x in enumerate(playlist) if x["id"] == item["id"]), 0)
        self.offset, self.paused = max(0.0, start), False
        if self._holds:
            self._held_playing, self.paused = True, True     # Lumi is talking: start when she is done
        else:
            await self._spawn()
        self.on_change()

    async def _spawn(self) -> None:
        if not self.available or self.path is None:
            return
        self._gen += 1
        gen = self._gen
        path, offset = self.path, self.offset
        vol = (max(0, min(100, self.volume)) / 100) ** 1.5 * 1.6
        dev = await asyncio.to_thread(self.device)
        if gen != self._gen:
            return
        rfd, wfd = os.pipe()
        started = []
        try:
            dec = await asyncio.create_subprocess_exec(
                "ffmpeg", "-nostdin", "-loglevel", "error", "-ss", f"{offset:.2f}", "-i", str(path),
                "-vn", "-af", f"volume={vol:.3f},alimiter=limit=0.95", "-f", "s16le", "-ac", "2", "-ar", "48000", "-",
                stdin=asyncio.subprocess.DEVNULL, stdout=wfd, stderr=asyncio.subprocess.DEVNULL)
            started.append(dec)
            playback = ["aplay", "-q", *(["-D", dev] if dev != "default" else []),
                        "-t", "raw", "-f", "S16_LE", "-r", "48000", "-c", "2"]
            playback_env = None
            if dev == "pipewire" and shutil.which("pw-play"):
                from .speech import desktop_audio_env
                playback = ["pw-play", "--latency", "50ms", "--raw", "--format", "s16",
                            "--rate", "48000", "--channels", "2", "-"]
                playback_env = desktop_audio_env()
            out = await asyncio.create_subprocess_exec(
                *playback, stdin=rfd, stdout=asyncio.subprocess.DEVNULL,
                stderr=asyncio.subprocess.DEVNULL, env=playback_env)
            started.append(out)
        except BaseException:
            await self._stop_processes(started)
            raise
        finally:
            os.close(rfd)
            os.close(wfd)
        if gen != self._gen:
            await self._stop_processes(started)
            return
        self._procs = started
        self.started = time.time()
        self._watch = asyncio.create_task(self._wait_end(out, gen))

    async def _wait_end(self, proc, gen: int) -> None:
        rc = await proc.wait()
        if gen != self._gen:           # stopped, paused or replaced on purpose
            return
        self._procs = []
        if rc != 0 and time.time() - self.started < 1.5:
            log.warning("audio playback failed to start (%s)", self.item and self.item.get("title"))
            self.item = None
        elif self.index + 1 < len(self.playlist):
            await self._advance(1)
            return
        else:
            self.item = None
        self.on_change()

    async def _advance(self, step: int) -> None:
        if not self.playlist:
            return
        self.index = (self.index + step) % len(self.playlist)
        nxt = self.playlist[self.index]
        path = nxt.get("_path") or nxt["file"]
        await self.play(nxt, Path(path))

    async def _kill(self) -> None:
        self._gen += 1
        running, self._procs = self._procs, []
        await self._stop_processes(running)

    @staticmethod
    async def _stop_processes(processes) -> None:
        for p in processes:
            if p.returncode is None:
                try:
                    p.terminate()
                except ProcessLookupError:
                    pass
        for p in processes:
            try:
                await asyncio.wait_for(p.wait(), 2)
            except asyncio.TimeoutError:
                try:
                    p.kill()
                except ProcessLookupError:
                    pass
                await p.wait()

    async def pause(self) -> None:
        if self.item is None or self.paused:
            return
        self.offset = self.position()
        self.paused = True
        await self._kill()
        self.on_change()

    async def resume(self) -> None:
        if self.item is None or not self.paused:
            return
        if self._holds:
            self._held_playing = True
            return
        self.paused = False
        await self._spawn()
        self.on_change()

    async def stop(self) -> None:
        await self._kill()
        self.item, self.playlist, self.paused, self._held_playing = None, [], False, False
        self.on_change()

    async def next(self, step: int = 1) -> None:
        if self.item is not None and self.playlist:
            await self._advance(step)

    async def seek(self, pos: float) -> None:
        if self.item is None:
            return
        self.offset = max(0.0, pos)
        if not self.paused:
            await self._kill()
            await self._spawn()
        self.on_change()

    async def set_volume(self, volume: int) -> None:
        self.volume = max(0, min(100, int(volume)))
        if self.playing:
            self.offset = self.position()
            await self._kill()
            await self._spawn()
        self.on_change()

    # ---- give the speaker to Lumi's voice ------------------------------------
    async def hold(self) -> None:
        self._holds += 1
        if self._holds == 1 and self.playing:
            self._held_playing = True
            self.offset = self.position()
            self.paused = True
            await self._kill()
            await asyncio.sleep(0.1)    # let aplay release the device

    async def release(self) -> None:
        self._holds = max(0, self._holds - 1)
        if self._holds == 0 and self._held_playing:
            self._held_playing = False
            if self.item is not None and self.paused:
                self.paused = False
                await self._spawn()
                self.on_change()
