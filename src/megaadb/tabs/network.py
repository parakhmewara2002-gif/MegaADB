"""Network tab — WiFi/data toggles, DNS, port forward, ADB-over-WiFi, ping.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import BG3, SUCCESS
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class NetworkTabMixin(TabMixinBase):
    """Adds the '🌐 Network' tab to MegaADB."""

    def _tab_network(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🌐 Network")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("🔄 Refresh", self._load_network_info, "B.TButton"),
            ("📡 WiFi Info", self._wifi_info, "G.TButton"),
            ("📶 Toggle WiFi", self._toggle_wifi, "Y.TButton"),
            ("📶 Toggle Data", self._toggle_data, "Y.TButton"),
            ("✈ Airplane Mode", self._airplane_mode, "O.TButton"),
            ("🌐 DNS Info", self._dns_info, "TButton"),
            ("🔌 Port Forward", self._port_forward, "P.TButton"),
            ("🚫 Port Remove", self._port_remove, "TButton"),
            ("📡 ADB WiFi", self._adb_over_wifi, "G.TButton"),
            ("🏓 Ping Test", self._ping_test, "TButton"),
            ("⚡ Speed Test", self._wifi_speed_test, "G.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=2)

        self.net_text = scrolledtext.ScrolledText(frame, bg="#07070f", fg=SUCCESS, font=("Consolas",9),
                                                  relief="flat", state="disabled", padx=10)
        self.net_text.pack(fill="both", expand=True, padx=4, pady=4)

    # ─────────────────────────────────────────
    #  NETWORK helpers
    # ─────────────────────────────────────────
    def _load_network_info(self):
        threading.Thread(target=self._net_info_thread, daemon=True).start()

    def _net_info_thread(self):
        self._start_prog()
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.ACCESS_FINE_LOCATION"], timeout=8)
        info = ""
        for label, cmd in [
            ("IP Addresses", "ip addr"),
            ("WiFi Info", "dumpsys wifi | head -30"),
            ("Network Stats", "netstat | head -20"),
            ("DNS", "getprop net.dns1 && getprop net.dns2"),
            ("Route", "ip route"),
            ("Connections", "ss -tulnp 2>/dev/null | head -20"),
        ]:
            out,_,_ = self._shell(cmd)
            info += f"{'─'*50}\n{label}:\n{out}\n"
        self.root.after(0, lambda: self._set_text(self.net_text, info))
        self._stop_prog()

    def _wifi_info(self):
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.ACCESS_FINE_LOCATION"], timeout=8)
        out,_,_ = self._shell("dumpsys wifi | grep -E 'SSID|BSSID|IP|state|frequency' | head -20")
        self._show_popup("📡 WiFi Info", out)

    def _toggle_wifi(self):
        """Toggle WiFi - properly detects current state and flips it."""
        def _do():
            out, _, _ = self._adb(["shell", "settings get global wifi_on"], timeout=8)
            current = out.strip()
            if current == "1":
                new_state = "disable"
                label = "OFF"
            else:
                new_state = "enable"
                label = "ON"
            _, err, rc = self._adb(["shell", f"svc wifi {new_state}"], timeout=10)
            if rc != 0:
                val = "0" if new_state == "disable" else "1"
                self._adb(["shell", f"settings put global wifi_on {val}"], timeout=8)
                self._adb(["shell", "am broadcast -a android.net.wifi.WIFI_STATE_CHANGED"], timeout=8)
            self.root.after(0, lambda msg=f"WiFi turned {label}!": messagebox.showinfo("WiFi", msg))
        threading.Thread(target=_do, daemon=True).start()

    def _toggle_data(self):
        state = simpledialog.askstring("Mobile Data","Enable or disable data? (enable/disable):", parent=self.root)
        if state and state.lower() in ["enable","disable"]:
            self._shell(f"svc data {state}")
            messagebox.showinfo("✅",f"Mobile data {state}d!")

    def _airplane_mode(self):
        """Toggle airplane mode with proper intent broadcast."""
        def _do():
            cur, _, _ = self._adb(["shell", "settings get global airplane_mode_on"], timeout=8)
            new_val = "0" if cur.strip() == "1" else "1"
            label = "ON" if new_val == "1" else "OFF"
            self._adb(["shell", f"settings put global airplane_mode_on {new_val}"], timeout=8)
            state_str = "true" if new_val == "1" else "false"
            self._adb(["shell",
                f"am broadcast -a android.intent.action.AIRPLANE_MODE --ez state {state_str} 2>/dev/null"],
                timeout=10)
            self._adb(["shell",
                f"cmd connectivity airplane-mode {'enable' if new_val=='1' else 'disable'} 2>/dev/null"],
                timeout=10)
            self.root.after(0, lambda lbl=label: messagebox.showinfo("Airplane Mode", f"Airplane Mode {lbl}!\nNote: Root may be needed on Android 10+"))
        threading.Thread(target=_do, daemon=True).start()

    def _dns_info(self):
        dns1,_,_ = self._shell("getprop net.dns1")
        dns2,_,_ = self._shell("getprop net.dns2")
        self._show_popup("🌐 DNS", f"DNS 1: {dns1}\nDNS 2: {dns2}")

    def _port_forward(self):
        local = simpledialog.askstring("Port Forward","Local port:", parent=self.root)
        remote = simpledialog.askstring("Port Forward","Remote port:", parent=self.root)
        if local and remote:
            out,_,_ = self._adb(["forward",f"tcp:{local}",f"tcp:{remote}"])
            messagebox.showinfo("✅",f"Forwarded {local} → {remote}")

    def _port_remove(self):
        self._adb(["forward","--remove-all"])
        messagebox.showinfo("✅","All port forwards removed!")

    def _adb_over_wifi(self):
        def _do():
            ip_out,_,_ = self._shell("ip route | grep wlan | awk '{print $9}'")
            if not ip_out:
                ip_out,_,_ = self._shell("ifconfig wlan0 | grep 'inet addr' | awk '{print $2}' | cut -d: -f2")
            if not ip_out:
                self.root.after(0, lambda: messagebox.showerror("❌","Phone WiFi IP not found — connect to WiFi first!"))
                return
            ip = ip_out.strip().split('\n')[0]
            self._shell("setprop service.adb.tcp.port 5555")
            self._shell("stop adbd && start adbd")
            time.sleep(2)
            self._adb(["tcpip","5555"], device="")
            time.sleep(2)
            out,err,rc = self._adb(["connect",f"{ip}:5555"], device="")
            msg = f"Result: {out or err}\nNow unplug USB!\nConnect with: adb connect {ip}:5555"
            self.root.after(0, lambda: messagebox.showinfo("📡 ADB WiFi", msg))
        threading.Thread(target=_do, daemon=True).start()

    def _ping_test(self):
        host = simpledialog.askstring("🏓 Ping","Host to ping:", initialvalue="8.8.8.8", parent=self.root)
        if host:
            out,_,_ = self._shell(f"ping -c 4 {host}")
            self._show_popup("🏓 Ping Result", out)

    def _connect_wifi(self):
        ip = simpledialog.askstring("Connect WiFi","Enter IP:port (e.g. 192.168.1.10:5555):", parent=self.root)
        if ip:
            out,err,_ = self._adb(["connect",ip], device="")
            messagebox.showinfo("Result",out or err)
            self._refresh_devices()

    def _disconnect_device(self):
        dev = self._dev()
        if dev:
            self._adb(["disconnect",dev], device="")
            self._refresh_devices()
