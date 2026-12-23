"""Lamp-AI camera service.

Owns the Pi camera (only one process may open it):
  * main stream 1280x960 (4:3, full sensor) -> hardware H.264 -> ffmpeg (stream copy) -> MediaMTX (RTSP)
  * lores stream 384x216 -> VisionWorker (pose + phone detection) -> brain

Run:  python -m lamp_ai.camera_service [--config /etc/lamp-ai/lamp-ai.toml]

Self-healing: a watchdog restarts ffmpeg when writing to it blocks or MediaMTX stops receiving
the stream, and exits the service (systemd restarts it) when the camera stops producing frames.
"""
from __future__ import annotations

import argparse
import faulthandler
import inspect
import io
import json
import logging
import os
import signal
import subprocess
import threading
import time
import urllib.request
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

    Timestamps come from the frame rate, NOT the wall clock: the Pi has no RTC, so the clock
    jumps by days when NTP syncs after boot, which made ffmpeg discard every timestamp.
    """

    def __init__(self, ffmpeg: str, url: str, fps: int = 25, restart_delay: float = 2.0):
        super().__init__()
        self.ffmpeg, self.url, self.fps, self.restart_delay = ffmpeg, url, fps, restart_delay
        self._proc: subprocess.Popen | None = None
        self._lock = threading.Lock()
        self._next_start = 0.0
        self.last_frame = time.monotonic()       # last time the encoder handed us data
        self.writing_since: float | None = None  # set while a write to ffmpeg is in progress

    def _cmd(self) -> list[str]:
        return [self.ffmpeg, "-hide_banner", "-loglevel", "error", "-fflags", "+genpts",
                "-thread_queue_size", "64", "-f", "h264", "-framerate", str(self.fps), "-i", "-",
                "-an", "-c:v", "copy", "-f", "rtsp", "-rtsp_transport", "tcp", self.url]

    def force_restart(self, reason: str) -> None:
        """Kill ffmpeg without taking the lock (a blocked write may hold it); the next write
        notices the broken pipe and starts a fresh ffmpeg."""
        proc = self._proc
        if proc is not None and proc.poll() is None:
            log.warning("restarting ffmpeg: %s", reason)
            try:
                proc.kill()
            except Exception:
                pass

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
        self.last_frame = time.monotonic()
        with self._lock:
            if self._ensure_running():
                self.writing_since = time.monotonic()
                try:
                    self._proc.stdin.write(data)
                except (BrokenPipeError, OSError, AttributeError) as exc:
                    log.warning("ffmpeg pipe broken: %s", exc)
                    self._kill()
                finally:
                    self.writing_since = None
        return len(data)

    def flush(self) -> None:
        pass

    def close(self) -> None:
        with self._lock:
            self._kill()
        super().close()


class StreamWatchdog:
    """Checked every second from the main loop; repairs what it can."""

    WRITE_STALL_S = 10      # one write to ffmpeg blocked this long -> restart ffmpeg
    NO_FRAMES_S = 20        # encoder produced nothing this long -> restart the whole service
    NOT_PUBLISHED_S = 30    # MediaMTX received nothing this long -> restart ffmpeg

    def __init__(self, sink: FfmpegRtspPipe, api_url: str | None):
        self.sink, self.api_url = sink, api_url
        self.started = time.monotonic()
        self.last_api = 0.0
        self.last_bytes = -1
        self.published_at = time.monotonic()
        self._api_warned = False

    def check(self) -> bool:
        """Returns False when the service should exit so systemd restarts it."""
        now = time.monotonic()
        ws = self.sink.writing_since
        if ws is not None and now - ws > self.WRITE_STALL_S:
            self.sink.force_restart(f"write blocked for {now - ws:.0f}s")
        if now - self.sink.last_frame > self.NO_FRAMES_S:
            log.error("camera produced no video for %.0fs; thread stacks follow", now - self.sink.last_frame)
            faulthandler.dump_traceback(all_threads=True)  # shows where the camera pipeline is stuck
            return False
        if self.api_url and now - self.last_api >= 5:
            self.last_api = now
            self._check_mediamtx(now)
        return True

    def _check_mediamtx(self, now: float) -> None:
        try:
            with urllib.request.urlopen(self.api_url, timeout=2) as r:
                path = json.load(r)
        except Exception as e:  # MediaMTX down or API off: nothing to fix from here
            if not self._api_warned:
                log.info("stream health check unavailable (%s)", e)
                self._api_warned = True
            self.published_at = now
            return
        got = int(path.get("bytesReceived") or 0)
        if path.get("ready") and got > self.last_bytes:
            self.published_at = now
        self.last_bytes = got
        if now - self.published_at > self.NOT_PUBLISHED_S and now - self.started > self.NOT_PUBLISHED_S:
            self.sink.force_restart(f"MediaMTX received no video for {now - self.published_at:.0f}s")
            self.published_at = now  # give the new ffmpeg time to connect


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
    if cam.get("scaler_crop"):
        picam2.set_controls({"ScalerCrop": tuple(cam["scaler_crop"])})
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
    sink = FfmpegRtspPipe(out.get("ffmpeg", "ffmpeg"), out.get("rtsp_url", "rtsp://127.0.0.1:8554/cam"), fps)
    watchdog = StreamWatchdog(sink, out.get("health_api", "http://127.0.0.1:9997/v3/paths/get/cam") or None)

    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    faulthandler.register(signal.SIGUSR1, all_threads=True)  # `kill -USR1 <pid>`: thread stacks -> journal

    picam2.start_recording(encoder, FileOutput(sink))
    if section(cfg, "camera").get("scaler_crop"):
        log.info("Active sensor crop: %s", picam2.capture_metadata().get("ScalerCrop"))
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
    healthy = True
    try:
        while not stop.wait(1.0):
            if not watchdog.check():
                healthy = False
                break
    finally:
        log.info("stopping")
        if not healthy:  # a stuck camera may hang the clean shutdown below: hard-exit after 10 s
            threading.Timer(10, lambda: os._exit(1)).start()
        if vision:
            vision.stop()
            vision.join(timeout=3)
        try:
            picam2.stop_recording()
        finally:
            sink.close()
            picam2.close()
    if not healthy:
        log.error("exiting so systemd restarts the camera service")
        os._exit(1)


if __name__ == "__main__":
    main()
