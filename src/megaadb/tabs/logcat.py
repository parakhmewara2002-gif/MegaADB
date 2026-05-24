"""Logcat tab — live logcat viewer with level filter + smart filter presets.

All helpers (_start_logcat, _stop_logcat, _clear_logcat, _save_logcat,
_filter_logcat, _apply_logcat_filter, _logcat_thread, _append_logcat,
_toggle_logcat_scroll, _clear_device_log) stay in main MegaADB.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3,
    BLUE, RED, SUBTEXT, SUCCESS, TEXT, WARNING, YELLOW,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class LogcatTabMixin(TabMixinBase):
    """Adds the '📋 Logcat' tab to MegaADB."""

    def _tab_logcat(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📋 Logcat")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        self._btn(top, "▶ Start Logcat", self._start_logcat, "G.TButton").pack(side="left", padx=2)
        self._btn(top, "⏹ Stop Logcat", self._stop_logcat, "R.TButton").pack(side="left", padx=2)
        self._btn(top, "🗑 Clear Log", self._clear_logcat, "Y.TButton").pack(side="left", padx=2)
        self._btn(top, "💾 Save Log", self._save_logcat, "B.TButton").pack(side="left", padx=2)
        self._btn(top, "🔍 Filter App", self._filter_logcat, "TButton").pack(side="left", padx=2)
        self._btn(top, "❌ Clear Device Log", self._clear_device_log, "R.TButton").pack(side="left", padx=2)
        # Phase 4: auto-scroll toggle
        self._logcat_scroll_btn_var = tk.StringVar(value="⏸ Pause Scroll")
        self._btn(top, "", self._toggle_logcat_scroll, "B.TButton",
                  textvariable=self._logcat_scroll_btn_var).pack(side="left", padx=2)
        tk.Label(top, text="Level:", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,3))
        self.log_level = ttk.Combobox(top, values=["V","D","I","W","E","F","S"], width=4, state="readonly")
        self.log_level.set("I")
        self.log_level.pack(side="left")
        tk.Label(top, text="Filter:", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,3))
        self.log_filter_var = tk.StringVar()
        fe, _ = self._entry(top, self.log_filter_var, width=20)
        fe.pack(side="left", ipady=3)

        # Phase 3: Smart Filter Presets
        preset_row = tk.Frame(frame, bg=BG, pady=2)
        preset_row.pack(fill="x", padx=4)
        tk.Label(preset_row, text="⚡ Presets:", bg=BG, fg=YELLOW, font=FONT_B).pack(side="left", padx=6)
        presets = [
            ("💥 Crashes", "FATAL|AndroidRuntime|E/"),
            ("🐌 ANR", "ANR|Not responding|Input event"),
            ("🌐 Network", "ConnectivityService|NetworkAgent|WifiManager"),
            ("🔋 Battery", "BatteryService|BatteryStats|PowerManager"),
            ("🔐 Security", "SELinux|keystore|avc:|permission"),
            ("📱 Activity", "ActivityManager|WindowManager"),
        ]
        for label, pattern in presets:
            tk.Button(preset_row, text=label, bg=BG3, fg=TEXT, font=("Consolas",7),
                     relief="flat", padx=4, pady=1, activebackground=BLUE,
                     command=lambda p=pattern: [self.log_filter_var.set(p), self._apply_logcat_filter()]
                     ).pack(side="left", padx=2)

        self.logcat_text = tk.Text(frame, bg="#07070f", fg=SUCCESS, font=("Consolas",8),
                                   relief="flat", state="disabled", wrap="none")
        sy = ttk.Scrollbar(frame, orient="vertical", command=self.logcat_text.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=self.logcat_text.xview)
        self.logcat_text.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        self.logcat_text.pack(side="top", fill="both", expand=True, padx=4, pady=4)
        sx.pack(side="bottom", fill="x", padx=4)
        sy.pack(side="right", fill="y")

        # Color tags
        self.logcat_text.tag_configure("E", foreground=RED)
        self.logcat_text.tag_configure("W", foreground=WARNING)
        self.logcat_text.tag_configure("I", foreground=SUCCESS)
        self.logcat_text.tag_configure("D", foreground=TEXT)
        self.logcat_text.tag_configure("V", foreground=SUBTEXT)
