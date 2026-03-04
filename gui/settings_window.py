"""Main settings GUI."""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from ai.responder import AIResponder
from audio.listener import AudioListener, TranscriptEvent
from overlay.stealth_window import StealthOverlay
from utils.config import load_config, save_config


class SettingsGUI:
    def __init__(self, audio_listener: AudioListener, ai_responder: AIResponder, overlay: StealthOverlay):
        self.audio_listener = audio_listener
        self.ai_responder = ai_responder
        self.overlay = overlay

        self.root = tk.Tk()
        self.root.title("GhostGPT Settings")
        self.root.geometry("760x560")

        self._config = load_config()
        self._is_running = False
        self.latest_question = ""
        self.latest_answer = ""

        self._build_widgets()
        self._load_config_into_form()

        self.audio_listener.on_transcript = self._on_transcript
        self.audio_listener.on_question_detected = self._on_question_detected

    def _build_widgets(self) -> None:
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="both", expand=True)

        ttk.Label(top, text="Microphone:").grid(row=0, column=0, sticky="w")
        self.mic_combo = ttk.Combobox(top, state="readonly", width=60)
        self.mic_combo.grid(row=0, column=1, sticky="ew", padx=8)
        self._refresh_microphones()

        ttk.Label(top, text="System prompt:").grid(row=1, column=0, sticky="nw", pady=(10, 0))
        self.prompt_text = scrolledtext.ScrolledText(top, height=7, wrap="word")
        self.prompt_text.grid(row=1, column=1, sticky="nsew", padx=8, pady=(10, 0))

        self.auto_mode_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(top, text="Automatic mode", variable=self.auto_mode_var).grid(
            row=2, column=1, sticky="w", padx=8, pady=(10, 0)
        )

        button_bar = ttk.Frame(top)
        button_bar.grid(row=3, column=1, sticky="w", padx=8, pady=10)
        self.start_btn = ttk.Button(button_bar, text="Start", command=self._toggle_start_stop)
        self.start_btn.pack(side="left")
        ttk.Button(button_bar, text="Show latest answer", command=self.show_latest_answer).pack(side="left", padx=8)

        ttk.Label(top, text="Transcription log:").grid(row=4, column=0, sticky="nw")
        self.log_text = scrolledtext.ScrolledText(top, height=16, wrap="word", state="disabled")
        self.log_text.grid(row=4, column=1, sticky="nsew", padx=8)

        top.columnconfigure(1, weight=1)
        top.rowconfigure(1, weight=1)
        top.rowconfigure(4, weight=1)

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _refresh_microphones(self) -> None:
        names = self.audio_listener.list_microphones()
        if not names:
            names = ["Default microphone"]
        self.mic_combo["values"] = names
        self.mic_combo.current(0)

    def _load_config_into_form(self) -> None:
        self.auto_mode_var.set(bool(self._config.get("auto_mode", True)))
        self.prompt_text.insert("1.0", self._config.get("system_prompt", ""))

        mic_index = self._config.get("microphone_index")
        if isinstance(mic_index, int) and mic_index < len(self.mic_combo["values"]):
            self.mic_combo.current(mic_index)

    def _save_form_config(self) -> None:
        config = {
            "microphone_index": self.mic_combo.current() if self.mic_combo["values"] else None,
            "system_prompt": self.prompt_text.get("1.0", "end").strip(),
            "auto_mode": self.auto_mode_var.get(),
        }
        save_config(config)
        self._config = config

    def _toggle_start_stop(self) -> None:
        if self._is_running:
            self._stop()
        else:
            self._start()

    def _start(self) -> None:
        try:
            self._save_form_config()
            self.ai_responder.update_system_prompt(self._config["system_prompt"])
            self.audio_listener.microphone_index = self._config["microphone_index"]
            self.audio_listener.start_listening()
            self._is_running = True
            self.start_btn.configure(text="Stop")
            self._append_log("[INFO] Listening started")
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("Start error", f"Could not start listener: {exc}")

    def _stop(self) -> None:
        self.audio_listener.stop_listening()
        self._is_running = False
        self.start_btn.configure(text="Start")
        self._append_log("[INFO] Listening stopped")

    def _on_transcript(self, event: TranscriptEvent) -> None:
        def ui_update() -> None:
            prefix = "[Q?]" if event.is_question else "[TXT]"
            self._append_log(f"{prefix} {event.text}")

        self.root.after(0, ui_update)

    def _on_question_detected(self, question: str) -> None:
        self.latest_question = question

        def worker() -> None:
            answer = self.ai_responder.generate_response(question)
            self.latest_answer = answer

            def ui_update() -> None:
                self._append_log(f"[AI] Answer ready for: {question}")
                if self.auto_mode_var.get():
                    self.overlay.show_answer(answer)

            self.root.after(0, ui_update)

        threading.Thread(target=worker, daemon=True).start()

    def show_latest_answer(self) -> None:
        if not self.latest_question:
            self._append_log("[INFO] No recognized question yet")
            return
        if not self.latest_answer:
            self._append_log("[INFO] Generating answer...")
            return
        self.overlay.show_answer(self.latest_answer)

    def screenshot_stub(self) -> None:
        messagebox.showinfo("Not implemented", "Screenshot solver is under development.")

    def _append_log(self, text: str) -> None:
        self.log_text.configure(state="normal")
        self.log_text.insert("end", text + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def run(self) -> None:
        self.overlay.create_window(self.root)
        self.root.mainloop()

    def on_close(self) -> None:
        try:
            self._save_form_config()
            self.audio_listener.stop_listening()
        finally:
            self.root.destroy()
