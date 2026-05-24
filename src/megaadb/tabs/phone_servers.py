"""Phone Servers tab — host files via HTTP from PC or phone (Termux).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, PANEL, ENTRY_BG, BLUE, GREEN, RED, TEXT, SUBTEXT,
    FONT, FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class PhoneServersTabMixin(TabMixinBase):
    """Adds the '🖧 Phone Servers' tab to MegaADB."""

    def _tab_phone_servers(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🖧 Phone Servers")
        tk.Label(frame, text="🖧 Phone-as-Server (HTTP / FTP / SMB / WebDAV)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Phone ko server bana do — PC se browser/explorer mein files dekho",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        h1 = tk.Frame(frame, bg=PANEL, padx=10, pady=6); h1.pack(fill="x", padx=10, pady=4)
        tk.Label(h1, text="🌐 PC-hosted HTTP for pulled folder:",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.ps_share = tk.StringVar(value=os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared"))
        self.ps_port = tk.StringVar(value="8000")
        hr = tk.Frame(h1, bg=PANEL); hr.pack(fill="x", pady=2)
        tk.Label(hr, text="Folder:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
        tk.Entry(hr, textvariable=self.ps_share, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=2, fill="x", expand=True)
        tk.Label(hr, text="Port:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=(4, 2))
        tk.Entry(hr, textvariable=self.ps_port, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=6).pack(side="left")
        hb = tk.Frame(h1, bg=PANEL); hb.pack(fill="x", pady=4)
        self._btn(hb, "▶ Start HTTP server (PC)",
                  lambda: self._ps_http_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(hb, "⏹ Stop", lambda: self._ps_http_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(hb, "📥 Pull phone files to share folder",
                  lambda: self._ps_pull_to_share(), "B.TButton").pack(side="left", padx=2)

        h2 = tk.Frame(frame, bg=PANEL, padx=10, pady=6); h2.pack(fill="x", padx=10, pady=4)
        tk.Label(h2, text="📱 Phone-hosted simple HTTP (needs Termux/Python):",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        hb2 = tk.Frame(h2, bg=PANEL); hb2.pack(fill="x", pady=4)
        self._btn(hb2, "▶ Start (Termux Python)",
                  lambda: self._ps_phone_http_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(hb2, "⏹ Stop", lambda: self._ps_phone_http_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(hb2, "📋 Show phone IP",
                  lambda: self._ps_phone_ip(), "B.TButton").pack(side="left", padx=2)
        self._btn(hb2, "📖 SMB/FTP/WebDAV setup guide",
                  lambda: self._ps_setup_guide(), "Y.TButton").pack(side="left", padx=2)

        lf, self.ps_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._ps_http_proc = None
        self._ps_phone_http_running = False

    def _ps_http_start(self):
        d = self.ps_share.get()
        port = self.ps_port.get()
        os.makedirs(d, exist_ok=True)
        if self._ps_http_proc:
            messagebox.showinfo("▶", "Already running"); return
        try:
            import http.server
            import socketserver
            import socket as _s
            handler = http.server.SimpleHTTPRequestHandler
            os.chdir(d)
            self._ps_http_proc = socketserver.TCPServer(("0.0.0.0", int(port)), handler)
            threading.Thread(target=self._ps_http_proc.serve_forever, daemon=True).start()
            ip = _s.gethostbyname(_s.gethostname())
            self._log(self.ps_log, f"▶ HTTP on http://{ip}:{port}/  (sharing {d})\n", GREEN)
        except Exception as e:
            self._log(self.ps_log, f"❌ {e}\n", RED)

    def _ps_http_stop(self):
        if self._ps_http_proc:
            try:
                self._ps_http_proc.shutdown()
                self._ps_http_proc.server_close()
            except Exception:
                pass
            self._ps_http_proc = None
            self._log(self.ps_log, "⏹ HTTP stopped\n", RED)

    def _ps_pull_to_share(self):
        path = simpledialog.askstring(
            "Pull", "Phone path (e.g. /sdcard/Download):",
            parent=self.root, initialvalue="/sdcard/Download")
        if not path:
            return
        d = self.ps_share.get()
        os.makedirs(d, exist_ok=True)

        def _do():
            self._start_prog()
            self._adb(["pull", path, d], timeout=600)
            self._log(self.ps_log, f"📥 Pulled {path} → {d}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ps_phone_http_start(self):
        if self._ps_phone_http_running:
            messagebox.showinfo("▶", "Already running"); return
        self._ps_phone_http_running = True

        def _run():
            self._adb(["shell", "cd /sdcard && python -m http.server 8888 &"], timeout=8)
            self._log(self.ps_log, "▶ Phone HTTP on :8888 (Termux Python needed)\n", GREEN)
        threading.Thread(target=_run, daemon=True).start()

    def _ps_phone_http_stop(self):
        self._adb(["shell", "pkill", "-f", "http.server"], timeout=8)
        self._ps_phone_http_running = False
        self._log(self.ps_log, "⏹ Phone HTTP stopped\n", RED)

    def _ps_phone_ip(self):
        out, _, _ = self._adb(["shell", "ip", "-f", "inet", "addr", "show", "wlan0"], timeout=10)
        m = re.search(r"inet (\d+\.\d+\.\d+\.\d+)", out or "")
        ip = m.group(1) if m else "?"
        self._log(self.ps_log, f"📋 Phone IP: {ip}\n", BLUE)

    def _ps_setup_guide(self):
        guide = """📖 Phone Server Setup
═══════════════════════════════

━━━ HTTP (simplest) ━━━
  Already done above — PC hosts a folder

━━━ HTTP on phone via Termux ━━━
  1. Install Termux from F-Droid
  2. pkg install python
  3. cd /sdcard
  4. python -m http.server 8888
  5. Browser: http://<phone-ip>:8888/

━━━ FTP (Termux) ━━━
  pkg install python pyftpdlib
  python -m pyftpdlib -p 21 -w

━━━ SMB (Android app) ━━━
  Install: Solid Explorer, X-plore (built-in SMB server)
  Or via Termux:
    pkg install samba
    Configure /etc/samba/smb.conf

━━━ WebDAV (Android app) ━━━
  Install: WebDAV Server (free apps on F-Droid)
  Set port + folder
  PC: mount via Windows Explorer (\\\\<ip>) or Files app

━━━ Network throughput ━━━
  WiFi: 50-300 Mbps depending on router
  USB tether: 30-50 Mbps
  USB-C 3.x adb push: 100+ MB/s
"""
        self._show_popup("📖 Phone Server Setup", guide)
