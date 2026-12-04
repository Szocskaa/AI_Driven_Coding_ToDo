"""A2: voice input. Whisper is faked in most tests; one opt-in test runs the real model."""

import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile

from ai import speech
from entries.models import Entry

pytestmark = pytest.mark.django_db

FIXTURE = Path(__file__).parent / "fixtures" / "shopping.webm"  # browser-style recording


def recording(content=b"fake webm bytes"):
    return SimpleUploadedFile("recording.webm", content, content_type="audio/webm")


@pytest.fixture
def voice_on(monkeypatch):
    monkeypatch.setattr(speech, "is_available", lambda: True)


@pytest.fixture
def voice_off(monkeypatch):
    monkeypatch.setattr(speech, "is_available", lambda: False)


@pytest.fixture
def fake_whisper(monkeypatch, voice_on):
    calls = []

    def fake_transcribe(audio):
        calls.append(audio.read())
        return "I have to go shopping tomorrow at 4 p.m."

    monkeypatch.setattr(speech, "transcribe", fake_transcribe)
    return calls


# --- The microphone button ----------------------------------------------------


def test_mic_button_and_script_present_when_whisper_installed(client, voice_on):
    html = client.get("/").content.decode()

    assert "btn--mic" in html
    assert "/voice/" in html
    assert "entries/voice.js" in html
    assert 'data-voice-target="todo_title"' in html  # text goes into the todo add field


def test_both_windows_have_a_mic_button(client, voice_on, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")

    html = client.get("/").content.decode()

    assert html.count('aria-label="Voice input"') == 2
    assert 'data-voice-target="assistant_text"' in html


def test_mic_button_hidden_without_whisper(client, voice_off):
    html = client.get("/").content.decode()

    assert "btn--mic" not in html
    assert "voice.js" not in html
    assert "Add" in html  # typing still works


def test_mic_works_without_api_key(client, voice_on, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    html = client.get("/").content.decode()

    assert "btn--mic" in html  # voice is local; it does not need Claude
    assert "Smart add" not in html


# --- Transcribing ---------------------------------------------------------------


def test_recording_is_turned_into_text(client, fake_whisper):
    response = client.post("/voice/", {"audio": recording(b"abc")})

    assert response.status_code == 200
    assert response.json() == {"text": "I have to go shopping tomorrow at 4 p.m."}
    assert fake_whisper == [b"abc"]  # the uploaded audio reached Whisper
    assert Entry.objects.count() == 0  # nothing is saved; the user decides


def test_missing_recording_gives_error(client, fake_whisper):
    response = client.post("/voice/", {})

    assert response.status_code == 400
    assert "No recording" in response.json()["error"]
    assert fake_whisper == []


def test_empty_recording_gives_error(client, fake_whisper):
    response = client.post("/voice/", {"audio": recording(b"")})

    assert response.status_code == 400


def test_too_long_recording_is_refused(client, fake_whisper, monkeypatch):
    monkeypatch.setattr(speech, "MAX_AUDIO_BYTES", 10)

    response = client.post("/voice/", {"audio": recording(b"x" * 11)})

    assert response.status_code == 400
    assert "too long" in response.json()["error"]


def test_whisper_error_is_shown(client, voice_on, monkeypatch):
    def silent(audio):
        raise speech.SpeechError("No speech heard. Try again and speak a bit louder.")

    monkeypatch.setattr(speech, "transcribe", silent)

    response = client.post("/voice/", {"audio": recording()})

    assert response.status_code == 422
    assert "No speech heard" in response.json()["error"]


def test_voice_endpoint_without_whisper(client, voice_off):
    response = client.post("/voice/", {"audio": recording()})

    assert response.status_code == 503


def test_voice_endpoint_only_accepts_post(client, voice_on):
    assert client.get("/voice/").status_code == 405


def test_voice_endpoint_needs_csrf_token(voice_on):
    from django.test import Client

    strict = Client(enforce_csrf_checks=True)
    response = strict.post("/voice/", {"audio": recording()})

    assert response.status_code == 403


# --- The speech module ----------------------------------------------------------


def _fake_model(*texts):
    segments = [SimpleNamespace(text=t) for t in texts]
    return SimpleNamespace(transcribe=lambda audio, **kwargs: (iter(segments), None))


def test_transcribe_joins_segments(voice_on, monkeypatch):
    monkeypatch.setattr(speech, "_get_model", lambda: _fake_model(" Buy milk,", " call mom. "))

    assert speech.transcribe("any.webm") == "Buy milk, call mom."


def test_transcribe_with_no_speech_raises(voice_on, monkeypatch):
    monkeypatch.setattr(speech, "_get_model", lambda: _fake_model())

    with pytest.raises(speech.SpeechError, match="No speech heard"):
        speech.transcribe("any.webm")


def test_transcribe_model_load_failure_raises_friendly_error(voice_on, monkeypatch):
    def offline():
        raise OSError("no internet")

    monkeypatch.setattr(speech, "_get_model", offline)

    with pytest.raises(speech.SpeechError, match="download"):
        speech.transcribe("any.webm")


@pytest.mark.parametrize("value, expected", [("", "base"), ("small", "small"), ("TINY", "tiny"), ("huge", "base")])
def test_model_size_comes_from_env(monkeypatch, value, expected):
    monkeypatch.setenv("WHISPER_MODEL", value)

    assert speech.model_size() == expected


def test_installed_libraries_can_read_a_browser_recording():
    """No model needed. Fails if faster-whisper and av don't fit together (see requirements.txt)."""
    audio = pytest.importorskip("faster_whisper.audio")

    assert len(audio.decode_audio(str(FIXTURE))) > 0


# --- Optional: the real Whisper model on a real browser-style recording -------


@pytest.mark.skipif(
    os.getenv("RUN_LIVE_WHISPER") != "1",
    reason="set RUN_LIVE_WHISPER=1 to run the real Whisper model (downloads ~140 MB once)",
)
def test_live_whisper_transcribes_browser_recording(client):
    with FIXTURE.open("rb") as audio:
        response = client.post("/voice/", {"audio": audio})

    text = response.json()["text"].lower()
    assert response.status_code == 200
    assert "shopping" in text
    assert "tomorrow" in text
