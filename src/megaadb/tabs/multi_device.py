"""Multi-Device tab — control commands across multiple ADB devices.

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
    ADB_PATH, NO_WINDOW,
    BG, BG3, PANEL, GREEN, RED, SUCCESS, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class MultiDeviceTabMixin(TabMixinBase):
    """Adds the '📱 Multi-Device' tab to MegaADB."""

    def _tab_multi_device(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📱 Multi-Device")

        tk.Label(frame, text="📱 Multi-Device Manager", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)
        tk.Label(frame, text="Manage, control and run commands on multiple devices simultaneously",
                 bg=BG, fg=SUBTEXT, font=FONT).pack(pady=(0,8))

        ctrl_row = tk.Frame(frame, bg=BG3, pady=6)
        ctrl_row.pack(fill="x", padx=10)
        self._btn(ctrl_row, "🔄 Scan All Devices", self._multi_scan, "B.TButton").pack(side="left", padx=4)
        self._btn(ctrl_row, "✅ Select All", self._multi_select_all, "G.TButton").pack(side="left", padx=4)
        self._btn(ctrl_row, "❌ Deselect All", self._multi_deselect_all, "R.TButton").pack(side="left", padx=4)
        self._btn(ctrl_row, "📊 Device Info (All)", lambda: self._multi_run_cmd("shell getprop ro.product.model"), "TButton").pack(side="left", padx=4)
        self._btn(ctrl_row, "🔋 Battery (All)", lambda: self._multi_run_cmd("shell dumpsys battery | grep level"), "TButton").pack(side="left", padx=4)
        self._btn(ctrl_row, "📸 Screenshot (All)", self._multi_screenshot_all, "O.TButton").pack(side="left", padx=4)

        list_frame = tk.Frame(frame, bg=BG, pady=5)
        list_frame.pack(fill="x", padx=15)
        tk.Label(list_frame, text="Connected Devices:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")

        tree_frame, self.multi_tree = self._make_tree(list_frame,
            ["✓", "Serial", "Model", "Android", "Status", "Battery"],
            [30, 160, 180, 80, 100, 80], height=6)
        tree_frame.pack(fill="x")

        cmd_row = tk.Frame(frame, bg=BG3, pady=6)
        cmd_row.pack(fill="x", padx=10, pady=5)
        tk.Label(cmd_row, text="Command to selected devices:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=5)
        self.multi_cmd_var = tk.StringVar()
        multi_entry = tk.Entry(cmd_row, textvariable=self.multi_cmd_var, bg=PANEL, fg=TEXT,
                               font=FONT, insertbackground=GREEN, relief="flat", width=40)
        multi_entry.pack(side="left", padx=5)
        self._btn(cmd_row, "▶ Run on Selected", self._multi_run_custom, "G.TButton").pack(side="left", padx=5)
        self._btn(cmd_row, "📲 Install APK (All)", self._multi_install_apk, "P.TButton").pack(side="left", padx=5)

        lf, self.multi_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=5)

    def _multi_scan(self):
        def _do():
            self._start_prog()
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            self._log(self.multi_log, "🔄 Scanning all connected devices...\n", GREEN)
            r = subprocess.run([ADB_PATH, "devices", "-l"], capture_output=True, text=True, timeout=15,
                creationflags=NO_WINDOW)
            lines = r.stdout.strip().split("\n")[1:]
            devices = []
            rows = []
            for line in lines:
                if not line.strip() or "offline" in line: continue
                parts = line.split()
                if len(parts) < 2: continue
                serial = parts[0]
                devices.append(serial)
                r2 = subprocess.run([ADB_PATH, "-s", serial, "shell", "getprop ro.product.model"],
                                     capture_output=True, text=True, timeout=10,
                                         creationflags=NO_WINDOW)
                model = r2.stdout.strip() or "Unknown"
                r3 = subprocess.run([ADB_PATH, "-s", serial, "shell", "getprop ro.build.version.release"],
                                     capture_output=True, text=True, timeout=10,
                                         creationflags=NO_WINDOW)
                android = r3.stdout.strip() or "?"
                r4 = subprocess.run([ADB_PATH, "-s", serial, "shell", "dumpsys battery | grep level"],
                                     capture_output=True, text=True, timeout=10,
                                         creationflags=NO_WINDOW)
                batt = r4.stdout.strip().replace("level: ","") + "%" if r4.stdout.strip() else "?"
                rows.append(("✅", serial, model, android, "Online", batt))
                self._log(self.multi_log, f"  ✅ {serial} — {model} (Android {android}) 🔋{batt}\n")
            def _update():
                self.multi_devices = devices
                self.multi_tree.delete(*self.multi_tree.get_children())
                for row in rows:
                    self.multi_tree.insert("", "end", values=row)
            self.root.after(0, _update)
            if not devices:
                self._log(self.multi_log, "  ❌ No devices found.\n", RED)
            else:
                self._log(self.multi_log, f"\n📱 Total: {len(devices)} device(s) found.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _multi_select_all(self):
        for item in self.multi_tree.get_children():
            self.multi_tree.set(item, "✓", "✅")

    def _multi_deselect_all(self):
        for item in self.multi_tree.get_children():
            self.multi_tree.set(item, "✓", "")

    def _multi_run_cmd(self, cmd, parallel=True):
        """Run ADB command on all multi_devices. parallel=True runs simultaneously."""
        def _do():
            self._start_prog()
            devices = list(self.multi_devices)
            if not devices:
                self._log(self.multi_log, "❌ No devices — click Scan first\n", RED)
                self._stop_prog(); return
            if parallel:
                threads = []
                results = {}
                def run_on(serial):
                    r = subprocess.run([ADB_PATH, "-s", serial] + cmd.split(),
                                       capture_output=True, text=True, timeout=30,
                                           creationflags=NO_WINDOW)
                    results[serial] = r.stdout.strip() or r.stderr.strip()
                for serial in devices:
                    t = threading.Thread(target=run_on, args=(serial,), daemon=True)
                    t.start(); threads.append(t)
                for t in threads: t.join(timeout=35)
                for serial in devices:
                    res = results.get(serial, "TIMEOUT")
                    self._log(self.multi_log, f"📱 [{serial}]:\n  {res[:200]}\n", YELLOW)
            else:
                for serial in devices:
                    r = subprocess.run([ADB_PATH, "-s", serial] + cmd.split(),
                                       capture_output=True, text=True, timeout=30,
                                           creationflags=NO_WINDOW)
                    self._log(self.multi_log, f"📱 [{serial}]:\n  {r.stdout.strip()[:200]}\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _multi_run_custom(self):
        cmd = self.multi_cmd_var.get().strip()
        if not cmd:
            messagebox.showwarning("⚠", "Enter a command first"); return
        self._multi_run_cmd(cmd)

    def _multi_screenshot_all(self):
        dest = filedialog.askdirectory(title="Save screenshots to:")
        if not dest: return
        def _do():
            self._start_prog()
            import time as _time
            for serial in self.multi_devices:
                self._log(self.multi_log, f"📸 [{serial}] Taking screenshot...\n", YELLOW)
                ts = int(_time.time())
                subprocess.run([ADB_PATH, "-s", serial, "shell", f"screencap /sdcard/ss_{ts}.png"],
                              capture_output=True, timeout=15,
                                  creationflags=NO_WINDOW)
                subprocess.run([ADB_PATH, "-s", serial, "pull", f"/sdcard/ss_{ts}.png",
                              os.path.join(dest, f"ss_{serial}_{ts}.png")],
                              capture_output=True, timeout=30,
                                  creationflags=NO_WINDOW)
                subprocess.run([ADB_PATH, "-s", serial, "shell", f"rm /sdcard/ss_{ts}.png"],
                              capture_output=True, timeout=10,
                                  creationflags=NO_WINDOW)
                self._log(self.multi_log, f"  ✅ Saved to {dest}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _multi_install_apk(self):
        apk = filedialog.askopenfilename(filetypes=[("APK","*.apk")])
        if not apk: return
        if not messagebox.askyesno("📲 Install APK", f"Install {os.path.basename(apk)} on ALL connected devices?"): return
        def _do():
            self._start_prog()
            for serial in self.multi_devices:
                self._log(self.multi_log, f"📲 [{serial}] Installing {os.path.basename(apk)}...\n", YELLOW)
                r = subprocess.run([ADB_PATH, "-s", serial, "install", "-r", apk],
                                   capture_output=True, text=True, timeout=120,
                                       creationflags=NO_WINDOW)
                result = "✅ Success" if "Success" in r.stdout else f"❌ {r.stdout or r.stderr}"
                self._log(self.multi_log, f"  {result}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
