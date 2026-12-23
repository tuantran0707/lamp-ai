"""Rule engine tests with synthetic MoveNet keypoints (no camera needed)."""
from lamp_ai.posture import compute_metrics, phone_use, posture_flags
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


def test_lowered_head_with_occluded_eye_and_tilted_torso():
    upright = person()
    upright[11:13] = [[0.62, 0.91, 0.9], [0.38, 0.91, 0.9]]
    base = compute_metrics(upright, *FRAME)
    bent = person(nose_y=0.46)
    bent[2][2] = 0.1
    bent[3:5] = [[0.58, 0.39, 0.9], [0.42, 0.46, 0.9]]
    bent[11:13] = [[0.55, 0.91, 0.9], [0.31, 0.91, 0.9]]
    flags = posture_flags(compute_metrics(bent, *FRAME), base, DEFAULT_RULES)
    assert all(flags[key] for key in ("head_down", "too_close", "head_tilt", "shoulder_tilt"))


def test_too_close_alert_after_delay_and_cooldown():
    eng, t = calibrated_engine()
    ev, t1 = feed(eng, 15, t, kp=person(eye_half=0.045))
    assert "posture" not in kinds(ev)                # not yet: needs 20 s
    ev, t2 = feed(eng, 10, t1, kp=person(eye_half=0.045))
    assert [e.data["type"] for e in ev if e.kind == "posture"] == ["too_close"]
    ev, _ = feed(eng, 120, t2, kp=person(eye_half=0.045))
    assert kinds(ev).count("posture") == 2           # default shared gap is 60 s
    assert eng.stats["alerts"]["too_close"] == 3
    assert eng.stats["bad_s"]["too_close"] > 100


def test_chin_rest():
    eng, t = calibrated_engine()
    ev, _ = feed(eng, 30, t, kp=person(wrist=[0.52, 0.38, 0.9]))
    assert [e.data["type"] for e in ev if e.kind == "posture"] == ["chin_rest"]


def test_shared_gap_for_repeated_and_switched_alerts():
    eng, t = calibrated_engine()
    eng.update_config({"phone_seconds": 5, "posture_bad_seconds": 5, "alert_gap_s": 10,
                       "phone_cooldown_s": 180, "posture_cooldown_s": 300})  # old saved settings
    phone = [{"box": [0.55, 0.85, 0.7, 1.0], "score": 0.7}]
    alerts = []
    for i in range(48 * 4):
        s = i / 4
        if s == 30:
            eng.update_config({"alert_gap_s": 15})
        sample = {"frame": FRAME, "kp": person(eye_half=0.045),
                  "phones": phone if s < 18 else [], "phones_age": 0.5}
        alerts.extend((s, e.kind) for e in eng.update(sample, t + s) if e.kind in ("phone", "posture"))
    assert [kind for _, kind in alerts] == ["phone", "phone", "posture", "posture"]
    times = [s for s, _ in alerts]
    assert times[0] >= 5
    assert [b - a for a, b in zip(times, times[1:])] == [10, 10, 15]


def test_phone_in_hand():
    eng, t = calibrated_engine()
    phone = [{"box": [0.55, 0.85, 0.7, 1.0], "score": 0.7}]
    ev, _ = feed(eng, 15, t, kp=person(), phones=phone, phones_age=0.5)
    assert "phone" in kinds(ev)
    # stale detections are ignored
    eng2, t = calibrated_engine()
    ev, _ = feed(eng2, 15, t, kp=person(), phones=phone, phones_age=10)
    assert "phone" not in kinds(ev)


def test_phone_requires_distinct_detections_and_hand_for_low_score():
    eng, t = calibrated_engine()
    box = [{"box": [0.60, 0.91, 0.67, 0.99], "score": 0.35}]
    _, t = feed(eng, 3, t, kp=person(), phones=box, phones_age=0.5, phones_at=1)
    assert not eng.snapshot["phone"]  # A cached box does not count as a new inference.
    _, t = feed(eng, 2, t, kp=person(), phones=box, phones_age=0.5, phones_at=2)
    assert eng.snapshot["phone"]
    unrelated = [{"box": [0.46, 0.42, 0.54, 0.52], "score": 0.35}]
    _, _ = feed(eng, 4, t, kp=person(), phones=unrelated, phones_age=0.5, phones_at=3)
    assert not eng.snapshot["phone"]


def test_phone_near_face_with_occluded_nose_and_wrists():
    kp = person()
    for index in (0, 9, 10):
        kp[index][2] = 0.1
    metrics = compute_metrics(kp, *FRAME)
    near = [{"box": [0.46, 0.40, 0.56, 0.64], "score": 0.44}]
    desk = [{"box": [0.46, 0.75, 0.56, 0.95], "score": 0.90}]
    assert phone_use(near, kp, metrics, *FRAME)
    assert not phone_use(desk, kp, metrics, *FRAME)


# Keypoints measured on the lamp camera (640x360) while a teen held a phone up in front of the face.
REAL_CLOSE_PHONE = [
    ([[0.34, 0.4633, 0.4998], [0.3564, 0.405, 0.4302], [0.3032, 0.4268, 0.635], [0.4629, 0.3759, 0.4998],
      [0.3114, 0.3977, 0.4302], [0.6391, 0.5361, 0.2991], [0.3073, 0.7036, 0.4998], [0.7661, 0.9877, 0.1557],
      [0.4015, 0.8711, 0.1966], [0.6104, 0.7255, 0.1557], [0.5613, 0.6599, 0.1966]],
     {"box": [0.397, 0.026, 0.635, 0.553], "score": 0.262}),
    ([[0.4343, 0.3103, 0.3646], [0.4466, 0.2156, 0.635], [0.4056, 0.2593, 0.4302], [0.5572, 0.2302, 0.4302],
      [0.34, 0.3176, 0.3646], [0.6842, 0.5215, 0.3646], [0.2909, 0.5579, 0.3646], [0, 0, 0], [0, 0, 0],
      [0.676, 0.6672, 0.1966], [0.3155, 0.7327, 0.1557]],
     {"box": [0.371, 0.018, 0.597, 0.516], "score": 0.371}),
    ([[0.5121, 0.2812, 0.2458], [0.5408, 0.1501, 0.3646], [0.4629, 0.0918, 0.5695], [0.5981, 0.2302, 0.4998],
      [0.4179, 0.2593, 0.4302], [0.7661, 0.3977, 0.4302], [0.3277, 0.3977, 0.3646], [0, 0, 0],
      [0.3277, 0.9877, 0.2458], [0.7292, 0.74, 0.7538], [0.3441, 0.7692, 0.5695]],
     {"box": [0.396, 0.19, 0.577, 0.418], "score": 0.277}),
]


def test_real_phone_held_over_face_counts_despite_weak_scores():
    for kp11, phone in REAL_CLOSE_PHONE:
        kp = kp11 + [[0, 0, 0]] * 6
        metrics = compute_metrics(kp, 640, 360)
        assert phone_use([phone], kp, metrics, 640, 360)
        beside = {"box": [0.80, 0.05, 0.95, 0.30], "score": phone["score"]}  # weak box away from face and hands
        assert not phone_use([beside], kp, metrics, 640, 360)


def test_phone_alert_survives_a_missed_detection():
    eng, t = calibrated_engine()
    phone = [{"box": [0.55, 0.85, 0.7, 1.0], "score": 0.7}]
    events = []
    for n in range(10):  # detector every 2 s; every third run misses the phone
        seen = n % 3 != 2
        ev, t = feed(eng, 2, t, kp=person(), phones=phone if seen else [], phones_age=0.5, phones_at=n + 1)
        events += ev
    assert "phone" in kinds(events)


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


def test_reading_is_not_slouching_but_a_slouch_is():
    base = make_baseline_from(person())
    reading = person()
    for i in (0, 1, 2):          # eyes and nose drop to look at the book; ears stay near the neck pivot
        reading[i][1] += 0.08
    assert not posture_flags(compute_metrics(reading, *FRAME), base, DEFAULT_RULES)["head_down"]
    slouch = person()
    for i in range(5):           # the whole head sinks towards the shoulders
        slouch[i][1] += 0.12
    assert posture_flags(compute_metrics(slouch, *FRAME), base, DEFAULT_RULES)["head_down"]


def make_baseline_from(kp):
    from lamp_ai.posture import make_baseline
    return make_baseline([compute_metrics(kp, *FRAME)] * 5)


def tilted(left_lower: bool):
    kp = person()
    kp[5 if left_lower else 6][1] += 0.08   # 5 = the child's left shoulder (image right)
    return kp


def test_shoulder_alert_names_the_lower_side_and_beats_head_tilt():
    for left, side in ((True, "left"), (False, "right")):
        eng, t = calibrated_engine()
        kp = tilted(left)
        kp[1][1] -= 0.03                     # the head tilts along with the body
        ev, _ = feed(eng, 25, t, kp=kp)
        posture = [e.data for e in ev if e.kind == "posture"]
        assert posture[0] == {"type": "shoulder_tilt", "side": side}


def test_hidden_keypoints_do_not_restart_the_posture_timer():
    eng, t = calibrated_engine()
    events = []
    for _ in range(12):                      # 1.5 s of every 3.5 s the shoulders are hidden (arm, turn)
        ev, t = feed(eng, 2, t, kp=tilted(True))
        events += ev
        hidden = tilted(True)
        hidden[5][2] = hidden[6][2] = 0.1
        ev, t = feed(eng, 1.5, t, kp=hidden)
        events += ev
    assert "posture" in kinds(events)


def test_crooked_calibration_is_retried_then_rejected():
    eng = RuleEngine()
    eng.set_study(True, 0)
    eng.start_calibration(0)
    events, t = feed(eng, 6, 0, kp=tilted(True))
    assert [e.kind for e in events] == ["calibration_retry"]
    events, t = feed(eng, 12, t, kp=tilted(True))
    assert kinds(events) == ["calibration_retry", "calibration_failed"]
    assert eng.baseline is None              # a crooked posture never becomes "normal"
    eng.start_calibration(t)
    events, _ = feed(eng, 6, t, kp=person())
    assert "calibrated" in kinds(events)
