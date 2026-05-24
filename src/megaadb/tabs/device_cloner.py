"""Device Cloner tab — transfer photos/WhatsApp/apps/docs between two devices.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import threading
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


class DeviceClonerTabMixin(TabMixinBase):
    """Adds the '📲 Cloner' tab to MegaADB."""

    def _tab_device_cloner(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📲 Cloner")

        tk.Label(frame, text="📲 Device Cloner & Transfer Wizard",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))
        tk.Label(frame, text="Ek phone se doosre phone pe sab kuch transfer karo",
                 bg=BG, fg=SUBTEXT, font=FONT).pack(pady=(0,6))

        # Source + Target device selector
        dev_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=10)
        dev_frame.pack(fill="x", padx=8, pady=4)

        row1 = tk.Frame(dev_frame, bg=PANEL); row1.pack(fill="x", pady=3)
        tk.Label(row1, text="📱 Source Device:", bg=PANEL, fg=GREEN,
                 font=FONT_B, width=18, anchor="w").pack(side="left")
        self.clone_src_var = tk.StringVar(value="Select source...")
        self.clone_src_cb  = ttk.Combobox(row1, textvariable=self.clone_src_var,
                                           state="readonly", width=30)
        self.clone_src_cb.pack(side="left", padx=4)

        row2 = tk.Frame(dev_frame, bg=PANEL); row2.pack(fill="x", pady=3)
        tk.Label(row2, text="📱 Target Device:", bg=PANEL, fg=YELLOW,
                 font=FONT_B, width=18, anchor="w").pack(side="left")
        self.clone_tgt_var = tk.StringVar(value="Select target...")
        self.clone_tgt_cb  = ttk.Combobox(row2, textvariable=self.clone_tgt_var,
                                           state="readonly", width=30)
        self.clone_tgt_cb.pack(side="left", padx=4)
        self._btn(dev_frame, "🔄 Refresh Devices",
                  self._clone_refresh_devices, "B.TButton").pack(anchor="e", pady=4)

        # What to transfer
        items_frame = tk.Frame(frame, bg=BG2, padx=12, pady=8)
        items_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(items_frame, text="📦 Transfer Items:",
                 bg=BG2, fg=GREEN, font=FONT_B).pack(anchor="w")
        grid = tk.Frame(items_frame, bg=BG2); grid.pack(fill="x", pady=4)
        self.clone_items = {}
        items = [
            ("📸 Photos & Videos", "photos", True),
            ("💬 WhatsApp",        "whatsapp", True),
            ("📦 User Apps (APK)", "apps",   True),
            ("📇 Contacts",        "contacts", True),
            ("💬 SMS",             "sms",    False),
            ("📄 Documents",       "docs",   True),
            ("🎵 Music",           "music",  True),
            ("⬇️ Downloads",       "downloads", False),
        ]
        for i, (label, key, default) in enumerate(items):
            var = tk.BooleanVar(value=default)
            self.clone_items[key] = var
            r, c = i//4, i%4
            tk.Checkbutton(grid, text=label, variable=var,
                           bg=BG2, fg=TEXT, font=FONT, selectcolor=BG2,
                           activebackground=BG2).grid(row=r, column=c, padx=12, pady=2, sticky="w")

        # Action buttons
        btn_row = tk.Frame(frame, bg=BG3, pady=6); btn_row.pack(fill="x", padx=8)
        self._btn(btn_row, "🔍 Analyze Source",   self._clone_analyze,   "B.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "▶ Start Transfer",    self._clone_start,     "G.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "⏹ Stop",             self._clone_stop,      "R.TButton").pack(side="left", padx=4)
        self._btn(btn_row, "📂 Via PC (Backup→Restore)", self._clone_via_pc, "Y.TButton").pack(side="left", padx=4)

        # Progress
        pf = tk.Frame(frame, bg=BG, padx=8); pf.pack(fill="x", padx=8, pady=2)
        self.clone_prog_var = tk.StringVar(value="Ready")
        tk.Label(pf, textvariable=self.clone_prog_var,
                 bg=BG, fg=GREEN, font=FONT_B).pack(side="left")
        self.clone_bar = ttk.Progressbar(pf, length=380, maximum=100, value=0)
        self.clone_bar.pack(side="left", padx=10)

        lf, self.clone_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=4)

    def _clone_refresh_devices(self):
        def _do():
            r = subprocess.run([ADB_PATH, "devices", "-l"],
                               capture_output=True, text=True, timeout=15,
                                   creationflags=NO_WINDOW)
            devices = []
            for line in r.stdout.strip().splitlines()[1:]:
                if "\t" in line and "offline" not in line:
                    serial = line.split()[0]
                    r2 = subprocess.run([ADB_PATH, "-s", serial, "shell",
                                        "getprop ro.product.model"],
                                       capture_output=True, text=True, timeout=8,
                                           creationflags=NO_WINDOW)
                    model = r2.stdout.strip() or serial
                    devices.append(f"{serial} ({model})")
            if devices:
                self.root.after(0, lambda: (
                    self.clone_src_cb.configure(values=devices),
                    self.clone_tgt_cb.configure(values=devices),
                    self.clone_src_var.set(devices[0]),
                    self.clone_tgt_var.set(devices[-1] if len(devices) > 1 else devices[0])
                ))
                self._log(self.clone_log, f"✅ {len(devices)} device(s) found\n", SUCCESS)
            else:
                self._log(self.clone_log, "❌ No devices found\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _clone_analyze(self):
        src_entry = self.clone_src_var.get().split("(")[0].strip()
        if not src_entry or "Select" in src_entry:
            messagebox.showwarning("⚠️", "Source device select karo"); return
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_CONTACTS"], timeout=8)
            self._start_prog()
            self._log(self.clone_log, f"🔍 Analyzing {src_entry}...\n", GREEN)
            checks = [
                ("Photos",    "shell find /sdcard/DCIM /sdcard/Pictures -type f 2>/dev/null | wc -l"),
                ("WhatsApp",  "shell ls /sdcard/WhatsApp 2>/dev/null && echo 'Found' || echo 'Not found'"),
                ("User Apps", "shell pm list packages -3 2>/dev/null | wc -l"),
                ("Storage",   "shell df -h /data 2>/dev/null | tail -1"),
                ("Contacts",  "shell content query --uri content://com.android.contacts/raw_contacts 2>/dev/null | grep -c Row"),
            ]
            for label, cmd in checks:
                r = subprocess.run([ADB_PATH, "-s", src_entry] + cmd.split(),
                                  capture_output=True, text=True, timeout=15,
                                      creationflags=NO_WINDOW)
                self._log(self.clone_log, f"  📊 {label:<12}: {r.stdout.strip() or 'N/A'}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _clone_start(self):
        src = self.clone_src_var.get().split("(")[0].strip()
        tgt = self.clone_tgt_var.get().split("(")[0].strip()
        if "Select" in src or "Select" in tgt:
            messagebox.showwarning("⚠️", "Source aur Target dono select karo"); return
        if src == tgt:
            messagebox.showwarning("⚠️", "Source aur Target alag hone chahiye!"); return
        if not messagebox.askyesno("📲 Start Clone",
            f"Transfer from:\n  {src}\nTo:\n  {tgt}\n\nConfirm?"): return

        self.cloner_stop_flag = False
        tmp_dir = os.path.join(os.path.expanduser("~"), "Desktop", "_clone_tmp")
        os.makedirs(tmp_dir, exist_ok=True)

        def _do():
            self._start_prog()
            selected = {k for k, v in self.clone_items.items() if v.get()}
            total_steps = len(selected)
            step = 0

            path_map = {
                "photos":    (["/sdcard/DCIM", "/sdcard/Pictures"], "Photos"),
                "whatsapp":  (["/sdcard/WhatsApp"], "WhatsApp"),
                "docs":      (["/sdcard/Documents"], "Documents"),
                "music":     (["/sdcard/Music"], "Music"),
                "downloads": (["/sdcard/Download"], "Downloads"),
            }

            for item in selected:
                if self.cloner_stop_flag: break
                step += 1
                pct = round(step / total_steps * 100)
                self.root.after(0, lambda p=pct, i=item:
                    (self.clone_bar.__setitem__("value", p),
                     self.clone_prog_var.set(f"📦 {i} ({p}%)")))

                if item in path_map:
                    paths, label = path_map[item]
                    for path in paths:
                        local = os.path.join(tmp_dir, label)
                        self._log(self.clone_log, f"  📥 Pulling {label}...\n", YELLOW)
                        subprocess.run([ADB_PATH, "-s", src, "pull", path, local],
                                      capture_output=True, timeout=600,
                                          creationflags=NO_WINDOW)
                        self._log(self.clone_log, f"  📤 Pushing {label}...\n", YELLOW)
                        subprocess.run([ADB_PATH, "-s", tgt, "push", local, path],
                                      capture_output=True, timeout=600,
                                          creationflags=NO_WINDOW)
                        self._log(self.clone_log, f"  ✅ {label} done\n", SUCCESS)

                elif item == "apps":
                    self._log(self.clone_log, "  📦 Backing up APKs...\n", YELLOW)
                    r = subprocess.run([ADB_PATH, "-s", src, "shell",
                                       "pm list packages -3 -f"],
                                      capture_output=True, text=True, timeout=30,
                                          creationflags=NO_WINDOW)
                    apks = []
                    for line in r.stdout.splitlines():
                        if "=" in line:
                            apk_path = line.split("=")[0].replace("package:", "")
                            apks.append(apk_path)
                    self._log(self.clone_log, f"  📦 Installing {len(apks)} apps to target...\n")
                    installed = 0
                    for apk_path in apks[:30]:
                        local = os.path.join(tmp_dir, os.path.basename(apk_path))
                        subprocess.run([ADB_PATH, "-s", src, "pull", apk_path, local],
                                      capture_output=True, timeout=60,
                                          creationflags=NO_WINDOW)
                        if os.path.exists(local):
                            r2 = subprocess.run([ADB_PATH, "-s", tgt, "install", "-r", local],
                                              capture_output=True, text=True, timeout=120,
                                                  creationflags=NO_WINDOW)
                            if "Success" in r2.stdout:
                                installed += 1
                    self._log(self.clone_log, f"  ✅ {installed}/{len(apks)} apps installed\n", SUCCESS)

                elif item == "contacts":
                    self._log(self.clone_log, "  📇 Contacts (limited via ADB)...\n", SUBTEXT)

            # Cleanup
            try:
                shutil.rmtree(tmp_dir, ignore_errors=True)
            except Exception:
                pass

            self._log(self.clone_log, "\n✅ Transfer complete!\n", SUCCESS)
            self._stop_prog()

        threading.Thread(target=_do, daemon=True).start()

    def _clone_stop(self):
        self.cloner_stop_flag = True
        self._log(self.clone_log, "⏹ Stopping...\n", YELLOW)

    def _clone_via_pc(self):
        """Two-step: backup source → restore to target"""
        messagebox.showinfo("📲 Via PC Method",
            "Step 1: Backup tab se Source device ka backup lo\n"
            "Step 2: Target device connect karo\n"
            "Step 3: Backup tab se Restore karo\n\n"
            "Ye safest method hai for full clone.")
