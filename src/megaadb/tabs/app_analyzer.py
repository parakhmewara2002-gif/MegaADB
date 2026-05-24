"""APK / App Analyzer tab — basic info, permissions, storage/battery/data usage, AI review, extract.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import threading
import zipfile
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL,
    GREEN, RED, SUBTEXT, SUCCESS, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AppAnalyzerTabMixin(TabMixinBase):
    """Adds the '🔬 APK Analyzer' tab to MegaADB."""

    def _tab_app_analyzer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔬 APK Analyzer")

        tk.Label(frame, text="🔬 App & APK Analyzer",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))

        # APK file selector
        file_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=8)
        file_frame.pack(fill="x", padx=8, pady=4)
        row1 = tk.Frame(file_frame, bg=PANEL); row1.pack(fill="x", pady=2)
        tk.Label(row1, text="APK File:", bg=PANEL, fg=TEXT,
                 font=FONT_B, width=12, anchor="w").pack(side="left")
        self.apk_path_var = tk.StringVar(value="No file selected")
        tk.Label(row1, textvariable=self.apk_path_var,
                 bg=PANEL, fg=SUBTEXT, font=("Consolas", 8),
                 width=50, anchor="w").pack(side="left", padx=4)
        self._btn(row1, "📂 Browse APK",
                  lambda: self.apk_path_var.set(
                      filedialog.askopenfilename(
                          filetypes=[("APK", "*.apk"), ("All", "*.*")]
                      ) or self.apk_path_var.get()),
                  "B.TButton").pack(side="left", padx=4)
        row2 = tk.Frame(file_frame, bg=PANEL); row2.pack(fill="x", pady=2)
        tk.Label(row2, text="Or Package:", bg=PANEL, fg=TEXT,
                 font=FONT_B, width=12, anchor="w").pack(side="left")
        self.apk_pkg_var = tk.StringVar()
        tk.Entry(row2, textvariable=self.apk_pkg_var,
                 bg=BG2, fg=TEXT, font=FONT, width=30,
                 relief="flat", insertbackground=GREEN).pack(side="left", padx=4)
        tk.Label(row2, text="(e.g. com.whatsapp)",
                 bg=PANEL, fg=SUBTEXT, font=FONT).pack(side="left")

        btn_row = tk.Frame(frame, bg=BG3, pady=6); btn_row.pack(fill="x", padx=8)
        actions = [
            ("📋 Basic Info",       self._apk_basic_info,    "B.TButton"),
            ("🔐 Permissions",      self._apk_permissions,   "G.TButton"),
            ("📊 Storage Usage",    self._apk_storage,       "O.TButton"),
            ("🔋 Battery Usage",    self._apk_battery,       "Y.TButton"),
            ("🌐 Data Usage",       self._apk_data_usage,    "TButton"),
            ("🧠 AI Review",        self._apk_ai_review,     "P.TButton"),
            ("💾 Extract APK",      self._apk_extract,       "TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(btn_row, txt, cmd, sty).pack(side="left", padx=3)

        lf, self.apk_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=6)

    def _apk_get_target(self):
        """Get package name from input fields."""
        if self.apk_pkg_var.get().strip():
            return self.apk_pkg_var.get().strip(), "package"
        if self.apk_path_var.get() not in ("No file selected", ""):
            return self.apk_path_var.get().strip(), "file"
        messagebox.showwarning("⚠️", "APK file browse karo ya package name enter karo")
        return None, None

    def _apk_basic_info(self):
        target, ttype = self._apk_get_target()
        if not target: return
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n📋 BASIC INFO: {os.path.basename(target)}\n" + "="*40 + "\n", GREEN)
            if ttype == "package":
                pkg = target
            else:
                # Pull package info for installed APK
                out, _, _ = self._adb(["shell",
                    f"pm list packages -f 2>/dev/null | grep '{os.path.basename(target).replace('.apk','')}' | head -5"],
                    timeout=15)
                pkg = out.split("=")[-1].strip() if "=" in out else ""

            if pkg:
                queries = [
                    ("Package",       f"shell pm dump {pkg} 2>/dev/null | grep 'packageName' | head -1"),
                    ("Version",       f"shell pm dump {pkg} 2>/dev/null | grep 'versionName' | head -1"),
                    ("Version Code",  f"shell pm dump {pkg} 2>/dev/null | grep 'versionCode' | head -1"),
                    ("Install Date",  f"shell pm dump {pkg} 2>/dev/null | grep 'firstInstallTime' | head -1"),
                    ("Last Updated",  f"shell pm dump {pkg} 2>/dev/null | grep 'lastUpdateTime' | head -1"),
                    ("Data Dir",      f"shell pm dump {pkg} 2>/dev/null | grep 'dataDir' | head -1"),
                    ("APK Path",      f"shell pm path {pkg}"),
                    ("Is System",     f"shell pm list packages -s 2>/dev/null | grep '{pkg}'"),
                    ("Min SDK",       f"shell pm dump {pkg} 2>/dev/null | grep 'minSdk' | head -1"),
                    ("Target SDK",    f"shell pm dump {pkg} 2>/dev/null | grep 'targetSdk' | head -1"),
                ]
                for label, cmd in queries:
                    out, _, _ = self._adb(cmd.split(" ", 1), timeout=10)
                    val = out.strip()
                    if val:
                        self._log(self.apk_log, f"  {label:<18}: {val[:60]}\n")
            elif ttype == "file" and os.path.exists(target):
                # Analyze APK file directly using zipfile (APK is a zip)
                try:
                    with zipfile.ZipFile(target) as z:
                        files = z.namelist()
                        self._log(self.apk_log, f"  APK File    : {target}\n")
                        self._log(self.apk_log, f"  Size        : {round(os.path.getsize(target)/1024/1024, 2)} MB\n")
                        self._log(self.apk_log, f"  Files       : {len(files)}\n")
                        self._log(self.apk_log, f"  Has native  : {'lib/' in str(files)}\n")
                        self._log(self.apk_log, f"  Has assets  : {'assets/' in str(files)}\n")
                        arches = [f for f in files if f.startswith("lib/")]
                        if arches:
                            arch_dirs = set(f.split("/")[1] for f in arches if "/" in f)
                            self._log(self.apk_log, f"  Arch(es)    : {', '.join(arch_dirs)}\n")
                except Exception as e:
                    self._log(self.apk_log, f"  ❌ Could not read APK: {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_permissions(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n🔐 PERMISSIONS: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell",
                f"pm dump {pkg} 2>/dev/null | grep -A1 'permission'"], timeout=15)
            dangerous = ["READ_SMS","RECEIVE_SMS","RECORD_AUDIO","CAMERA",
                        "ACCESS_FINE_LOCATION","READ_CONTACTS","READ_CALL_LOG",
                        "BIND_ACCESSIBILITY_SERVICE","DEVICE_ADMIN","READ_PHONE_STATE"]
            normal = flagged = 0
            for line in out.splitlines():
                line = line.strip()
                if "android.permission." in line:
                    perm = line.split("android.permission.")[-1].split(":")[0].strip()
                    is_danger = perm in dangerous
                    icon = "🔴" if is_danger else "🟢"
                    self._log(self.apk_log, f"  {icon} {perm}\n",
                              RED if is_danger else SUCCESS)
                    if is_danger: flagged += 1
                    else: normal += 1
            self._log(self.apk_log,
                f"\n  🟢 Normal: {normal}  🔴 Dangerous: {flagged}\n",
                RED if flagged > 3 else SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_storage(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._start_prog()
            self._log(self.apk_log, f"\n📊 STORAGE: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell", f"dumpsys diskstats 2>/dev/null | grep -A5 '{pkg}'"], timeout=10)
            if out.strip():
                self._log(self.apk_log, out + "\n")
            else:
                # Try du command
                for path in [f"/data/data/{pkg}", f"/data/user/0/{pkg}"]:
                    out2, _, rc = self._adb(["shell", f"du -sh {path} 2>/dev/null"], timeout=10)
                    if rc == 0 and out2.strip():
                        self._log(self.apk_log, f"  Data dir  : {out2.strip()}\n")
                # APK size
                out3, _, _ = self._adb(["shell", f"pm path {pkg}"], timeout=8)
                if out3.strip():
                    apk = out3.strip().replace("package:", "")
                    out4, _, _ = self._adb(["shell", f"ls -lh {apk} 2>/dev/null"], timeout=8)
                    if out4.strip():
                        self._log(self.apk_log, f"  APK size  : {out4.strip()}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_battery(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._start_prog()
            self._log(self.apk_log, f"\n🔋 BATTERY USAGE: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell",
                f"dumpsys batterystats 2>/dev/null | grep '{pkg}' | head -20"], timeout=15)
            if out.strip():
                self._log(self.apk_log, out[:2000] + "\n")
            else:
                out2, _, _ = self._adb(["shell",
                    f"dumpsys battery 2>/dev/null | grep -i '{pkg}' | head -10"], timeout=10)
                self._log(self.apk_log,
                    out2.strip() or f"  Battery stats not available for {pkg}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_data_usage(self):
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n🌐 DATA USAGE: {pkg}\n" + "="*40 + "\n", GREEN)
            # Get UID first
            out, _, _ = self._adb(["shell", f"pm dump {pkg} 2>/dev/null | grep 'userId' | head -1"], timeout=10)
            uid_line = out.strip()
            uid = None
            m = re.search(r'userId=(\d+)', uid_line)
            if m: uid = m.group(1)
            if uid:
                out2, _, _ = self._adb(["shell",
                    f"cat /proc/net/xt_qtaguid/stats 2>/dev/null | grep ' {uid} '"], timeout=10)
                if out2.strip():
                    total_rx = total_tx = 0
                    for line in out2.splitlines():
                        parts = line.split()
                        if len(parts) >= 8:
                            try:
                                total_rx += int(parts[5])
                                total_tx += int(parts[7])
                            except (ValueError, IndexError):
                                pass
                    self._log(self.apk_log,
                        f"  📥 Received: {round(total_rx/1024/1024, 2)} MB\n"
                        f"  📤 Sent    : {round(total_tx/1024/1024, 2)} MB\n"
                        f"  📊 Total   : {round((total_rx+total_tx)/1024/1024, 2)} MB\n", SUCCESS)
                else:
                    self._log(self.apk_log, f"  UID: {uid}\n  Data stats not accessible\n")
            else:
                self._log(self.apk_log, "  ❌ Could not get UID\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _apk_ai_review(self):
        if not self.ai_api_key:
            messagebox.showwarning("🔑", "AI API key set karo!"); return
        target, ttype = self._apk_get_target()
        if not target: return
        pkg = target if ttype == "package" else os.path.basename(target).replace(".apk","")
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"\n🧠 AI REVIEW: {pkg}\n" + "="*40 + "\n", GREEN)
            out, _, _ = self._adb(["shell",
                f"pm dump {pkg} 2>/dev/null | grep -E 'version|permission|activity|service' | head -30"],
                timeout=15)
            prompt = (f"Review this Android app: {pkg}\n\nDump info:\n{out[:800]}\n\n"
                     f"Analyze for: 1) Security risks 2) Privacy concerns "
                     f"3) Battery/data impact 4) Overall rating /10\nBe concise.")
            def _done(text):
                self._log(self.apk_log, f"{text}\n", GREEN); self._stop_prog()
            self._ai_call([{"role":"user","content":prompt}],
                system_prompt="You are an Android security expert. Review apps concisely.",
                on_done=_done, on_error=lambda e:(self._log(self.apk_log,f"❌ {e}\n",RED),self._stop_prog()))
        threading.Thread(target=_do, daemon=True).start()

    def _apk_extract(self):
        target, ttype = self._apk_get_target()
        if not target: return
        if ttype != "package":
            messagebox.showinfo("ℹ️", "Installed app ka package name enter karo")
            return
        dest = filedialog.asksaveasfilename(
            defaultextension=".apk",
            filetypes=[("APK", "*.apk")],
            initialfile=f"{target}.apk")
        if not dest: return
        def _do():
            self._start_prog()
            self._log(self.apk_log, f"💾 Extracting APK: {target}\n", GREEN)
            out, _, _ = self._adb(["shell", f"pm path {target}"], timeout=10)
            apk_path = out.strip().replace("package:", "")
            if apk_path:
                _, err, rc = self._adb(["pull", apk_path, dest], timeout=120)
                if rc == 0:
                    self._log(self.apk_log, f"✅ Saved: {dest}\n", SUCCESS)
                else:
                    self._log(self.apk_log, f"❌ Failed: {err}\n", RED)
            else:
                self._log(self.apk_log, "❌ APK path not found\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
