"""On-device storage: child profile, persona, memories, settings, logs and daily stats.

Everything stays on the Pi (data_dir, default /var/lib/lamp-ai) so parents can read,
edit or wipe it from the dashboard.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import threading
import time
from pathlib import Path

from .config import PKG_DIR

DEFAULT_PROFILE = {
    "name": "",               # tên gọi của bé
    "age": "",
    "grade": "",
    "interests": "",          # sở thích
    "favorite_subjects": "",
    "hard_subjects": "",
    "goals": "",              # mục tiêu phụ huynh mong muốn
    "personality": "",        # tính cách
    "support_style": "",
    "when_upset": "",
    "avoid_topics": "",       # chủ đề cần tránh
    "parent_notes": "",       # dặn dò thêm
}

PROFILE_LABELS = {
    "name": "Tên gọi", "age": "Tuổi", "grade": "Lớp", "interests": "Sở thích",
    "favorite_subjects": "Môn yêu thích", "hard_subjects": "Môn còn khó",
    "goals": "Mục tiêu bố mẹ mong muốn", "personality": "Tính cách",
    "support_style": "Cách động viên và trò chuyện", "when_upset": "Cách hỗ trợ khi buồn hoặc căng thẳng",
    "avoid_topics": "Chủ đề cần tránh", "parent_notes": "Bố mẹ dặn thêm",
}


def today() -> str:
    return dt.date.today().isoformat()


class Store:
    def __init__(self, data_dir: Path):
        self.dir = Path(data_dir)
        for sub in ("logs", "stats", "tts_cache"):
            (self.dir / sub).mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()

    # ---- json helpers --------------------------------------------------
    def _read(self, name: str, default):
        p = self.dir / name
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            return default

    def _write(self, name: str, data) -> None:
        p = self.dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(p.suffix + ".tmp")
        with self._lock:
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(tmp, p)

    # ---- profile / persona ---------------------------------------------
    def profile(self) -> dict:
        return {**DEFAULT_PROFILE, **self._read("profile.json", {})}

    def save_profile(self, data: dict) -> dict:
        prof = {k: str(data.get(k, "")).strip()[:500] for k in DEFAULT_PROFILE}
        self._write("profile.json", prof)
        return prof

    def child_name(self) -> str:
        return self.profile().get("name", "").strip()

    def persona(self) -> str:
        p = self.dir / "persona.md"
        if p.exists():
            return p.read_text(encoding="utf-8")
        return (PKG_DIR / "persona_default.md").read_text(encoding="utf-8")

    def save_persona(self, text: str) -> None:
        (self.dir / "persona.md").write_text(text.strip() + "\n", encoding="utf-8")

    def reset_persona(self) -> None:
        (self.dir / "persona.md").unlink(missing_ok=True)

    # ---- memories --------------------------------------------------------
    def memories(self) -> dict:
        m = self._read("memories.json", {})
        return {"summary": m.get("summary", ""), "notes": m.get("notes", [])}

    def save_memories(self, mem: dict) -> None:
        self._write("memories.json", mem)

    def add_notes(self, notes: list[str]) -> None:
        mem = self.memories()
        for n in notes:
            n = n.strip()[:300]
            if n:
                mem["notes"].append({"date": today(), "text": n})
        self.save_memories(mem)

    def delete_note(self, idx: int) -> bool:
        mem = self.memories()
        if 0 <= idx < len(mem["notes"]):
            mem["notes"].pop(idx)
            self.save_memories(mem)
            return True
        return False

    def clear_memories(self) -> None:
        self.save_memories({"summary": "", "notes": []})

    # ---- settings --------------------------------------------------------
    def settings(self) -> dict:
        return self._read("settings.json", {})

    def update_settings(self, **parts) -> dict:
        s = self.settings()
        for k, v in parts.items():
            if isinstance(v, dict) and isinstance(s.get(k), dict):
                s[k].update(v)
            else:
                s[k] = v
        self._write("settings.json", s)
        return s

    # ---- logs ------------------------------------------------------------
    def _append(self, kind: str, rec: dict) -> None:
        rec = {"t": round(time.time(), 1), **rec}
        p = self.dir / "logs" / f"{kind}-{today()}.jsonl"
        with self._lock, p.open("a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def log_event(self, kind: str, data: dict | None = None) -> None:
        self._append("events", {"kind": kind, "data": data or {}})

    def log_chat(self, role: str, text: str) -> None:
        self._append("chat", {"role": role, "text": text})

    def read_log(self, kind: str, date: str | None = None, limit: int = 500) -> list[dict]:
        p = self.dir / "logs" / f"{kind}-{date or today()}.jsonl"
        if not p.exists():
            return []
        out = []
        for line in p.read_text(encoding="utf-8").splitlines()[-limit:]:
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
        return out

    def log_dates(self, kind: str) -> list[str]:
        return sorted((p.stem.split("-", 1)[1] for p in (self.dir / "logs").glob(f"{kind}-*.jsonl")), reverse=True)

    # ---- stats -----------------------------------------------------------
    def stats(self, date: str | None = None) -> dict | None:
        return self._read(f"stats/{date or today()}.json", None)

    def save_stats(self, stats: dict, date: str | None = None) -> None:
        self._write(f"stats/{date or today()}.json", stats)

    def stats_range(self, days: int = 7) -> list[dict]:
        out = []
        d0 = dt.date.today()
        for i in range(days - 1, -1, -1):
            d = (d0 - dt.timedelta(days=i)).isoformat()
            out.append({"date": d, "stats": self.stats(d)})
        return out

    # ---- maintenance -----------------------------------------------------
    def prune_tts_cache(self, keep: int = 3000) -> None:
        """Drop the least recently used sentences. Pre-rendered reminders, English words and story
        sentences add up to ~1000 files (~100 KB each), so keep plenty; "_*.wav" (beep, game
        sounds) are made once at start-up and are never pruned."""
        files = sorted((p for p in (self.dir / "tts_cache").glob("*.wav") if not p.name.startswith("_")),
                       key=lambda p: p.stat().st_mtime)
        for p in files[:-keep]:
            p.unlink(missing_ok=True)
