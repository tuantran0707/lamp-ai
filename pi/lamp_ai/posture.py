"""Pure posture / phone-use geometry from MoveNet keypoints (no I/O, unit-testable).

Keypoints are a list of 17 ``[x, y, score]`` with x/y normalised to the camera frame
(0..1, origin top-left). Index order is MoveNet / COCO.
"""
from __future__ import annotations

import math
from statistics import median

NOSE, LEYE, REYE, LEAR, REAR, LSH, RSH, LEL, REL, LWR, RWR = range(11)
MIN_SCORE = 0.3
POSTURE_TYPES = ("too_close", "head_down", "head_tilt", "shoulder_tilt", "chin_rest")
BASELINE_KEYS = ("eye_dist", "head_height", "head_tilt", "shoulder_tilt", "shoulder_w")


def _pt(kp, i, fw, fh):
    if not kp or i >= len(kp):
        return None
    x, y, s = kp[i]
    return (x * fw, y * fh) if s >= MIN_SCORE else None


def _dist(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _line_angle(a, b) -> float:
    """Angle of line a-b vs horizontal in degrees, folded into [-90, 90]."""
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    if ang > 90:
        ang -= 180
    elif ang < -90:
        ang += 180
    return ang


def compute_metrics(kp, fw: float, fh: float) -> dict:
    """Return posture metrics. ``present`` is False when no person is visible."""
    nose, le, re = _pt(kp, NOSE, fw, fh), _pt(kp, LEYE, fw, fh), _pt(kp, REYE, fw, fh)
    lsh, rsh = _pt(kp, LSH, fw, fh), _pt(kp, RSH, fw, fh)
    core = sum(p is not None for p in (nose, le, re, lsh, rsh))
    m: dict = {"present": core >= 3}
    if not m["present"]:
        return m
    if le and re:
        m["eye_dist"] = _dist(le, re) / fw
        m["head_tilt"] = _line_angle(le, re)
    if lsh and rsh:
        sw = _dist(lsh, rsh)
        m["shoulder_w"] = sw / fw
        m["shoulder_tilt"] = _line_angle(lsh, rsh)
        if nose and sw > 0:
            mid_y = (lsh[1] + rsh[1]) / 2
            m["head_height"] = (mid_y - nose[1]) / sw  # smaller = head lowered
    if nose:
        ref = m.get("eye_dist", 0) * fw or m.get("shoulder_w", 0) * fw * 0.3
        near = False
        if ref > 0:
            for w in (_pt(kp, LWR, fw, fh), _pt(kp, RWR, fw, fh)):
                if w and _dist(w, nose) < 2.2 * ref:
                    near = True
        m["hand_on_face"] = near
    return m


def posture_flags(m: dict, base: dict | None, cfg: dict) -> dict[str, bool]:
    """Compare metrics with the child's calibrated baseline (or loose absolute limits)."""
    flags: dict[str, bool] = {}
    if not m.get("present"):
        return flags
    if base:
        if "eye_dist" in m and base.get("eye_dist"):
            flags["too_close"] = m["eye_dist"] > base["eye_dist"] * cfg["too_close_ratio"]
        if "head_height" in m and base.get("head_height", 0) > 0:
            flags["head_down"] = m["head_height"] < base["head_height"] * cfg["head_down_ratio"]
        if "head_tilt" in m and "head_tilt" in base:
            flags["head_tilt"] = abs(m["head_tilt"] - base["head_tilt"]) > cfg["head_tilt_deg"]
        if "shoulder_tilt" in m and "shoulder_tilt" in base:
            flags["shoulder_tilt"] = abs(m["shoulder_tilt"] - base["shoulder_tilt"]) > cfg["shoulder_tilt_deg"]
    else:  # not calibrated yet: only obvious cases
        if "head_tilt" in m:
            flags["head_tilt"] = abs(m["head_tilt"]) > cfg["head_tilt_deg"] + 8
        if "shoulder_tilt" in m:
            flags["shoulder_tilt"] = abs(m["shoulder_tilt"]) > cfg["shoulder_tilt_deg"] + 5
    flags["chin_rest"] = bool(m.get("hand_on_face"))
    return flags


def make_baseline(samples: list[dict]) -> dict | None:
    out = {}
    for k in BASELINE_KEYS:
        vals = [s[k] for s in samples if k in s]
        if len(vals) >= 5:
            out[k] = round(median(vals), 4)
    if "eye_dist" not in out and "head_height" not in out:
        return None
    return out


def phone_use(phones: list[dict], kp, m: dict, fw: float, fh: float) -> bool:
    """True when a detected phone is in a hand or held up near the face."""
    if not phones or not m.get("present"):
        return False
    wrists = [p for p in (_pt(kp, LWR, fw, fh), _pt(kp, RWR, fw, fh)) if p]
    nose = _pt(kp, NOSE, fw, fh)
    eye = m.get("eye_dist", 0) * fw
    for ph in phones:
        x0, y0, x1, y1 = ph["box"]
        x0, x1, y0, y1 = x0 * fw, x1 * fw, y0 * fh, y1 * fh
        c = ((x0 + x1) / 2, (y0 + y1) / 2)
        reach = 0.6 * max(x1 - x0, y1 - y0) + 0.04 * fw
        if any(_dist(w, c) <= reach for w in wrists):
            return True
        if nose and eye > 0 and _dist(nose, c) <= 4 * eye:
            return True
    return False
