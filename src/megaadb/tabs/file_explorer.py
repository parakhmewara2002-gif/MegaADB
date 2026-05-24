"""File Explorer tab (original v7.0 'Files' tab) — sidebar shortcuts + tree + action bar.

Helpers (_go_up, _navigate, _refresh_files, _pull_selected, _push_file, etc.)
live in main MegaADB and resolve via MRO.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, ACCENT,
    GREEN, SUBTEXT, TEXT,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class FileExplorerTabMixin(TabMixinBase):
    """Adds the '📁 Files' tab to MegaADB."""

    def _tab_file_explorer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📁 Files")

        # Path bar
        pb = tk.Frame(frame, bg=BG3, pady=5)
        pb.pack(fill="x", padx=4, pady=(4,0))
        self._btn(pb, "⬆ Up", self._go_up).pack(side="left", padx=3)
        self._btn(pb, "🏠", lambda: self._navigate("/sdcard")).pack(side="left", padx=2)
        self._btn(pb, "🔄", self._refresh_files).pack(side="left", padx=2)
        self._btn(pb, "📸 Screenshot", self._take_screenshot, "P.TButton").pack(side="left", padx=2)
        self._btn(pb, "📂 Open in PC", self._open_in_pc).pack(side="left", padx=2)

        pe, self.path_var = self._entry(pb, self.path_var, width=55)
        pe.pack(side="left", padx=8, ipady=4, fill="x", expand=True)
        pe.bind("<Return>", lambda e: self._navigate(self.path_var.get()))
        self._btn(pb, "Go →", lambda: self._navigate(self.path_var.get())).pack(side="left", padx=4)

        # Body
        body = tk.Frame(frame, bg=BG)
        body.pack(fill="both", expand=True, padx=4, pady=4)

        # Sidebar shortcuts
        sb = tk.Frame(body, bg=BG3, width=155)
        sb.pack(side="left", fill="y", padx=(0,4))
        sb.pack_propagate(False)
        tk.Label(sb, text="📌 Quick Access", bg=BG3, fg=GREEN, font=FONT_B).pack(pady=8)
        shorts = [
            ("📱 /sdcard", "/sdcard"), ("💬 WhatsApp", "/sdcard/Android/media/com.whatsapp/WhatsApp"),
            ("💼 WA Biz", "/sdcard/Android/media/com.whatsapp.w4b/WhatsApp Business"),
            ("📷 DCIM", "/sdcard/DCIM"), ("🖼 Pictures", "/sdcard/Pictures"),
            ("🎵 Music", "/sdcard/Music"), ("📥 Downloads", "/sdcard/Download"),
            ("🎬 Movies", "/sdcard/Movies"), ("🤖 Android", "/sdcard/Android"),
            ("📦 APKs", "/sdcard/Download"), ("🗂 Documents", "/sdcard/Documents"),
            ("💾 Root /", "/"), ("⚙ System", "/system"), ("💿 Data", "/data"),
        ]
        for name, path in shorts:
            tk.Button(sb, text=name, bg=BG3, fg=TEXT, font=("Consolas",8), relief="flat",
                     anchor="w", command=lambda p=path: self._navigate(p),
                     activebackground=ACCENT, activeforeground=GREEN
                     ).pack(fill="x", padx=4, pady=1, ipady=3)

        # File tree
        tf, self.file_tree = self._make_tree(body,
            ("Name","Type","Size","Date","Permissions"),
            (320, 90, 90, 130, 120))
        tf.pack(side="left", fill="both", expand=True)
        self.file_tree.bind("<Double-1>", self._file_dbl_click)
        self.file_tree.bind("<Button-3>", self._file_ctx)

        # Action bar
        ab = tk.Frame(frame, bg="#070712", pady=5)
        ab.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("⬇ Pull", self._pull_selected, "G.TButton"),
            ("⬆ Push", self._push_file, "B.TButton"),
            ("🗑 Delete", self._delete_selected, "R.TButton"),
            ("📁 New Folder", self._create_folder, "TButton"),
            ("✏ Rename", self._rename_item, "TButton"),
            ("📋 Copy Path", self._copy_path, "TButton"),
            ("🔍 Search", self._search_files, "Y.TButton"),
            ("📊 Disk Usage", self._disk_usage, "O.TButton"),
            ("🗜 Zip", self._zip_selected, "P.TButton"),
            ("📝 View File", self._view_file, "TButton"),
        ]:
            self._btn(ab, txt, cmd, sty).pack(side="left", padx=2)

        self.file_info_var = tk.StringVar(value="Ready")
        tk.Label(ab, textvariable=self.file_info_var, bg="#070712", fg=SUBTEXT, font=("Consolas",8)).pack(side="right", padx=10)
