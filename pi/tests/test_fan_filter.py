import numpy as np
import pytest
from unittest.mock import Mock

from lamp_ai.fan_filter import FanFilter
from lamp_ai.voice import VoiceService


def test_fan_noise_and_voice_transition():
    filt = FanFilter()
    t = np.arange(160 * 480) / 16000
    fan = 1800 * np.sin(2 * np.pi * 100 * t)
    signal = fan.copy()
    signal[100*480:120*480] += 3000 * np.sin(2 * np.pi * 750 * t[100*480:120*480])
    rms, speech = [], []
    for frame in signal.astype(np.int16).reshape(-1, 480):
        out = filt.process(frame)
        assert out.dtype == np.int16 and out.shape == frame.shape
        rms.append(out.std())
        speech.append(filt.speech)
    assert np.median(rms[60:95]) < 0.25 * fan.std()
    assert np.median(rms[104:119]) > 1800
    assert all(speech[104:119])
    assert not any(speech[-10:])


def test_silence_and_full_scale_do_not_overflow():
    filt = FanFilter()
    for _ in range(40):
        assert not filt.process(np.zeros(480, np.int16)).any()
    assert not filt.speech
    for _ in range(3):
        frame = np.tile(np.array([-32768, 32767], np.int16), 240)
        out = filt.process(frame)
    assert out[0] < 0 < out[1]


def test_quiet_speech_survives_fan_and_releases_after_pause():
    f = FanFilter()
    t = np.arange(480 * 200) / 16000
    x = 1600 * np.sin(2 * np.pi * 100 * t)
    x += np.random.default_rng(24).normal(0, 250, len(t))
    x[480*145:480*168] += 900 * np.sin(2 * np.pi * 500 * t[480*145:480*168])
    rms = []
    for i, frame in enumerate(x.astype(np.int16).reshape(-1, 480)):
        rms.append(f.process(frame).std())
        if i == 162:
            assert f.speech and f.hold == 6
    assert np.median(rms[110:140]) < 95
    assert np.median(rms[150:165]) > 530
    assert f.hold == 0


@pytest.mark.asyncio
async def test_fan_gain_and_single_bursts_do_not_extend_listening(monkeypatch):
    v = VoiceService({"fan_filter": True, "end_silence_s": 0.7}, Mock())
    v.fan_filter = Mock(speech=True, process=lambda x: x)
    v.state, v.capture_ready = "listening", True
    v.listen_started = v.voice_started = 10
    v.noise, v._speech_level, v.last_voice = 230, 9000, 12
    v._finish = Mock()
    clock = Mock()
    monkeypatch.setattr("lamp_ai.voice.time", clock)
    for i in range(24):
        clock.monotonic.return_value = 12 + (i + 1) * 0.03
        level = 6000 if i % 5 == 0 else 950
        await v._on_frame(np.tile(np.array([-level, level], np.int16), 240))
    v._finish.assert_called_once_with()
