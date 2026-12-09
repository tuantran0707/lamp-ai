import asyncio
import datetime as dt

from lamp_ai import commands
from lamp_ai.brain import Brain
from lamp_ai.cloud import ParentCloud
from lamp_ai.timetable import timetable_reply


def test_cloud_profile_and_timetable_reach_lumi(tmp_path):
    brain = Brain({"general": {"data_dir": str(tmp_path)}, "lamp": {"port": "sim"}, "voice": {"enabled": False}})
    bridge = ParentCloud(brain, {})

    async def exercise():
        brain.agent.system_static = "old prompt"
        await bridge.execute({"kind": "student", "value": {"personality": "Ít nói", "when_upset": "Cho thời gian bình tĩnh"}})
        assert brain.agent.system_static == ""
        assert "Cho thời gian bình tĩnh" in brain.agent._build_static()
        await bridge.execute({"kind": "timetable", "value": [
            {"day": 1, "time": "09:00", "subject": "Toán"}, {"day": 1, "time": "07:30", "subject": "Văn"},
        ]})
        contents = bridge.snapshot()
        assert contents["student"]["personality"] == "Ít nói"
        assert [entry["subject"] for entry in contents["timetable"]] == ["Văn", "Toán"]
        speech = timetable_reply(contents["timetable"], "tomorrow", dt.date(2026, 12, 7))
        assert "tiết 1 lúc 7 giờ 30 phút học Văn, tiết 2 lúc 9 giờ học Toán" in speech
        assert commands.match_spoken_command("ngày mai học gì")[1] == {"timetable": "tomorrow"}
        assert commands.match_spoken_command("thứ hai học gì")[1] == {"timetable": 0}

        brain.engine.stats.update(posture_observed_s=45, posture_good_s=36)
        brain.store.log_event("posture", {"type": "too_close"})
        brain.store.log_event("parent_message", {"text": "Do not sync this content"})
        snapshot = bridge.snapshot()
        assert snapshot["days"][-1]["postureQuality"] == 80
        assert snapshot["activity"][1]["detail"] == "too_close"
        assert "Do not sync" not in repr(snapshot["activity"])

    asyncio.run(exercise())
