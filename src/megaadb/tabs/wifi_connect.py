"""WiFi ADB Auto-Connect tab — enable tcpip, connect/disconnect, auto-scan LAN.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    ADB_PATH, NO_WINDOW,
    BG, BG2, BG3, PANEL, GREEN, RED, SUCCESS, TEXT, YELLOW, WARNING,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class WifiConnectTabMixin(TabMixinBase):
    """Adds the '📡 WiFi ADB' tab to MegaADB."""

    def _tab_wifi_connect(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="📡 WiFi ADB")
        tk.Label(frame,text="📡 WiFi ADB Auto-Connect",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        conn=tk.Frame(frame,bg=PANEL,padx=15,pady=10); conn.pack(fill="x",padx=8,pady=4)
        r1=tk.Frame(conn,bg=PANEL); r1.pack(fill="x",pady=3)
        tk.Label(r1,text="Device IP:",bg=PANEL,fg=TEXT,font=FONT_B,width=12,anchor="w").pack(side="left")
        self.wifi_ip_var=tk.StringVar(value=self.wifi_last_ip or "192.168.1.")
        tk.Entry(r1,textvariable=self.wifi_ip_var,bg=BG2,fg=TEXT,font=FONT,
                 width=18,relief="flat",insertbackground=GREEN).pack(side="left",padx=4)
        tk.Label(r1,text="Port:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left",padx=(10,4))
        self.wifi_port_var=tk.StringVar(value="5555")
        tk.Entry(r1,textvariable=self.wifi_port_var,bg=BG2,fg=TEXT,font=FONT,
                 width=6,relief="flat").pack(side="left")
        r2=tk.Frame(conn,bg=PANEL); r2.pack(fill="x",pady=3)
        self.wifi_remember_var=tk.BooleanVar(value=True)
        tk.Checkbutton(r2,text="💾 Remember last IP",variable=self.wifi_remember_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left")
        btn_row=tk.Frame(frame,bg=BG3,pady=6); btn_row.pack(fill="x",padx=8)
        for txt,cmd,sty in [("📡 Enable WiFi ADB",self._wifi_enable,"G.TButton"),
                             ("🔗 Connect",self._wifi_connect,"G.TButton"),
                             ("❌ Disconnect",self._wifi_disconnect,"R.TButton"),
                             ("🔍 Auto-Find IP",self._wifi_auto_find,"B.TButton"),
                             ("🔄 Reconnect",self._wifi_reconnect,"Y.TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=3)
        self.wifi_conn_var=tk.StringVar(value="🔴 Not connected")
        tk.Label(frame,textvariable=self.wifi_conn_var,bg=BG,fg=YELLOW,font=FONT_B).pack(pady=4)
        hist_f=tk.Frame(frame,bg=BG2,padx=12,pady=6); hist_f.pack(fill="x",padx=8,pady=2)
        tk.Label(hist_f,text="📋 Recent:",bg=BG2,fg=GREEN,font=FONT_B).pack(anchor="w")
        self.wifi_hist_frame=tk.Frame(hist_f,bg=BG2); self.wifi_hist_frame.pack(fill="x",pady=4)
        lf,self.wifi_log=self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=4)
        self._wifi_load_history_btns()

    def _wifi_enable(self):
        if not self._require_device(): return
        def _do():
            self._start_prog()
            out,_,_=self._adb(["tcpip","5555"],timeout=10)
            self._log(self.wifi_log,f"📡 {out}\n")
            out2,_,_=self._adb(["shell","getprop dhcp.wlan0.ipaddress"],timeout=8)
            ip=out2.strip()
            if ip:
                self.root.after(0,lambda:self.wifi_ip_var.set(ip))
                self._log(self.wifi_log,f"  📱 IP: {ip}\n  Now disconnect USB and click Connect.\n",SUCCESS)
            else: self._log(self.wifi_log,"  ⚠️  IP not found. Check WiFi.\n",WARNING)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _wifi_connect(self):
        ip=self.wifi_ip_var.get().strip(); port=self.wifi_port_var.get().strip()
        if not ip: messagebox.showwarning("⚠️","IP address enter karo!"); return
        if self.wifi_remember_var.get(): self._wifi_save_ip(ip)
        def _do():
            self._start_prog()
            self._log(self.wifi_log,f"🔗 Connecting {ip}:{port}...\n",GREEN)
            r=subprocess.run([ADB_PATH,"connect",f"{ip}:{port}"],capture_output=True,text=True,timeout=15,
                creationflags=NO_WINDOW)
            out=(r.stdout or r.stderr).strip()
            ok="connected" in out.lower()
            self._log(self.wifi_log,f"  {'✅' if ok else '❌'} {out}\n",SUCCESS if ok else RED)
            self.root.after(0,lambda:self.wifi_conn_var.set(
                f"{'🟢 Connected' if ok else '🔴 Failed'}: {ip}:{port}"))
            if ok: self._refresh_devices()
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _wifi_disconnect(self):
        ip=self.wifi_ip_var.get().strip(); port=self.wifi_port_var.get().strip()
        def _do():
            r=subprocess.run([ADB_PATH,"disconnect",f"{ip}:{port}"],capture_output=True,text=True,timeout=10,
                creationflags=NO_WINDOW)
            self._log(self.wifi_log,f"❌ {r.stdout.strip()}\n",YELLOW)
            self.root.after(0,lambda:self.wifi_conn_var.set("🔴 Disconnected"))
        threading.Thread(target=_do,daemon=True).start()

    def _wifi_auto_find(self):
        def _do():
            self._start_prog()
            import socket
            self._log(self.wifi_log,"🔍 Scanning network for ADB devices...\n",GREEN)
            try: local=socket.gethostbyname(socket.gethostname())
            except Exception: local="192.168.1.1"
            base=".".join(local.split(".")[:3])
            self._log(self.wifi_log,f"  Scanning {base}.1-254:5555...\n",YELLOW)
            found=[]
            for i in range(1,255):
                if len(found)>=3: break
                ip=f"{base}.{i}"
                try:
                    s=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
                    s.settimeout(0.25)
                    if s.connect_ex((ip,5555))==0:
                        found.append(ip)
                        self._log(self.wifi_log,f"  ✅ Found: {ip}:5555\n",SUCCESS)
                    s.close()
                except Exception: pass
            if found: self.root.after(0,lambda:self.wifi_ip_var.set(found[0]))
            self._log(self.wifi_log,
                f"{'✅ '+str(len(found))+' device(s) found!' if found else '❌ No devices found.'}\n",
                SUCCESS if found else RED)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _wifi_reconnect(self):
        ip=self.wifi_last_ip or self.wifi_ip_var.get().strip()
        if ip: self.wifi_ip_var.set(ip); self._wifi_connect()

    def _wifi_save_ip(self, ip):
        try:
            hf=os.path.join(_project_root(),".megaadb_wifi_hist")
            hist=[]
            if os.path.exists(hf):
                with open(hf, encoding="utf-8") as f: hist=json.load(f)
            if ip not in hist: hist.insert(0,ip)
            hist=hist[:10]
            with open(hf, "w", encoding="utf-8") as f: json.dump(hist,f)
            self.root.after(0,self._wifi_load_history_btns)
        except Exception: pass

    def _wifi_load_history_btns(self):
        if not hasattr(self,"wifi_hist_frame"): return
        for w in self.wifi_hist_frame.winfo_children(): w.destroy()
        try:
            hf=os.path.join(_project_root(),".megaadb_wifi_hist")
            if os.path.exists(hf):
                with open(hf, encoding="utf-8") as f: hist=json.load(f)
                for ip in hist[:8]:
                    self._btn(self.wifi_hist_frame,ip,
                              lambda i=ip:(self.wifi_ip_var.set(i),self._wifi_connect()),
                              "B.TButton").pack(side="left",padx=3)
        except Exception: pass
