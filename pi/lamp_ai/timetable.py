"""Read the recurring weekly timetable locally."""
import datetime as dt
import re

from .commands import normalize

DAYS = ("thứ hai", "thứ ba", "thứ tư", "thứ năm", "thứ sáu", "thứ bảy", "chủ nhật")
QUESTIONS = [
    (["hôm nay học gì", "hôm nay học môn gì", "lịch học hôm nay", "thời khóa biểu"], "today"),
    (["ngày mai học gì", "mai học môn gì", "lịch học ngày mai"], "tomorrow"),
    *(([f"{day} học gì", f"lịch học {day}"], i) for i, day in enumerate(DAYS)),
]


def validate_timetable(entries):
    if not isinstance(entries, list) or len(entries) > 32:
        raise ValueError("invalid timetable")
    cleaned = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("invalid timetable entry")
        day, time, subject = (entry.get(key) for key in ("day", "time", "subject"))
        if (type(day) is not int or not 0 <= day <= 6
                or not isinstance(time, str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", time)
                or not isinstance(subject, str) or not 1 <= len(subject.strip()) <= 70):
            raise ValueError("invalid timetable entry")
        cleaned.append({"day": day, "time": time, "subject": subject.strip()})
    return sorted(cleaned, key=lambda entry: (entry["day"], entry["time"]))


def question_day(text):
    words = f" {normalize(text)} "
    matches = [(len(phrase), selector) for phrases, selector in QUESTIONS for phrase in phrases
               if f" {phrase} " in words]
    return max(matches, key=lambda match: match[0])[1] if matches else None


def timetable_reply(entries, selector, today=None):
    weekday = (today or dt.date.today()).weekday()
    day = weekday if selector == "today" else (weekday + 1) % 7 if selector == "tomorrow" else selector
    label = "Hôm nay" if selector == "today" else "Ngày mai" if selector == "tomorrow" else DAYS[day].capitalize()
    lessons = [entry for entry in entries if entry["day"] == day]
    if not lessons:
        return f"{label}, thời khóa biểu chưa có môn nào được lưu."
    spoken = []
    for period, entry in enumerate(sorted(lessons, key=lambda e: e["time"]), 1):
        hour, minute = map(int, entry["time"].split(":"))
        when = f"{hour} giờ" + (f" {minute} phút" if minute else "")
        spoken.append(f"tiết {period} lúc {when} học {entry['subject']}")
    return f"{label}, bạn có lịch: {', '.join(spoken)}."
