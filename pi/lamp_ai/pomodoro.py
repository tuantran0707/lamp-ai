"""The Pi owns the timer so a session continues offline."""
import time

PRESETS = {"gentle": (15, 5), "standard": (25, 5), "deep": (40, 10)}


def study_plan(value):
    if not isinstance(value, dict) or value.get("preset") not in PRESETS:
        raise ValueError("invalid study preset")
    rounds = value.get("rounds")
    if type(rounds) is not int or not 1 <= rounds <= 4:
        raise ValueError("invalid number of rounds")
    return {"preset": value["preset"], "rounds": rounds}


class Pomodoro:
    def __init__(self, saved):
        try:
            self.plan = study_plan(saved)
        except (ValueError, TypeError):
            self.plan = {"preset": "standard", "rounds": 4}
        self.active_plan = self.plan
        self.stop()

    def start(self, now):
        self.active_plan = self.plan.copy()
        self.round = 1
        self.phase = "focus"
        self.deadline = now + self.durations[0] * 60

    @property
    def durations(self):
        return PRESETS[self.active_plan["preset"]]

    def stop(self):
        self.phase = "idle"
        self.deadline = None
        self.round = 0

    def tick(self, now):
        if self.deadline is None or now < self.deadline:
            return None
        focus, rest = self.durations
        if self.phase == "rest":
            self.round += 1
            self.phase = "focus"
            self.deadline = now + focus * 60
        elif self.round < self.active_plan["rounds"]:
            self.phase = "rest"
            self.deadline = now + rest * 60
        else:
            return "complete"
        return self.phase

    def progress(self, now):
        """Share of the planned focus time done so far, 0..100 (rest time does not count)."""
        if self.phase == "idle":
            return 0
        focus = self.durations[0] * 60
        planned = self.active_plan["rounds"] * focus
        done = (self.round - 1) * focus
        if self.phase == "rest":
            done += focus
        elif self.deadline is not None:
            done += min(focus, max(0.0, focus - (self.deadline - now)))
        return max(0, min(100, round(100 * done / planned)))

    def state(self):
        wall = time.time()
        ends = None if self.deadline is None else wall + max(0, self.deadline - time.monotonic())
        return {"plan": self.plan, "phase": self.phase, "round": self.round,
                "totalRounds": (self.plan if self.phase == "idle" else self.active_plan)["rounds"],
                "endsAt": ends, "sampledAt": wall}
