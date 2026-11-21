"""Rule engine tests with synthetic MoveNet keypoints (no camera needed)."""
from lamp_ai.posture import compute_metrics, posture_flags
from lamp_ai.rules import DEFAULT_RULES, RuleEngine

FRAME = [384, 216]


def person(eye_half=0.03, nose_y=0.35, shoulder_y=0.62, tilt=0.0, wrist=None, score=0.9):
    """Front-facing seated child. eye_half = half distance between the eyes (frame width units)."""
    kp = [[0.0, 0.0, 0.05] for _ in range(17)]
    kp[0] = [0.5, nose_y, score]                              # nose
    kp[1] = [0.5 + eye_half, nose_y - 0.03 - tilt, score]     # left eye (image right)
    kp[2] = [0.5 - eye_half, nose_y - 0.03 + tilt, score]     # right eye
    kp[3] = [0.5 + eye_half * 2, nose_y - 0.01, score]
    kp[4] = [0.5 - eye_half * 2, nose_y - 0.01, score]
    kp[5] = [0.62, shoulder_y, score]                          # left shoulder
    kp[6] = [0.38, shoulder_y, score]                          # right shoulder
    kp[9] = wrist or [0.62, 0.95, score]
    kp[10] = [0.38, 0.95, score]
    return kp


def feed(engine, seconds, t0, hz=4, **sample):
    events = []
    n = int(seconds * hz)
    for i in range(n):
        s = {"frame": FRAME, "luma": 120.0, **sample}
        events += engine.update(s, t0 + i / hz)
    return events, t0 + n / hz


def kinds(events):
    return [e.kind for e in events]


def calibrated_engine(t0=1000.0):
    eng = RuleEngine()
    eng.set_study(True, t0)
    eng.start_calibration(t0)
    ev, t = feed(eng, 6, t0, kp=person())
    assert "calibrated" in kinds(ev)
    return eng, t


def test_metrics_present_and_absent():
    m = compute_metrics(person(), *FRAME)
    assert m["present"] and abs(m["eye_dist"] - 0.06) < 1e-6
    assert abs(m["head_tilt"]) < 1
    assert not m["hand_on_face"]
    assert compute_metrics(person(score=0.1), *FRAME) == {"present": False}


def test_flags_against_baseline():
    base = {k: v for k, v in compute_metrics(person(), *FRAME).items() if k != "present"}
    close = compute_metrics(person(eye_half=0.045), *FRAME)
    assert posture_flags(close, base, DEFAULT_RULES)["too_close"]
    tilted = compute_metrics(person(tilt=0.03), *FRAME)
    assert posture_flags(tilted, base, DEFAULT_RULES)["head_tilt"]
    ok = compute_metrics(person(), *FRAME)
    assert not any(posture_flags(ok, base, DEFAULT_RULES).values())


def test_too_close_alert_after_delay_and_cooldown():
    eng, t = calibrated_engine()
    ev, t1 = feed(eng, 15, t, kp=person(eye_half=0.045))
    assert "posture" not in kinds(ev)                # not yet: needs 20 s
    ev, t2 = feed(eng, 10, t1, kp=person(eye_half=0.045))
    assert [e.data["type"] for e in ev if e.kind == "posture"] == ["too_close"]
    ev, _ = feed(eng, 120, t2, kp=person(eye_half=0.045))
    assert "posture" not in kinds(ev)                # cooldown 5 min
    assert eng.stats["alerts"]["too_close"] == 1
    assert eng.stats["bad_s"]["too_close"] > 100


def test_chin_rest():
    eng, t = calibrated_engine()
    ev, _ = feed(eng, 30, t, kp=person(wrist=[0.52, 0.38, 0.9]))
    assert [e.data["type"] for e in ev if e.kind == "posture"] == ["chin_rest"]


def test_phone_in_hand():
    eng, t = calibrated_engine()
    phone = [{"box": [0.55, 0.85, 0.7, 1.0], "score": 0.7}]
    ev, _ = feed(eng, 15, t, kp=person(), phones=phone, phones_age=0.5)
    assert "phone" in kinds(ev)
    # stale detections are ignored
    eng2, t = calibrated_engine()
    ev, _ = feed(eng2, 15, t, kp=person(), phones=phone, phones_age=10)
    assert "phone" not in kinds(ev)


def test_no_alerts_outside_study():
    eng = RuleEngine(baseline={"eye_dist": 0.06, "head_height": 1.1, "head_tilt": 0, "shoulder_tilt": 0})
    ev, _ = feed(eng, 60, 1000.0, kp=person(eye_half=0.05))
    assert "posture" not in kinds(ev)
    assert kinds(ev) == ["greet"]  # first sight


def test_left_and_returned():
    eng, t = calibrated_engine()
    ev, t1 = feed(eng, 70, t, kp=None)
    assert "left" in kinds(ev)
    ev, _ = feed(eng, 5, t1, kp=person())
    assert "returned" in kinds(ev)


def test_dark_desk():
    eng, t = calibrated_engine()
    ev, _ = feed(eng, 30, t, kp=person(), luma=20.0)
    assert "dark" in kinds(ev)


def test_break_and_praise():
    eng = RuleEngine({"break_after_min": 1, "praise_after_min": 0.5, "alert_gap_s": 5})
    eng.set_study(True, 0.0)
    ev, _ = feed(eng, 70, 0.0, kp=person(), hz=2)
    assert "praise" in kinds(ev)
    assert "break" in kinds(ev)
