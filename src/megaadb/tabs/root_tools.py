"""Root Tools tab — one-click root status check / Magisk patch / adb root.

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
    BG, PANEL,
    GREEN, RED, SUBTEXT, SUCCESS, YELLOW,
    FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class RootToolsTabMixin(TabMixinBase):
    """Adds the '🔓 Root Tools' tab to MegaADB."""

    def _tab_root_tools(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔓 Root Tools")

        tk.Label(frame, text="⚡ One-Click Root Tools", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)
        tk.Label(frame, text="⚠ USE AT YOUR OWN RISK — May void warranty. Always backup first.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,2))
        # Guardrail: SDK compatibility warning
        self.root_compat_var = tk.StringVar(value="⏳ Connect device to check compatibility")
        tk.Label(frame, textvariable=self.root_compat_var, bg=BG, fg=YELLOW, font=FONT_SM).pack(pady=(0,6))

        cards = tk.Frame(frame, bg=BG)
        cards.pack(fill="x", padx=15)

        root_actions = [
            ("📦 Check Root Status", self._root_check_status, "B.TButton",
             "Checks if device is already rooted (su binary, Magisk, SuperSU)"),
            ("🔍 Check Magisk", self._root_check_magisk, "G.TButton",
             "Detects installed Magisk version and status"),
            ("📲 Install Magisk via ADB", self._root_install_magisk, "P.TButton",
             "Sideload Magisk Manager APK to device"),
            ("🩹 Patch Boot Image", self._root_patch_boot, "O.TButton",
             "Pull boot.img, patch with Magisk, push back"),
            ("🔬 ADB Root (Debug builds)", self._root_adb_root, "Y.TButton",
             "Run 'adb root' — only works on eng/userdebug builds"),
            ("📋 Root Apps List", self._root_list_granted, "TButton",
             "List apps that have been granted root access"),
        ]

        for i, (txt, cmd, sty, tip) in enumerate(root_actions):
            col = i % 2
            if col == 0:
                rframe = tk.Frame(cards, bg=BG)
                rframe.pack(fill="x", pady=3)
            card = tk.Frame(rframe, bg=PANEL, padx=12, pady=8)
            card.pack(side="left", fill="both", expand=True, padx=5)
            self._btn(card, txt, cmd, sty).pack(fill="x")
            tk.Label(card, text=tip, bg=PANEL, fg=SUBTEXT, font=("Consolas",8), wraplength=280).pack(pady=(4,0))

        lf, self.root_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=10)

    def _root_check_status(self):
        def _do():
            self._start_prog()
            self._log(self.root_log, "🔍 Checking root status...\n", GREEN)
            checks = [
                ("su binary", ["shell", "which su"]),
                ("Magisk", ["shell", "which magisk"]),
                ("SuperSU", ["shell", "ls /system/xbin/su"]),
                ("Root via id", ["shell", "su -c id"]),
            ]
            for name, args in checks:
                out, err, rc = self._adb(args)
                result = out.strip() or err.strip()
                symbol = "✅" if result and "not found" not in result.lower() and rc == 0 else "❌"
                self._log(self.root_log, f"  {symbol} {name}: {result or 'Not found'}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_check_magisk(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell", "magisk --version"])
            if out.strip():
                self._log(self.root_log, f"✅ Magisk version: {out.strip()}\n", SUCCESS)
            else:
                out2, _, _ = self._adb(["shell", "pm list packages | grep magisk"])
                if out2.strip():
                    self._log(self.root_log, f"✅ Magisk package found: {out2.strip()}\n", SUCCESS)
                else:
                    self._log(self.root_log, "❌ Magisk not detected on this device.\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_guardrail(self, action_name):
        """Check safety before dangerous root actions. Returns True if safe to proceed."""
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON — root operations disabled.", parent=self.root)
            return False
        if not self._dev():
            messagebox.showwarning("📱 No Device", "Connect a device first.", parent=self.root)
            return False
        sdk = getattr(self, "device_sdk", 0)
        warn = []
        if sdk > 0:
            android_ver = {21:"5",22:"5.1",23:"6",24:"7",25:"7.1",26:"8",27:"8.1",28:"9",
                           29:"10",30:"11",31:"12",32:"12L",33:"13",34:"14",35:"15"}.get(sdk, f"SDK{sdk}")
            self.root_compat_var.set(f"Device: Android {android_ver} (SDK {sdk})")
            if sdk >= 30:
                warn.append(f"⚠ Android {android_ver} (SDK {sdk}) — AVB/Verified Boot may re-lock after root.")
            if sdk >= 33:
                warn.append("⚠ Android 13+ — many root methods restricted. Risk of bootloop.")
        warn.append(f"🔴 '{action_name}' can BRICK your device if done incorrectly.")
        warn.append("✅ Ensure you have a full backup before proceeding.")
        msg = "\n".join(warn) + "\n\nAre you sure you want to continue?"
        return messagebox.askyesno(f"⚠ Guardrail — {action_name}", msg, parent=self.root)

    def _root_install_magisk(self):
        if not self._root_guardrail("Install Magisk"): return
        apk = filedialog.askopenfilename(title="Select Magisk APK", filetypes=[("APK","*.apk")])
        if not apk: return
        if not messagebox.askyesno("⚠ Confirm", "Install Magisk APK to device?\nThis is the first step of rooting.", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._log(self.root_log, f"📲 Installing Magisk: {os.path.basename(apk)}\n", YELLOW)
            out, err, _ = self._adb(["install", "-r", apk], timeout=120)
            msg = f"✅ Installed! {out}" if "Success" in out else f"❌ Failed: {err or out}"
            self._log(self.root_log, msg + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_patch_boot(self):
        if not self._root_guardrail("Patch Boot Image"): return
        messagebox.showinfo("📖 Instructions",
            "1. Use 'adb pull /dev/block/bootdevice/by-name/boot boot.img' manually first.\n"
            "2. Copy boot.img to phone.\n"
            "3. In Magisk Manager → Install → Select boot.img → Patch.\n"
            "4. Pull patched_boot.img and flash with fastboot.\n\n"
            "This tool will pull boot.img for you automatically if device is rooted.")
        if not messagebox.askyesno("Pull boot.img?", "Try to pull boot.img from device now?"):
            return
        dest = filedialog.asksaveasfilename(defaultextension=".img", initialfile="boot.img")
        if dest:
            def _do():
                self._start_prog()
                self._log(self.root_log, "📦 Pulling boot.img...\n", YELLOW)
                out, err, rc = self._adb(["shell", "dd if=/dev/block/bootdevice/by-name/boot of=/sdcard/boot.img bs=4096"], timeout=60)
                if rc == 0:
                    out2, err2, rc2 = self._adb(["pull", "/sdcard/boot.img", dest], timeout=60)
                    self._log(self.root_log, f"✅ Saved to: {dest}\n", SUCCESS)
                else:
                    self._log(self.root_log, f"❌ Failed (need root or different partition path): {err}\n", RED)
                self._stop_prog()
            threading.Thread(target=_do, daemon=True).start()

    def _root_adb_root(self):
        if not self._root_guardrail("ADB Root"): return
        def _do():
            self._start_prog()
            self._log(self.root_log, "🔬 Running 'adb root'...\n", YELLOW)
            result = subprocess.run([ADB_PATH, "root"], capture_output=True, text=True, timeout=15,
                creationflags=NO_WINDOW)
            msg = result.stdout.strip() or result.stderr.strip()
            color = SUCCESS if "restarting" in msg.lower() or "already" in msg.lower() else RED
            self._log(self.root_log, f"  {msg}\n", color)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _root_list_granted(self):
        def _do():
            self._start_prog()
            self._log(self.root_log, "📋 Apps with root access:\n", GREEN)
            out, _, _ = self._adb(["shell", "sqlite3 /data/data/com.topjohnwu.magisk/databases/magisk.db 'select package_name,policy from policies'"], timeout=15)
            if out.strip():
                for line in out.strip().split("\n"):
                    self._log(self.root_log, f"  {line}\n")
            else:
                self._log(self.root_log, "  (No data — Magisk may not be installed or needs root)\n", SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
