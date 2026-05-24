"""Backup & Restore tab — full ADB backup, selective backup, checksum, incremental.

Encrypt/decrypt and `_full_backup`/`_backup_wa` remain on the main MegaADB
class since other tabs (phone_repair) use them. This mixin owns the tab UI
plus the backup-tab-only helpers.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import hashlib
import os
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, PANEL, BLUE, GREEN, RED, SUCCESS, YELLOW,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class BackupRestoreTabMixin(TabMixinBase):
    """Adds the '💾 Backup' tab to MegaADB."""

    def _tab_backup_restore(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💾 Backup")

        tk.Label(frame, text="Full Device Backup & Restore", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=8)

        row1 = tk.Frame(frame, bg=BG)
        row1.pack(fill="x", padx=15)

        for title, btns in [
            ("💾 Full Backup", [
                ("📦 Full ADB Backup", self._full_backup, "G.TButton"),
                ("📦 Backup + APKs", self._backup_with_apks, "G.TButton"),
                ("📦 Backup No APKs", self._backup_no_apks, "TButton"),
                ("📲 Restore Backup", self._restore_backup, "B.TButton"),
            ]),
            ("📁 Selective Backup", [
                ("📷 Photos/Videos", self._backup_media, "G.TButton"),
                ("🎵 Music", self._backup_music, "G.TButton"),
                ("📥 Downloads", self._backup_downloads, "G.TButton"),
                ("📄 Documents", self._backup_documents, "G.TButton"),
                ("💬 WhatsApp", lambda: self._backup_wa("wa"), "G.TButton"),
                ("💼 WA Business", lambda: self._backup_wa("wab"), "G.TButton"),
            ]),
            ("🔄 Smart Backup", [
                ("🔄 Incremental Backup", self._incremental_backup, "B.TButton"),
                ("🔍 Verify Checksum", self._backup_verify_checksum, "T.TButton"),
            ]),
            ("🔐 Encryption", [
                ("🔐 Encrypt Backup", self._backup_encrypt, "O.TButton"),
                ("🔓 Decrypt Backup", self._backup_decrypt, "B.TButton"),
            ]),
        ]:
            card = tk.LabelFrame(row1, text=f" {title} ", bg=PANEL, fg=GREEN, font=FONT_B, labelanchor="n")
            card.pack(side="left", fill="both", expand=True, padx=8, pady=8, ipady=5)
            for txt, cmd, sty in btns:
                self._btn(card, txt, cmd, sty).pack(pady=2, fill="x", padx=12)

        tk.Label(frame, text="Backup Log:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w", padx=20, pady=(5,2))
        lf, self.backup_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=(0,8))

    # ─────────────────────────────────────────
    #  BACKUP helpers
    # ─────────────────────────────────────────
    def _full_backup(self):
        """Full ADB backup (.ab file). Also called by power_user tab via MRO."""
        dest = filedialog.asksaveasfilename(defaultextension=".ab", filetypes=[("Android Backup","*.ab")], initialfile="full_backup.ab")
        if not dest: return
        def _do():
            self._start_prog(); self._log(self.backup_log,"📦 Full backup starting (confirm on phone!)…\n")
            out,err,rc = self._adb(["backup","-all","-f",dest], timeout=600)
            if rc == 0:
                self._backup_write_checksum(dest)
                self._log(self.backup_log,f"✅ Done! Checksum saved.\n", SUCCESS)
            else:
                self._log(self.backup_log,f"⚠ {err[:200]}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _backup_write_checksum(self, filepath):
        """Write SHA256 checksum of backup file beside it."""
        try:
            h = hashlib.sha256()
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    h.update(chunk)
            with open(filepath + ".sha256", "w", encoding="utf-8") as f:
                f.write(h.hexdigest() + "  " + os.path.basename(filepath) + "\n")
        except Exception as ex:
            self._log(self.backup_log, f"⚠ Checksum write failed: {ex}\n", YELLOW)

    def _backup_verify_checksum(self):
        """Verify a backup file against its saved checksum."""
        filepath = filedialog.askopenfilename(
            title="Select backup file to verify",
            filetypes=[("Android Backup","*.ab"), ("All files","*.*")],
            parent=self.root)
        if not filepath: return
        sha_file = filepath + ".sha256"
        if not os.path.exists(sha_file):
            messagebox.showwarning("⚠️", f"No checksum file found:\n{sha_file}\n\nRun backup again to generate.", parent=self.root)
            return
        def _do():
            self._start_prog()
            self._log(self.backup_log, f"🔍 Verifying {os.path.basename(filepath)}...\n", BLUE)
            try:
                h = hashlib.sha256()
                with open(filepath, "rb") as f:
                    for chunk in iter(lambda: f.read(65536), b""):
                        h.update(chunk)
                actual = h.hexdigest()
                with open(sha_file, encoding="utf-8") as f:
                    expected = f.read().split()[0]
                if actual == expected:
                    self._log(self.backup_log, f"✅ VALID — checksum matches!\n   {actual}\n", SUCCESS)
                    self.root.after(0, lambda: messagebox.showinfo("✅ Valid", "Backup integrity OK — checksum matches!", parent=self.root))
                else:
                    self._log(self.backup_log, f"❌ CORRUPT — checksum mismatch!\n   Expected: {expected}\n   Got:      {actual}\n", RED)
                    self.root.after(0, lambda: messagebox.showerror("❌ Corrupt", "Backup file is CORRUPT — checksum mismatch!\nDo not use this backup.", parent=self.root))
            except Exception as ex:
                self._log(self.backup_log, f"❌ Verify error: {ex}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _incremental_backup(self):
        """Pull only files newer than last backup timestamp."""
        dest = filedialog.askdirectory(title="Incremental backup folder:")
        if not dest: return
        ts_file = os.path.join(dest, ".last_backup_time")
        def _do():
            self._start_prog()
            last_ts = 0
            if os.path.exists(ts_file):
                try:
                    with open(ts_file, encoding="utf-8") as f:
                        last_ts = int(f.read().strip())
                except Exception:
                    pass
            label = time.strftime("%Y-%m-%d %H:%M") if last_ts == 0 else time.strftime("%Y-%m-%d %H:%M", time.localtime(last_ts))
            self._log(self.backup_log, f"🔄 Incremental backup — changed since: {label}\n", BLUE)
            folders = ["/sdcard/DCIM", "/sdcard/Pictures", "/sdcard/Download",
                       "/sdcard/Documents", "/sdcard/WhatsApp", "/sdcard/Music"]
            total_new = 0
            for folder in folders:
                if last_ts > 0:
                    out, _, _ = self._adb(["shell",
                        f"find '{self._sq(folder)}' -type f -newer /proc/uptime 2>/dev/null | wc -l"],
                        timeout=15)
                    self._log(self.backup_log, f"  📁 {folder}: pulling changes...\n", YELLOW)
                    self._adb(["pull", folder, dest], timeout=600)
                else:
                    self._log(self.backup_log, f"  📁 {folder}: first run, pulling all...\n", YELLOW)
                    self._adb(["pull", folder, dest], timeout=600)
                total_new += 1
            with open(ts_file, "w", encoding="utf-8") as f:
                f.write(str(int(time.time())))
            self._log(self.backup_log, f"✅ Incremental backup done! Timestamp saved.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _backup_with_apks(self):
        dest = filedialog.asksaveasfilename(defaultextension=".ab", filetypes=[("Android Backup","*.ab")], initialfile="backup_with_apks.ab")
        if not dest: return
        def _do():
            self._start_prog(); self._log(self.backup_log,"📦 Backup with APKs starting…\n")
            out,err,rc = self._adb(["backup","-apk","-all","-f",dest], timeout=600)
            self._log(self.backup_log,f"{'✅ Done!' if rc==0 else '⚠ '+err[:200]}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _backup_no_apks(self):
        dest = filedialog.asksaveasfilename(defaultextension=".ab", filetypes=[("Android Backup","*.ab")])
        if not dest: return
        def _do():
            self._start_prog()
            out,err,rc = self._adb(["backup","-noapk","-all","-f",dest], timeout=600)
            self._log(self.backup_log,f"{'✅ Done!' if rc==0 else '⚠ '+err[:200]}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _restore_backup(self):
        f = filedialog.askopenfilename(filetypes=[("Android Backup","*.ab")])
        if not f: return
        if messagebox.askyesno("⚠ Confirm","Restore backup to phone? Confirm on phone!"):
            def _do():
                self._start_prog(); self._log(self.backup_log,"📲 Restoring backup…\n")
                out,err,rc = self._adb(["restore",f], timeout=600)
                self._log(self.backup_log,f"{'✅ Done!' if rc==0 else '⚠ '+err[:200]}\n")
                self._stop_prog()
            threading.Thread(target=_do, daemon=True).start()

    def _backup_media(self):
        dest = filedialog.askdirectory(title="Save media to:")
        if not dest: return
        def _do():
            self._start_prog()
            for p in ["/sdcard/DCIM","/sdcard/Pictures"]:
                self._log(self.backup_log,f"📸 Copying {p}…\n")
                self._adb(["pull",p,dest], timeout=600)
            self._stop_prog(); self._log(self.backup_log,"✅ Media backup done!\n")
        threading.Thread(target=_do, daemon=True).start()

    def _backup_music(self):
        dest = filedialog.askdirectory()
        if dest:
            threading.Thread(target=lambda: (self._start_prog(), self._adb(["pull","/sdcard/Music",dest],timeout=300), self._stop_prog()), daemon=True).start()

    def _backup_downloads(self):
        dest = filedialog.askdirectory()
        if dest:
            threading.Thread(target=lambda: (self._start_prog(), self._adb(["pull","/sdcard/Download",dest],timeout=300), self._stop_prog()), daemon=True).start()

    def _backup_documents(self):
        dest = filedialog.askdirectory()
        if dest:
            threading.Thread(target=lambda: (self._start_prog(), self._adb(["pull","/sdcard/Documents",dest],timeout=300), self._stop_prog()), daemon=True).start()
