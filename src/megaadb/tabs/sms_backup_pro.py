"""SMS Backup Pro tab — HTML/TXT/CSV/JSON export of SMS + contacts dump.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import csv
import json
import os
import re
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, GREEN, RED, SUCCESS, TEXT, WARNING,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class SmsBackupProTabMixin(TabMixinBase):
    """Adds the '📇 SMS Backup Pro' tab to MegaADB."""

    def _tab_sms_backup_pro(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="📇 SMS Backup Pro")
        tk.Label(frame,text="📇 SMS Backup Pro",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        cfg=tk.Frame(frame,bg=PANEL,padx=12,pady=8); cfg.pack(fill="x",padx=8,pady=4)
        r1=tk.Frame(cfg,bg=PANEL); r1.pack(fill="x",pady=2)
        tk.Label(r1,text="Format:",bg=PANEL,fg=TEXT,font=FONT_B,width=10,anchor="w").pack(side="left")
        self.sms_fmt_var=tk.StringVar(value="HTML")
        for fmt in ["HTML","TXT","CSV","JSON"]:
            tk.Radiobutton(r1,text=fmt,variable=self.sms_fmt_var,value=fmt,
                           bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL,
                           activebackground=PANEL).pack(side="left",padx=8)
        btn_row=tk.Frame(frame,bg=BG3,pady=6); btn_row.pack(fill="x",padx=8)
        for txt,cmd,sty in [("📱 Read SMS",self._sms_list,"B.TButton"),
                             ("💾 Export SMS",self._sms_export,"G.TButton"),
                             ("📲 Backup Contacts",self._sms_contacts,"O.TButton"),
                             ("📂 Open Dir",self._sms_open_dir,"TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=4)
        lf,self.sms_log=self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=6)

    def _sms_list(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_SMS"], timeout=8)
            self._start_prog()
            self._log(self.sms_log,"📱 Reading SMS...\n",GREEN)
            out,err,rc=self._adb(["shell",
                "content query --uri content://sms --projection address,date,type,body "
                "--sort 'date DESC' 2>/dev/null | head -50"],timeout=30)
            if out.strip():
                count=out.count("Row:")
                self._log(self.sms_log,f"✅ {count} messages found\n",SUCCESS)
                self._log(self.sms_log,out[:2000]+"\n")
            else:
                self._log(self.sms_log,
                    "⚠️  SMS access restricted (Android 10+)\n"
                    "Root access needed for full SMS backup.\n",WARNING)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _sms_export(self):
        dest_dir=filedialog.askdirectory(title="Select save folder")
        if not dest_dir: return
        fmt=self.sms_fmt_var.get()
        def _do():
            self._start_prog()
            self._log(self.sms_log,f"💾 Exporting as {fmt}...\n",GREEN)
            out,_,_=self._adb(["shell",
                "content query --uri content://sms --projection address,date,type,body "
                "--sort 'date ASC' 2>/dev/null"],timeout=60)
            if not out.strip():
                self._log(self.sms_log,"❌ No SMS data accessible.\n",RED)
                self._stop_prog(); return
            messages=[]
            for row in out.split("Row:"):
                if not row.strip(): continue
                msg={}
                for field in ["address","date","type","body"]:
                    m=re.search(rf"{field}=([^,\n]+)",row)
                    if m: msg[field]=m.group(1).strip()
                if msg: messages.append(msg)
            fname=os.path.join(dest_dir,f"sms_{int(time.time())}.{fmt.lower()}")
            if fmt=="HTML":
                html=["<!DOCTYPE html><html><head><meta charset='utf-8'>",
                      "<style>body{background:#1a1a2e;color:#e0e0f0;font-family:Arial}",
                      ".m{background:#16213e;margin:8px;padding:12px;border-radius:8px}",
                      ".f{color:#00ff88;font-weight:bold}.d{color:#666688;font-size:11px}",
                      "</style></head><body>",
                      f"<h2>📱 SMS Backup — {len(messages)} messages</h2>"]
                for m in messages:
                    dt=""
                    if m.get("date","").isdigit():
                        dt=time.strftime("%Y-%m-%d %H:%M",time.localtime(int(m["date"])//1000))
                    html.append(f'<div class="m"><span class="f">{m.get("address","?")}</span>'
                                f'<span class="d"> — {dt}</span><p>{m.get("body","")}</p></div>')
                html.append("</body></html>")
                with open(fname,"w",encoding="utf-8") as f: f.write("\n".join(html))
            elif fmt=="CSV":
                with open(fname,"w",encoding="utf-8",newline="") as f:
                    w=csv.DictWriter(f,fieldnames=["address","date","type","body"])
                    w.writeheader(); w.writerows(messages)
            elif fmt=="JSON":
                with open(fname,"w",encoding="utf-8") as f: json.dump(messages,f,indent=2,ensure_ascii=False)
            else:
                with open(fname,"w",encoding="utf-8") as f:
                    for m in messages:
                        f.write(f"From:{m.get('address','')}\nDate:{m.get('date','')}\nBody:{m.get('body','')}\n{'─'*40}\n")
            self._log(self.sms_log,f"✅ {len(messages)} messages → {fname}\n",SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _sms_contacts(self):
        def _do():
            self._start_prog()
            self._log(self.sms_log,"📲 Backing up contacts...\n",GREEN)
            out,_,_=self._adb(["shell",
                "content query --uri content://com.android.contacts/data "
                "--projection data1,mimetype 2>/dev/null | head -100"],timeout=30)
            if out.strip():
                dest=os.path.join(os.path.expanduser("~"),"Desktop",f"contacts_{int(time.time())}.txt")
                with open(dest, "w", encoding="utf-8") as f: f.write(out)
                self._log(self.sms_log,f"✅ Contacts saved: {dest}\n",SUCCESS)
            else:
                self._log(self.sms_log,"⚠️  Contacts restricted — try root.\n",WARNING)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _sms_open_dir(self):
        d=os.path.expanduser("~")+"/Desktop"
        if sys.platform=="win32": os.startfile(d)
        else: subprocess.run(["xdg-open",d],check=False)
