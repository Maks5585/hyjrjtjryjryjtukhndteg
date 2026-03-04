"""Global hotkey registration."""

from __future__ import annotations

from collections.abc import Callable

import keyboard


class HotkeyManager:
    def __init__(self):
        self._registered = False

    def register_hotkeys(
        self,
        show_answer_callback: Callable[[], None],
        screenshot_callback: Callable[[], None],
        toggle_overlay_callback: Callable[[], None],
    ) -> None:
        if self._registered:
            return
        keyboard.add_hotkey("ctrl+enter", show_answer_callback)
        keyboard.add_hotkey("f2", screenshot_callback)
        keyboard.add_hotkey("ctrl+shift+h", toggle_overlay_callback)
        self._registered = True

    def unregister_all(self) -> None:
        keyboard.unhook_all_hotkeys()
        self._registered = False
