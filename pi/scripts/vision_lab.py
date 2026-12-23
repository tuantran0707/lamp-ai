"""Guided posture / phone test on a laptop webcam with the lamp's own models and rules.

The webcam image is cropped to 16:9 and scaled to the Pi's 384x216 AI stream, then run through
the same code as the lamp (lamp_ai.vision models, lamp_ai.posture metrics, lamp_ai.rules
thresholds). A window walks through poses; each pose is recorded and summarised in report.json,
with one snapshot per pose, so thresholds can be tuned from real numbers.

    python scripts/vision_lab.py --models <dir with MoveNet and YOLO11n> --out <output dir>

Needs: ai-edge-litert, onnxruntime, numpy, opencv-python, pillow. Keys: Space = skip pose, Q/Esc = quit.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lamp_ai.posture import compute_metrics, make_baseline, phone_use, posture_flags  # noqa: E402
from lamp_ai.rules import DEFAULT_RULES  # noqa: E402
from lamp_ai.vision import Letterbox, PoseModel, load_phone_detector, phone_window  # noqa: E402

AI_W, AI_H = 384, 216
DETECT_EVERY_S = 0.5  # the lamp runs the detector every 2 s; faster here to collect more samples
PREP_S = 4

# (key, instruction, seconds). The first pose is the calibration, like "Bắt đầu học" on the lamp.
POSES = [
    ("calibrate", "Ngồi thẳng tự nhiên, nhìn vào màn hình (đang hiệu chỉnh)", 6),
    ("upright", "Tiếp tục ngồi thẳng tự nhiên", 8),
    ("reading", "Cúi mắt nhìn xuống bàn như đang đọc sách / viết bài (lưng vẫn thẳng)", 10),
    ("slouch", "Gù lưng thật rõ: cong lưng, vai đổ về trước, đầu chúi ra trước", 10),
    ("too_close", "Cúi sát mặt lại gần camera", 8),
    ("lean_left", "Nghiêng người, hạ thấp vai TRÁI của bạn", 8),
    ("lean_right", "Nghiêng người, hạ thấp vai PHẢI của bạn", 8),
    ("head_tilt", "Nghiêng đầu sang một bên (tai gần vai)", 8),
    ("chin_rest", "Chống cằm bằng một tay", 8),
    ("phone_low", "Cầm điện thoại thấp trước ngực, cúi nhìn vào nó", 10),
    ("phone_face", "Giơ điện thoại lên trước mặt như đang xem", 8),
    ("upright_end", "Ngồi thẳng lại tự nhiên", 6),
]
EDGES = [(0, 1), (0, 2), (1, 3), (2, 4), (5, 6), (5, 7), (7, 9), (6, 8), (8, 10), (5, 11), (6, 12)]


def load_font(size: int):
    for name in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf",
                 "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def to_ai_frame(frame: np.ndarray) -> np.ndarray:
    """Centre-crop to 16:9 and scale to the lamp's AI stream size (RGB)."""
    h, w = frame.shape[:2]
    ch = min(h, round(w * 9 / 16))
    cw = round(ch * 16 / 9)
    y0, x0 = (h - ch) // 2, (w - cw) // 2
    crop = frame[y0:y0 + ch, x0:x0 + cw]
    return cv2.cvtColor(cv2.resize(crop, (AI_W, AI_H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)


def run_models(rgb, pose, det, lb_pose, lb_det, detect: bool):
    kp = []
    for y, x, s in pose.run(lb_pose.apply(rgb)):
        fx, fy = lb_pose.to_frame(float(y), float(x))
        kp.append([fx, fy, float(s)] if 0 <= fx <= 1 and 0 <= fy <= 1 and 0 <= s <= 1 else [0, 0, 0])
    phones = None
    if detect:
        phones = []
        left, width = phone_window(kp, AI_W, AI_H)
        lb = lb_det if width == AI_W else Letterbox(width, AI_H, det.size)
        for (y0, x0, y1, x1), sc in det.run(lb.apply(rgb[:, left:left + width])):
            fx0, fy0 = lb.to_frame(y0, x0)
            fx1, fy1 = lb.to_frame(y1, x1)
            fx0, fx1 = (left + fx0 * width) / AI_W, (left + fx1 * width) / AI_W
            fx0, fy0, fx1, fy1 = (max(0.0, min(1.0, c)) for c in (fx0, fy0, fx1, fy1))
            if fx1 > fx0 and fy1 > fy0:
                phones.append({"box": [round(v, 4) for v in (fx0, fy0, fx1, fy1)], "score": round(sc, 3)})
    return kp, phones


def draw(view: np.ndarray, kp, phones, header: str, sub: str, lines: list[str], font_big, font) -> np.ndarray:
    """Mirror the preview (natural for the user) and draw keypoints, boxes and text."""
    h, w = view.shape[:2]
    view = cv2.flip(view, 1)
    for a, b in EDGES:
        if kp[a][2] >= 0.3 and kp[b][2] >= 0.3:
            pa = (int((1 - kp[a][0]) * w), int(kp[a][1] * h))
            pb = (int((1 - kp[b][0]) * w), int(kp[b][1] * h))
            cv2.line(view, pa, pb, (255, 220, 90), 2)
    for x, y, s in kp[:13]:
        if s >= 0.3:
            cv2.circle(view, (int((1 - x) * w), int(y * h)), 4, (90, 255, 160), -1)
    for ph in phones or []:
        x0, y0, x1, y1 = ph["box"]
        cv2.rectangle(view, (int((1 - x1) * w), int(y0 * h)), (int((1 - x0) * w), int(y1 * h)), (60, 60, 255), 2)
    img = Image.fromarray(cv2.cvtColor(view, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([0, 0, w, 92], fill=(10, 16, 36, 210))
    d.text((14, 8), header, font=font_big, fill=(255, 236, 160))
    d.text((14, 54), sub, font=font, fill=(200, 230, 255))
    d.rectangle([0, h - 26 * len(lines) - 12, w, h], fill=(10, 16, 36, 190))
    for i, line in enumerate(lines):
        d.text((14, h - 26 * (len(lines) - i) - 4), line, font=font, fill=(220, 255, 220))
    return cv2.cvtColor(np.asarray(img), cv2.COLOR_RGB2BGR)


def summarise(records: list[dict]) -> dict:
    out: dict = {"frames": len(records)}
    if not records:
        return out
    out["present"] = round(sum(r["m"].get("present", False) for r in records) / len(records), 2)
    keys = sorted({k for r in records for k, v in r["m"].items() if isinstance(v, float)})
    out["metrics"] = {k: round(statistics.median([r["m"][k] for r in records if k in r["m"]]), 4)
                      for k in keys}
    flag_names = sorted({k for r in records for k in r["flags"]})
    out["flags_on"] = {k: round(sum(bool(r["flags"].get(k)) for r in records) / len(records), 2)
                       for k in flag_names}
    dets = [r for r in records if r["phones"] is not None]
    if dets:
        scores = [max((p["score"] for p in r["phones"]), default=0) for r in dets]
        out["phone"] = {"detections": len(dets),
                        "detected": round(sum(s > 0 for s in scores) / len(dets), 2),
                        "best_score_median": round(statistics.median(scores), 3),
                        "phone_use": round(sum(r["phone_use"] for r in dets) / len(dets), 2)}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--camera", type=int, default=0)
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    pose = PoseModel(str(args.models / "movenet_lightning_int8.tflite"), 2)
    model = args.models / "yolo11n.onnx"
    if not model.exists():
        model = args.models / "efficientdet_lite0_int8.tflite"
    det = load_phone_detector(str(model), 2, 0.25)
    lb_pose, lb_det = Letterbox(AI_W, AI_H, pose.size), Letterbox(AI_W, AI_H, det.size)
    cap = cv2.VideoCapture(args.camera, cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    if not cap.isOpened():
        sys.exit("cannot open the webcam")
    font_big, font = load_font(30), load_font(20)
    win = "Lumi - thu nhan dien tu the"
    cv2.namedWindow(win, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(win, 1152, 648)

    # Laptop webcams return black frames for several seconds while exposure settles, and the
    # calibration must see the person: wait for a lit frame with a person before starting.
    ready_since = None
    while True:
        ok, frame = cap.read()
        if not ok:
            continue
        rgb = to_ai_frame(frame)
        kp, _ = run_models(rgb, pose, det, lb_pose, lb_det, False)
        lit = float(rgb.mean()) > 25
        seen = lit and compute_metrics(kp, AI_W, AI_H).get("present")
        ready_since = (ready_since or time.monotonic()) if seen else None
        if ready_since and time.monotonic() - ready_since > 1.5:
            break
        msg = "Đang bật camera..." if not lit else "Ngồi vào giữa khung hình, thấy rõ đầu và hai vai"
        cv2.imshow(win, draw(cv2.resize(frame, (1152, 648)), kp, None, msg, "Q: thoát", [], font_big, font))
        if (cv2.waitKey(1) & 0xFF) in (ord("q"), 27):
            sys.exit(0)

    baseline, report, quit_all = None, {}, False
    poses = list(POSES)
    index = -1
    while index + 1 < len(poses):
        index += 1
        key, text, seconds = poses[index]
        records: list[dict] = []
        start = time.monotonic()
        last_det = 0.0
        snap_saved = False
        while True:
            ok, frame = cap.read()
            if not ok:
                continue
            now = time.monotonic()
            elapsed = now - start
            recording = elapsed >= PREP_S
            if recording and elapsed - PREP_S >= seconds:
                break
            rgb = to_ai_frame(frame)
            detect = now - last_det >= DETECT_EVERY_S
            if detect:
                last_det = now
            kp, phones = run_models(rgb, pose, det, lb_pose, lb_det, detect)
            m = compute_metrics(kp, AI_W, AI_H)
            flags = posture_flags(m, baseline, DEFAULT_RULES)
            use = bool(phones) and phone_use(phones, kp, m, AI_W, AI_H)
            if recording:
                records.append({"m": m, "flags": flags, "phones": phones, "phone_use": use, "kp": kp})
                if not snap_saved and elapsed - PREP_S >= seconds / 2:
                    cv2.imwrite(str(args.out / f"{index:02d}-{key}.jpg"), cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
                    snap_saved = True
            on = [k for k, v in flags.items() if v] + (["PHONE"] if use else [])
            state = (f"GHI {seconds - (elapsed - PREP_S):.0f}s" if recording
                     else f"Chuẩn bị {PREP_S - elapsed:.0f}s")
            lines = [f"[{index + 1}/{len(POSES)}] {state}   có người: {m.get('present')}   "
                     f"cảnh báo: {', '.join(on) or '-'}",
                     "  ".join(f"{k}={m[k]:.2f}" for k in ("head_height", "eye_dist", "shoulder_tilt",
                                                            "head_tilt") if k in m)]
            view = cv2.resize(frame, (1152, 648))
            cv2.imshow(win, draw(view, kp, phones if detect else None, text,
                                 "Space: bỏ qua  ·  Q: thoát", lines, font_big, font))
            pressed = cv2.waitKey(1) & 0xFF
            if pressed in (ord("q"), 27):
                quit_all = True
                break
            if pressed == ord(" "):
                break
        if key == "calibrate":
            baseline = make_baseline([r["m"] for r in records if r["m"].get("present")])
            report["baseline"] = baseline
            if baseline is None and not quit_all:
                poses.insert(index + 1, POSES[0])  # calibration failed: do it again
        report[key] = summarise(records)
        (args.out / f"{index:02d}-{key}.json").write_text(
            json.dumps([{k: v for k, v in r.items()} for r in records], ensure_ascii=False), encoding="utf-8")
        if quit_all:
            break
    cap.release()
    cv2.destroyAllWindows()
    (args.out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
