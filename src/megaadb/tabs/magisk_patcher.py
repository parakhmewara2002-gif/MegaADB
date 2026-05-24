"""Magisk / KernelSU boot.img Patcher tab.

Pre-flash boot.img patching workflow (push → patch via Magisk app → pull).
Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    FASTBOOT_PATH, NO_WINDOW,
    BG, BG3, PANEL, ENTRY_BG, BLUE, GREEN, RED, YELLOW, TEXT, SUBTEXT,
    FONT, FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class MagiskPatcherTabMixin(TabMixinBase):
    """Adds the '🩹 Magisk Patch' tab to MegaADB."""

    def _tab_magisk_patcher(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🩹 Magisk Patch")
        tk.Label(frame, text="🩹 Magisk / KernelSU boot.img Patcher",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Patch boot.img on PC without flashing device first (ready patched_boot.img output)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        inp = tk.Frame(frame, bg=PANEL, padx=10, pady=6); inp.pack(fill="x", padx=10, pady=4)
        tk.Label(inp, text="boot.img:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.mp_boot = tk.StringVar()
        tk.Entry(inp, textvariable=self.mp_boot, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50).pack(side="left", padx=2, fill="x", expand=True)
        self._btn(inp, "📂 Pick",
                  lambda: self.mp_boot.set(
                      filedialog.askopenfilename(filetypes=[("img", "*.img *.bin")]) or self.mp_boot.get()),
                  "G.TButton").pack(side="left", padx=2)

        method = tk.Frame(frame, bg=PANEL, padx=10, pady=6); method.pack(fill="x", padx=10, pady=4)
        tk.Label(method, text="Method:", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.mp_method = tk.StringVar(value="magisk_app")
        for txt, val in (("📱 Push to Magisk app → patch → pull", "magisk_app"),
                          ("🔧 Local magiskboot (advanced)",       "magiskboot"),
                          ("📦 KernelSU app patch",                "ksud")):
            tk.Radiobutton(method, text=txt, variable=self.mp_method, value=val,
                           bg=PANEL, fg=TEXT, selectcolor=PANEL,
                           activebackground=PANEL, font=FONT).pack(anchor="w", padx=4)

        act = tk.Frame(frame, bg=BG3, pady=4); act.pack(fill="x", padx=10, pady=4)
        self._btn(act, "🩹 Patch boot.img", lambda: self._mp_patch(), "R.TButton").pack(side="left", padx=2)
        self._btn(act, "🔥 Flash patched (fastboot)", lambda: self._mp_flash(), "Y.TButton").pack(side="left", padx=2)
        self._btn(act, "📖 Guide", lambda: self._mp_guide(), "B.TButton").pack(side="left", padx=2)

        lf, self.mp_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _mp_patch(self):
        boot = self.mp_boot.get()
        if not os.path.exists(boot):
            messagebox.showwarning("⚠", "Pick boot.img"); return
        method = self.mp_method.get()

        def _do():
            self._start_prog()
            if method == "magisk_app":
                if not self._dev():
                    self._log(self.mp_log, "❌ Device needed for app-patch method\n", RED)
                    self._stop_prog(); return
                self._log(self.mp_log, "📥 Push boot.img → /sdcard/...\n", BLUE)
                self._adb(["push", boot, "/sdcard/boot.img"], timeout=120)
                self._log(self.mp_log,
                          "📱 Now on phone:\n"
                          "   1. Open Magisk app\n"
                          "   2. Install → Select and patch a file → /sdcard/boot.img\n"
                          "   3. Result will be /sdcard/Download/magisk_patched_*.img\n"
                          "   4. Click 'Pull patched' below when done\n", YELLOW)
                import threading as _threading
                _event = _threading.Event()
                _resp = [False]
                def _ask_main():
                    _resp[0] = messagebox.askyesno("📱 Wait", "Click YES when patching done on phone.")
                    _event.set()
                self.root.after(0, _ask_main)
                _event.wait()
                resp = _resp[0]
                if resp:
                    out, _, _ = self._adb(["shell", "ls", "/sdcard/Download/magisk_patched_*"], timeout=10)
                    if out.strip():
                        remote = out.strip().splitlines()[-1]
                        local = boot.replace(".img", "_patched.img")
                        self._adb(["pull", remote, local], timeout=120)
                        self._log(self.mp_log, f"✅ Patched: {local}\n", GREEN)
                    else:
                        self._log(self.mp_log, "❌ No patched file found in /sdcard/Download\n", RED)
            elif method == "magiskboot":
                mb = shutil.which("magiskboot")
                if not mb:
                    self._log(self.mp_log, "❌ magiskboot not in PATH\n  Extract from Magisk APK or build from source\n", RED)
                    self._stop_prog(); return
                self._log(self.mp_log, "🔧 Local magiskboot patch (advanced)...\n", BLUE)
                self._log(self.mp_log,
                          "  Run manually:\n    magiskboot unpack boot.img\n    magiskboot repack boot.img new-boot.img\n",
                          YELLOW)
            else:
                self._log(self.mp_log,
                          "📦 KernelSU: install ksud APK on device, then KernelSU app's 'Install to a slot' or boot.img patcher\n",
                          BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mp_flash(self):
        boot = self.mp_boot.get().replace(".img", "_patched.img")
        if not os.path.exists(boot):
            messagebox.showwarning("⚠", "Patched boot.img not found"); return
        if not messagebox.askyesno("🔥", "Flash patched boot.img via fastboot?\nDevice must be in fastboot mode."):
            return
        r = subprocess.run([FASTBOOT_PATH, "flash", "boot", boot],
                           capture_output=True, text=True, timeout=120, creationflags=NO_WINDOW)
        self._log(self.mp_log, (r.stdout + r.stderr) + "\n", GREEN if r.returncode == 0 else RED)

    def _mp_guide(self):
        guide = """🩹 Magisk Boot Image Patch Guide
═════════════════════════════════════

WHY: To get root via Magisk, you need patched boot.img
     specific to your device's firmware version.

METHODS:
  1. App-based (easiest):
     - Get stock boot.img from your firmware
     - Push to device → open Magisk app
     - Install → Select and patch a file
     - Pull magisk_patched_*.img from Download/
     - Flash via fastboot

  2. Local magiskboot (advanced):
     - Extract magiskboot binary from Magisk APK
     - magiskboot unpack boot.img
     - magiskboot ...
     - magiskboot repack boot.img new-boot.img

  3. KernelSU (kernel-level root):
     - Install KernelSU app
     - Use "Install to a slot" or boot.img patcher
     - Different from Magisk (kernel mod vs usermode)

WHERE TO GET STOCK boot.img:
  - Firmware archive from manufacturer
  - GitHub repos (XDA)
  - Extract from payload.bin (A/B OTA) via payload_dumper

FLASH:
  fastboot flash boot patched_boot.img
  fastboot reboot
"""
        self._show_popup("🩹 Magisk Patch Guide", guide)
