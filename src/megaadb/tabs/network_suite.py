"""Network Suite tab — WiFi analyzer, BT scan, port scan, LAN sweep, speed test.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import re
import socket
import threading
import time
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, ENTRY_BG, BLUE, GREEN, RED, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class NetworkSuiteTabMixin(TabMixinBase):
    """Adds the '📶 Network+' tab to MegaADB."""

    def _tab_network_suite(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📶 Network+")

        tk.Label(frame, text="📶 Network Suite — WiFi / Bluetooth / Ports / Speed",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

        wf = tk.Frame(frame, bg=BG3, pady=4); wf.pack(fill="x", padx=10, pady=4)
        tk.Label(wf, text="📡 WiFi Analyzer:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(wf, "🔍 Scan Networks",
                  lambda: self._ns_wifi_scan(), "G.TButton").pack(side="left", padx=2)
        self._btn(wf, "📊 Channel Graph",
                  lambda: self._ns_wifi_graph(), "B.TButton").pack(side="left", padx=2)
        self._btn(wf, "📡 Current RSSI",
                  lambda: self._ns_wifi_rssi(), "P.TButton").pack(side="left", padx=2)

        bt = tk.Frame(frame, bg=BG3, pady=4); bt.pack(fill="x", padx=10, pady=4)
        tk.Label(bt, text="🔵 Bluetooth:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(bt, "🔍 BT Scan",
                  lambda: self._ns_bt_scan(), "G.TButton").pack(side="left", padx=2)
        self._btn(bt, "📋 Paired",
                  lambda: self._ns_bt_paired(), "B.TButton").pack(side="left", padx=2)

        ps = tk.Frame(frame, bg=BG3, pady=4); ps.pack(fill="x", padx=10, pady=4)
        tk.Label(ps, text="🔌 Port Scan:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self.ns_target = tk.StringVar(value="192.168.1.1")
        self.ns_ports  = tk.StringVar(value="22,80,443,5555,8080,8888")
        tk.Entry(ps, textvariable=self.ns_target, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=16).pack(side="left", padx=2)
        tk.Label(ps, text="Ports:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=2)
        tk.Entry(ps, textvariable=self.ns_ports, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=30).pack(side="left", padx=2)
        self._btn(ps, "🔍 Scan", lambda: self._ns_port_scan(), "G.TButton").pack(side="left", padx=2)
        self._btn(ps, "📡 LAN Sweep (find ADB devices)",
                  lambda: self._ns_lan_sweep(), "B.TButton").pack(side="left", padx=2)

        sp = tk.Frame(frame, bg=BG3, pady=4); sp.pack(fill="x", padx=10, pady=4)
        tk.Label(sp, text="⚡ Speed Test:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(sp, "📶 Run Speed Test (on device)",
                  lambda: self._ns_speed_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(sp, "🌐 Open speedtest.net",
                  lambda: webbrowser.open("https://www.speedtest.net/"), "B.TButton").pack(side="left", padx=2)

        lf, self.ns_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _ns_wifi_scan(self):
        def _do():
            self._start_prog()
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.ACCESS_FINE_LOCATION"], timeout=8)
            self._log(self.ns_log, "🔍 Triggering WiFi scan...\n", BLUE)
            self._adb(["shell","cmd","wifi","start-scan"], timeout=10)
            time.sleep(2)
            out, _, _ = self._adb(["shell","cmd","wifi","list-scan-results"], timeout=15)
            self._log(self.ns_log, (out or "(no results — needs Android 10+ or root)") + "\n")
            out2, _, _ = self._adb(["shell","dumpsys","wifi"], timeout=15)
            ssids = set(re.findall(r"SSID:\s*([^,\n]+)", out2 or ""))
            if ssids:
                self._log(self.ns_log, "Visible SSIDs (from dumpsys):\n", GREEN)
                for s in sorted(ssids): self._log(self.ns_log, f"  • {s}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ns_wifi_graph(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","cmd","wifi","list-scan-results"], timeout=15)
            chans = {}
            for line in (out or "").splitlines():
                m = re.search(r"freq=(\d+).*level=(-?\d+)", line)
                if m:
                    freq = int(m.group(1))
                    if 2412 <= freq <= 2472:
                        ch = (freq - 2412)//5 + 1
                    elif 5170 <= freq <= 5825:
                        ch = (freq - 5000)//5
                    else: ch = freq
                    chans.setdefault(ch, []).append(int(m.group(2)))
            if not chans:
                self._log(self.ns_log, "(no scan data; tap 'Scan Networks' first)\n", YELLOW)
                self._stop_prog(); return
            self._log(self.ns_log, "📊 Channel usage (best RSSI per channel):\n", BLUE)
            for ch in sorted(chans):
                best = max(chans[ch])
                bars = "█" * max(1, (100 + best) // 4)
                self._log(self.ns_log, f"  ch{ch:>3}  {best:>4}dBm  {bars}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ns_wifi_rssi(self):
        def _do():
            out, _, _ = self._adb(["shell","dumpsys","wifi"], timeout=10)
            m = re.search(r"RSSI:\s*(-?\d+)", out or "")
            link = re.search(r"Link speed:\s*(\d+)\s*Mbps", out or "")
            ssid = re.search(r"SSID:\s*\"?([^\"\n,]+)", out or "")
            msg = (f"📡 SSID: {ssid.group(1) if ssid else '?'}\n"
                   f"   RSSI: {m.group(1) if m else '?'} dBm\n"
                   f"   Link: {link.group(1) if link else '?'} Mbps\n")
            self._log(self.ns_log, msg, GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _ns_bt_scan(self):
        def _do():
            self._start_prog()
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BLUETOOTH_SCAN"], timeout=8)
            self._adb(["shell","cmd","bluetooth","scan","on"], timeout=10)
            self._log(self.ns_log, "🔵 BT scan started — 10s wait...\n", BLUE)
            time.sleep(10)
            out, _, _ = self._adb(["shell","dumpsys","bluetooth_manager"], timeout=15)
            devs = re.findall(r"([0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2}:[0-9A-F]{2})", out or "")
            seen = set()
            for d in devs:
                if d not in seen:
                    seen.add(d)
                    self._log(self.ns_log, f"  • {d}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ns_bt_paired(self):
        def _do():
            out, _, _ = self._adb(["shell","settings","get","secure","bluetooth_address"], timeout=10)
            self._log(self.ns_log, f"🔵 This device BT: {out.strip()}\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _ns_port_scan(self):
        target = self.ns_target.get().strip()
        ports_str = self.ns_ports.get().strip()
        try:
            ports = []
            for p in ports_str.split(","):
                if "-" in p:
                    a,b = p.split("-")
                    ports += list(range(int(a), int(b)+1))
                else: ports.append(int(p))
        except Exception:
            messagebox.showerror("⚠","Bad port list"); return
        def _do():
            self._start_prog()
            self._log(self.ns_log, f"🔍 Scanning {target} ({len(ports)} ports)...\n", BLUE)
            for p in ports:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.5)
                    if sock.connect_ex((target, p)) == 0:
                        self._log(self.ns_log, f"  ✅ {p} OPEN\n", GREEN)
                    sock.close()
                except Exception: pass
            self._log(self.ns_log, "Done.\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ns_lan_sweep(self):
        prefix = simpledialog.askstring("LAN sweep","Subnet prefix (e.g. 192.168.1.):", parent=self.root,
                                         initialvalue="192.168.1.")
        if not prefix: return
        def _do():
            self._start_prog()
            self._log(self.ns_log, f"📡 Sweeping {prefix}1-254 for ADB port 5555...\n", BLUE)
            for i in range(1, 255):
                ip = f"{prefix}{i}"
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(0.2)
                    if sock.connect_ex((ip, 5555)) == 0:
                        self._log(self.ns_log, f"  ✅ {ip}:5555 (likely ADB)\n", GREEN)
                    sock.close()
                except Exception: pass
            self._log(self.ns_log, "Done.\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ns_speed_test(self):
        def _do():
            self._start_prog()
            self._log(self.ns_log, "⚡ Downloading 10MB test file on device...\n", BLUE)
            url = "http://speedtest.tele2.net/10MB.zip"
            start = time.time()
            out, err, _ = self._adb(["shell","curl","-s","-o","/dev/null","-w","%{speed_download}",url], timeout=120)
            dur = time.time()-start
            try:
                bps = float(out.strip())
                mbps = bps * 8 / 1_000_000
                self._log(self.ns_log, f"📊 Download: {mbps:.2f} Mbps ({dur:.1f}s)\n", GREEN)
            except Exception:
                self._log(self.ns_log, "❌ Failed (no curl on device?)\n" + err + "\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
