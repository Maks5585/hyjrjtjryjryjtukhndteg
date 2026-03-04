"""Overlay window for displaying AI hints.

This module intentionally avoids stealth/evasion techniques and is meant for
transparent on-screen practice assistance.
"""

from __future__ import annotations

import platform
import tkinter as tk
from tkinter import ttk


class StealthOverlay:
    def __init__(self):
        self.window: tk.Toplevel | None = None
        self.text_widget: tk.Text | None = None
        self._visible = True

    def create_window(self, root: tk.Tk) -> None:
        self.window = tk.Toplevel(root)
        self.window.title("GhostGPT Overlay")
        self.window.attributes("-topmost", True)
        self.window.attributes("-alpha", 0.9)
        self.window.geometry(self._default_geometry(root))
        self.window.configure(bg="#12131A")

        frame = ttk.Frame(self.window, padding=8)
        frame.pack(fill="both", expand=True)

        self.text_widget = tk.Text(
            frame,
            wrap="word",
            bg="#1B1D26",
            fg="#D9E3FF",
            insertbackground="#D9E3FF",
            relief="flat",
            font=("Segoe UI", 11),
            height=12,
            width=48,
        )
        self.text_widget.pack(fill="both", expand=True)
        self.text_widget.insert("1.0", "GhostGPT ready. Waiting for question…")
        self.text_widget.configure(state="disabled")

        if platform.system().lower() == "windows":
            # Keep tool-like behavior without implementing stealth/capture bypass.
            self.window.wm_attributes("-toolwindow", True)

    def _default_geometry(self, root: tk.Tk) -> str:
        root.update_idletasks()
        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        width, height = 540, 260
        x = max(0, screen_w - width - 24)
        y = max(0, screen_h - height - 72)
        return f"{width}x{height}+{x}+{y}"

    def show_answer(self, text: str) -> None:
        if not self.text_widget:
            return
        self.text_widget.configure(state="normal")
        self.text_widget.delete("1.0", "end")
        self.text_widget.insert("1.0", text)
        self.text_widget.configure(state="disabled")

    def hide(self) -> None:
        if self.window:
            self.window.withdraw()
            self._visible = False

    def show(self) -> None:
        if self.window:
            self.window.deiconify()
            self._visible = True

    def toggle(self) -> None:
        if self._visible:
            self.hide()
        else:
            self.show()
