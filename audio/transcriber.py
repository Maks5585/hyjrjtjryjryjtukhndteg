"""Speech transcription helpers."""

from __future__ import annotations

import speech_recognition as sr


def transcribe_audio(audio_data: sr.AudioData) -> str | None:
    """Transcribe audio using the free Google recognizer endpoint.

    Returns recognized text or None when speech could not be recognized.
    Raises RuntimeError on transient service errors to let caller log/retry.
    """
    recognizer = sr.Recognizer()
    try:
        text = recognizer.recognize_google(audio_data)
        return text.strip() or None
    except sr.UnknownValueError:
        return None
    except sr.RequestError as exc:
        raise RuntimeError(f"Speech recognition service error: {exc}") from exc
