"""English vocabulary for the "Học từ mới" cards and the games, plus the child's progress.

Words live in data/english_words.json (topic, English, Vietnamese, picture, example). Progress is
kept on the Pi in <data_dir>/english.json so parents can see what was learned and how games went.
"""
from __future__ import annotations

import json
import threading
import time
from pathlib import Path

from .config import PKG_DIR

GAMES = {"pick": "Nghe và chọn hình", "match": "Lật thẻ ghép cặp", "spell": "Xếp chữ thành từ",
         "quiz": "Đố nhanh tính điểm"}
LEARNED_AFTER = 3          # right answers (or "Mình nhớ rồi") before a word counts as learned


class English:
    def __init__(self, data_dir: Path, words_file: Path | None = None):
        src = Path(words_file or PKG_DIR / "data" / "english_words.json")
        data = json.loads(src.read_text(encoding="utf-8"))
        self.topics: list[dict] = data["topics"]
        self.words: list[dict] = data["words"]
        self.by_id = {w["id"]: w for w in self.words}
        self.credit = data.get("source", "")
        self.path = Path(data_dir) / "english.json"
        self._lock = threading.Lock()
        try:
            self.p = json.loads(self.path.read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            self.p = {}
        self.p.setdefault("words", {})
        self.p.setdefault("best", {})
        self.p.setdefault("history", [])

    def _save(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.p, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    def _w(self, wid: str) -> dict:
        return self.p["words"].setdefault(wid, {"seen": 0, "right": 0, "wrong": 0, "learned": False})

    def seen(self, wid: str) -> None:
        if wid not in self.by_id:
            return
        with self._lock:
            w = self._w(wid)
            w["seen"] += 1
            w["last"] = time.time()
            self._save()

    def mark_learned(self, wid: str, learned: bool = True) -> None:
        if wid not in self.by_id:
            return
        with self._lock:
            self._w(wid)["learned"] = learned
            self._save()

    def game_result(self, game: str, score: int, total: int, right: list[str], wrong: list[str],
                    seconds: int = 0) -> dict:
        game = game if game in GAMES else "quiz"
        with self._lock:
            for wid in right:
                if wid in self.by_id:
                    w = self._w(wid)
                    w["right"] += 1
                    if w["right"] - w["wrong"] >= LEARNED_AFTER:
                        w["learned"] = True
            for wid in wrong:
                if wid in self.by_id:
                    self._w(wid)["wrong"] += 1
            best = self.p["best"].get(game, 0)
            record = score > best
            if record:
                self.p["best"][game] = score
            item = {"t": time.time(), "game": game, "score": int(score), "total": int(total),
                    "seconds": int(seconds), "wrong": [self.by_id[w]["en"] for w in wrong if w in self.by_id][:10]}
            self.p["history"] = (self.p["history"] + [item])[-100:]
            self._save()
        return {"record": record, "best": max(best, score)}

    def progress(self) -> dict:
        """Compact per-word progress for the screen (which words to practise)."""
        return {wid: {"l": w.get("learned", False), "r": w.get("right", 0), "x": w.get("wrong", 0),
                      "s": w.get("seen", 0)} for wid, w in self.p["words"].items()}

    def summary(self) -> dict:
        learned = [wid for wid, w in self.p["words"].items() if w.get("learned") and wid in self.by_id]
        hard = sorted((w for w in self.p["words"].items() if w[0] in self.by_id and w[1].get("wrong", 0)),
                      key=lambda kv: kv[1]["wrong"] - kv[1].get("right", 0), reverse=True)[:8]
        day0 = time.mktime(time.localtime()[:3] + (0, 0, 0, 0, 0, -1))
        today = [h for h in self.p["history"] if h["t"] >= day0]
        done = set(learned)
        topics = [{"id": t["id"], "name": t["name"], "total": sum(1 for w in self.words if w["topic"] == t["id"]),
                   "learned": sum(1 for w in self.words if w["topic"] == t["id"] and w["id"] in done)} for t in self.topics]
        return {"total": len(self.words), "learned": len(learned), "topics": topics,
                "best_by_game": {g: self.p["best"].get(g) for g in GAMES},
                "learned_words": [self.by_id[w]["en"] for w in learned][-30:],
                "hard_words": [f"{self.by_id[k]['en']} ({self.by_id[k]['vi']})" for k, _ in hard],
                "best": {GAMES[g]: s for g, s in self.p["best"].items() if g in GAMES},
                "games_today": len(today), "history": list(reversed(self.p["history"][-20:])),
                "game_names": GAMES}

    def public(self) -> dict:
        return {"topics": self.topics, "words": self.words, "progress": self.progress(),
                "games": GAMES, "best": self.p["best"], "credit": self.credit}
