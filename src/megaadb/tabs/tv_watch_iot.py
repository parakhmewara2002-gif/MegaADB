"""TV/Watch/IoT tab — Android TV remote, Wear OS, LAN smart device discovery."""

from __future__ import annotations

import shutil
import socket as _socket
import subprocess
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, BG, BG3, ENTRY_BG, BLUE, GREEN, RED, PURPLE, TEXT, SUBTEXT,
    FONT, FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class TvWatchIotTabMixin(TabMixinBase):
    """Adds the '📺 TV/Watch/IoT' tab to MegaADB."""

    def _tab_tv_watch_iot(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📺 TV/Watch/IoT")
        tk.Label(frame, text="📺 Android TV / Wear OS / LAN IoT discovery",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        sub = ttk.Notebook(frame); sub.pack(fill="both", expand=True, padx=8, pady=6)

        f1 = ttk.Frame(sub, style="Dark.TFrame"); sub.add(f1, text="📺 Android TV")
        tk.Label(f1, text="Connect via WiFi: enable Dev mode + ADB Debugging on TV → 'adb connect <TV IP>:5555'",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=4)
        tv1 = tk.Frame(f1, bg=BG3, pady=4); tv1.pack(fill="x", padx=10, pady=4)
        self.tv_ip = tk.StringVar(value="192.168.1.100")
        tk.Label(tv1, text="TV IP:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=2)
        tk.Entry(tv1, textvariable=self.tv_ip, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=16).pack(side="left", padx=2)
        self._btn(tv1, "Connect",
                  lambda: self._adb(["connect", f"{self.tv_ip.get()}:5555"], 10),
                  "G.TButton").pack(side="left", padx=2)
        self._btn(tv1, "Disconnect",
                  lambda: self._adb(["disconnect", f"{self.tv_ip.get()}:5555"], 10),
                  "R.TButton").pack(side="left", padx=2)
        tv2 = tk.Frame(f1, bg=BG3, pady=4); tv2.pack(fill="x", padx=10, pady=4)
        tk.Label(tv2, text="Remote:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        for name, key in (("⬆", "DPAD_UP"), ("⬇", "DPAD_DOWN"), ("⬅", "DPAD_LEFT"), ("➡", "DPAD_RIGHT"),
                           ("OK", "DPAD_CENTER"), ("◀ Back", "BACK"), ("🏠 Home", "HOME"),
                           ("▶ Play", "MEDIA_PLAY_PAUSE"), ("⏪", "MEDIA_REWIND"), ("⏩", "MEDIA_FAST_FORWARD"),
                           ("🔊+", "VOLUME_UP"), ("🔊-", "VOLUME_DOWN"), ("🔇", "VOLUME_MUTE")):
            tk.Button(tv2, text=name,
                      command=lambda k=key: self._adb(["shell", "input", "keyevent", f"KEYCODE_{k}"]),
                      bg=BG3, fg=TEXT, font=FONT_B, relief="flat", padx=4).pack(side="left", padx=1)
        tv3 = tk.Frame(f1, bg=BG3, pady=4); tv3.pack(fill="x", padx=10, pady=4)
        self._btn(tv3, "📦 List TV apps", lambda: self._tvw_list_apps(), "G.TButton").pack(side="left", padx=2)
        self._btn(tv3, "🚀 Launch YouTube",
                  lambda: self._adb(["shell", "am", "start",
                                     "com.google.android.youtube.tv/com.google.android.apps.youtube.tv.activity.ShellActivity"]),
                  "P.TButton").pack(side="left", padx=2)
        self._btn(tv3, "🚀 Launch Netflix",
                  lambda: self._adb(["shell", "am", "start", "com.netflix.ninja/.MainActivity"]),
                  "Y.TButton").pack(side="left", padx=2)
        self._btn(tv3, "📸 TV screenshot",
                  lambda: self._tvw_tv_screenshot(), "B.TButton").pack(side="left", padx=2)

        f2 = ttk.Frame(sub, style="Dark.TFrame"); sub.add(f2, text="⌚ Wear OS")
        tk.Label(f2, text="Connect via WiFi: enable ADB Debugging on watch via paired phone",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=4)
        wr = tk.Frame(f2, bg=BG3, pady=4); wr.pack(fill="x", padx=10, pady=4)
        self.wr_ip = tk.StringVar(value="192.168.1.101")
        tk.Label(wr, text="Watch IP:", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=2)
        tk.Entry(wr, textvariable=self.wr_ip, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=16).pack(side="left", padx=2)
        self._btn(wr, "Connect (Pair via phone first)",
                  lambda: self._adb(["connect", f"{self.wr_ip.get()}:5555"], 10),
                  "G.TButton").pack(side="left", padx=2)
        wr2 = tk.Frame(f2, bg=BG3, pady=4); wr2.pack(fill="x", padx=10, pady=4)
        self._btn(wr2, "📦 List watch apps", lambda: self._tvw_list_apps(), "G.TButton").pack(side="left", padx=2)
        self._btn(wr2, "🔋 Battery", lambda: self._tvw_watch_battery(), "B.TButton").pack(side="left", padx=2)
        self._btn(wr2, "📊 Heart rate (HRM)", lambda: self._tvw_watch_hr(), "P.TButton").pack(side="left", padx=2)
        self._btn(wr2, "📖 Wear OS setup guide",
                  lambda: self._tvw_wear_guide(), "Y.TButton").pack(side="left", padx=2)

        f3 = ttk.Frame(sub, style="Dark.TFrame"); sub.add(f3, text="🏠 IoT LAN")
        tk.Label(f3, text="Discover smart bulbs, cameras, speakers via mDNS + port scan",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=4)
        io = tk.Frame(f3, bg=BG3, pady=4); io.pack(fill="x", padx=10, pady=4)
        self._btn(io, "🔍 mDNS scan (avahi/dns-sd)",
                  lambda: self._tvw_mdns_scan(), "G.TButton").pack(side="left", padx=2)
        self._btn(io, "🌐 LAN device sweep",
                  lambda: self._tvw_lan_sweep(), "B.TButton").pack(side="left", padx=2)
        self._btn(io, "💡 LIFX bulb discover (UDP)",
                  lambda: self._tvw_lifx_discover(), "P.TButton").pack(side="left", padx=2)

        lf, self.tvw_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _tvw_list_apps(self):
        out, _, _ = self._adb(["shell", "pm", "list", "packages", "-3"], timeout=15)
        self._show_popup("📦 Apps", out or "(empty)")

    def _tvw_tv_screenshot(self):
        dest = filedialog.asksaveasfilename(defaultextension=".png", initialfile=f"tv_{int(time.time())}.png")
        if not dest:
            return
        self._adb(["shell", "screencap", "/sdcard/_tv.png"], timeout=15)
        self._adb(["pull", "/sdcard/_tv.png", dest], timeout=30)
        self._log(self.tvw_log, f"📸 {dest}\n", GREEN)

    def _tvw_watch_battery(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            out, _, _ = self._adb(["shell", "dumpsys", "battery"], timeout=10)
            self._log(self.tvw_log, "🔋 Watch:\n" + (out or "") + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _tvw_watch_hr(self):
        out, _, _ = self._shell("dumpsys sensorservice | grep -i heart", timeout=15)
        self._log(self.tvw_log, "📊 HRM sensor:\n" + (out or "(not found)") + "\n", PURPLE)

    def _tvw_wear_guide(self):
        guide = """⌚ Wear OS ADB Setup
═══════════════════════════

1. On paired PHONE:
   • Open Wear OS Companion app
   • Settings → Advanced settings → Developer options (tap 7x)
   • Enable: ADB debugging + Debug over Wi-Fi/BT
2. On WATCH:
   • Settings → Developer options
   • Enable: ADB debugging + Debug over Wi-Fi
   • Note IP address shown
3. On PC:
   adb connect <watch-ip>:5555
   • Approve dialog on watch
4. Confirm: adb devices
"""
        self._show_popup("⌚ Wear OS Setup", guide)

    def _tvw_mdns_scan(self):
        def _do():
            tool = shutil.which("avahi-browse") or shutil.which("dns-sd")
            if not tool:
                self._log(self.tvw_log, "❌ avahi-browse / dns-sd not installed\n", RED); return
            if "avahi" in tool:
                cmd = [tool, "-art"]
            else:
                cmd = [tool, "-B", "_services._dns-sd._udp"]
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=10, creationflags=NO_WINDOW)
                self._log(self.tvw_log, "🔍 mDNS:\n" + (r.stdout or "(empty)")[:4000] + "\n", BLUE)
            except Exception as e:
                self._log(self.tvw_log, f"❌ {e}\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _tvw_lan_sweep(self):
        prefix = simpledialog.askstring("LAN", "Subnet prefix (192.168.1.):",
                                         parent=self.root, initialvalue="192.168.1.")
        if not prefix:
            return

        def _do():
            for i in range(1, 255):
                ip = f"{prefix}{i}"
                try:
                    sock = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM); sock.settimeout(0.15)
                    if sock.connect_ex((ip, 80)) == 0 or sock.connect_ex((ip, 443)) == 0:
                        self._log(self.tvw_log, f"  🌐 {ip}\n", GREEN)
                    sock.close()
                except Exception:
                    pass
        threading.Thread(target=_do, daemon=True).start()

    def _tvw_lifx_discover(self):
        def _do():
            s = _socket.socket(_socket.AF_INET, _socket.SOCK_DGRAM)
            s.setsockopt(_socket.SOL_SOCKET, _socket.SO_BROADCAST, 1)
            s.settimeout(3)
            pkt = bytes.fromhex("2400001434" + "5247424b00000000"
                                + "00000000000000000000000000000000"
                                + "0000020000000000")
            try:
                s.sendto(pkt, ("255.255.255.255", 56700))
                while True:
                    data, addr = s.recvfrom(2048)
                    self._log(self.tvw_log, f"  💡 LIFX at {addr[0]}\n", PURPLE)
            except _socket.timeout:
                pass
            except Exception as e:
                self._log(self.tvw_log, f"❌ {e}\n", RED)
            s.close()
        threading.Thread(target=_do, daemon=True).start()
