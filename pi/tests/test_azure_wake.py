import sys
from unittest.mock import AsyncMock, Mock, patch

import pytest

from lamp_ai.azure_wake import AzureWake
from lamp_ai.speech import STT
from lamp_ai.voice import VoiceService


@pytest.mark.asyncio
@pytest.mark.parametrize("text,action", [
    ("Lumi ơi!", "listen"), ("Lu mi ơi.", "listen"), ("Lumier.", "listen"),
    ("Lumia.", "listen"), ("Lumia bật đèn", "ignore"), ("Bật đèn", "ignore"),
    ("Lumi ơi, bật đèn.", "command"), ("", "ignore"),
])
async def test_azure_wake(text, action):
    brain = Mock()
    brain.stt.transcribe = AsyncMock(return_value=text)
    brain.on_heard = AsyncMock()
    voice = VoiceService({"wake_phrases": ["lu mi ơi"]}, brain)
    voice.status = "ready"
    with patch.dict(sys.modules, webrtcvad=Mock()):
        voice.cloud_wake = wake = AzureWake(voice)
    await wake.check(b"audio", wake.generation - 1)
    assert voice.state == "idle"
    brain.on_heard.assert_not_awaited()
    await wake.check(b"audio", wake.generation)
    assert voice.listening == (action == "listen")
    if action == "command":
        brain.on_heard.assert_awaited_once_with("bật đèn")
    else:
        brain.on_heard.assert_not_awaited()


@pytest.mark.asyncio
async def test_azure_never_falls_back(monkeypatch):
    monkeypatch.setenv("AZURE_SPEECH_KEY", "test")
    stt = STT({"stt": "azure"}, Mock(side_effect=AssertionError))
    stt._azure = Mock(return_value="")
    assert await stt.transcribe(b"audio") == ""
    stt._azure.side_effect = TimeoutError
    with pytest.raises(TimeoutError):
        await stt.transcribe(b"audio")
