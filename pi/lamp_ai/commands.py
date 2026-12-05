"""Offline Vietnamese commands (voice and text) and wake-phrase handling."""
from __future__ import annotations

import re
import unicodedata

# (phrases, action). Actions are interpreted by Brain.exec_command.
COMMANDS: list[tuple[list[str], dict]] = [
    (["bật đèn", "mở đèn"], {"lamp": {"power": True}}),  # from off: comes up as the study light
    (["đèn học", "bật đèn học", "chế độ học", "ánh sáng học tập", "ánh sáng chuẩn"], {"lamp_preset": "study"}),
    (["tắt đèn"], {"lamp": {"power": False}}),
    (["tăng sáng", "sáng hơn", "sáng lên", "tăng độ sáng"], {"lamp_delta": 20}),
    (["giảm sáng", "tối hơn", "tối lại", "giảm độ sáng"], {"lamp_delta": -20}),
    (["sáng nhất", "sáng tối đa"], {"lamp": {"power": True, "brightness": 100}}),
    (["ánh sáng vàng", "đèn vàng"], {"lamp": {"power": True, "mode": "warm"}}),
    (["ánh sáng trắng", "đèn trắng"], {"lamp": {"power": True, "mode": "cool"}}),
    (["ánh sáng trung tính", "đèn trung tính"], {"lamp": {"power": True, "mode": "neutral"}}),
    (["bắt đầu học", "vào học"], {"study": True}),
    (["kết thúc học", "nghỉ học", "học xong rồi"], {"study": False}),
    (["mấy giờ rồi"], {"time": True}),
    (["dừng lại", "im lặng"], {"stop": True}),
    (["ghi nhớ tư thế"], {"calibrate": True}),
]


def all_phrases() -> list[str]:
    return [p for phrases, _ in COMMANDS for p in phrases]


def normalize(text: str) -> str:
    t = unicodedata.normalize("NFC", (text or "").lower())
    t = re.sub(r"[^\w\s]", " ", t)
    return " ".join(t.split())


def match_command(text: str) -> tuple[str, dict] | None:
    """Return (phrase, action) if the text is a short command; long sentences go to chat."""
    t = normalize(text)
    words = t.split()
    if not words:
        return None
    best: tuple[str, dict] | None = None
    for phrases, action in COMMANDS:
        for p in phrases:
            if re.search(rf"(^| ){re.escape(p)}( |$)", t) and len(words) <= len(p.split()) + 3:
                if best is None or len(p) > len(best[0]):
                    best = (p, action)
    return best


def strip_wake(text: str, wakes: list[str]) -> tuple[bool, str]:
    """('lu mi ơi bật đèn', ['lu mi ơi']) -> (True, 'bật đèn')."""
    t = normalize(text)
    for w in sorted((normalize(w) for w in wakes), key=len, reverse=True):
        if w and (t == w or t.startswith(w + " ")):
            return True, t[len(w):].strip()
    return False, t
