"""Web Remote tab — HTTP server with password-protected ADB command UI.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import time
import tkinter as tk
import webbrowser
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL, GREEN, RED, SUBTEXT, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class WebRemoteTabMixin(TabMixinBase):
    """Adds the '🖥 Web Remote' tab to MegaADB."""

    def _tab_web_remote(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="🖥 Web Remote")
        tk.Label(frame,text="🖥 Web Remote Control",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        tk.Label(frame,text="Browser mein kholo — doosre PC se bhi control kar sakte ho",
                 bg=BG,fg=SUBTEXT,font=FONT).pack()
        cfg=tk.Frame(frame,bg=PANEL,padx=15,pady=10); cfg.pack(fill="x",padx=8,pady=4)
        r=tk.Frame(cfg,bg=PANEL); r.pack(fill="x",pady=3)
        tk.Label(r,text="Port:",bg=PANEL,fg=TEXT,font=FONT_B,width=8,anchor="w").pack(side="left")
        self.web_port_var=tk.StringVar(value="8888")
        tk.Entry(r,textvariable=self.web_port_var,bg=BG2,fg=TEXT,font=FONT,width=6,relief="flat").pack(side="left",padx=4)
        tk.Label(r,text="  Password:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left",padx=(10,4))
        self.web_pass_var=tk.StringVar(value="uggamer")
        tk.Entry(r,textvariable=self.web_pass_var,bg=BG2,fg=TEXT,font=FONT,width=12,relief="flat",show="•").pack(side="left")
        self.web_local_var=tk.BooleanVar(value=True)
        tk.Checkbutton(r,text="  Local only",variable=self.web_local_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left",padx=10)
        btn_row=tk.Frame(frame,bg=BG3,pady=6); btn_row.pack(fill="x",padx=8)
        for txt,cmd,sty in [("▶ Start Server",self._web_start,"G.TButton"),
                             ("⏹ Stop",self._web_stop,"R.TButton"),
                             ("🌐 Open Browser",self._web_open,"B.TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=4)
        self.web_status_var=tk.StringVar(value="🔴 Server not running")
        tk.Label(frame,textvariable=self.web_status_var,bg=BG,fg=YELLOW,font=FONT_BIG).pack(pady=8)
        lf,self.web_log=self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=4)
        self.web_server=None

    def _web_start(self):
        port=int(self.web_port_var.get()); passwd=self.web_pass_var.get()
        host="127.0.0.1" if self.web_local_var.get() else "0.0.0.0"
        def _make():
            from http.server import HTTPServer,BaseHTTPRequestHandler
            import urllib.parse as up
            parent=self
            class H(BaseHTTPRequestHandler):
                _req_times = {}

                def _rate_ok(self):
                    """Return True if request is within rate limit (10 req/sec per IP)."""
                    ip = self.client_address[0]
                    now = time.time()
                    times = H._req_times.get(ip, [])
                    times = [t for t in times if now - t < 1.0]
                    times.append(now)
                    H._req_times[ip] = times
                    return len(times) <= 10

                def log_message(self,fmt,*args):
                    parent._log(parent.web_log,f"[WEB] {self.address_string()} {fmt%args}\n")
                def do_GET(self):
                    if not self._rate_ok():
                        self._resp(429, "Too many requests"); return
                    parsed=up.urlparse(self.path); qs=up.parse_qs(parsed.query)
                    p=qs.get("p",[""])[0]
                    if parsed.path=="/run":
                        if p!=passwd: self._resp(403,"❌ Wrong password"); return
                        cmd=qs.get("cmd",[""])[0]
                        if cmd:
                            out,err,_=parent._adb(cmd.split(),timeout=30)
                            self._resp(200,out or err or "no output")
                        return
                    dev=parent._dev() or "No device"
                    html=f"""<!DOCTYPE html><html><head><meta charset='utf-8'>
<title>MegaADB Web Remote</title>
<style>body{{background:#0d0d1a;color:#e0e0f0;font-family:monospace;padding:20px}}
h1{{color:#00ff88}}input,select{{background:#16213e;color:#e0e0f0;border:1px solid #333;padding:6px;border-radius:4px}}
button{{background:#7c3aed;color:white;border:none;padding:8px 16px;border-radius:4px;cursor:pointer;margin:4px}}
button:hover{{background:#9c4aed}}#out{{background:#07070f;padding:12px;border-radius:8px;min-height:80px;white-space:pre;margin-top:12px;color:#00ff88}}
.q{{display:flex;flex-wrap:wrap;gap:6px;margin:10px 0}}</style></head><body>
<h1>⚡ MegaADB Web Remote</h1><p>Device: <b style='color:#00ff88'>{dev}</b></p>
<input type='password' id='pw' placeholder='password' value=''><hr>
<div class='q'>
<button onclick='run("shell getprop ro.product.model")'>📱 Model</button>
<button onclick='run("shell dumpsys battery | grep level")'>🔋 Battery</button>
<button onclick='run("shell cat /proc/meminfo | grep MemAvail")'>🧠 RAM</button>
<button onclick='run("shell df /data")'>💾 Storage</button>
<button onclick='run("shell getprop dhcp.wlan0.ipaddress")'>🌐 IP</button>
<button onclick='run("shell am kill-all && echo RAM cleared")'>🧹 Clear RAM</button>
<button onclick='run("shell input keyevent 26")'>🔒 Screen Off</button>
<button onclick='run("shell screencap -p /sdcard/ss.png && echo done")'>📸 Screenshot</button>
</div>
<input id='cmd' style='width:70%' placeholder='adb command e.g. shell getprop ro.product.model'>
<button onclick='rc()'>▶ Run</button>
<div id='out'>Output here...</div>
<script>
async function run(cmd){{const pw=document.getElementById('pw').value||'{passwd}';
const r=await fetch('/run?cmd='+encodeURIComponent(cmd)+'&p='+pw);
document.getElementById('out').textContent=await r.text();}}
function rc(){{run(document.getElementById('cmd').value)}}
document.getElementById('cmd').addEventListener('keydown',e=>{{if(e.key==='Enter')rc()}});
</script></body></html>"""
                    self.send_response(200); self.send_header("Content-type","text/html; charset=utf-8"); self.end_headers()
                    self.wfile.write(html.encode())
                def _resp(self,code,text):
                    self.send_response(code); self.send_header("Content-type","text/plain"); self.end_headers()
                    self.wfile.write(text.encode())
            return HTTPServer((host,port),H)
        def _run():
            try:
                self.web_server=_make()
                url=f"http://127.0.0.1:{port}"
                self._log(self.web_log,f"🌐 Server at {url}\n",SUCCESS)
                self.root.after(0,lambda:self.web_status_var.set(f"🟢 Running: {url}"))
                self.web_server.serve_forever()
            except Exception as ex:
                self._log(self.web_log,f"❌ {ex}\n",RED)
                self.root.after(0,lambda:self.web_status_var.set("🔴 Error"))
        threading.Thread(target=_run,daemon=True).start()
        self._log(self.web_log,f"▶ Starting on port {port}...\n",GREEN)

    def _web_stop(self):
        if self.web_server:
            server = self.web_server
            self.web_server = None
            self.web_status_var.set("🔴 Stopped")
            self._log(self.web_log,"⏹ Server stopped.\n",YELLOW)
            threading.Thread(target=server.shutdown, daemon=True).start()

    def _web_open(self):
        webbrowser.open(f"http://127.0.0.1:{self.web_port_var.get()}")
