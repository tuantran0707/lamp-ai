"""Lamp-AI camera service.

Owns the Pi camera (only one process may open it):
  * main stream 1280x720 -> hardware H.264 -> ffmpeg (stream copy) -> MediaMTX (RTSP)
  * lores stream 384x216 -> VisionWorker (pose + phone detection) -> brain

Run:  python -m lamp_ai.camera_service [--config /etc/lamp-ai/lamp-ai.toml]
"""
from __future__ import annotations

import argparse
import inspect
import io
import logging
import signal
import subprocess
import threading
import time
from pathlib import Path

from libcamera import Transform
from picamera2 import Picamera2
from picamera2.encoders import H264Encoder
from picamera2.outputs import FileOutput

from .config import load_config, section

log = logging.getLogger("lamp-camera")


class FfmpegRtspPipe(io.BufferedIOBase):
    """File-like sink (Picamera2 FileOutput needs BufferedIOBase) feeding ffmpeg -> RTSP.

    If ffmpeg dies (e.g. MediaMTX restarted) frames are dropped and ffmpeg is restarted at
    most every `restart_delay` s; SPS/PPS are repeated on each keyframe so it resyncs quickly.
    """

    def __init__(self, ffmpeg: str, url: str, restart_delay: float = 2.0):
        super().__init__()
        self.ffmpeg, self.url, self.restart_delay = ffmpeg, url, restart_delay
        self._proc: subprocess.Popen | None = None
        self._lock = threading.Lock()
        self._next_start = 0.0

    def _cmd(self) -> list[str]:
        return [self.ffmpeg, "-hide_banner", "-loglevel", "warning",
                "-use_wallclock_as_timestamps", "1", "-thread_queue_size", "64",
                "-f", "h264", "-i", "-", "-an", "-c:v", "copy",
                "-f", "rtsp", "-rtsp_transport", "tcp", self.url]

    def _ensure_running(self) -> bool:
        if self._proc is not None and self._proc.poll() is None:
            return True
        if self._proc is not None:
            log.warning("ffmpeg exited (code %s)", self._proc.returncode)
            self._kill()
        now = time.monotonic()
        if now < self._next_start:
            return False
        self._next_start = now + self.restart_delay
        log.info("starting ffmpeg -> %s", self.url)
        self._proc = subprocess.Popen(self._cmd(), stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, bufsize=0)
        return True

    def _kill(self) -> None:
        proc, self._proc = self._proc, None
        if proc is None:
            return
        try:
            proc.stdin.close()
        except Exception:
            pass
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except Exception:
            proc.kill()

    def writable(self) -> bool:
        return True

    def write(self, data) -> int:
        with self._lock:
            if self._ensure_running():
                try:
                    self._proc.stdin.write(data)
                except (BrokenPipeError, OSError) as exc:
                    log.warning("ffmpeg pipe broken: %s", exc)
                    self._kill()
        return len(data)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        with self._lock:
            self._kill()
        super().close()


def make_encoder(enc: dict, fps: int) -> H264Encoder:
    params = inspect.signature(H264Encoder.__init__).parameters
    kwargs = {"bitrate": int(enc.get("bitrate", 2_500_000)), "repeat": True,
              "iperiod": max(1, int(fps * float(enc.get("keyframe_interval_s", 2))))}
    if enc.get("profile") and "profile" in params:
        kwargs["profile"] = enc["profile"]
    return H264Encoder(**kwargs)


def configure_camera(picam2: Picamera2, cam: dict) -> tuple[int, tuple[int, int]]:
    fps = int(cam.get("fps", 25))
    lores = (int(cam.get("lores_width", 384)), int(cam.get("lores_height", 216)))
    kwargs = {
        "main": {"size": (int(cam.get("width", 1280)), int(cam.get("height", 720))), "format": "YUV420"},
        "lores": {"size": lores, "format": "YUV420"},
        "controls": {"FrameRate": fps},
        "transform": Transform(hflip=bool(cam.get("hflip")), vflip=bool(cam.get("vflip"))),
    }
    if cam.get("sensor_output_size"):
        kwargs["sensor"] = {"output_size": tuple(cam["sensor_output_size"])}
    try:
        config = picam2.create_video_configuration(**kwargs)
    except TypeError:
        kwargs.pop("sensor", None)
        config = picam2.create_video_configuration(**kwargs)
    picam2.configure(config)
    return fps, lores


def main() -> None:
    ap = argparse.ArgumentParser(description="Lamp-AI camera service")
    ap.add_argument("--config")
    ap.add_argument("--no-vision", action="store_true")
    ap.add_argument("-v", "--verbose", action="store_true")
    args = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.verbose else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    cfg = load_config(args.config)
    out = section(cfg, "output")

    picam2 = Picamera2()
    fps, lores = configure_camera(picam2, section(cfg, "camera"))
    encoder = make_encoder(section(cfg, "encoder"), fps)
    sink = FfmpegRtspPipe(out.get("ffmpeg", "ffmpeg"), out.get("rtsp_url", "rtsp://127.0.0.1:8554/cam"))

    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())

    picam2.start_recording(encoder, FileOutput(sink))
    log.info("streaming %sx%s@%sfps -> %s", *picam2.camera_configuration()["main"]["size"], fps, sink.url)

    vision = None
    vcfg = section(cfg, "vision")
    if vcfg.get("enabled", True) and not args.no_vision:
        missing = [p for p in (vcfg.get("pose_model", ""),) if not Path(p).exists()]
        if missing:
            log.warning("vision disabled: model not found %s", missing)
        else:
            try:
                from .vision import VisionWorker
                vision = VisionWorker(picam2, vcfg, lores)
                vision.start()
            except Exception as e:
                log.warning("vision disabled: %s", e)
    try:
        while not stop.wait(1.0):
            pass
    finally:
        log.info("stopping")
        if vision:
            vision.stop()
            vision.join(timeout=3)
        try:
            picam2.stop_recording()
        finally:
            sink.close()
            picam2.close()


if __name__ == "__main__":
    main()
