"""Background microphone listener with pause-based question detection."""

from __future__ import annotations

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

import speech_recognition as sr

from audio.transcriber import transcribe_audio


@dataclass
class TranscriptEvent:
    text: str
    is_question: bool


class AudioListener:
    def __init__(self, pause_seconds: float = 1.5):
        self.microphone_index: int | None = None
        self.is_listening = False
        self.on_question_detected: Callable[[str], None] | None = None
        self.on_transcript: Callable[[TranscriptEvent], None] | None = None

        self._recognizer = sr.Recognizer()
        self._stop_background: Callable[[bool], None] | None = None
        self._buffer: list[str] = []
        self._buffer_lock = threading.Lock()
        self._last_audio_ts = 0.0
        self._pause_seconds = pause_seconds
        self._watcher_thread: threading.Thread | None = None

    @staticmethod
    def list_microphones() -> list[str]:
        try:
            return sr.Microphone.list_microphone_names()
        except Exception:
            return []

    def _audio_callback(self, _recognizer: sr.Recognizer, audio_data: sr.AudioData) -> None:
        self._last_audio_ts = time.time()
        try:
            text = transcribe_audio(audio_data)
        except Exception as exc:  # noqa: BLE001 - external service can fail unpredictably
            if self.on_transcript:
                self.on_transcript(TranscriptEvent(text=f"[STT error] {exc}", is_question=False))
            return

        if not text:
            return

        is_question = text.strip().endswith("?")
        with self._buffer_lock:
            self._buffer.append(text)

        if self.on_transcript:
            self.on_transcript(TranscriptEvent(text=text, is_question=is_question))

    def _pause_watcher(self) -> None:
        while self.is_listening:
            time.sleep(0.25)
            timed_out = time.time() - self._last_audio_ts > self._pause_seconds
            if not timed_out:
                continue

            with self._buffer_lock:
                if not self._buffer:
                    continue
                question_candidate = " ".join(self._buffer).strip()
                self._buffer.clear()

            if question_candidate and self.on_question_detected:
                self.on_question_detected(question_candidate)

    def start_listening(self) -> None:
        if self.is_listening:
            return

        mic = sr.Microphone(device_index=self.microphone_index)
        with mic as source:
            self._recognizer.adjust_for_ambient_noise(source, duration=0.4)

        self.is_listening = True
        self._last_audio_ts = time.time()
        self._stop_background = self._recognizer.listen_in_background(
            mic,
            self._audio_callback,
            phrase_time_limit=6,
        )
        self._watcher_thread = threading.Thread(target=self._pause_watcher, daemon=True)
        self._watcher_thread.start()

    def stop_listening(self) -> None:
        self.is_listening = False
        if self._stop_background:
            self._stop_background(wait_for_stop=False)
            self._stop_background = None
        with self._buffer_lock:
            self._buffer.clear()
