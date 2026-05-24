"""Samsung Download Mode tab — Odin / Heimdall flashing.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, BG3, PANEL, BLUE, GREEN, ORANGE, RED, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class SamsungDownloadTabMixin(TabMixinBase):
    """Adds the '📲 Samsung DL' tab to MegaADB."""

    def _tab_samsung_download(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📲 Samsung DL")

        tk.Label(frame, text="📲 Samsung Download Mode (Odin / Heimdall)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="⚠ Wrong firmware = HARD BRICK. Always verify model + CSC before flashing.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        # Status row
        st_card = tk.Frame(frame, bg=PANEL,
                           highlightbackground=ORANGE, highlightthickness=1,
                           padx=10, pady=8)
        st_card.pack(fill="x", padx=10, pady=4)
        self.sam_status = tk.Label(st_card, text="⏳ Checking Download Mode…",
                                    bg=PANEL, fg=YELLOW,
                                    font=("Consolas", 10, "bold"))
        self.sam_status.pack(side="left")
        self._btn(st_card, "🔄 Refresh",
                  lambda: self._sam_refresh_status(), "B.TButton").pack(side="right", padx=4)

        # Action row 1: Enter Download Mode
        act1 = tk.Frame(frame, bg=BG3, pady=4)
        act1.pack(fill="x", padx=10, pady=4)
        tk.Label(act1, text="ENTER DOWNLOAD MODE:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(act1, "📥 adb reboot download",
                  lambda: self._sam_enter_download(), "O.TButton").pack(side="left", padx=4)
        self._btn(act1, "📖 Hardware Combo",
                  lambda: self._sam_hw_combo_guide(), "B.TButton").pack(side="left", padx=4)

        # Action row 2: Heimdall (open-source Odin)
        act2 = tk.Frame(frame, bg=BG3, pady=4)
        act2.pack(fill="x", padx=10, pady=4)
        tk.Label(act2, text="HEIMDALL (Linux/Mac/Win):",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(act2, "🔍 Detect Device (heimdall detect)",
                  lambda: self._sam_heimdall_detect(), "G.TButton").pack(side="left", padx=4)
        self._btn(act2, "📜 print-pit",
                  lambda: self._sam_heimdall_pit(), "P.TButton").pack(side="left", padx=4)
        self._btn(act2, "📦 Install Heimdall",
                  lambda: self._sam_heimdall_install_guide(), "Y.TButton").pack(side="left", padx=4)

        # Flash row
        flash = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        flash.pack(fill="x", padx=10, pady=6)
        tk.Label(flash, text="🔥 Flash Partition (Heimdall)",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")

        self.sam_files = {}
        partitions = [
            ("BOOT (boot.img)",       "BOOT"),
            ("RECOVERY (recovery.img)","RECOVERY"),
            ("SYSTEM (system.img)",   "SYSTEM"),
            ("USERDATA",              "USERDATA"),
            ("CACHE",                 "CACHE"),
        ]
        for label, key in partitions:
            row = tk.Frame(flash, bg=PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"  {label}:", bg=PANEL, fg=TEXT,
                     font=FONT, width=24, anchor="w").pack(side="left")
            var = tk.StringVar(value="(not selected)")
            self.sam_files[key] = var
            tk.Label(row, textvariable=var, bg=PANEL, fg=SUBTEXT,
                     font=("Consolas", 8), width=40,
                     anchor="w").pack(side="left", padx=4)
            self._btn(row, "Browse",
                      lambda k=key: self._sam_browse(k), "B.TButton").pack(side="left")

        fbtn = tk.Frame(flash, bg=PANEL)
        fbtn.pack(fill="x", pady=(6,2))
        self._btn(fbtn, "🔥 FLASH Selected (Heimdall)",
                  lambda: self._sam_heimdall_flash(), "R.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "🔄 Reboot Device",
                  lambda: self._sam_heimdall_reboot(), "G.TButton").pack(side="left", padx=4)

        # Log
        lf, self.sam_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        # Start status polling
        self._sam_refresh_status()

    def _sam_refresh_status(self):
        def _do():
            specials = self._usb_detect_special_modes()
            dl = [s for s in specials if s[0] == "samsung_download"]
            def _ui():
                try:
                    if dl:
                        _, vp, desc, friendly = dl[0]
                        self.sam_status.configure(
                            text=f"✅ {friendly} detected [{vp}]",
                            fg=GREEN)
                    else:
                        self.sam_status.configure(
                            text="○ No Samsung Download Mode device detected",
                            fg=SUBTEXT)
                except Exception:
                    pass
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _sam_enter_download(self):
        if not self._dev():
            messagebox.showwarning("📱", "No ADB device connected.\nUse hardware combo instead (see 'Hardware Combo' button).")
            return
        if not messagebox.askyesno("📥 Enter Download Mode",
            "Reboot device into Samsung Download Mode?\n\n"
            "(Equivalent to: adb reboot download)"):
            return
        def _do():
            self._start_prog()
            self._log(self.sam_log, "📥 Sending: adb reboot download\n", YELLOW)
            out, err, rc = self._adb(["reboot", "download"])
            self._log(self.sam_log, (out or err or "Command sent.\n"))
            self._stop_prog()
            # Refresh status after a moment
            self.root.after(3000, self._sam_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _sam_hw_combo_guide(self):
        guide = """📖 Samsung Download Mode — Hardware Combo
═══════════════════════════════════════════════

━━━ Standard (most Galaxy models with hardware buttons) ━━━
  1. Power OFF the device completely
  2. Hold: VOLUME DOWN + HOME + POWER
  3. When warning screen appears, press VOLUME UP to confirm

━━━ Modern Galaxy (no Home key — S8/S9/S10/S20/S21/Note series) ━━━
  1. Power OFF
  2. Connect USB cable to PC
  3. Hold: VOLUME DOWN + VOLUME UP simultaneously
  4. Keep holding until Download warning screen appears
  5. Press VOLUME UP to confirm

━━━ Galaxy S22/S23/S24/Fold/Flip (no Bixby) ━━━
  1. Power OFF
  2. Hold: VOLUME DOWN + VOLUME UP
  3. While holding, plug in USB to PC
  4. Press VOLUME UP at warning screen

━━━ With Bixby key (S8/S9/Note 8/9) ━━━
  1. Power OFF
  2. Hold: VOLUME DOWN + BIXBY + POWER

━━━ Tablets (Tab S series) ━━━
  1. Power OFF
  2. Hold VOLUME DOWN + POWER for 7s → release POWER, keep VOL DOWN
  3. At warning press VOLUME UP

━━━ Exit Download Mode ━━━
  • Hold POWER + VOL DOWN for ~10s (force reboot)

━━━ Detection ━━━
  Linux:   lsusb | grep 04e8:685d
  Windows: Device Manager → Ports → "SAMSUNG Mobile USB CDC Composite Device"

⚠ Samsung does NOT support fastboot.
⚠ Use Odin (Windows) or Heimdall (Linux/Mac/Win) to flash.
⚠ Always match firmware MODEL + CSC (region) — wrong = brick!
"""
        self._show_popup("📖 Samsung Download Mode — Hardware Combo", guide)

    def _sam_heimdall_install_guide(self):
        if sys.platform.startswith("linux"):
            install = (
                "Ubuntu/Debian:\n"
                "  sudo apt install heimdall-flash\n\n"
                "Arch:\n"
                "  sudo pacman -S heimdall\n\n"
                "Fedora:\n"
                "  sudo dnf install heimdall"
            )
        elif sys.platform == "darwin":
            install = "brew install libusb\nbrew install --HEAD heimdall"
        elif sys.platform == "win32":
            install = (
                "Windows:\n"
                "  Download from: https://glassechidna.com.au/heimdall/\n"
                "  Install Zadig USB driver first\n"
                "  Add heimdall.exe to PATH"
            )
        else:
            install = "See: https://gitlab.com/BenjaminDobell/Heimdall"
        guide = f"""📦 Heimdall — Open-source Samsung Odin alternative
═══════════════════════════════════════════════════

Heimdall is a cross-platform tool that talks to Samsung
devices in Download Mode (same protocol as Odin).

━━━ INSTALL ━━━
{install}

━━━ VERIFY ━━━
  heimdall version
  heimdall detect

━━━ USAGE FROM THIS APP ━━━
  1. Boot device to Download Mode (see Hardware Combo)
  2. Click 'Detect Device' to confirm Heimdall sees it
  3. 'print-pit' to view partition table
  4. Browse partition image file (.img / .bin / .tar)
  5. Click 'FLASH Selected'

━━━ FIRMWARE FORMAT ━━━
  Stock firmwares come as .tar / .tar.md5 archives.
  Extract them first — they contain individual .img files.
  Use 7-zip or:  tar xf FIRMWARE.tar.md5

⚠ NEVER flash a firmware from a different model/region!
⚠ NEVER unplug during a flash — wait for 'PASS!' message.
"""
        self._show_popup("📦 Heimdall Install Guide", guide)

    def _sam_heimdall_check(self):
        return shutil.which("heimdall") is not None

    def _sam_heimdall_detect(self):
        def _do():
            self._start_prog()
            if not self._sam_heimdall_check():
                self._log(self.sam_log, "❌ heimdall not found on PATH. Click 'Install Heimdall' for instructions.\n", RED)
                self._stop_prog()
                return
            self._log(self.sam_log, "🔍 Running: heimdall detect\n", YELLOW)
            try:
                r = subprocess.run(["heimdall", "detect"],
                                   capture_output=True, text=True, timeout=10,
                                   creationflags=NO_WINDOW)
                self._log(self.sam_log, (r.stdout or r.stderr or "(no output)") + "\n")
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_heimdall_pit(self):
        def _do():
            self._start_prog()
            if not self._sam_heimdall_check():
                self._log(self.sam_log, "❌ heimdall not found.\n", RED)
                self._stop_prog()
                return
            self._log(self.sam_log, "📜 Reading PIT (partition table)...\n", YELLOW)
            try:
                r = subprocess.run(["heimdall", "print-pit"],
                                   capture_output=True, text=True, timeout=30,
                                   creationflags=NO_WINDOW)
                out = r.stdout or r.stderr or "(no output)"
                self._log(self.sam_log, out + "\n")
                if len(out) > 500:
                    self._show_popup("📜 PIT — Partition Table", out)
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_browse(self, key):
        f = filedialog.askopenfilename(
            title=f"Select {key} image",
            filetypes=[("Image", "*.img *.bin *.tar *.md5"), ("All", "*.*")])
        if f:
            self.sam_files[key].set(f)

    def _sam_heimdall_flash(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not self._sam_heimdall_check():
            messagebox.showerror("❌", "heimdall not installed.")
            return
        # Build flash args from selected files
        args = ["heimdall", "flash"]
        selected = []
        for key, var in self.sam_files.items():
            val = var.get()
            if val and val != "(not selected)" and os.path.exists(val):
                args += [f"--{key}", val]
                selected.append(f"  {key}: {os.path.basename(val)}")
        if not selected:
            messagebox.showwarning("⚠", "Select at least one partition file to flash.")
            return
        msg = ("⚠ FLASH WARNING ⚠\n\n"
               "About to flash these partitions:\n\n"
               + "\n".join(selected) +
               "\n\nWrong firmware = HARD BRICK.\n"
               "Device MUST be in Download Mode.\n\nContinue?")
        if not messagebox.askyesno("🔥 Confirm Flash", msg):
            return
        if not messagebox.askyesno("⚠ FINAL", "Last chance — really flash?"):
            return
        def _do():
            self._start_prog()
            self._log(self.sam_log, "🔥 Starting heimdall flash...\n", RED)
            self._log(self.sam_log, "    " + " ".join(args) + "\n", SUBTEXT)
            try:
                p = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     text=True, creationflags=NO_WINDOW)
                for line in iter(p.stdout.readline, ""):
                    self._log(self.sam_log, line)
                p.wait(timeout=900)
                if p.returncode == 0:
                    self._log(self.sam_log, "✅ FLASH SUCCESS!\n", GREEN)
                else:
                    self._log(self.sam_log, f"❌ heimdall exited with code {p.returncode}\n", RED)
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_heimdall_reboot(self):
        def _do():
            self._start_prog()
            if not self._sam_heimdall_check():
                self._log(self.sam_log, "❌ heimdall not found.\n", RED)
                self._stop_prog()
                return
            self._log(self.sam_log, "🔄 heimdall close-pc (reboot)...\n", YELLOW)
            try:
                r = subprocess.run(["heimdall", "close-pc"],
                                   capture_output=True, text=True, timeout=30,
                                   creationflags=NO_WINDOW)
                self._log(self.sam_log, (r.stdout or r.stderr or "Rebooting") + "\n")
            except Exception as e:
                self._log(self.sam_log, f"❌ Error: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
