# GhostGPT (Practice Assistant)

> ⚠️ Ethical use only: this prototype is designed for interview **practice and learning**.
> It does **not** implement stealth, click-through, or screen-capture evasion behavior.

GhostGPT is a desktop Python application that listens to microphone input, detects question-like phrases, asks a free LLM through `g4f`, and displays hints in an overlay window.

## Features

- Real-time microphone listening in a background thread.
- Speech-to-text via `SpeechRecognition` (Google free endpoint) with graceful fallback behavior.
- AI response generation using `g4f.client.Client`.
- Overlay window (`tkinter`) that stays on top and shows generated answers.
- Global hotkeys (`keyboard`):
  - `Ctrl+Enter` — show answer for latest question
  - `F2` — screenshot solver stub (not implemented)
  - `Ctrl+Shift+H` — hide/show overlay
- Settings GUI:
  - Microphone selection
  - Editable system prompt (Junior mode by default)
  - Automatic mode toggle
  - Start/Stop controls
  - Live transcription log
- User config persistence in `~/.ghostgpt/config.json`.

## Installation (Python 3.12)

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Notes

- On Linux, global hotkeys may require elevated permissions depending on environment.
- On Windows, `PyAudio` installation may require system audio build tools; `sounddevice` is provided as an alternative capture backend for future extension.
- If `g4f` provider is unavailable at runtime, the app reports an error in logs and continues running.
