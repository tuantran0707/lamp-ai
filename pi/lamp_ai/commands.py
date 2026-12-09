"""Offline Vietnamese commands (voice and text) and wake-phrase handling."""
from __future__ import annotations

import re
import unicodedata

# (phrases, action). Actions are interpreted by Brain.exec_command.
COMMANDS: list[tuple[list[str], dict]] = [
    (["bật đèn", "mở đèn", "mở đèn lên"], {"lamp": {"power": True}}),
    (["đèn học", "bật đèn học", "chế độ học", "ánh sáng học tập", "ánh sáng chuẩn"], {"lamp_preset": "study"}),
    (["tắt đèn", "tắt đèn học", "tắt bóng đèn", "tắt đèn đi", "cho đèn tắt"], {"lamp": {"power": False}}),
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
    # entertainment & learning
    (["mở nhạc", "bật nhạc", "nghe nhạc", "phát nhạc", "nhạc thư giãn"], {"media": "music"}),
    (["nghe truyện", "đọc truyện", "kể truyện", "sách nói", "nghe sách nói"], {"media": "books"}),
    (["xem video", "mở video", "bật video", "xem phim hoạt hình"], {"media": "videos"}),
    (["học từ mới", "học tiếng anh", "học từ vựng"], {"app": "words"}),
    (["chơi trò chơi", "chơi game", "trò chơi tiếng anh"], {"app": "games"}),
    (["bài tiếp theo", "bài tiếp", "bài khác", "chuyển bài"], {"media_ctl": "next"}),
    (["tạm dừng"], {"media_ctl": "pause"}),
    (["tiếp tục", "phát tiếp", "nghe tiếp"], {"media_ctl": "resume"}),
    (["tắt nhạc", "dừng nhạc", "tắt video", "dừng video", "tắt truyện", "dừng truyện", "dừng phát"],
     {"media_ctl": "stop"}),
    (["to lên", "to hơn", "vặn to"], {"media_vol": 15}),
    (["nhỏ lại", "nhỏ hơn", "vặn nhỏ"], {"media_vol": -15}),
    (["về màn hình chính", "thoát ra"], {"app": None}),
]

POWER_VERBS = frozenset(("bật", "mở", "tắt"))
POWER_PHRASES = {
    phrase: action.get("lamp", {}).get("power", True)
    for phrases, action in COMMANDS
    if action.get("lamp", {}).keys() == {"power"} or action.get("lamp_preset") == "study"
    for phrase in phrases
}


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


def _wake_forms(wake: str) -> set[str]:
    """Vosk writes the name as syllables ("lu mi ơi"); cloud speech writes it as a word ("Lumi ơi")."""
    w = normalize(wake)
    tokens = w.split()
    forms = {w}
    if len(tokens) > 2:
        forms.add("".join(tokens[:-1]) + " " + tokens[-1])
    return forms


def strip_wake(text: str, wakes: list[str]) -> tuple[bool, str]:
    """('lu mi ơi bật đèn', ['lu mi ơi']) -> (True, 'bật đèn'); 'Lumi ơi, bật đèn' works too."""
    t = normalize(text)
    for w in sorted((f for wake in wakes for f in _wake_forms(wake)), key=len, reverse=True):
        if w and (t == w or t.startswith(w + " ")):
            return True, t[len(w):].strip()
    return False, t


def match_spoken_command(text: str) -> tuple[str, dict] | None:
    """Require the full phrase for on/off so extra or negated speech cannot toggle the light."""
    normalized = normalize(text)
    from .timetable import question_day
    day = question_day(normalized)
    if day is not None:
        return normalized, {"timetable": day}
    match = match_command(normalized)
    if match and match[0] in POWER_PHRASES and normalized not in POWER_PHRASES:
        return None
    return match
