"""Terminal tab — ADB shell terminal with quick command buttons + history.

All helpers (_run_term, _append_term, _clear_term, _save_term_log, _hist_up,
_hist_down, _term_add_favorite, _term_show_favorites, _adb_ping_latency,
_show_manufacturer_commands) stay in main MegaADB.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, ACCENT,
    BLUE, GREEN, SUCCESS, TEAL, TEXT,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class TerminalTabMixin(TabMixinBase):
    """Adds the '💻 Terminal' tab to MegaADB."""

    def _tab_terminal(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💻 Terminal")
        tk.Label(frame, text="ADB Shell Terminal", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=8)

        # Quick buttons
        qf = tk.Frame(frame, bg=BG3)
        qf.pack(fill="x", padx=6, pady=4)
        tk.Label(qf, text="Quick:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=6)
        quicks = [
            ("Device Info", "getprop | head -30"),
            ("Storage", "df -h"),
            ("Running Procs", "ps -A | head -30"),
            ("Network", "netstat"),
            ("Env Vars", "env"),
            ("CPU Info", "cat /proc/cpuinfo | head -20"),
            ("Memory", "cat /proc/meminfo"),
            ("Kernel", "uname -a"),
            ("Uptime", "uptime"),
            ("Top", "top -n 1 | head -20"),
            ("Logcat 20", "logcat -d | tail -20"),
            ("Screen Size", "wm size"),
            ("Screen DPI", "wm density"),
            ("IP", "ip addr"),
            ("Route", "ip route"),
            ("WiFi", "dumpsys wifi | head -20"),
            ("Battery", "dumpsys battery"),
            ("All Props", "getprop"),
            ("Installed", "pm list packages"),
            ("Permissions", "pm list permissions"),
        ]
        for name, cmd in quicks:
            tk.Button(qf, text=name, bg=ACCENT, fg=TEXT, font=("Consolas",7), relief="flat",
                     command=lambda c=cmd: self._run_term(f"shell {c}"),
                     activebackground=BLUE, padx=4, pady=2).pack(side="left", padx=2, pady=3)
        # Phase 4: Manufacturer commands
        tk.Button(qf, text="📱 Brand Cmds", bg=TEAL, fg="#000000", font=("Consolas",7,"bold"),
                 relief="flat", command=self._show_manufacturer_commands,
                 activebackground=GREEN, padx=5, pady=2).pack(side="left", padx=4, pady=3)

        self.term_out = tk.Text(frame, bg="#07070f", fg=SUCCESS, font=("Consolas",9),
                               relief="flat", state="disabled", wrap="none")
        sy = ttk.Scrollbar(frame, orient="vertical", command=self.term_out.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=self.term_out.xview)
        self.term_out.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.term_out.pack(fill="both", expand=True, padx=6, pady=4)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")

        inp = tk.Frame(frame, bg="#070712", pady=6)
        inp.pack(fill="x", padx=6, side="bottom")
        tk.Label(inp, text="adb>", bg="#070712", fg=GREEN, font=("Consolas",11,"bold")).pack(side="left", padx=8)
        self.term_input = tk.Entry(inp, bg=PANEL, fg=TEXT, font=("Consolas",10),
                                  insertbackground=GREEN, relief="flat")
        self.term_input.pack(side="left", fill="x", expand=True, padx=6, ipady=5)
        self.term_input.bind("<Return>", lambda e: self._run_term())
        self.term_input.bind("<Up>", self._hist_up)
        self.term_input.bind("<Down>", self._hist_down)
        self._btn(inp, "▶ Run", self._run_term, "G.TButton").pack(side="left", padx=4)
        self._btn(inp, "🗑 Clear", self._clear_term, "R.TButton").pack(side="left", padx=2)
        self._btn(inp, "💾 Save", self._save_term_log).pack(side="left", padx=2)
        self._btn(inp, "⭐ Favorite", self._term_add_favorite, "Y.TButton").pack(side="left", padx=2)
        self._btn(inp, "📋 Favorites", self._term_show_favorites, "B.TButton").pack(side="left", padx=2)
        self._btn(inp, "⏱ Ping ADB", self._adb_ping_latency, "TButton").pack(side="left", padx=2)
