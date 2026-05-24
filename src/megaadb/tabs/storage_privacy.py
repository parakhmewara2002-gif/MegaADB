"""Storage + Privacy tab — disk tree, dupes, QR pair, tracker scan, perm audit.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import re
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, GREEN, BLUE, RED, SUBTEXT,
    FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class StoragePrivacyTabMixin(TabMixinBase):
    """Adds the '🔒 Storage+Priv' tab to MegaADB."""

    def _tab_storage_privacy(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔒 Storage+Priv")

        tk.Label(frame, text="🔒 Storage + Privacy Suite",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

        st = tk.Frame(frame, bg=BG3, pady=4); st.pack(fill="x", padx=10, pady=4)
        tk.Label(st, text="💾 Storage:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(st, "📊 Disk Usage Tree",
                  lambda: self._sp_disk_tree(), "G.TButton").pack(side="left", padx=2)
        self._btn(st, "🔍 Top 20 Heaviest Dirs",
                  lambda: self._sp_top_dirs(), "B.TButton").pack(side="left", padx=2)
        self._btn(st, "👯 Duplicate Files",
                  lambda: self._sp_dupes(), "P.TButton").pack(side="left", padx=2)
        self._btn(st, "🗑 Empty Folders",
                  lambda: self._sp_empty_dirs(), "Y.TButton").pack(side="left", padx=2)

        ap = tk.Frame(frame, bg=BG3, pady=4); ap.pack(fill="x", padx=10, pady=4)
        tk.Label(ap, text="📡 Wireless ADB:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(ap, "📷 QR Pair Code",
                  lambda: self._sp_qr_pair(), "G.TButton").pack(side="left", padx=2)
        self._btn(ap, "📖 Wireless Setup Guide",
                  lambda: self._sp_wireless_guide(), "B.TButton").pack(side="left", padx=2)

        pr = tk.Frame(frame, bg=BG3, pady=4); pr.pack(fill="x", padx=10, pady=4)
        tk.Label(pr, text="🔍 Privacy:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(pr, "🕵 Tracker Scan",
                  lambda: self._sp_tracker_scan(), "P.TButton").pack(side="left", padx=2)
        self._btn(pr, "🔓 Permission Audit",
                  lambda: self._sp_perm_audit(), "R.TButton").pack(side="left", padx=2)
        self._btn(pr, "🎤 Mic/Cam Usage Log",
                  lambda: self._sp_mic_cam_log(), "Y.TButton").pack(side="left", padx=2)
        self._btn(pr, "📡 Network Connections",
                  lambda: self._sp_conn_log(), "O.TButton").pack(side="left", padx=2)

        lf, self.sp_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _sp_disk_tree(self):
        def _do():
            self._start_prog()
            self._log(self.sp_log, "📊 Reading storage tree (top dirs)...\n", BLUE)
            out, _, _ = self._adb(["shell","du","-sh","/sdcard/*","2>/dev/null"], timeout=60)
            total = 0
            entries = []
            for line in (out or "").splitlines():
                m = re.match(r"^(\S+)\s+(.+)$", line.strip())
                if not m: continue
                size_s = m.group(1)
                path = m.group(2)
                size_b = 0
                try:
                    if size_s.endswith("K"): size_b = float(size_s[:-1])*1024
                    elif size_s.endswith("M"): size_b = float(size_s[:-1])*1024*1024
                    elif size_s.endswith("G"): size_b = float(size_s[:-1])*1024*1024*1024
                    elif size_s.endswith("T"): size_b = float(size_s[:-1])*1024*1024*1024*1024
                    else: size_b = float(size_s)
                except Exception: pass
                entries.append((path, size_s, size_b))
                total += size_b
            entries.sort(key=lambda x: -x[2])
            for path, size_s, size_b in entries:
                pct = (size_b/total*100) if total else 0
                bar = "█" * int(pct/2)
                self._log(self.sp_log, f"  {size_s:>8}  {pct:5.1f}%  {bar} {path}\n")
            self._log(self.sp_log, f"\n  TOTAL: {total/1024/1024/1024:.2f} GB\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sp_top_dirs(self):
        def _do():
            self._start_prog()
            out, _, _ = self._shell("du -h /sdcard 2>/dev/null | sort -hr | head -20", timeout=120)
            self._log(self.sp_log, "🔍 Top 20:\n" + (out or "(empty)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sp_dupes(self):
        def _do():
            self._start_prog()
            self._log(self.sp_log, "👯 Finding duplicate files by md5 (slow on large /sdcard)...\n", BLUE)
            out, _, _ = self._adb(["shell",
                "find /sdcard -type f -size +100k -exec md5sum {} \\; 2>/dev/null | sort | awk '{c[$1]++;m[$1]=m[$1] \" \" $2} END {for (k in c) if (c[k]>1) print c[k] \" copies of\" m[k]}'"],
                timeout=600)
            self._log(self.sp_log, out or "(no duplicates found)" + "\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sp_empty_dirs(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","find","/sdcard","-type","d","-empty"], timeout=60)
            self._log(self.sp_log, "🗑 Empty folders:\n" + (out or "(none)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sp_qr_pair(self):
        try:
            import qrcode
        except ImportError:
            messagebox.showerror("📷","qrcode package not installed.\n  pip install qrcode[pil]")
            return
        ip = simpledialog.askstring("Pair","Your PC IP (where adb runs):", parent=self.root,
                                     initialvalue="192.168.1.100")
        if not ip: return
        port = simpledialog.askstring("Pair","ADB pair port (e.g. 37123):", parent=self.root,
                                       initialvalue="37123")
        if not port: return
        code = simpledialog.askstring("Pair","6-digit pair code:", parent=self.root,
                                       initialvalue="123456")
        if not code: return
        pair_string = f"WIFI:T:ADB;S:{ip}:{port};P:{code};;"
        d = tk.Toplevel(self.root); d.title("📷 ADB Pair QR")
        d.configure(bg=BG)
        qr = qrcode.QRCode(box_size=10, border=2)
        qr.add_data(pair_string); qr.make()
        from PIL import ImageTk
        img = qr.make_image(fill_color="white", back_color="black")
        photo = ImageTk.PhotoImage(img)
        lbl = tk.Label(d, image=photo, bg=BG); lbl.image = photo; lbl.pack(padx=10, pady=10)
        tk.Label(d, text="Scan with: Settings → Dev Options → Wireless debugging → Pair with QR",
                 bg=BG, fg=GREEN, font=FONT_SM, wraplength=400, justify="center").pack(pady=8)

    def _sp_wireless_guide(self):
        guide = """📖 Wireless ADB Setup (Android 11+)
═══════════════════════════════════════

ON PHONE:
  1. Enable Developer Options
  2. Settings → Developer Options → Wireless debugging
  3. Turn it ON
  4. Note the IP:PORT shown
  5. For first connect: tap "Pair device with QR code"
     OR "Pair device with pairing code"

ON PC:
  Method A (QR code):
    Click '📷 QR Pair Code' button above
    Enter your PC's IP, the pair port, and 6-digit code
    Scan the QR with phone

  Method B (pairing code):
    adb pair <phone-ip>:<pair-port>
    Enter 6-digit code shown on phone
    Then: adb connect <phone-ip>:<adb-port>

  Method C (no pair needed — older Android 9/10):
    Connect USB → adb tcpip 5555 → unplug
    adb connect <phone-ip>:5555

⚠ Both PC and phone must be on same WiFi.
⚠ Pair port and connect port are different (Android 11+).
"""
        self._show_popup("📖 Wireless ADB Setup", guide)

    def _sp_tracker_scan(self):
        pkg = simpledialog.askstring("Tracker Scan","Package to scan (or 'all'):",
                                      parent=self.root, initialvalue="all")
        if not pkg: return
        trackers = [
            ("Google Analytics", "com.google.android.gms.analytics"),
            ("Firebase",         "com.google.firebase"),
            ("Crashlytics",      "com.crashlytics"),
            ("Facebook SDK",     "com.facebook"),
            ("AppLovin",         "com.applovin"),
            ("AdMob",            "com.google.ads"),
            ("Unity Ads",        "com.unity3d.ads"),
            ("Branch.io",        "io.branch"),
            ("Mixpanel",         "com.mixpanel"),
            ("Amplitude",        "com.amplitude"),
            ("Flurry",           "com.flurry"),
            ("AppsFlyer",        "com.appsflyer"),
            ("Adjust",           "com.adjust"),
            ("Mopub",            "com.mopub"),
            ("Tenjin",           "com.tenjin"),
        ]
        def _do():
            self._start_prog()
            if pkg == "all":
                out, _, _ = self._adb(["shell","pm","list","packages","-3"], timeout=15)
                pkgs = [p.replace("package:","").strip() for p in out.splitlines() if "package:" in p]
            else:
                pkgs = [pkg]
            results = {}
            for p in pkgs[:30]:
                self._log(self.sp_log, f"🔍 {p}...\n", SUBTEXT)
                cls, _, _ = self._shell(f"dumpsys package {p} | grep -i 'tracker\\|analytic\\|firebase\\|ad'", timeout=15)
                found = []
                for tname, sig in trackers:
                    if sig.lower() in (cls or "").lower():
                        found.append(tname)
                if found:
                    results[p] = found
                    self._log(self.sp_log, f"  ⚠ {len(found)} trackers: {', '.join(found)}\n", RED)
            self._log(self.sp_log, f"\n━━ Summary ━━\n{len(results)} of {len(pkgs)} apps have known trackers\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sp_perm_audit(self):
        def _do():
            self._start_prog()
            self._log(self.sp_log, "🔓 Auditing dangerous permissions across apps...\n", BLUE)
            dangerous = [
                "android.permission.READ_SMS","android.permission.SEND_SMS",
                "android.permission.READ_CONTACTS","android.permission.READ_CALL_LOG",
                "android.permission.CAMERA","android.permission.RECORD_AUDIO",
                "android.permission.ACCESS_FINE_LOCATION","android.permission.READ_PHONE_STATE",
                "android.permission.READ_EXTERNAL_STORAGE",
                "android.permission.WRITE_EXTERNAL_STORAGE",
                "android.permission.SYSTEM_ALERT_WINDOW",
                "android.permission.BIND_ACCESSIBILITY_SERVICE",
            ]
            out, _, _ = self._adb(["shell","pm","list","packages","-3"], timeout=15)
            pkgs = [p.replace("package:","").strip() for p in out.splitlines() if "package:" in p]
            for p in pkgs[:50]:
                perm_out, _, _ = self._shell(f"dumpsys package {p} | grep permission", timeout=15)
                found = [d.split(".")[-1] for d in dangerous if d in perm_out]
                if len(found) >= 3:
                    self._log(self.sp_log, f"⚠ {p} ({len(found)}): {', '.join(found)}\n", RED)
            self._log(self.sp_log, "Done.\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sp_mic_cam_log(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.PACKAGE_USAGE_STATS"], timeout=8)
            out, _, _ = self._shell("dumpsys appops | grep -A2 'CAMERA\\|RECORD_AUDIO'", timeout=15)
            self._log(self.sp_log, "🎤 Mic/Cam ops (recent):\n" + (out or "(empty)") + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _sp_conn_log(self):
        def _do():
            out, _, _ = self._adb(["shell","ss","-tunap"], timeout=10)
            if not out.strip():
                out, _, _ = self._adb(["shell","netstat","-natp"], timeout=10)
            self._log(self.sp_log, "📡 Connections:\n" + (out[:4000] if out else "(none)") + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()
