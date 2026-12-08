"""Outbound HTTPS bridge for the parent web. Only a summary leaves the Pi."""
from __future__ import annotations

import asyncio
import logging
import os
import uuid
from urllib.parse import urlsplit

import aiohttp

from .lamp import LampCommandError
from .pomodoro import study_plan

log = logging.getLogger("parent-cloud")
ACTIVITY = {"study_start", "study_end", "pomodoro_rest", "pomodoro_focus", "posture", "phone"}
RULE_RANGES = {"posture_bad_seconds": (5, 120), "phone_seconds": (3, 120), "alert_gap_s": (5, 300)}
FUN_RANGES = {"daily_limit_min": (0, 600), "volume": (0, 100)}
SETTINGS_FIELDS = {
    "profile": {"childName": 60, "voice": ("male", "female"), "speed": (70, 140)},
    "rules": {**RULE_RANGES, "calibrate_on_study_start": bool},
    "lamp": {"study_mode": ("warm", "neutral", "cool"), "study_brightness": (1, 100),
             "study_light_on_start": bool, "auto_light": bool},
    "fun": {**FUN_RANGES, "allow_in_study": bool},
}


def preference_changes(value):
    if not isinstance(value, dict) or not isinstance(value.get("group"), str):
        raise ValueError("invalid settings")
    group, changes = value["group"], value.get("changes")
    fields = SETTINGS_FIELDS.get(group, {})
    if not isinstance(changes, dict) or not changes or set(changes) - fields.keys():
        raise ValueError("invalid settings fields")
    for name, item in changes.items():
        rule = fields[name]
        if rule is bool:
            valid = type(item) is bool
        elif name == "childName":
            valid = isinstance(item, str) and len(item.strip()) <= rule
        elif isinstance(rule[0], int):
            valid = type(item) is int and rule[0] <= item <= rule[1]
        else:
            valid = isinstance(item, str) and item in rule
        if not valid:
            raise ValueError(f"invalid setting: {name}")
    return group, changes


def cloud_origin(cfg):
    raw = str(cfg.get("url") or os.environ.get("LUMI_CLOUD_URL", "")).rstrip("/")
    try:
        url = urlsplit(raw)
        if (not url.hostname or url.username or url.password or url.query or url.fragment or url.path
                or (url.scheme != "https" and
                    not (url.scheme == "http" and url.hostname in {"localhost", "127.0.0.1", "::1"}))):
            return ""
    except ValueError:
        return ""
    return raw


class ParentCloud:
    def __init__(self, brain, cfg):
        self.brain = brain
        self.origin = cloud_origin(cfg)
        self.token = os.environ.get("LUMI_DEVICE_TOKEN", "")

    def snapshot(self):
        brain = self.brain
        lamp = brain.lamp.state
        days = brain.store.stats_range(7)
        days[-1]["stats"] = brain.engine.stats
        daily = []
        for row in days:
            stats = row["stats"] or {}
            alerts = stats.get("alerts", {})
            daily.append({"date": row["date"], "minutes": int(stats.get("study_s", 0) / 60),
                          "posture": sum(v for k, v in alerts.items() if k not in ("phone", "break")),
                          "phone": alerts.get("phone", 0)})
        activity = []
        for date in [row["date"] for row in days[-2:]]:
            for event in brain.store.read_log("events", date)[-120:]:
                if event.get("kind") in ACTIVITY and isinstance(event.get("t"), (float, int)):
                    activity.append({"kind": event["kind"], "at": event["t"]})
        return {
            "lamp": {k: lamp[k] for k in ("connected", "power", "brightness", "mode", "estimated")}
                    | {"simulated": brain.lamp_cfg.get("port") == "sim"},
            "camera": brain.vision_online(),
            "microphone": brain.voice.status.startswith("ready"),
            "ai": brain.agent.available,
            "study": brain.pomodoro.state(),
            "settings": {
                "childName": brain.child_name()[:60], "voice": brain.tts.voice_style, "speed": brain.tts.speed,
                "rules": {key: max(0, int(brain.engine.c[key])) for key in RULE_RANGES}
                         | {"calibrate_on_study_start": bool(brain.engine.c["calibrate_on_study_start"])},
                "lamp": brain.study_light_settings()
                        | {key: bool(brain.lamp_cfg.get(key, True)) for key in ("study_light_on_start", "auto_light")},
                "fun": {"daily_limit_min": max(0, min(600, int(brain.fun_cfg["daily_limit_min"]))),
                        "volume": max(0, min(100, int(brain.fun_cfg["volume"]))),
                        "allow_in_study": bool(brain.fun_cfg["allow_in_study"])},
            },
            "days": daily, "activity": activity[-20:][::-1],
        }

    async def execute(self, command):
        brain = self.brain
        kind, value = command["kind"], command["value"]
        if kind == "lamp":
            if not isinstance(value, dict) or not value or set(value) - {"power", "brightness", "mode"}:
                raise ValueError("invalid lamp command")
            if ("power" in value and type(value["power"]) is not bool
                    or "brightness" in value and (type(value["brightness"]) is not int or not 1 <= value["brightness"] <= 100)
                    or "mode" in value and value["mode"] not in ("warm", "neutral", "cool")):
                raise ValueError("invalid lamp value")
            await brain.run_lamp_command({"lamp": value}, src="cloud", announce=False, strict=True)
            if brain.lamp_cfg.get("port") == "sim":
                return "Đã áp dụng trên đèn mô phỏng."
            if brain.lamp.state["estimated"]:
                return "ESP32 đã phản hồi. Trạng thái đèn là ước tính."
            return "ESP32 đã xác nhận điều chỉnh đèn."
        if kind == "study" and type(value) is bool:
            await brain.set_study(value, announce=False)
            text = "Mình bắt đầu giờ tập trung nhé!" if value else "Buổi học đã kết thúc rồi."
            brain._spawn(brain.say(text, expr="happy"))
            return "Đã bắt đầu buổi học." if value else "Đã kết thúc buổi học."
        if kind == "schedule":
            brain.pomodoro.plan = study_plan(value)
            brain.store.update_settings(pomodoro=brain.pomodoro.plan)
            await brain.broadcast_state()
            return "Đã lưu lịch cho buổi học tiếp theo."
        if kind == "profile" and isinstance(value, str) and len(value) <= 60:
            brain.store.save_profile({**brain.store.profile(), "name": value})
            await brain.broadcast_state()
            return "Đã lưu tên gọi."
        if kind == "voice" and value in ("male", "female"):
            brain.apply_settings(voice={"voice_style": value})
            await brain.broadcast_state()
            return "Đã đổi giọng Lumi."
        if kind == "preferences":
            group, changes = preference_changes(value)
            if group == "profile":
                if "childName" in changes:
                    brain.store.save_profile({**brain.store.profile(), "name": changes["childName"].strip()})
                voice = {target: changes[source] for source, target in (("voice", "voice_style"), ("speed", "speed"))
                         if source in changes}
                if voice:
                    brain.apply_settings(voice=voice)
            else:
                brain.apply_settings(**{group: changes})
                if group == "fun" and "volume" in changes:
                    await brain.broadcast({"type": "media_cmd", "action": "volume", "volume": changes["volume"]})
            await brain.broadcast_state()
            return "Lumi đã lưu cài đặt."
        if kind == "message" and isinstance(value, str) and 1 <= len(value.strip()) <= 160:
            brain._spawn(brain.say("Bố mẹ nhắn cho bạn nè. " + value.strip(), expr="happy"))
            return "Lumi đã nhận lời nhắn."
        raise ValueError("invalid command")

    async def run(self):
        if not self.origin or len(self.token) < 32:
            log.warning("Parent web requires a valid URL and device token")
            return
        ack = None
        failures = 0
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=8)) as session:
            while True:
                try:
                    async with session.post(
                        self.origin + "/api/device/sync", headers={"Authorization": "Bearer " + self.token},
                        json={"snapshot": self.snapshot(), "ack": ack}, allow_redirects=False,
                    ) as response:
                        if response.status != 200:
                            raise RuntimeError(f"HTTP {response.status}")
                        payload = await response.json()
                    ack = None
                    failures = 0
                    command = payload.get("command")
                    if command:
                        command_id = str(uuid.UUID(command["id"]))
                        try:
                            message = await asyncio.wait_for(self.execute(command["body"]), timeout=10)
                            ack = {"id": command_id, "ok": True, "message": message}
                        except LampCommandError:
                            ack = {"id": command_id, "ok": False, "message": "ESP32 chưa xác nhận lệnh."}
                        except asyncio.TimeoutError:
                            ack = {"id": command_id, "ok": False, "message": "Lumi chưa thể xác nhận kết quả."}
                        except Exception:
                            log.exception("Parent command failed")
                            ack = {"id": command_id, "ok": False, "message": "Lumi không thực hiện được lệnh."}
                        continue
                    await asyncio.sleep(2)
                except Exception as exc:
                    failures += 1
                    if failures == 1:
                        log.warning("Parent web sync interrupted: %s", type(exc).__name__)
                    await asyncio.sleep(min(30, 2 ** min(failures, 5)))
