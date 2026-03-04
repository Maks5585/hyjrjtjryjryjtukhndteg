"""GhostGPT entrypoint."""

from __future__ import annotations

from ai.responder import AIResponder
from audio.listener import AudioListener
from gui.settings_window import SettingsGUI
from overlay.stealth_window import StealthOverlay
from utils.hotkeys import HotkeyManager


def main() -> None:
    audio_listener = AudioListener()
    ai_responder = AIResponder()
    overlay = StealthOverlay()
    gui = SettingsGUI(audio_listener, ai_responder, overlay)

    hotkeys = HotkeyManager()
    try:
        hotkeys.register_hotkeys(
            show_answer_callback=gui.show_latest_answer,
            screenshot_callback=gui.screenshot_stub,
            toggle_overlay_callback=overlay.toggle,
        )
    except Exception as exc:  # noqa: BLE001
        gui._append_log(f"[WARN] Could not register global hotkeys: {exc}")

    gui.run()
    hotkeys.unregister_all()


if __name__ == "__main__":
    main()
