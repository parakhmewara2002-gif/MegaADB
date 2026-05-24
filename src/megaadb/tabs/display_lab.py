"""Display Lab tab — DPI / refresh / color / resolution controls.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, PANEL, BLUE, GREEN, ENTRY_BG, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class DisplayLabTabMixin(TabMixinBase):
    """Adds the '🖥 Display Lab' tab to MegaADB."""

    def _tab_display_lab(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🖥 Display Lab")
        tk.Label(frame, text="🖥 Display Lab — DPI / Refresh / Color",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        d1 = tk.Frame(frame, bg=PANEL, padx=10, pady=6); d1.pack(fill="x", padx=10, pady=4)
        tk.Label(d1, text="📏 DPI:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.dl_dpi = tk.StringVar(value="420")
        tk.Entry(d1, textvariable=self.dl_dpi, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=6).pack(side="left", padx=2)
        self._btn(d1, "Apply DPI", lambda: self._dl_set_dpi(), "G.TButton").pack(side="left", padx=2)
        self._btn(d1, "Reset DPI", lambda: self._adb(["shell", "wm", "density", "reset"], 10), "Y.TButton").pack(side="left", padx=2)
        self._btn(d1, "Show current", lambda: self._dl_show_dpi(), "B.TButton").pack(side="left", padx=2)

        d2 = tk.Frame(frame, bg=PANEL, padx=10, pady=6); d2.pack(fill="x", padx=10, pady=4)
        tk.Label(d2, text="🔄 Refresh rate:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        for hz in (60, 90, 120, 144):
            self._btn(d2, f"{hz}Hz", lambda h=hz: self._dl_set_refresh(h), "B.TButton").pack(side="left", padx=2)
        self._btn(d2, "Show modes", lambda: self._dl_show_modes(), "G.TButton").pack(side="left", padx=2)

        d3 = tk.Frame(frame, bg=PANEL, padx=10, pady=6); d3.pack(fill="x", padx=10, pady=4)
        tk.Label(d3, text="🎨 Color:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self._btn(d3, "Night mode ON",
                  lambda: self._adb(["shell", "cmd", "uimode", "night", "yes"]), "Y.TButton").pack(side="left", padx=2)
        self._btn(d3, "Night mode OFF",
                  lambda: self._adb(["shell", "cmd", "uimode", "night", "no"]), "B.TButton").pack(side="left", padx=2)
        self._btn(d3, "Grayscale ON",
                  lambda: self._adb(["shell", "settings", "put", "secure", "accessibility_display_daltonizer_enabled", "1"]),
                  "R.TButton").pack(side="left", padx=2)
        self._btn(d3, "Grayscale OFF",
                  lambda: self._adb(["shell", "settings", "put", "secure", "accessibility_display_daltonizer_enabled", "0"]),
                  "G.TButton").pack(side="left", padx=2)

        d4 = tk.Frame(frame, bg=PANEL, padx=10, pady=6); d4.pack(fill="x", padx=10, pady=4)
        tk.Label(d4, text="📐 Resolution:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.dl_res = tk.StringVar(value="1080x2400")
        tk.Entry(d4, textvariable=self.dl_res, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=14).pack(side="left", padx=2)
        self._btn(d4, "Apply", lambda: self._dl_set_res(), "G.TButton").pack(side="left", padx=2)
        self._btn(d4, "Reset", lambda: self._adb(["shell", "wm", "size", "reset"]), "Y.TButton").pack(side="left", padx=2)

        lf, self.dl_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _dl_set_dpi(self):
        d = self.dl_dpi.get().strip()
        if d.isdigit():
            self._adb(["shell", "wm", "density", d], timeout=8)
            self._log(self.dl_log, f"📏 DPI → {d}\n", GREEN)

    def _dl_show_dpi(self):
        out, _, _ = self._adb(["shell", "wm", "density"], timeout=8)
        self._log(self.dl_log, out + "\n", BLUE)

    def _dl_set_refresh(self, hz):
        self._adb(["shell", "settings", "put", "system", "peak_refresh_rate", str(hz)], timeout=8)
        self._adb(["shell", "settings", "put", "system", "min_refresh_rate", str(hz)], timeout=8)
        self._log(self.dl_log, f"🔄 Refresh → {hz}Hz\n", GREEN)

    def _dl_show_modes(self):
        out, _, _ = self._adb(["shell", "dumpsys", "display", "|", "grep", "-i", "mode\\|fps\\|hz"], timeout=10)
        self._show_popup("🔄 Display modes", out or "(empty)")

    def _dl_set_res(self):
        r = self.dl_res.get().strip()
        if "x" in r:
            self._adb(["shell", "wm", "size", r], timeout=8)
            self._log(self.dl_log, f"📐 Resolution → {r}\n", GREEN)
