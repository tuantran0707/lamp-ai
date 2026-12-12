"""Study-session rule engine: turns vision samples into debounced, rate-limited events.

All timing logic lives here (pure Python, unit-testable). The brain feeds samples from
the camera service and reacts to the returned events (speech, lamp, logs).
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, field

from .posture import (POSTURE_TYPES, baseline_problem, compute_metrics, make_baseline, phone_use,
                      posture_flags, shoulder_side)

PHONE_GRACE_S = 4.5  # tolerate one missed detection (detector runs every ~2 s)
FLAG_HOLD_S = 3.0    # keypoints hidden this long (hand, turned head) keep a posture flag as it was
CALIB_RETRIES = 2
# When several bad postures overlap, name the root cause: leaning tilts the head too, and a
# slouch also brings the face closer.
ALERT_PRIORITY = ("head_down", "shoulder_tilt", "too_close", "chin_rest", "head_tilt")

DEFAULT_RULES = {
    "calibrate_seconds": 5,
    "calibrate_on_study_start": True,
    "posture_bad_seconds": 20,
    "posture_cooldown_s": 300,
    "alert_gap_s": 60,
    "too_close_ratio": 1.25,
    "head_down_ratio": 0.70,
    "head_tilt_deg": 12,
    "shoulder_tilt_deg": 9,
    "phone_seconds": 10,
    "phone_cooldown_s": 180,
    "absent_seconds": 60,
    "break_after_min": 45,
    "break_repeat_min": 10,
    "praise_after_min": 15,
    "praise_cooldown_min": 20,
    "dark_luma": 50,
    "dark_seconds": 20,
    "dark_cooldown_min": 10,
    "greet_after_absent_min": 10,
}


@dataclass
class Event:
    kind: str
    data: dict = field(default_factory=dict)


class Smoother:
    """Exponential smoothing of a boolean with hysteresis; remembers when it turned on."""

    def __init__(self, tau: float):
        self.tau = tau
        self.v = 0.0
        self.on = False
        self.since: float | None = None
        self.t: float | None = None

    def update(self, x: bool, t: float) -> bool:
        target = 1.0 if x else 0.0
        if self.t is None:
            self.v = target
        else:
            dt = max(0.0, t - self.t)
            a = 1.0 - math.exp(-dt / self.tau) if dt > 0 else 0.0
            self.v += a * (target - self.v)
        self.t = t
        if not self.on and self.v >= 0.6:
            self.on, self.since = True, t
        elif self.on and self.v <= 0.4:
            self.on, self.since = False, None
        return self.on

    def duration(self, t: float) -> float:
        return t - self.since if self.on and self.since is not None else 0.0

    def reset(self) -> None:
        self.v, self.on, self.since = 0.0, False, None


def new_stats() -> dict:
    return {
        "study_s": 0.0,
        "posture_observed_s": 0.0,
        "posture_good_s": 0.0,
        "phone_s": 0.0,
        "bad_s": {k: 0.0 for k in POSTURE_TYPES},
        "alerts": {k: 0 for k in (*POSTURE_TYPES, "phone", "break")},
        "praise": 0,
        "sessions": 0,
        "chat_turns": 0,
    }


def merge_stats(saved: dict | None) -> dict:
    st = new_stats()
    for k, v in (saved or {}).items():
        if isinstance(v, dict) and isinstance(st.get(k), dict):
            st[k].update(v)
        else:
            st[k] = v
    return st


class RuleEngine:
    def __init__(self, cfg: dict | None = None, baseline: dict | None = None):
        self.c = {**DEFAULT_RULES, **(cfg or {})}
        self.baseline = baseline
        self.study = False
        self.study_rest = False
        self.calib: dict | None = None
        self.flags = {k: Smoother(1.5) for k in POSTURE_TYPES}
        self.flag_seen: dict[str, float] = {}
        self.side: str | None = None
        self.phone = Smoother(1.0)
        self.phone_sample: float | None = None
        self.phone_hits = 0
        self.phone_hit_t: float | None = None
        self.present = Smoother(1.5)
        self.dark = Smoother(4.0)
        self.last_alert: dict[str, float] = {}
        self.last_any_alert = -1e9
        self.good_since: float | None = None
        self.absent_since: float | None = 0.0  # "long ago" -> greet on first sight
        self.left_announced = False
        self.active_study_s = 0.0
        self.stats = new_stats()
        self.last_t: float | None = None
        self.snapshot: dict = {"present": False, "flags": [], "phone": False, "luma": None,
                               "calibrating": False, "metrics": {}, "has_baseline": baseline is not None}

    # ---- control -------------------------------------------------------
    def update_config(self, cfg: dict) -> None:
        self.c.update(cfg)

    def set_study(self, on: bool, t: float | None = None) -> None:
        self.study = on
        self.set_study_rest(False)
        self.calib = None
        self.last_alert = {k: v for k, v in self.last_alert.items() if k == "dark"}
        self.last_any_alert = -1e9
        if on:
            self.stats["sessions"] += 1

    def set_study_rest(self, resting: bool) -> None:
        self.study_rest = resting
        self.calib = None
        for sm in self.flags.values():
            sm.reset()
        self.flag_seen.clear()
        self.phone.reset()
        self.phone_hits = 0
        self.phone_hit_t = None
        self.good_since = None
        self.active_study_s = 0.0
        self.left_announced = False

    def start_calibration(self, t: float | None = None) -> None:
        t = time.time() if t is None else t
        self.phone.reset()
        self.phone_hits = 0
        self.phone_hit_t = None
        self.calib = {"until": t + self.c["calibrate_seconds"], "samples": [], "retries": 0}

    # ---- main update ---------------------------------------------------
    def update(self, sample: dict, t: float | None = None) -> list[Event]:
        t = time.time() if t is None else t
        dt = 0.0 if self.last_t is None else max(0.0, min(t - self.last_t, 2.0))
        self.last_t = t
        c = self.c
        ev: list[Event] = []
        fw, fh = sample.get("frame") or (1, 1)
        kp = sample.get("kp")
        m = compute_metrics(kp, fw, fh) if kp else {"present": False}
        present = self.present.update(m["present"], t)

        # presence: greet / left / returned
        if present:
            if self.absent_since is not None:
                away = t - self.absent_since
                if self.study and not self.study_rest and self.left_announced:
                    ev.append(Event("returned", {"away_s": round(away)}))
                elif not self.study and away >= c["greet_after_absent_min"] * 60:
                    ev.append(Event("greet"))
                if away >= 180:
                    self.active_study_s = 0.0  # a real break was taken
                self.absent_since, self.left_announced = None, False
        else:
            if self.absent_since is None:
                self.absent_since = t
            elif self.study and not self.study_rest and not self.left_announced and t - self.absent_since >= c["absent_seconds"]:
                self.left_announced = True
                ev.append(Event("left"))

        # calibration window: collect metrics, no alerts
        if self.calib is not None:
            if m["present"]:
                self.calib["samples"].append(m)
            if t >= self.calib["until"]:
                base = make_baseline(self.calib["samples"])
                problem = baseline_problem(base) if base else None
                retries = self.calib.get("retries", 0)
                self.calib = None
                if base and problem and retries < CALIB_RETRIES:
                    self.calib = {"until": t + c["calibrate_seconds"], "samples": [], "retries": retries + 1}
                    ev.append(Event("calibration_retry", {"problem": problem}))
                elif base and not problem:
                    self.baseline = base
                    ev.append(Event("calibrated", {"baseline": base}))
                else:  # keep the previous baseline rather than learning a crooked one
                    ev.append(Event("calibration_failed", {"problem": problem} if problem else {}))
            self._snap(m, [], False, sample)
            return ev

        flags = posture_flags(m, self.baseline, c) if present else {}
        active = []
        for k, sm in self.flags.items():
            if k in flags:
                self.flag_seen[k] = t
                on = sm.update(bool(flags[k]), t)
            elif t - self.flag_seen.get(k, -1e9) <= FLAG_HOLD_S:
                on = sm.on  # the keypoints behind this flag are hidden for a moment: keep its timer
            else:
                sm.reset()
                on = False
            if on:
                active.append(k)
        side = shoulder_side(m, self.baseline) if present else None
        if side:
            self.side = side
        phones = sample.get("phones") or []
        age = sample.get("phones_age")
        fresh = age is not None and 0 <= age <= 3.0
        associated = fresh and present and phone_use(phones, kp, m, fw, fh)
        if fresh:
            detection = sample.get("phones_at", t)
            if detection != self.phone_sample:
                self.phone_sample = detection
                if associated:
                    self.phone_hits = min(2, self.phone_hits + 1)
                    self.phone_hit_t = t
        # The detector runs every ~2 s and often misses one frame while a phone is in use.
        # Keep the phone "on" through a single miss instead of restarting the timer.
        recent = self.phone_hit_t is not None and t - self.phone_hit_t <= PHONE_GRACE_S
        if not recent:
            self.phone_hits = 0
        phone_on = self.phone.update(present and recent and self.phone_hits >= 2, t)

        if self.study and not self.study_rest and present:
            st = self.stats
            st["study_s"] += dt
            if self.baseline is not None and ("too_close" in flags or "head_down" in flags):
                st["posture_observed_s"] += dt
                if not active:
                    st["posture_good_s"] += dt
            self.active_study_s += dt
            for k in active:
                st["bad_s"][k] += dt
            if phone_on:
                st["phone_s"] += dt
            can_alert = t - self.last_any_alert >= c["alert_gap_s"]
            if (phone_on and can_alert and self.phone.duration(t) >= c["phone_seconds"]
                    and self._cooled("phone", t, c["phone_cooldown_s"])):
                ev.append(self._alert("phone", t))
                can_alert = False
            if can_alert:
                for k in sorted(active, key=ALERT_PRIORITY.index):
                    if (self.flags[k].duration(t) >= c["posture_bad_seconds"]
                            and self._cooled(k, t, c["posture_cooldown_s"])):
                        data = {"type": k, "side": self.side} if k == "shoulder_tilt" and self.side else {"type": k}
                        ev.append(self._alert(k, t, kind="posture", data=data))
                        can_alert = False
                        break
            if active or phone_on:
                self.good_since = None
            elif self.good_since is None:
                self.good_since = t
            elif (can_alert and t - self.good_since >= c["praise_after_min"] * 60
                  and self._cooled("praise", t, c["praise_cooldown_min"] * 60)):
                ev.append(self._alert("praise", t, data={"minutes": int((t - self.good_since) // 60)}))
                st["praise"] += 1
                self.good_since = t
                can_alert = False
            if (not c.get("pomodoro") and can_alert and self.active_study_s >= c["break_after_min"] * 60
                    and self._cooled("break", t, c["break_repeat_min"] * 60)):
                ev.append(self._alert("break", t, data={"minutes": int(self.active_study_s // 60)}))
        else:
            self.good_since = None

        luma = sample.get("luma")
        if luma is not None:
            dark_on = self.dark.update(present and luma < c["dark_luma"], t)
            if (dark_on and self.dark.duration(t) >= c["dark_seconds"]
                    and self._cooled("dark", t, c["dark_cooldown_min"] * 60)):
                self.last_alert["dark"] = t
                ev.append(Event("dark", {"luma": round(luma, 1)}))

        self._snap(m, active, phone_on, sample)
        return ev

    # ---- helpers -------------------------------------------------------
    def _cooled(self, key: str, t: float, cooldown: float) -> bool:
        return t - self.last_alert.get(key, -1e9) >= cooldown

    def _alert(self, key: str, t: float, kind: str | None = None, data: dict | None = None) -> Event:
        self.last_alert[key] = t
        self.last_any_alert = t
        if key in self.stats["alerts"]:
            self.stats["alerts"][key] += 1
        return Event(kind or key, data or {})

    def _snap(self, m: dict, active: list, phone_on: bool, sample: dict) -> None:
        self.snapshot = {
            "present": bool(m.get("present")),
            "flags": active,
            "phone": phone_on,
            "luma": sample.get("luma"),
            "calibrating": self.calib is not None,
            "metrics": {k: round(v, 3) for k, v in m.items()
                        if isinstance(v, (int, float)) and not isinstance(v, bool)},
            "has_baseline": self.baseline is not None,
        }
