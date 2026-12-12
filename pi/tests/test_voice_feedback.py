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
    ("tắt đèn học", "bật đèn học", 0.98, None),
    ("tắt đèn học", "đèn học", 0.98, None),
    ("bật đèn học", "bật đèn học", 0.45, None),
    ("tắt đèn học", "tắt đèn học", 0.95, False),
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
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    for _ in range(2):
        voice._on_wake_result({"partial": "lu mi ơi"})
    text = "lu mi tắt bóng đèn"
    voice._on_wake_result({"text": text, "result": [{"word": w, "conf": 0.95} for w in text.split()]})
    await asyncio.sleep(0)
    brain.exec_command.assert_awaited_once_with({"lamp": {"power": False}}, heard="tắt bóng đèn")


def test_inexact_power_phrase_does_not_toggle_lamp():
    assert match_spoken_command("đừng bật đèn") is None
    assert match_spoken_command("đừng bật đèn học") is None
    assert match_spoken_command("bật đèn học")[1] == {"lamp_preset": "study"}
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


@pytest.mark.asyncio
async def test_lamp_command_while_lamp_busy_is_refused_not_queued(tmp_path):
    brain = Brain(make_cfg(tmp_path))
    brain.lamp_cfg["port"] = "sim"
    release = asyncio.Event()
    calls, messages = [], []

    async def slow_set(**kwargs):
        calls.append(kwargs)
        await release.wait()
        return {**brain.lamp.state, "power": kwargs.get("power", True)}

    async def broadcast(message):
        messages.append(message)

    brain.set_lamp = slow_set
    brain.say = AsyncMock()
    brain.broadcast = broadcast
    first = asyncio.create_task(brain.run_lamp_command({"lamp": {"power": False}}, src="screen"))
    await asyncio.sleep(0)
    second = await brain.run_lamp_command({"lamp": {"power": True}}, src="screen")
    assert second == "Đèn đang chỉnh, bạn đợi một chút nhé."
    assert {"type": "toast", "text": second, "ok": False} in messages
    release.set()
    await first
    assert calls == [{"power": False, "src": "screen", "require_hardware": True}]


@pytest.mark.asyncio
async def test_spoken_lamp_reply_does_not_block_next_command(tmp_path):
    brain = Brain(make_cfg(tmp_path))
    brain.lamp_cfg["port"] = "sim"
    speaking = asyncio.Event()
    finish_speech = asyncio.Event()

    async def say(*args, **kwargs):
        speaking.set()
        await finish_speech.wait()

    async def quick_set(**kwargs):
        return {**brain.lamp.state, "power": kwargs.get("power", True)}

    brain.set_lamp = quick_set
    brain.say = say
    first = asyncio.create_task(brain.run_lamp_command({"lamp": {"power": False}}, src="screen"))
    await speaking.wait()
    assert not brain._lamp_feedback_lock.locked()
    brain.say = AsyncMock()
    assert await brain.run_lamp_command({"lamp": {"power": True}}, src="screen") != "Đèn đang chỉnh, bạn đợi một chút nhé."
    finish_speech.set()
    await first


SPEECH = np.tile(np.array([-3000, 3000], dtype=np.int16), FRAME // 2)
SILENCE = np.zeros(FRAME, dtype=np.int16)


@pytest.mark.asyncio
async def test_question_in_one_breath_keeps_audio_and_skips_prompt_tone():
    brain = Mock(exec_command=AsyncMock())
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    voice.status = "ready"
    for _ in range(40):  # "lu mi ơi hôm nay mình buồn quá" while idle (no Vosk in tests)
        await voice._on_frame(SPEECH)
    voice._on_wake_result({"partial": "lu mi ơi"})
    voice._on_wake_result({"text": "lu mi ơi [unk]",
                           "result": [{"word": w, "conf": 0.9} for w in ("lu", "mi", "ơi", "[unk]")]})
    assert brain.on_listening.call_args.kwargs == {"cue": False}
    assert voice.phase == "pause" and len(voice.buf) == 40  # already recording, nothing to repeat
    for _ in range(45):  # the child stops: the sentence is sent after the usual pause
        await voice._on_frame(SILENCE)
        await asyncio.sleep(0.03)
    brain.on_capture_end.assert_called_once_with(heard=True)


def test_pause_after_first_words_waits_longer_than_after_a_sentence():
    voice = VoiceService({"end_silence_s": 1.0, "end_silence_short_s": 1.6}, Mock())
    voice.voice_started, voice.last_voice = 100.0, 100.5   # "Lumi ơi, mình..." then thinking
    assert voice._end_silence() == 1.6
    voice.last_voice = 103.0                                # a full sentence
    assert voice._end_silence() == 1.0


@pytest.mark.asyncio
async def test_wake_phrase_alone_plays_prompt_and_reports_live_level():
    brain = Mock()
    voice = VoiceService({"wake_phrases": ["lu mi ơi"], "listen_timeout_s": 6}, brain)
    voice.status = "ready"
    voice._on_wake_result({"text": "lu mi ơi", "result": [{"word": w, "conf": 0.9} for w in ("lu", "mi", "ơi")]})
    assert brain.on_listening.call_args.kwargs == {}  # default: play the "ting" first
    assert voice.phase == "arming"
    voice.begin_capture(brain.on_listening.call_args.args[0])
    await voice._on_frame(SPEECH)
    info = brain.on_voice_level.call_args.args[0]
    assert 0 < info["level"] <= 1 and info["total"] == 6 and 5 < info["left"] <= 6


def test_cloud_transcript_wake_spelling_is_stripped():
    from lamp_ai.commands import strip_wake
    assert strip_wake("Lumi ơi, hôm nay học gì?", ["lu mi ơi"]) == (True, "hôm nay học gì")
    assert strip_wake("lu mi ơi bật đèn", ["lu mi ơi"]) == (True, "bật đèn")


@pytest.mark.parametrize(("transcript", "confs"), [
    ("đèn ơi lịch nhạc theo", [0.9, 0.9, 0.3, 0.3, 0.6]),  # the old second wake phrase no longer opens the mic
    ("lu mi ơi nhạc", [0.95, 0.6, 0.95, 0.7]),             # one weak wake word (music) is not a wake
])
def test_only_a_clear_lumi_oi_opens_the_mic(transcript, confs):
    brain = Mock()
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    voice.status = "ready"
    voice._on_wake_result({"text": transcript,
                           "result": [{"word": w, "conf": c} for w, c in zip(transcript.split(), confs)]})
    assert voice.state == "idle"
    brain.on_listening.assert_not_called()


def test_clear_lumi_oi_opens_the_mic_even_if_the_rest_is_unclear():
    brain = Mock()
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    voice.status = "ready"
    transcript = "lu mi ơi hôm nay"
    voice._on_wake_result({"text": transcript,
                           "result": [{"word": w, "conf": c} for w, c in zip(transcript.split(), [1, 1, 1, 0.3, 0.4])]})
    assert voice.state == "listening"


@pytest.mark.asyncio
async def test_lu_mi_without_oi_never_wakes():
    brain = Mock(exec_command=AsyncMock())
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    voice.status = "ready"
    text = "lu mi tắt bóng đèn"
    voice._on_wake_result({"text": text, "result": [{"word": w, "conf": 0.95} for w in text.split()]})
    await asyncio.sleep(0)
    brain.exec_command.assert_not_awaited()
    assert voice.state == "idle"
