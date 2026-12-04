"""Speech to text with local Whisper (faster-whisper). Audio never leaves the laptop.

The app works without it: if faster-whisper is not installed, is_available() is False
and the microphone button is hidden. The model (WHISPER_MODEL, default "base", about
140 MB) is downloaded on first use and cached; after that it works offline.
"""

import importlib.util
import os
import threading

os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")  # harmless Windows notice

MODEL_SIZES = ("tiny", "base", "small")
MAX_AUDIO_BYTES = 10 * 1024 * 1024  # about 10 minutes of browser audio, far more than needed

_model = None
_model_lock = threading.Lock()  # two recordings at once must not load the model twice


class SpeechError(Exception):
    """Transcription failed. The message is safe to show to users."""


def is_available():
    return importlib.util.find_spec("faster_whisper") is not None


def model_size():
    size = os.getenv("WHISPER_MODEL", "base").strip().lower()
    return size if size in MODEL_SIZES else "base"


def _get_model():
    """Load the Whisper model once and keep it in memory (loading takes seconds)."""
    global _model
    with _model_lock:
        if _model is None:
            from faster_whisper import WhisperModel  # heavy import, only when needed

            _model = WhisperModel(model_size(), device="cpu", compute_type="int8")
    return _model


def transcribe(audio_file):
    """Turn a recording (file path or binary file object, e.g. browser WebM) into text.

    The language is detected automatically, so Hungarian and English both work.
    Raises SpeechError on failure or when nothing was said.
    """
    if not is_available():
        raise SpeechError("Voice input is not installed (pip install -r requirements.txt).")

    try:
        model = _get_model()
    except Exception:
        raise SpeechError(
            "Could not load the speech model. The first use needs internet to download it."
        )

    try:
        segments, _info = model.transcribe(audio_file, vad_filter=True)
        text = " ".join(segment.text.strip() for segment in segments).strip()
    except Exception:
        raise SpeechError("Could not read the recording. Please try again.")

    if not text:
        raise SpeechError("No speech heard. Try again and speak a bit louder.")
    return text
