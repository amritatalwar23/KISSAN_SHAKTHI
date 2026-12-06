"""Tests for Voice Assistance Service & Endpoints (mocked offline models)."""
from unittest.mock import patch, MagicMock
from starlette.testclient import TestClient
from backend.app.main import app
from backend.app.services.voice_service import voice_service, _clean_for_speech, _shorten

client = TestClient(app)


def test_voice_helpers():
    cleaned = _clean_for_speech("**Hello** [farmer](https://example.com) #1")
    assert "https://" not in cleaned
    assert "*" not in cleaned
    short = _shorten("First sentence. Second sentence is longer.", 20)
    assert short == "First sentence."


def test_voice_transcribe_short_audio_rejected():
    response = client.post(
        "/voice/transcribe",
        files={"file": ("tiny.wav", b"123", "audio/wav")},
    )
    assert response.status_code == 400


def test_voice_query_mocked():
    fake_heard = {
        "text": "How can I get crop insurance under PMFBY?",
        "language": "en",
        "language_probability": 0.99,
        "duration_seconds": 2.5,
    }
    with patch.object(voice_service, "transcribe", return_value=fake_heard):
        response = client.post(
            "/voice/query",
            files={"file": ("clip.wav", b"0" * 2048, "audio/wav")},
            data={"language": "en", "state": "Karnataka"},
        )
    assert response.status_code == 200
    data = response.json()
    assert data["routed_module"] == "schemes"
    assert data["transcription"]["text"] == fake_heard["text"]


def test_voice_speak_mocked():
    with patch.object(voice_service, "synthesize", return_value=b"FAKE_MP3_BYTES"):
        response = client.post(
            "/voice/speak",
            json={"text": "Hello farmer", "language": "en"},
        )
    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/mpeg"
    assert response.content == b"FAKE_MP3_BYTES"
