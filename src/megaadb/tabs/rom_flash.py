"""ROM Flash tab — custom ROM flash helper (recovery / sideload / boot.img / cache wipe).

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
    NO_WINDOW, FASTBOOT_PATH,
    BG, BG3, PANEL,
    GREEN, RED, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class RomFlashTabMixin(TabMixinBase):
    """Adds the '💿 ROM Flash' tab to MegaADB."""

    def _tab_rom_flash(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💿 ROM Flash")

        tk.Label(frame, text="💿 Custom ROM Flash Helper", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)
        tk.Label(frame, text="⚠ ALWAYS backup data first! Wrong ROM = brick risk.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,5))

        # File selectors
        files_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=10)
        files_frame.pack(fill="x", padx=15, pady=5)

        self.rom_files = {}
        file_types = [
            ("ROM ZIP", "rom", "*.zip"),
            ("Recovery (TWRP)", "recovery", "*.img"),
            ("Boot.img", "boot", "*.img"),
            ("Magisk APK", "magisk", "*.apk"),
        ]
        for label, key, ftype in file_types:
            row = tk.Frame(files_frame, bg=PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{label}:", bg=PANEL, fg=TEXT, font=FONT, width=18, anchor="w").pack(side="left")
            var = tk.StringVar(value="Not selected")
            self.rom_files[key] = var
            tk.Label(row, textvariable=var, bg=PANEL, fg=SUBTEXT, font=("Consolas",8), width=40, anchor="w").pack(side="left", padx=5)
            self._btn(row, "Browse", lambda k=key, ft=ftype: self._rom_browse(k, ft), "B.TButton").pack(side="left")

        # Actions
        act_frame = tk.Frame(frame, bg=BG3, pady=6)
        act_frame.pack(fill="x", padx=10, pady=5)
        actions = [
            ("🔄 Reboot Recovery", self._rom_reboot_recovery, "G.TButton"),
            ("📲 Flash Recovery", self._rom_flash_recovery, "O.TButton"),
            ("📦 Sideload ROM", self._rom_sideload, "P.TButton"),
            ("💿 Flash Boot.img", self._rom_flash_boot, "Y.TButton"),
            ("🔄 Reboot System", self._rom_reboot_system, "TButton"),
            ("🗃 Wipe Cache", self._rom_wipe_cache, "R.TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(act_frame, txt, cmd, sty).pack(side="left", padx=3)

        lf, self.rom_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=5)

    def _rom_browse(self, key, ftype):
        f = filedialog.askopenfilename(filetypes=[("File", ftype), ("All","*.*")])
        if f:
            self.rom_files[key].set(f)

    def _rom_reboot_recovery(self):
        def _do():
            self._start_prog()
            self._log(self.rom_log, "🔄 Rebooting to recovery...\n", YELLOW)
            self._adb(["reboot", "recovery"])
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_flash_recovery(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        img = self.rom_files["recovery"].get()
        if img == "Not selected":
            messagebox.showwarning("⚠","Select Recovery IMG first!"); return
        if not messagebox.askyesno("⚠ Confirm", f"Flash recovery:\n{os.path.basename(img)}"): return
        def _do():
            self._start_prog()
            self._log(self.rom_log, f"📲 Flashing recovery: {os.path.basename(img)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", "recovery", img],
                               capture_output=True, text=True, timeout=120,
                                   creationflags=NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_sideload(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        rom = self.rom_files["rom"].get()
        if rom == "Not selected":
            messagebox.showwarning("⚠","Select ROM ZIP first!"); return
        if not messagebox.askyesno("⚠ Confirm Sideload", f"Sideload ROM:\n{os.path.basename(rom)}\n\nDevice must be in ADB Sideload mode (TWRP → Advanced → ADB Sideload)."): return
        def _do():
            self._start_prog()
            self._log(self.rom_log, f"📦 Sideloading: {os.path.basename(rom)}\n", YELLOW)
            out, err, _ = self._adb(["sideload", rom], timeout=300, device="")
            self._log(self.rom_log, (out or err or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_flash_boot(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        boot = self.rom_files["boot"].get()
        if boot == "Not selected":
            messagebox.showwarning("⚠","Select Boot.img first!"); return
        if not messagebox.askyesno("⚠ Confirm", f"Flash boot.img:\n{os.path.basename(boot)}"): return
        def _do():
            self._start_prog()
            self._log(self.rom_log, f"💿 Flashing boot: {os.path.basename(boot)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", "boot", boot],
                               capture_output=True, text=True, timeout=120,
                                   creationflags=NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rom_reboot_system(self):
        def _do():
            r = subprocess.run([FASTBOOT_PATH, "reboot"], capture_output=True, text=True, timeout=30,
                creationflags=NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Rebooting...") + "\n")
        threading.Thread(target=_do, daemon=True).start()

    def _rom_wipe_cache(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON."); return
        if not messagebox.askyesno("Wipe Cache?", "Wipe cache partition via fastboot?"): return
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "erase", "cache"], capture_output=True, text=True, timeout=60,
                creationflags=NO_WINDOW)
            self._log(self.rom_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
