"""WhatsApp tab — WhatsApp + WA Business backup/restore.

Owns WA_PATHS class attr + all _wa_* helpers + _change_backup_loc +
_open_backup_folder. backup_restore mixin calls self._backup_wa via MRO.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
Phase 2C: WA helpers consolidated from main into this mixin.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL,
    GREEN, SUBTEXT, SUCCESS, TEXT, WARNING,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class WhatsappTabMixin(TabMixinBase):
    """Adds the '💬 WhatsApp' tab to MegaADB."""

    WA_PATHS = {
        "wa": ["/sdcard/Android/media/com.whatsapp/WhatsApp", "/sdcard/WhatsApp"],
        "wab": ["/sdcard/Android/media/com.whatsapp.w4b/WhatsApp Business",
                "/sdcard/Android/media/com.whatsapp.w4b", "/sdcard/WhatsApp Business"],
    }

    def _tab_whatsapp(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💬 WhatsApp")
        tk.Label(frame, text="WhatsApp & Business Transfer", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)

        cards = tk.Frame(frame, bg=BG)
        cards.pack(fill="x", padx=15)

        for title, key, fg_col in [("💬 WhatsApp","wa",SUCCESS), ("💼 WA Business","wab",WARNING)]:
            card = tk.LabelFrame(cards, text=f" {title} ", bg=PANEL, fg=fg_col, font=FONT_B, labelanchor="n")
            card.pack(side="left", fill="both", expand=True, padx=8, pady=8, ipady=8)
            setattr(self, f"{key}_status", tk.StringVar(value="❓ Not checked"))
            tk.Label(card, textvariable=getattr(self, f"{key}_status"), bg=PANEL, fg=TEXT, font=FONT).pack(pady=5)
            setattr(self, f"{key}_size", tk.StringVar(value="Size: Unknown"))
            tk.Label(card, textvariable=getattr(self, f"{key}_size"), bg=PANEL, fg=SUBTEXT, font=FONT).pack()
            for txt, cmd, sty in [
                ("🔍 Detect", lambda k=key: self._detect_wa(k), "B.TButton"),
                ("💾 Backup to PC", lambda k=key: self._backup_wa(k), "G.TButton"),
                ("📲 Restore to Phone", lambda k=key: self._restore_wa(k), "B.TButton"),
                ("📁 Browse Folder", lambda k=key: self._browse_wa(k), "TButton"),
                ("🗑 Clear WA Cache", lambda k=key: self._clear_wa_cache(k), "R.TButton"),
            ]:
                self._btn(card, txt, cmd, sty).pack(pady=2, fill="x", padx=15)

        # Backup location
        bl = tk.Frame(frame, bg=BG3, pady=8)
        bl.pack(fill="x", padx=15, pady=5)
        tk.Label(bl, text="📁 Backup Folder:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=8)
        self.wa_backup_var = tk.StringVar(value=self.backup_dir)
        tk.Label(bl, textvariable=self.wa_backup_var, bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=5)
        self._btn(bl, "Change", self._change_backup_loc).pack(side="left", padx=8)
        self._btn(bl, "📂 Open", self._open_backup_folder, "G.TButton").pack(side="left")

        # Log
        tk.Label(frame, text="Transfer Log:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w", padx=20, pady=(8,2))
        lf, self.wa_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=(0,8))

    # ── WhatsApp helpers (also called by backup_restore mixin via MRO) ──

    def _find_wa_path(self, key):
        for p in self.WA_PATHS[key]:
            out, _, rc = self._shell(f"ls '{p}' 2>/dev/null")
            if rc==0 and out: return p
        return None

    def _detect_wa(self, key):
        p  = self._find_wa_path(key)
        sv = getattr(self, f"{key}_status", None)
        sz = getattr(self, f"{key}_size",   None)
        if sv is None or sz is None:
            return  # Tab not built yet
        if p:
            sv.set(f"✅ Found: {p}")
            out, _, _ = self._shell(f"du -sh '{p}' 2>/dev/null")
            sz.set(f"Size: {out.split()[0] if out else 'Unknown'}")
            self._log(self.wa_log, f"✅ Found at: {p}\n")
        else:
            sv.set("❌ Not found")
            self._log(self.wa_log, f"❌ {key} not found on device\n")

    def _backup_wa(self, key):
        p = self._find_wa_path(key)
        if not p:
            messagebox.showerror("❌",f"{'WhatsApp' if key=='wa' else 'WA Business'} folder not found!")
            return
        label = "WhatsApp" if key=="wa" else "WhatsApp_Business"
        dest = os.path.join(self.wa_backup_var.get(), label)
        os.makedirs(dest, exist_ok=True)
        self._log(self.wa_log, f"📥 Backing up {label} from {p}…\n")
        def _do():
            self._start_prog()
            out, err, rc = self._adb(["pull", p, dest], timeout=600)
            self._log(self.wa_log, f"{'✅ Done!' if rc==0 else '⚠ Completed with issues'}\n{err[:200] if err else ''}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _restore_wa(self, key):
        label = "WhatsApp" if key=="wa" else "WhatsApp_Business"
        src = os.path.join(self.wa_backup_var.get(), label)
        if not os.path.exists(src):
            return messagebox.showerror("❌",f"Backup not found: {src}\nBackup first!")
        dest = "/sdcard/Android/media/com.whatsapp/" if key=="wa" else "/sdcard/Android/media/com.whatsapp.w4b/"
        if not messagebox.askyesno("Confirm",f"Restore {label} to phone?\nSource: {src}"): return
        def _do():
            self._start_prog()
            self._shell(f"mkdir -p '{dest}'")
            out, err, rc = self._adb(["push", src, dest], timeout=600)
            self._log(self.wa_log, f"{'✅ Restored!' if rc==0 else '⚠ Issues: '+err[:200]}\n")
            self._stop_prog()
            self.root.after(0, lambda: messagebox.showinfo("✅",f"{label} restored! Now install app & restore."))
        threading.Thread(target=_do, daemon=True).start()

    def _browse_wa(self, key):
        p = self._find_wa_path(key)
        if p: self._navigate(p)
        else: messagebox.showwarning("⚠","WhatsApp folder not found!")

    def _clear_wa_cache(self, key):
        pkg = "com.whatsapp" if key=="wa" else "com.whatsapp.w4b"
        if messagebox.askyesno("Confirm",f"Clear cache for {pkg}?"):
            self._shell(f"pm clear {pkg}")
            messagebox.showinfo("✅","Cache cleared!")

    def _change_backup_loc(self):
        p = filedialog.askdirectory()
        if p: self.wa_backup_var.set(p)

    def _open_backup_folder(self):
        p = self.wa_backup_var.get()
        os.makedirs(p, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(p)
        else:
            subprocess.run(["xdg-open", p], check=False)
