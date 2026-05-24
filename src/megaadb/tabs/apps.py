"""Apps tab (original v7.0 'App Manager') — install/uninstall/launch/disable apps.

Helpers (_load_apps, _filter_apps, _extract_apk, etc.) live in main MegaADB.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG3,
    GREEN, SUBTEXT,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AppsTabMixin(TabMixinBase):
    """Adds the '📦 Apps' tab to MegaADB."""

    def _tab_apps(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📦 Apps")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        tk.Label(top, text="📦 App Manager", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=8)
        self._btn(top, "🔄 Load All", self._load_apps, "B.TButton").pack(side="left", padx=4)
        self._btn(top, "👤 User Only", lambda: self._load_apps(user_only=True), "G.TButton").pack(side="left", padx=2)
        self._btn(top, "⚙ System Only", lambda: self._load_apps(system=True)).pack(side="left", padx=2)
        self._btn(top, "🚫 Disabled", lambda: self._load_apps(disabled=True)).pack(side="left", padx=2)
        tk.Label(top, text="🔍", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(15,2))
        self.app_filter_var = tk.StringVar()
        fe, _ = self._entry(top, self.app_filter_var, width=25)
        fe.pack(side="left", ipady=3)
        fe.bind("<KeyRelease>", lambda e: self._filter_apps())

        tf, self.app_tree = self._make_tree(frame,
            ("Package","Type","Version","Size","Install Date"),
            (290, 80, 100, 80, 140))
        tf.pack(fill="both", expand=True, padx=4, pady=4)
        self.app_tree.bind("<Button-3>", self._app_ctx)

        ab = tk.Frame(frame, bg="#070712", pady=5)
        ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Extract APK", self._extract_apk, "G.TButton"),
            ("⬆ Install APK", self._install_apk, "B.TButton"),
            ("🗑 Uninstall", self._uninstall_app, "R.TButton"),
            ("🚀 Launch", self._launch_app, "TButton"),
            ("🛑 Force Stop", self._force_stop, "R.TButton"),
            ("🧹 Clear Data", self._clear_data, "Y.TButton"),
            ("🔒 Disable", self._disable_app, "O.TButton"),
            ("🔓 Enable", self._enable_app, "G.TButton"),
            ("📋 App Info", self._show_app_info, "TButton"),
            ("🔄 Kill All BG", self._kill_background, "R.TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=2)
        self.app_count_var = tk.StringVar(value="0 apps")
        tk.Label(ab, textvariable=self.app_count_var, bg="#070712", fg=SUBTEXT, font=("Consolas",8)).pack(side="right", padx=10)
