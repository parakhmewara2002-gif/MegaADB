"""Driver Install tab — ADB / USB driver auto-detect + install helper (Windows-centric).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import subprocess
import threading
import time
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_PATH,
    BG, BG2, BG3, PANEL,
    GREEN, RED, SUBTEXT, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class DriverInstallTabMixin(TabMixinBase):
    """Adds the '🖥 Drivers' tab to MegaADB."""

    def _tab_driver_install(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🖥 Drivers")

        tk.Label(frame, text="🖥 ADB Driver Auto Install", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)

        info = tk.Frame(frame, bg=PANEL, padx=15, pady=10)
        info.pack(fill="x", padx=15, pady=5)
        tk.Label(info, text="📋 Automatic ADB/USB Driver Detection & Install for Windows",
                 bg=PANEL, fg=TEXT, font=FONT_B).pack(anchor="w")
        tk.Label(info, text="Downloads Universal ADB Driver if no device is detected.",
                 bg=PANEL, fg=SUBTEXT, font=FONT).pack(anchor="w", pady=3)

        btn_row = tk.Frame(frame, bg=BG3, pady=8)
        btn_row.pack(fill="x", padx=10)
        actions = [
            ("🔍 Check ADB Status", self._drv_check_adb, "B.TButton"),
            ("📥 Download Universal ADB Driver", self._drv_download_universal, "G.TButton"),
            ("🔄 Restart ADB Server", self._drv_restart_adb, "Y.TButton"),
            ("📋 List USB Devices", self._drv_list_usb, "TButton"),
            ("🔌 Kill ADB Server", self._drv_kill_adb, "R.TButton"),
            ("🚀 Start ADB Server", self._drv_start_adb, "G.TButton"),
            ("📂 Browse ADB", self._adb_manual_browse, "O.TButton"),  # Feature 7
        ]
        for txt, cmd, sty in actions:
            self._btn(btn_row, txt, cmd, sty).pack(side="left", padx=3)

        # Troubleshoot tips
        tips_frame = tk.Frame(frame, bg=BG2, padx=12, pady=8)
        tips_frame.pack(fill="x", padx=15, pady=5)
        tk.Label(tips_frame, text="💡 Troubleshooting Tips:", bg=BG2, fg=YELLOW, font=FONT_B).pack(anchor="w")
        tips = [
            "✅ Enable USB Debugging in Developer Options",
            "✅ Try different USB cables (data cable, not charge-only)",
            "✅ Try different USB ports (USB 2.0 vs 3.0)",
            "✅ Accept RSA fingerprint on phone when prompted",
            "✅ Change USB Mode to 'File Transfer (MTP)' on phone",
            "✅ Install phone manufacturer's drivers (Samsung Kies, Xiaomi USB, etc.)",
        ]
        for tip in tips:
            tk.Label(tips_frame, text=tip, bg=BG2, fg=SUBTEXT, font=("Consolas",8)).pack(anchor="w")

        lf, self.drv_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=5)

    def _drv_check_adb(self):
        def _do():
            self._start_prog()
            self._log(self.drv_log, "🔍 Checking ADB installation...\n", GREEN)
            if os.path.exists(ADB_PATH):
                r = subprocess.run([ADB_PATH, "version"], capture_output=True, text=True, timeout=10,
                    creationflags=NO_WINDOW)
                self._log(self.drv_log, f"✅ ADB Found: {ADB_PATH}\n{r.stdout}\n", SUCCESS)
            else:
                self._log(self.drv_log, f"❌ ADB not found at: {ADB_PATH}\nClick 'Download Universal ADB Driver' to fix.\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _drv_download_universal(self):
        self._log(self.drv_log, "📥 Opening Universal ADB Driver download page...\n", YELLOW)
        webbrowser.open("https://adb.clockworkmod.com/")
        webbrowser.open("https://developer.android.com/studio/releases/platform-tools")
        messagebox.showinfo("📥 Driver Download",
            "Opening in browser:\n\n"
            "1. Universal ADB Driver (adb.clockworkmod.com)\n"
            "2. Official Platform Tools (developer.android.com)\n\n"
            "For Samsung: Download 'Samsung USB Drivers'\n"
            "For Xiaomi: Download 'Xiaomi USB Drivers'\n"
            "For general use: Install Universal ADB Driver")

    def _drv_restart_adb(self):
        def _do():
            self._start_prog()
            self._log(self.drv_log, "🔄 Restarting ADB server...\n", YELLOW)
            subprocess.run([ADB_PATH, "kill-server"], capture_output=True, timeout=10,
                creationflags=NO_WINDOW)
            time.sleep(1)
            r = subprocess.run([ADB_PATH, "start-server"], capture_output=True, text=True, timeout=15,
                creationflags=NO_WINDOW)
            self._log(self.drv_log, f"✅ ADB restarted.\n{r.stdout}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _drv_list_usb(self):
        def _do():
            self._start_prog()
            self._log(self.drv_log, "📋 USB Device List (Windows):\n", GREEN)
            r = subprocess.run(["powershell", "-Command", "Get-PnpDevice -Class USB | Select-Object Status,FriendlyName | Format-Table -AutoSize"],
                               capture_output=True, text=True, timeout=20,
                                   creationflags=NO_WINDOW)
            self._log(self.drv_log, r.stdout or r.stderr or "Could not query USB devices.\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _drv_kill_adb(self):
        def _do():
            subprocess.run([ADB_PATH, "kill-server"], capture_output=True, text=True, timeout=10,
                creationflags=NO_WINDOW)
            self._log(self.drv_log, "🔌 ADB server killed.\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()

    def _drv_start_adb(self):
        def _do():
            r = subprocess.run([ADB_PATH, "start-server"], capture_output=True, text=True, timeout=15,
                creationflags=NO_WINDOW)
            self._log(self.drv_log, f"🚀 ADB server started.\n{r.stdout}\n", SUCCESS)
        threading.Thread(target=_do, daemon=True).start()
