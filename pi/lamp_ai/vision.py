"""Vision worker: MoveNet Lightning pose and YOLO11n or EfficientDet phone detection.

Runs inside the camera service (the only process that may open the camera) and posts compact
results to the brain on localhost. All timing / alert logic lives in the brain (rules.py).
No images leave this process.
"""
from __future__ import annotations

import json
import logging
import queue
import threading
import time
import urllib.request
import zipfile

import numpy as np

from .posture import LWR, RWR, NOSE, MIN_SCORE

log = logging.getLogger("lamp-vision")


def yuv420_to_rgb(arr: np.ndarray, w: int, h: int) -> np.ndarray:
    """Picamera2 lores YUV420 (I420, shape (h*3/2, stride)) -> RGB uint8 (h, w, 3)."""
    s = arr.shape[1]
    y = arr[:h, :w].astype(np.float32) - 16.0
    uv = arr[h:h + h // 2].reshape(-1)
    n = (h // 2) * (s // 2)
    u = uv[:n].reshape(h // 2, s // 2)[:, : w // 2].astype(np.float32) - 128.0
    v = uv[n:2 * n].reshape(h // 2, s // 2)[:, : w // 2].astype(np.float32) - 128.0
    u = u.repeat(2, 0).repeat(2, 1)[:h, :w]
    v = v.repeat(2, 0).repeat(2, 1)[:h, :w]
    r = 1.164 * y + 1.793 * v
    g = 1.164 * y - 0.213 * u - 0.533 * v
    b = 1.164 * y + 2.112 * u
    return np.clip(np.dstack((r, g, b)), 0, 255).astype(np.uint8)


class Letterbox:
    """Resize into a square model input while preserving the camera aspect ratio."""

    def __init__(self, w: int, h: int, size: int):
        scale = size / max(w, h)
        self.size, self.nw, self.nh = size, round(w * scale), round(h * scale)
        self.ox, self.oy = (size - self.nw) // 2, (size - self.nh) // 2
        self.y0, self.y1, dy = self._axis(h, self.nh)
        self.x0, self.x1, dx = self._axis(w, self.nw)
        self.dy, self.dx = dy[:, None, None], dx[None, :, None]

    @staticmethod
    def _axis(length: int, resized: int):
        coord = np.clip((np.arange(resized, dtype=np.float32) + 0.5) * (length / resized) - 0.5,
                        0, length - 1)
        lo = coord.astype(np.intp)
        return lo, np.minimum(lo + 1, length - 1), (coord - lo).astype(np.float32)

    def apply(self, rgb: np.ndarray) -> np.ndarray:
        out = np.zeros((self.size, self.size, 3), np.uint8)
        left, right = rgb[:, self.x0], rgb[:, self.x1]
        horizontal = left * (1 - self.dx) + right * self.dx
        out[self.oy:self.oy + self.nh, self.ox:self.ox + self.nw] = (
            horizontal[self.y0] * (1 - self.dy) + horizontal[self.y1] * self.dy + 0.5)
        return out

    def to_frame(self, y: float, x: float) -> tuple[float, float]:
        """Model-normalised (y, x) -> frame-normalised (x, y)."""
        return (x * self.size - self.ox) / self.nw, (y * self.size - self.oy) / self.nh


def _interpreter(path: str, threads: int):
    from ai_edge_litert.interpreter import Interpreter
    it = Interpreter(model_path=path, num_threads=threads)
    it.allocate_tensors()
    return it


def _to_input(img: np.ndarray, dtype) -> np.ndarray:
    if dtype == np.int8:
        return (img.astype(np.int16) - 128).astype(np.int8)[None]
    if dtype == np.float32:
        return img.astype(np.float32)[None]
    return img.astype(dtype)[None]


def _output_tensor(interpreter, detail: dict) -> np.ndarray:
    data = interpreter.get_tensor(detail["index"])
    scale, zero = detail.get("quantization", (0, 0))
    return (data.astype(np.float32) - zero) * scale if scale else data


class PoseModel:
    def __init__(self, path: str, threads: int):
        self.it = _interpreter(path, threads)
        self.inp = self.it.get_input_details()[0]
        self.size = int(self.inp["shape"][1])
        self.out = self.it.get_output_details()[0]

    def run(self, img: np.ndarray) -> np.ndarray:
        self.it.set_tensor(self.inp["index"], _to_input(img, self.inp["dtype"]))
        self.it.invoke()
        return _output_tensor(self.it, self.out).reshape(-1, 3)[:17]  # (17, 3): y, x, score


class PhoneDetector:
    def __init__(self, path: str, threads: int, min_score: float):
        self.it = _interpreter(path, threads)
        self.inp = self.it.get_input_details()[0]
        self.size = int(self.inp["shape"][1])
        self.outs = self.it.get_output_details()
        shapes = [tuple(output["shape"]) for output in self.outs]
        box_count = next((shape[1] for shape in shapes
                          if len(shape) == 3 and shape[0] == 1 and shape[2] == 4), 0)
        if not box_count or shapes.count((1, box_count)) != 2 or (1,) not in shapes:
            raise ValueError("phone model must output postprocessed boxes, classes, scores and detection count")
        self.min_score = min_score
        self.phone_ids = self._phone_ids(path)

    @staticmethod
    def _phone_ids(path: str) -> set[int]:
        try:  # TFLite files with metadata are also zip archives holding the label map
            with zipfile.ZipFile(path) as z:
                for name in z.namelist():
                    if name.endswith(".txt"):
                        labels = [ln.strip() for ln in z.read(name).decode().splitlines()]
                        if "cell phone" in labels:
                            return {labels.index("cell phone")}
        except Exception:
            pass
        return {76}

    def run(self, img: np.ndarray) -> list[tuple[list[float], float]]:
        self.it.set_tensor(self.inp["index"], _to_input(img, self.inp["dtype"]))
        self.it.invoke()
        arrs = [_output_tensor(self.it, o) for o in self.outs]
        boxes = next((a[0] for a in arrs if a.ndim == 3 and a.shape[-1] == 4), None)
        if boxes is None or not len(boxes):
            return []
        flat = [a[0] for a in arrs if a.shape == (1, len(boxes))]
        if len(flat) != 2:
            return []
        classes, scores = flat[0], flat[1]
        if (np.any(scores > 1) or np.any(~np.isclose(classes, np.rint(classes)))) and np.all(
                np.isclose(scores, np.rint(scores))):
            classes, scores = scores, classes
        count = next((int(a.item()) for a in arrs if a.shape == (1,) and np.isfinite(a.item())), len(boxes))
        out = []
        for box, cls, sc in zip(boxes[:max(0, count)], classes, scores):
            if (self.min_score <= sc <= 1 and np.isfinite(cls) and int(round(float(cls))) in self.phone_ids
                    and np.isfinite(box).all()):
                out.append((box.tolist(), float(sc)))  # ymin, xmin, ymax, xmax (model-normalised)
        return out


class YoloPhoneDetector:
    """Ultralytics YOLO11n COCO export, dynamic NCHW input and decoded xywh output."""

    size = 320
    phone_class = 67

    def __init__(self, path: str, threads: int, min_score: float):
        import onnxruntime as ort

        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        options.add_session_config_entry("session.intra_op.allow_spinning", "0")
        self.session = ort.InferenceSession(path, options, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name
        self.min_score = min_score
        self.run(np.zeros((self.size, self.size, 3), np.uint8))  # validate export before starting

    def run(self, img: np.ndarray) -> list[tuple[list[float], float]]:
        tensor = np.ascontiguousarray(img.transpose(2, 0, 1)[None], dtype=np.float32)
        tensor /= 255.0
        output = self.session.run(None, {self.input_name: tensor})[0]
        if output.ndim != 3 or output.shape[:2] != (1, 84):
            raise ValueError("expected YOLO11 COCO output [1, 84, anchors]")
        pred = output[0]
        scores = pred[4 + self.phone_class]
        candidates = np.flatnonzero((scores >= self.min_score) & (scores <= 1))
        # One learner. Return the strongest valid phone, not repeated anchors for the same box.
        for i in candidates[np.argsort(-scores[candidates])]:
            if np.argmax(pred[4:, i]) != self.phone_class:
                continue
            x, y, w, h = pred[:4, i] / self.size
            if w <= 0 or h <= 0 or not np.isfinite([x, y, w, h]).all():
                continue
            return [([float(y-h/2), float(x-w/2), float(y+h/2), float(x+w/2)], float(scores[i]))]
        return []


def load_phone_detector(path: str, threads: int, min_score: float):
    detector = YoloPhoneDetector if path.endswith(".onnx") else PhoneDetector
    return detector(path, threads, min_score)


def phone_window(kp, width: int, height: int) -> tuple[int, int]:
    """Fit face and hands in a full-height square, falling back to the wide view."""
    xs = [kp[i][0] * width for i in (NOSE, LWR, RWR) if kp[i][2] >= MIN_SCORE]
    if width <= height or not xs:
        return 0, width
    margin = height * 0.15
    left = max(0, int(max(xs) + margin - height))
    right = min(width - height, int(min(xs) - margin))
    if left > right:
        return 0, width
    return max(left, min(right, (width - height) // 2)), height


class Sender(threading.Thread):
    """Posts the latest result to the brain; drops stale ones instead of queueing."""

    def __init__(self, url: str):
        super().__init__(daemon=True, name="vision-sender")
        self.url = url
        self.q: queue.Queue = queue.Queue(maxsize=1)
        self._warned = 0.0

    def offer(self, payload: dict) -> None:
        try:
            self.q.get_nowait()
        except queue.Empty:
            pass
        self.q.put_nowait(payload)

    def run(self) -> None:
        while True:
            payload = self.q.get()
            req = urllib.request.Request(self.url, data=json.dumps(payload).encode(),
                                         headers={"Content-Type": "application/json"})
            try:
                urllib.request.urlopen(req, timeout=2).read()
            except Exception as e:
                if time.time() - self._warned > 60:
                    self._warned = time.time()
                    log.warning("cannot reach brain at %s (%s)", self.url, e)


class VisionWorker(threading.Thread):
    def __init__(self, picam2, cfg: dict, lores_size: tuple[int, int]):
        super().__init__(daemon=True, name="vision")
        self.picam2 = picam2
        self.c = cfg
        self.w, self.h = lores_size
        threads = int(cfg.get("threads", 2))
        self.pose = PoseModel(cfg["pose_model"], threads)
        self.lb_pose = Letterbox(self.w, self.h, self.pose.size)
        self.det = None
        try:
            score = float(cfg.get("phone_min_score", 0.25))
            try:
                self.det = load_phone_detector(cfg["detector_model"], threads, score)
            except Exception:
                if not cfg.get("detector_fallback"):
                    raise
                log.exception("primary phone detector unavailable, using fallback")
                self.det = load_phone_detector(cfg["detector_fallback"], threads, score)
            log.info("phone detector: %s", type(self.det).__name__)
            self.lb_det = Letterbox(self.w, self.h, self.det.size)
            self.lb_square = Letterbox(self.h, self.h, self.det.size)
        except Exception as e:
            log.warning("phone detector disabled: %s", e)
        self.sender = Sender(cfg.get("report_url", "http://127.0.0.1:8080/api/internal/vision"))
        self.stop_evt = threading.Event()

    def stop(self) -> None:
        self.stop_evt.set()

    def run(self) -> None:
        self.sender.start()
        period = 1.0 / float(self.c.get("pose_fps", 8))
        det_every = float(self.c.get("detector_interval_s", 1.0))
        last_det, det_t, phones = 0.0, 0.0, []
        fps, n, t_fps = 0.0, 0, time.monotonic()
        log.info("vision running: pose %dpx, detector %s", self.pose.size, "on" if self.det else "off")
        while not self.stop_evt.is_set():
            t0 = time.monotonic()
            try:
                arr = self.picam2.capture_array("lores")
            except Exception as e:
                log.warning("lores capture failed: %s", e)
                time.sleep(1)
                continue
            luma = float(arr[: self.h, : self.w].mean())
            rgb = yuv420_to_rgb(arr, self.w, self.h)
            kp = []
            for y, x, s in self.pose.run(self.lb_pose.apply(rgb)):
                fx, fy = self.lb_pose.to_frame(float(y), float(x))
                if 0 <= fx <= 1 and 0 <= fy <= 1 and 0 <= s <= 1:
                    kp.append([round(fx, 4), round(fy, 4), round(float(s), 3)])
                else:
                    kp.append([0, 0, 0])
            if self.det and t0 - last_det >= det_every:
                last_det, det_t = t0, time.time()
                phones = []
                left, width = phone_window(kp, self.w, self.h)
                lb = self.lb_det if width == self.w else self.lb_square
                for (y0, x0, y1, x1), sc in self.det.run(lb.apply(rgb[:, left:left + width])):
                    fx0, fy0 = lb.to_frame(y0, x0)
                    fx1, fy1 = lb.to_frame(y1, x1)
                    fx0, fx1 = (left + fx0 * width) / self.w, (left + fx1 * width) / self.w
                    fx0, fy0, fx1, fy1 = (max(0.0, min(1.0, c)) for c in (fx0, fy0, fx1, fy1))
                    if fx1 <= fx0 or fy1 <= fy0:
                        continue
                    phones.append({"box": [round(fx0, 4), round(fy0, 4), round(fx1, 4), round(fy1, 4)],
                                   "score": round(sc, 3)})
            n += 1
            if t0 - t_fps >= 2.0:
                fps, n, t_fps = n / (t0 - t_fps), 0, t0
            self.sender.offer({"t": time.time(), "frame": [self.w, self.h], "kp": kp, "luma": round(luma, 1),
                               "phones": phones, "phones_age": round(time.time() - det_t, 2) if det_t else None,
                               "phones_at": det_t or None,
                               "fps": round(fps, 1)})
            time.sleep(max(0.0, period - (time.monotonic() - t0)))
