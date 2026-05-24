"""Anti-Stalkerware Detector tab — defensive scanner for known spyware.

Scans for known spyware package fingerprints (mSpy, FlexiSpy, Pegasus
indicators, Cocospy, Cerberus, etc.), suspicious permission combinations,
accessibility services, device admins, and hidden processes.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, BLUE, GREEN, RED, YELLOW, ORANGE, SUBTEXT,
    FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class StalkerwareTabMixin(TabMixinBase):
    """Adds the '🕵 Anti-Stalkerware' tab to MegaADB."""

    STALKERWARE_PKGS = [
        ("mSpy", "com.mspy.lite"), ("mSpy", "com.mspy.locator"),
        ("FlexiSpy", "com.flexispy"), ("FlexiSpy", "com.cydia.unrestrict"),
        ("Cocospy", "com.cocospy"),
        ("Hoverwatch", "com.refog.kidlogger"),
        ("KidLogger", "kidlogger.parent"),
        ("Spyzie", "com.spyzie"),
        ("Highster", "com.androidlost"),
        ("Cerberus", "com.lsdroid.cerberus"),
        ("FlexiNet", "net.flexispy"),
        ("eSurv", "com.android.protect"),
        ("Pegasus indicator", "com.android.providers.bridge"),
        ("Pegasus indicator", "net.hiviewsdk.fota"),
        ("TheTruthSpy", "com.thetruthspy"),
        ("XNSPY", "com.xnspy"),
        ("Hoverwatch", "com.actionspy"),
        ("SpyHuman", "com.spyhuman.spyapp"),
        ("Spyera", "com.spyera"),
        ("AppMia", "com.appmia"),
        ("PhoneSpector", "com.phonespector"),
    ]
    STALKERWARE_PATHS = [
        "/data/local/tmp/.spy", "/system/app/SystemUpdate.apk",
        "/system/priv-app/Spy.apk", "/data/system/sysservice",
        "/sdcard/Android/.sys", "/data/.config/spy",
    ]

    def _tab_stalkerware(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🕵 Anti-Stalkerware")
        tk.Label(frame, text="🕵 Stalkerware Detector — Defensive scanner",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Scan for known spyware fingerprints (mSpy, FlexiSpy, Pegasus indicators, Cocospy, etc.)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self._btn(ctrl, "🔍 Full Scan", lambda: self._sw_scan(), "R.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📋 Suspicious Permissions",
                  lambda: self._sw_perm_scan(), "Y.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📡 Accessibility services",
                  lambda: self._sw_access_scan(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🔐 Device admins",
                  lambda: self._sw_admin_scan(), "P.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "👁 Hidden processes",
                  lambda: self._sw_proc_scan(), "O.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "💾 Export report",
                  lambda: self._sw_export(), "G.TButton").pack(side="right", padx=2)

        lf, self.sw_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _sw_scan(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._start_prog()
            self._log(self.sw_log, "🕵 Stalkerware scan starting...\n\n", BLUE)
            out, _, _ = self._adb(["shell", "pm", "list", "packages", "-a"], timeout=15)
            installed = [ln.replace("package:", "").strip()
                          for ln in (out or "").splitlines() if ln.strip()]
            found = []
            for name, pkg_sig in self.STALKERWARE_PKGS:
                for p in installed:
                    if pkg_sig.lower() in p.lower():
                        found.append((name, p))
            if found:
                self._log(self.sw_log, f"🚨 {len(found)} KNOWN STALKERWARE FOUND:\n", RED)
                for n, p in found:
                    self._log(self.sw_log, f"   • [{n}] {p}\n", RED)
            else:
                self._log(self.sw_log, "✅ No known stalkerware packages detected\n", GREEN)
            self._log(self.sw_log, "\n📂 Checking suspicious paths...\n", BLUE)
            for path in self.STALKERWARE_PATHS:
                out, _, _ = self._adb(["shell", "ls", path, "2>/dev/null"], timeout=8)
                if out.strip():
                    self._log(self.sw_log, f"  ⚠ Found: {path}\n", RED)
            self._log(self.sw_log, "\n✅ Path scan complete\n\n", GREEN)
            self._sw_perm_scan_inner()
            self._sw_access_scan_inner()
            self._sw_admin_scan_inner()
            self._log(self.sw_log, "\n━━━ SCAN COMPLETE ━━━\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_perm_scan_inner(self):
        self._log(self.sw_log, "🔐 Apps with SUS combo (SMS+CAMERA+MIC+LOC+ACCESSIBILITY)...\n", BLUE)
        out, _, _ = self._adb(["shell", "pm", "list", "packages", "-3"], timeout=15)
        pkgs = [ln.replace("package:", "").strip()
                 for ln in (out or "").splitlines() if ln.strip()]
        sus_perms = ["READ_SMS", "RECORD_AUDIO", "CAMERA",
                      "ACCESS_FINE_LOCATION", "BIND_ACCESSIBILITY_SERVICE"]
        for p in pkgs[:80]:
            o, _, _ = self._shell(f"dumpsys package {p} | grep permission", timeout=12)
            n = sum(1 for s in sus_perms if s in (o or ""))
            if n >= 4:
                self._log(self.sw_log, f"  ⚠ {p} ({n}/5 dangerous combo)\n", ORANGE)

    def _sw_perm_scan(self):
        threading.Thread(target=lambda: (self._start_prog(), self._sw_perm_scan_inner(), self._stop_prog()),
                          daemon=True).start()

    def _sw_access_scan_inner(self):
        out, _, _ = self._adb(["shell", "settings", "get", "secure", "enabled_accessibility_services"], timeout=8)
        self._log(self.sw_log, "\n♿ Accessibility services enabled:\n", BLUE)
        if out and out.strip() not in ("null", ""):
            for svc in out.strip().split(":"):
                self._log(self.sw_log, f"  • {svc}\n", YELLOW)
        else:
            self._log(self.sw_log, "  (none)\n", GREEN)

    def _sw_access_scan(self):
        threading.Thread(target=lambda: (self._start_prog(), self._sw_access_scan_inner(), self._stop_prog()),
                          daemon=True).start()

    def _sw_admin_scan_inner(self):
        out, _, _ = self._adb(["shell", "dpm", "list-owners"], timeout=10)
        out2, _, _ = self._adb(["shell", "dumpsys", "device_policy"], timeout=15)
        self._log(self.sw_log, "\n🔐 Device admins:\n", BLUE)
        self._log(self.sw_log, (out + "\n" + (out2[:1500] if out2 else "")), YELLOW)

    def _sw_admin_scan(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._start_prog()
            self._sw_admin_scan_inner()
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_proc_scan(self):
        def _do():
            out, _, _ = self._adb(["shell", "ps", "-A"], timeout=15)
            self._log(self.sw_log, "👁 Process list:\n" + (out or "")[:5000] + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _sw_export(self):
        dest = filedialog.asksaveasfilename(defaultextension=".txt",
                                             initialfile=f"stalkerware_scan_{int(time.time())}.txt")
        if not dest:
            return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(self.sw_log.get("1.0", "end"))
            messagebox.showinfo("💾", "Report saved")
        except Exception as e:
            messagebox.showerror("❌", str(e))
