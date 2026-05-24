"""Mini Tools tab — Vibration patterns + NFC + Splash/Icon ripper + Captive portal.

Sub-tabbed collection of small utilities that don't warrant their own tabs.
Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import time
import tkinter as tk
import zipfile
from tkinter import ttk, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, ENTRY_BG, BLUE, GREEN, RED, YELLOW, TEXT, SUBTEXT,
    FONT, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class MiniToolsTabMixin(TabMixinBase):
    """Adds the '🧩 Mini Tools' tab to MegaADB."""

    def _tab_mini_tools(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🧩 Mini Tools")
        tk.Label(frame, text="🧩 Mini Tools — Vibration / NFC / Splash / Captive",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        sub = ttk.Notebook(frame); sub.pack(fill="both", expand=True, padx=8, pady=6)

        # Vibration sub-tab
        v = ttk.Frame(sub, style="Dark.TFrame"); sub.add(v, text="📳 Vibration")
        tk.Label(v, text="Test vibration patterns. Custom = comma-sep ms (on,off,on,off...)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=4)
        for label, pattern in (
            ("Short tap (50ms)", "50"),
            ("Long buzz (1000ms)", "1000"),
            ("3 quick (50,100,50,100,50)", "50,100,50,100,50"),
            ("SOS (...---...)", "200,100,200,100,200,300,500,100,500,100,500,300,200,100,200,100,200"),
            ("Heartbeat", "200,200,200,1000"),
        ):
            self._btn(v, label, lambda p=pattern: self._mn_vib(p), "G.TButton").pack(anchor="w", padx=10, pady=2)
        cv = tk.Frame(v, bg=BG); cv.pack(fill="x", padx=10, pady=8)
        self.mn_vib_pattern = tk.StringVar(value="100,50,100,50,100")
        tk.Entry(cv, textvariable=self.mn_vib_pattern, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=2, fill="x", expand=True)
        self._btn(cv, "▶ Custom",
                  lambda: self._mn_vib(self.mn_vib_pattern.get()), "P.TButton").pack(side="left", padx=2)

        # NFC sub-tab
        n = ttk.Frame(sub, style="Dark.TFrame"); sub.add(n, text="📡 NFC")
        tk.Label(n, text="NFC reader/writer (needs NFC-enabled phone + app like NFC Tools)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=4)
        nb = tk.Frame(n, bg=BG3, pady=4); nb.pack(fill="x", padx=10, pady=4)
        self._btn(nb, "📡 Check NFC status", lambda: self._mn_nfc_status(), "G.TButton").pack(side="left", padx=2)
        self._btn(nb, "▶ Enable NFC",
                  lambda: self._adb(["shell", "svc", "nfc", "enable"], 8),
                  "B.TButton").pack(side="left", padx=2)
        self._btn(nb, "⏹ Disable NFC",
                  lambda: self._adb(["shell", "svc", "nfc", "disable"], 8),
                  "R.TButton").pack(side="left", padx=2)
        self._btn(nb, "📖 Read via NFC Tools app",
                  lambda: self._adb(["shell", "am", "start", "com.wakdev.wdnfc"], 8),
                  "Y.TButton").pack(side="left", padx=2)

        # Splash + Icon ripper sub-tab
        s = ttk.Frame(sub, style="Dark.TFrame"); sub.add(s, text="🖼 Splash/Icon Ripper")
        tk.Label(s, text="Extract splash screens + launcher icons from any APK",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=4)
        sr = tk.Frame(s, bg=BG3, pady=4); sr.pack(fill="x", padx=10, pady=4)
        self._btn(sr, "📦 Pick APK + rip", lambda: self._mn_rip_apk(), "G.TButton").pack(side="left", padx=2)
        self._btn(sr, "📱 Rip from installed pkg", lambda: self._mn_rip_pkg(), "B.TButton").pack(side="left", padx=2)

        # Captive portal sub-tab
        c = ttk.Frame(sub, style="Dark.TFrame"); sub.add(c, text="🚪 Captive Portal")
        tk.Label(c, text="Hotel/airport WiFi login helpers",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=4)
        cb = tk.Frame(c, bg=BG3, pady=4); cb.pack(fill="x", padx=10, pady=4)
        self._btn(cb, "🚪 Open captive portal page",
                  lambda: self._adb(["shell", "am", "start", "-a", "android.intent.action.VIEW",
                                     "-d", "http://connectivitycheck.gstatic.com/generate_204"], 10),
                  "G.TButton").pack(side="left", padx=2)
        self._btn(cb, "🌐 Force re-detect", lambda: self._mn_captive_redetect(), "B.TButton").pack(side="left", padx=2)
        self._btn(cb, "🔧 DNS to 8.8.8.8 (fix captive)",
                  lambda: self._mn_captive_dns(), "P.TButton").pack(side="left", padx=2)

        lf, self.mn_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _mn_vib(self, pattern):
        parts = pattern.split(",")
        if len(parts) == 1:
            self._adb(["shell", "cmd", "vibrator", "vibrate", "oneshot", parts[0]], timeout=5)
        else:
            cmd = ["shell", "cmd", "vibrator", "vibrate", "pattern"] + parts
            self._adb(cmd, timeout=5)
        self._log(self.mn_log, f"📳 {pattern}ms\n", YELLOW)

    def _mn_nfc_status(self):
        out, _, _ = self._adb(["shell", "dumpsys", "nfc", "|", "head", "-30"], timeout=10)
        self._log(self.mn_log, "📡 NFC:\n" + (out or "(disabled/not present)") + "\n", BLUE)

    def _mn_rip_apk(self):
        f = filedialog.askopenfilename(filetypes=[("APK", "*.apk")])
        if not f:
            return
        dest = filedialog.askdirectory(title="Save assets to")
        if not dest:
            return
        try:
            with zipfile.ZipFile(f) as z:
                count = 0
                for n in z.namelist():
                    if (n.endswith(".png") or n.endswith(".webp") or n.endswith(".jpg")) \
                       and ("mipmap" in n or "drawable" in n):
                        z.extract(n, dest); count += 1
                self._log(self.mn_log, f"🖼 Extracted {count} images to {dest}\n", GREEN)
        except Exception as e:
            self._log(self.mn_log, f"❌ {e}\n", RED)

    def _mn_rip_pkg(self):
        pkg = simpledialog.askstring("Pkg", "Package on device:", parent=self.root)
        if not pkg:
            return
        out, _, _ = self._adb(["shell", "pm", "path", pkg], timeout=15)
        for line in out.splitlines():
            if line.startswith("package:"):
                remote = line.replace("package:", "").strip()
                import sys
                base = os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) \
                    or os.getcwd()
                local = os.path.join(base, f"_{pkg}.apk")
                self._adb(["pull", remote, local], timeout=120)
                dest = filedialog.askdirectory(title="Save assets to")
                if dest:
                    try:
                        with zipfile.ZipFile(local) as z:
                            count = 0
                            for n in z.namelist():
                                if (n.endswith(".png") or n.endswith(".webp")) \
                                   and ("mipmap" in n or "drawable" in n):
                                    z.extract(n, dest); count += 1
                            self._log(self.mn_log, f"🖼 {count} images extracted\n", GREEN)
                    except Exception as e:
                        self._log(self.mn_log, f"❌ {e}\n", RED)
                try:
                    os.remove(local)
                except Exception:
                    pass
                return

    def _mn_captive_redetect(self):
        self._adb(["shell", "svc", "wifi", "disable"], timeout=8); time.sleep(1)
        self._adb(["shell", "svc", "wifi", "enable"], timeout=8)
        self._log(self.mn_log, "🌐 WiFi cycle\n", GREEN)

    def _mn_captive_dns(self):
        self._adb(["shell", "settings", "put", "global", "private_dns_mode", "hostname"], timeout=8)
        self._adb(["shell", "settings", "put", "global", "private_dns_specifier", "dns.google"], timeout=8)
        self._log(self.mn_log, "🔧 Private DNS → dns.google\n", GREEN)
