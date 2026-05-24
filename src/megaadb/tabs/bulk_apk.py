"""Bulk APK Installer tab — multi-APK queue + install all.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_PATH,
    BG, BG2, BG3,
    GREEN, ORANGE, RED, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class BulkApkTabMixin(TabMixinBase):
    """Adds the '📦 Bulk Install' tab to MegaADB."""

    def _tab_bulk_apk(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📦 Bulk Install")
        tk.Label(frame, text="📦 Bulk APK Installer", bg=BG, fg=ORANGE, font=FONT_BIG).pack(pady=(8,4))

        top = tk.Frame(frame, bg=BG3, padx=10, pady=6)
        top.pack(fill="x", padx=8, pady=4)
        for txt, cmd, sty in [
            ("➕ Add APKs", self._bulk_add_apks, "G.TButton"),
            ("🗑 Remove Selected", self._bulk_remove, "R.TButton"),
            ("🗑 Clear All", self._bulk_clear, "TButton"),
            ("🚀 Install All", self._bulk_install_all, "G.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=3)

        self.bulk_reinstall_var = tk.BooleanVar(value=True)
        tk.Checkbutton(top, text="Reinstall (-r)", variable=self.bulk_reinstall_var,
                       bg=BG3, fg=TEXT, font=FONT, selectcolor=BG2,
                       activebackground=BG3).pack(side="left", padx=8)
        self.bulk_downgrade_var = tk.BooleanVar(value=False)
        tk.Checkbutton(top, text="Allow downgrade (-d)", variable=self.bulk_downgrade_var,
                       bg=BG3, fg=TEXT, font=FONT, selectcolor=BG2,
                       activebackground=BG3).pack(side="left", padx=4)

        cols = ("APK File", "Size", "Status")
        tf, self.bulk_tree = self._make_tree(frame, cols, [380, 80, 100], height=14)
        tf.pack(fill="both", expand=True, padx=8, pady=4)
        self.bulk_apk_list = []

        prog_f = tk.Frame(frame, bg=BG)
        prog_f.pack(fill="x", padx=8, pady=2)
        self.bulk_prog_var = tk.StringVar(value="Ready")
        tk.Label(prog_f, textvariable=self.bulk_prog_var, bg=BG, fg=GREEN, font=FONT_B).pack(side="left")

        lf, self.bulk_log = self._log_widget(frame)
        lf.pack(fill="x", padx=8, pady=4)

    def _bulk_add_apks(self):
        files = filedialog.askopenfilenames(
            title="Select APK files",
            filetypes=[("APK files", "*.apk"), ("All files", "*.*")],
            parent=self.root)
        for f in files:
            if f not in self.bulk_apk_list:
                self.bulk_apk_list.append(f)
        self._bulk_refresh_tree()

    def _bulk_refresh_tree(self):
        self.bulk_tree.delete(*self.bulk_tree.get_children())
        for apk in self.bulk_apk_list:
            try:
                size = f"{os.path.getsize(apk)/1_048_576:.1f} MB"
            except Exception:
                size = "?"
            self.bulk_tree.insert("", "end", values=(os.path.basename(apk), size, "⏳ Pending"))

    def _bulk_remove(self):
        sel = self.bulk_tree.selection()
        for s in sel:
            idx = self.bulk_tree.index(s)
            if 0 <= idx < len(self.bulk_apk_list):
                self.bulk_apk_list.pop(idx)
        self._bulk_refresh_tree()

    def _bulk_clear(self):
        self.bulk_apk_list.clear()
        self._bulk_refresh_tree()

    def _bulk_install_all(self):
        if not self.bulk_apk_list:
            messagebox.showwarning("⚠️", "Pehle APK files add karo!", parent=self.root)
            return
        dev = self._dev()
        if not dev:
            return
        def _do():
            self._start_prog()
            total = len(self.bulk_apk_list)
            ok = 0
            fail = 0
            cmd_flags = []
            if self.bulk_reinstall_var.get(): cmd_flags.append("-r")
            if self.bulk_downgrade_var.get(): cmd_flags.append("-d")
            items = list(self.bulk_tree.get_children())
            for i, apk in enumerate(self.bulk_apk_list):
                name = os.path.basename(apk)
                self.bulk_prog_var.set(f"Installing {i+1}/{total}: {name}")
                self._log(self.bulk_log, f"📦 [{i+1}/{total}] {name}...\n", YELLOW)
                r = subprocess.run(
                    [ADB_PATH, "-s", dev, "install"] + cmd_flags + [apk],
                    capture_output=True, text=True, timeout=120,
                        creationflags=NO_WINDOW)
                success = r.returncode == 0 and "Success" in r.stdout
                status = "✅ OK" if success else "❌ FAIL"
                if success: ok += 1
                else: fail += 1
                msg = f"  → {status}: {r.stdout.strip() or r.stderr.strip()[:60]}\n"
                self._log(self.bulk_log, msg, SUCCESS if success else RED)
                if i < len(items):
                    item = items[i]
                    self.root.after(0, lambda it=item, st=status: self.bulk_tree.set(it, "Status", st))
            summary = f"\n✅ Done! {ok} installed, {fail} failed out of {total}\n"
            self._log(self.bulk_log, summary, SUCCESS)
            self.bulk_prog_var.set(f"Done: {ok}/{total} installed")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
