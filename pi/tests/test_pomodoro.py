from lamp_ai.pomodoro import Pomodoro
from lamp_ai.rules import RuleEngine
from test_rules import FRAME, person


def test_pomodoro_keeps_running_plan_until_next_session():
    timer = Pomodoro({"preset": "gentle", "rounds": 2})
    timer.start(100)
    assert timer.tick(999) is None
    assert timer.tick(1000) == "rest"
    timer.plan = {"preset": "deep", "rounds": 4}
    assert timer.tick(1300) == "focus"
    assert timer.round == 2 and timer.deadline == 2200
    assert timer.tick(2200) == "complete"
    timer.stop()
    timer.start(2400)
    assert timer.deadline == 4800 and timer.active_plan["rounds"] == 4


def test_study_minutes_exclude_rest():
    engine = RuleEngine({"pomodoro": True})
    engine.set_study(True)
    sample = {"frame": FRAME, "kp": person(), "luma": 100}
    engine.update(sample, 1)
    engine.update(sample, 2)
    engine.set_study_rest(True)
    assert not engine.update(sample, 3)
    assert engine.stats["study_s"] == 1
    engine.set_study_rest(False)
    engine.update(sample, 4)
    assert engine.stats["study_s"] == 2
    assert engine.stats["sessions"] == 1


import asyncio as _asyncio

import pytest as _pytest


@_pytest.mark.asyncio
async def test_screen_study_choice_becomes_plan(tmp_path):
    from test_web import Brain, make_cfg
    brain = Brain(make_cfg(tmp_path))
    brain.set_study = lambda on, announce=True: _asyncio.sleep(0)
    await brain.on_ui_message({"type": "study", "on": True, "plan": {"preset": "deep", "rounds": 2}})
    assert brain.pomodoro.plan == {"preset": "deep", "rounds": 2}
    assert brain.store.settings()["pomodoro"] == {"preset": "deep", "rounds": 2}
    toasts = []

    async def broadcast(message):
        toasts.append(message)

    brain.broadcast = broadcast
    await brain.on_ui_message({"type": "study", "on": True, "plan": {"preset": "lesson", "rounds": 9}})
    assert brain.pomodoro.plan == {"preset": "deep", "rounds": 2}
    assert toasts and toasts[0]["type"] == "toast"
