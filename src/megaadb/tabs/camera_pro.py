"""Camera Pro tab — manual camera control, torch, strobe, HAL info.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, ENTRY_BG, BLUE, GREEN, YELLOW, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class CameraProTabMixin(TabMixinBase):
    """Adds the '📷 Camera Pro' tab to MegaADB."""

    def _tab_camera_pro(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📷 Camera Pro")
        tk.Label(frame, text="📷 Camera Pro — Manual control + HAL info",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        c1 = tk.Frame(frame, bg=BG3, pady=4); c1.pack(fill="x", padx=10, pady=4)
        self._btn(c1, "📸 Open camera app",
                  lambda: self._adb(["shell", "am", "start", "-a", "android.media.action.STILL_IMAGE_CAMERA"]),
                  "G.TButton").pack(side="left", padx=2)
        self._btn(c1, "🎥 Open video",
                  lambda: self._adb(["shell", "am", "start", "-a", "android.media.action.VIDEO_CAMERA"]),
                  "B.TButton").pack(side="left", padx=2)
        self._btn(c1, "📸 Snap (volume up)",
                  lambda: self._adb(["shell", "input", "keyevent", "KEYCODE_VOLUME_UP"]),
                  "P.TButton").pack(side="left", padx=2)
        self._btn(c1, "🔦 Torch ON", lambda: self._cp_torch(True), "Y.TButton").pack(side="left", padx=2)
        self._btn(c1, "🔦 Torch OFF", lambda: self._cp_torch(False), "R.TButton").pack(side="left", padx=2)

        c2 = tk.Frame(frame, bg=BG3, pady=4); c2.pack(fill="x", padx=10, pady=4)
        self._btn(c2, "📋 Camera HAL info", lambda: self._cp_hal_info(), "G.TButton").pack(side="left", padx=2)
        self._btn(c2, "📊 Camera2 char dump", lambda: self._cp_char_dump(), "B.TButton").pack(side="left", padx=2)
        self._btn(c2, "📁 List camera apps", lambda: self._cp_list_camera_apps(), "P.TButton").pack(side="left", padx=2)

        c3 = tk.Frame(frame, bg=BG3, pady=4); c3.pack(fill="x", padx=10, pady=4)
        tk.Label(c3, text="🔦 Strobe (ms ON/OFF):", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.cp_strobe = tk.StringVar(value="100")
        tk.Entry(c3, textvariable=self.cp_strobe, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=6).pack(side="left", padx=2)
        self._btn(c3, "▶ Strobe 5s", lambda: self._cp_strobe_start(), "Y.TButton").pack(side="left", padx=2)

        lf, self.cp_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _cp_torch(self, on):
        if on:
            self._adb(["shell", "cmd", "torch", "on"], timeout=8)
            self._adb(["shell", "service", "call", "statusbar", "2"], timeout=8)
        else:
            self._adb(["shell", "cmd", "torch", "off"], timeout=8)
        self._log(self.cp_log, f"🔦 Torch {'ON' if on else 'OFF'}\n", YELLOW if on else SUBTEXT)

    def _cp_hal_info(self):
        out, _, _ = self._adb(["shell", "getprop", "|", "grep", "-i", "camera"], timeout=10)
        self._show_popup("📋 Camera HAL props", out or "(empty)")

    def _cp_char_dump(self):
        out, _, _ = self._adb(["shell", "dumpsys", "media.camera"], timeout=20)
        self._show_popup("📊 Camera characteristics", (out or "")[:8000])

    def _cp_list_camera_apps(self):
        out, _, _ = self._adb(
            ["shell", "pm", "query-activities", "-a", "android.media.action.STILL_IMAGE_CAMERA"], timeout=15)
        self._show_popup("📁 Camera apps", out or "(empty)")

    def _cp_strobe_start(self):
        try:
            ms = int(self.cp_strobe.get())
        except Exception:
            ms = 100

        def _do():
            self._log(self.cp_log, f"🔦 Strobe {ms}ms x 5s\n", YELLOW)
            end = time.time() + 5
            while time.time() < end:
                self._adb(["shell", "cmd", "torch", "on"], timeout=3)
                time.sleep(ms / 1000.0)
                self._adb(["shell", "cmd", "torch", "off"], timeout=3)
                time.sleep(ms / 1000.0)
        threading.Thread(target=_do, daemon=True).start()
