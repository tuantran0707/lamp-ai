import asyncio
from unittest.mock import AsyncMock, Mock

import numpy as np
import pytest

from lamp_ai.commands import match_spoken_command
from lamp_ai.speech import vosk_result
from lamp_ai.voice import FRAME, VoiceService
from test_web import Brain, make_cfg


@pytest.mark.asyncio
async def test_listening_only_accepts_audio_after_ready_prompt():
    brain = Mock()
    voice = VoiceService({}, brain)
    voice.status = "ready"
    assert voice.start_listening()
    assert voice.phase == "arming"
    frame = np.tile(np.array([-2000, 2000], dtype=np.int16), FRAME // 2)
    await voice._on_frame(frame)
    assert voice.buf == []

    requested_at = brain.on_listening.call_args.args[0]
    voice.begin_capture(requested_at - 1)
    assert voice.phase == "arming"
    voice.begin_capture(requested_at)
    assert voice.phase == "listening"
    await voice._on_frame(frame)
    await voice._on_frame(np.full(FRAME, 2500, dtype=np.int16))  # DC offset is not speech
    assert voice.phase == "listening"
    await voice._on_frame(frame)
    await voice._on_frame(frame)
    assert voice.phase == "recording"
    assert np.array_equal(voice.buf[0], frame)


def test_vosk_keeps_words_committed_before_final_result():
    recognizer = Mock(AcceptWaveform=Mock(return_value=True),
                      Result=Mock(return_value='{"text":"tắt đèn","result":[{"word":"tắt","conf":0.95}]}'),
                      FinalResult=Mock(return_value='{"text":""}'))
    assert vosk_result(recognizer, b"audio") == {
        "text": "tắt đèn",
        "result": [{"word": "tắt", "conf": 0.95}],
    }


@pytest.mark.asyncio
async def test_wake_confidence_does_not_hide_weak_command():
    brain = Mock(exec_command=AsyncMock())
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    voice.status = "ready"
    transcript = "lu mi ơi giảm độ sáng"
    words = [{"word": w, "conf": 1 if i < 3 else 0.55} for i, w in enumerate(transcript.split())]
    voice._on_wake_result({"text": transcript, "result": words})
    await asyncio.sleep(0)
    assert voice.phase == "arming"
    brain.exec_command.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize(("partial", "final", "verb_confidence", "power"), [
    ("tắt đèn", "bật đèn", 0.98, None),
    ("bật đèn", "bật đèn", 0.45, None),
    ("tắt bóng đèn", "tắt bóng đèn", 0.91, False),
    ("mở đèn", "mở đèn", 0.92, True),
])
async def test_power_words_require_consistent_recognition(partial, final, verb_confidence, power):
    brain = Mock(on_unclear_power=AsyncMock(), exec_command=AsyncMock())
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    for _ in range(2):
        voice._on_wake_result({"partial": "lu mi ơi " + partial})
    words = [{"word": word, "conf": verb_confidence if i == 3 else 1.0}
             for i, word in enumerate(("lu mi ơi " + final).split())]
    voice._on_wake_result({"text": "lu mi ơi " + final, "result": words})
    await asyncio.sleep(0)

    if power is None:
        brain.on_unclear_power.assert_awaited_once()
        brain.exec_command.assert_not_awaited()
    else:
        brain.exec_command.assert_awaited_once_with({"lamp": {"power": power}}, heard=final)
        brain.on_unclear_power.assert_not_awaited()


@pytest.mark.asyncio
async def test_power_command_after_truncated_lumi_wake():
    brain = Mock(exec_command=AsyncMock())
    voice = VoiceService({"wake_phrases": ["lu mi ơi", "đèn ơi"]}, brain)
    text = "lu mi tắt bóng đèn"
    voice._on_wake_result({"text": text, "result": [{"word": w, "conf": 0.95} for w in text.split()]})
    await asyncio.sleep(0)
    brain.exec_command.assert_awaited_once_with({"lamp": {"power": False}}, heard="tắt bóng đèn")


def test_inexact_power_phrase_does_not_toggle_lamp():
    assert match_spoken_command("đừng bật đèn") is None
    assert match_spoken_command("cho đèn tắt")[1] == {"lamp": {"power": False}}


@pytest.mark.asyncio
async def test_speech_state_and_caption_follow_playback(tmp_path):
    brain = Brain(make_cfg(tmp_path))
    ready = asyncio.Event()
    allow_playback = asyncio.Event()
    snapshots = []

    async def synth(text, lang):
        ready.set()
        await allow_playback.wait()
        return tmp_path / "voice.wav"

    async def play(path, on_start):
        await on_start()
        assert brain.speaking and not brain.speech_preparing

    async def broadcast(message):
        snapshots.append(message)

    brain.tts.synth = synth
    brain.player = Mock(available=True, play=play)
    brain.broadcast = broadcast
    task = asyncio.create_task(brain.say("Chào bạn."))
    await ready.wait()
    assert brain.speech_preparing and not brain.speaking
    assert all(m["type"] != "caption" for m in snapshots)
    allow_playback.set()
    await task

    captions = [m["text"] for m in snapshots if m["type"] == "caption"]
    assert captions == ["Chào bạn."]
    assert not brain.speaking and not brain.speech_preparing
