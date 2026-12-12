"""Pure posture / phone-use geometry from MoveNet keypoints (no I/O, unit-testable).

Keypoints are a list of 17 ``[x, y, score]`` with x/y normalised to the camera frame
(0..1, origin top-left). Index order is MoveNet / COCO.
"""
from __future__ import annotations

import math
from statistics import median

NOSE, LEYE, REYE, LEAR, REAR, LSH, RSH, LEL, REL, LWR, RWR = range(11)
LHIP, RHIP = 11, 12
MIN_SCORE = 0.3
HAND_MIN_SCORE = 0.15  # a hand pressed on the cheek leaves MoveNet unsure of the wrist
NOSE_COLLAPSE_RATIO = 0.25  # without ears: only a nose dropping to shoulder level counts as slouching
CALIB_MAX_SHOULDER_DEG = 10  # a calibration this crooked would make the bad posture "normal"
CALIB_MAX_HEAD_DEG = 15
PHONE_ON_FACE_SCORE = 0.25  # the camera's phone_min_score must not be above this
POSTURE_TYPES = ("too_close", "head_down", "head_tilt", "shoulder_tilt", "chin_rest")
BASELINE_KEYS = ("eye_dist", "ear_dist", "head_height", "ear_height", "head_tilt", "ear_tilt",
                 "shoulder_tilt", "shoulder_w", "torso_tilt")


def _pt(kp, i, fw, fh, min_score: float = MIN_SCORE):
    if not kp or i >= len(kp):
        return None
    x, y, s = kp[i]
    return (x * fw, y * fh) if s >= min_score else None


def _dist(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _mid(a, b):
    return (a[0] + b[0]) / 2, (a[1] + b[1]) / 2


def _angle_change(angle: float, baseline: float) -> float:
    return abs((angle - baseline + 90) % 180 - 90)


def _box_distance(point, box) -> float:
    x, y = point
    x0, y0, x1, y1 = box
    return math.hypot(max(x0 - x, x - x1, 0), max(y0 - y, y - y1, 0))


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
    lear, rear = _pt(kp, LEAR, fw, fh), _pt(kp, REAR, fw, fh)
    if lear and rear:
        m["ear_dist"] = _dist(lear, rear) / fw
        m["ear_tilt"] = _line_angle(lear, rear)
    if lsh and rsh:
        sw = _dist(lsh, rsh)
        m["shoulder_w"] = sw / fw
        m["shoulder_tilt"] = _line_angle(lsh, rsh)
        mid_y = (lsh[1] + rsh[1]) / 2
        if nose and sw > 0:
            m["head_height"] = (mid_y - nose[1]) / sw  # smaller = head lowered (also when just reading)
        ears = [p for p in (lear, rear) if p]
        if ears and sw > 0:
            # Ears sit near the neck's pivot: looking down at a book barely moves them, while a
            # slouch drops the whole head towards the shoulders (measured: reading -11 %, slouch -52 %).
            m["ear_height"] = (mid_y - sum(p[1] for p in ears) / len(ears)) / sw
        lhip, rhip = _pt(kp, LHIP, fw, fh), _pt(kp, RHIP, fw, fh)
        if sw and lhip and rhip:
            shoulder_mid, hip_mid = _mid(lsh, rsh), _mid(lhip, rhip)
            torso_height = hip_mid[1] - shoulder_mid[1]
            if torso_height > 0.35 * sw:
                m["torso_tilt"] = math.degrees(math.atan2(shoulder_mid[0] - hip_mid[0], torso_height))
    if nose:
        ref = m.get("eye_dist", 0) * fw or m.get("shoulder_w", 0) * fw * 0.3
        near = False
        if ref > 0:
            for w in (_pt(kp, LWR, fw, fh, HAND_MIN_SCORE), _pt(kp, RWR, fw, fh, HAND_MIN_SCORE)):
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
        # "head_down" means slouching / folding over the desk, not looking down at a book.
        if "ear_height" in m and base.get("ear_height", 0) > 0:
            flags["head_down"] = m["ear_height"] < base["ear_height"] * cfg["head_down_ratio"]
        elif "head_height" in m and base.get("head_height", 0) > 0:
            flags["head_down"] = m["head_height"] < base["head_height"] * NOSE_COLLAPSE_RATIO
        spans = [m[k] / base[k] for k in ("eye_dist", "ear_dist") if k in m and base.get(k, 0) > 0]
        if spans:
            # When the face turns, one span can shrink. A second cue helps if the head also drops.
            scale = max(spans) if flags.get("head_down") else median(spans)
            flags["too_close"] = scale > cfg["too_close_ratio"]
        elif flags.get("head_down") and "shoulder_w" in m and base.get("shoulder_w", 0) > 0:
            flags["too_close"] = m["shoulder_w"] > base["shoulder_w"] * cfg["too_close_ratio"]
        for tilt in ("head_tilt", "ear_tilt"):
            if tilt in m and tilt in base:
                flags["head_tilt"] = _angle_change(m[tilt], base[tilt]) > cfg["head_tilt_deg"]
                break
        if "shoulder_tilt" in m and "shoulder_tilt" in base:
            flags["shoulder_tilt"] = _angle_change(m["shoulder_tilt"], base["shoulder_tilt"]) > cfg["shoulder_tilt_deg"]
        if "torso_tilt" in m and "torso_tilt" in base:
            leaning = _angle_change(m["torso_tilt"], base["torso_tilt"]) > cfg["shoulder_tilt_deg"] + 4
            flags["shoulder_tilt"] = flags.get("shoulder_tilt", False) or leaning
    else:  # not calibrated yet: only obvious cases
        if "head_tilt" in m:
            flags["head_tilt"] = abs(m["head_tilt"]) > cfg["head_tilt_deg"] + 8
        if "shoulder_tilt" in m:
            flags["shoulder_tilt"] = abs(m["shoulder_tilt"]) > cfg["shoulder_tilt_deg"] + 5
    flags["chin_rest"] = bool(m.get("hand_on_face"))
    return flags


def shoulder_side(m: dict, base: dict | None) -> str | None:
    """Which shoulder (the child's own left/right) is lower than at calibration.

    MoveNet labels the child's anatomical sides; a positive change of the shoulder line means
    the left shoulder dropped (verified on a webcam: lean left +17 deg, lean right -15 deg)."""
    if "shoulder_tilt" not in m:
        return None
    change = m["shoulder_tilt"] - (base or {}).get("shoulder_tilt", 0.0)
    change = (change + 90) % 180 - 90
    return "left" if change > 0 else "right"


def baseline_problem(base: dict) -> str | None:
    """A calibration taken while sitting crooked would hide that posture for the whole session."""
    if abs(base.get("shoulder_tilt", 0)) > CALIB_MAX_SHOULDER_DEG:
        return "shoulder_tilt"
    head = base.get("head_tilt", base.get("ear_tilt", 0))
    if abs(head) > CALIB_MAX_HEAD_DEG:
        return "head_tilt"
    return None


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
    face = [p for i in (NOSE, LEYE, REYE, LEAR, REAR) if (p := _pt(kp, i, fw, fh))]
    face_reach = fw * min(0.12, max(0.023, 1.25 * m.get("eye_dist", 0),
                                   0.60 * m.get("ear_dist", 0), 0.32 * m.get("shoulder_w", 0)))
    # A hand is roughly half a shoulder width long, so a phone held in the fingers can sit that far
    # from the wrist keypoint. Scale with the body so a child sitting close to the lamp still counts.
    hand = fw * min(0.25, max(0.45 * m.get("shoulder_w", 0), 2.2 * m.get("eye_dist", 0)))
    for ph in phones:
        x0, y0, x1, y1 = ph["box"]
        box = (x0 * fw, y0 * fh, x1 * fw, y1 * fh)
        score = ph.get("score", 0.0)
        reach = max((0.035 if score >= 0.4 else 0.012) * fw, hand if score >= 0.4 else 0.6 * hand)
        if score >= 0.28 and any(_box_distance(wrist, box) <= reach for wrist in wrists):
            return True
        # A phone held up in front of the face covers facial landmarks. Fingers and the close
        # range keep detector scores low, so a box over the face counts even when weak.
        if len(face) >= 2:
            gaps = [_box_distance(point, box) for point in face]
            if score >= PHONE_ON_FACE_SCORE and min(gaps) == 0:
                return True
            if score >= 0.42 and min(gaps) <= face_reach:
                return True
    return False
