import pytest

from lamp_ai import phrases
from lamp_ai.pomodoro import Pomodoro


def test_progress_counts_only_focus_time():
    p = Pomodoro({"preset": "standard", "rounds": 2})   # 2 x 25 min focus = 50 min planned
    p.start(0)
    assert p.progress(10 * 60) == 20                     # 10 of 50 min
    assert p.tick(25 * 60) == "rest"
    assert p.progress(27 * 60) == 50                     # rest time does not count
    assert p.tick(30 * 60) == "focus"
    assert p.progress(50 * 60) == 90
    p.stop()
    assert p.progress(60 * 60) == 0


@pytest.mark.parametrize(("percent", "key"), [
    (0, "study_end.early"), (29, "study_end.early"),
    (30, "study_end.encourage"), (59, "study_end.encourage"),
    (60, "study_end.almost"), (89, "study_end.almost"),
    (90, "study_end.praise"), (100, "study_end.praise"),
])
def test_study_end_phrase_by_percent(percent, key):
    assert phrases.study_end_key(percent) == key
    text = phrases.pick(key, "An", minutes=12, percent=percent)
    assert text and "{" not in text and "phần trăm" not in text and str(percent) not in text
