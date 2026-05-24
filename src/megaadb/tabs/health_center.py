"""Health Center tab — battery wear, storage speed, root scan, thermal zones, full report.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL,
    GREEN, SUBTEXT, SUCCESS, TEXT, WARNING, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class HealthCenterTabMixin(TabMixinBase):
    """Adds the '🏥 Health Center' tab to MegaADB."""

    def _tab_health_center(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🏥 Health Center")
        tk.Label(frame, text="🏥 Device Health Center",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,2))
        tk.Label(frame, text="Battery wear, Cycle count, Storage speed, Root diagnostics",
                 bg=BG,fg=SUBTEXT,font=FONT).pack(pady=(0,6))
        btn_row = tk.Frame(frame, bg=BG3, pady=6); btn_row.pack(fill="x", padx=8)
        for txt,cmd,sty in [("🔋 Battery Health",self._health_battery,"G.TButton"),
                             ("💾 Storage Speed", self._health_storage,"B.TButton"),
                             ("🔓 Root Scan",     self._health_root,   "P.TButton"),
                             ("🌡 Temp Scan",     self._health_temp,   "O.TButton"),
                             ("📊 Full Report",   self._health_full_report,"Y.TButton"),
                             ("💾 Save Report",   self._health_save_report,"TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=3)
        sf = tk.Frame(frame,bg=PANEL,padx=12,pady=6); sf.pack(fill="x",padx=8,pady=4)
        tk.Label(sf,text="Health Grade:",bg=PANEL,fg=TEXT,font=FONT_B).pack(side="left")
        self.health_grade_var = tk.StringVar(value="?")
        tk.Label(sf,textvariable=self.health_grade_var,bg=PANEL,fg=YELLOW,font=FONT_BIG).pack(side="left",padx=10)
        lf,self.health_log = self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=6)
        self.health_data = {}

    def _health_battery(self):
        def _do():
            self._start_prog()
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            self._log(self.health_log,"\n🔋 BATTERY HEALTH\n"+"="*40+"\n",GREEN)
            out,_,_ = self._adb(["shell","dumpsys battery"],timeout=10)
            for line in out.splitlines():
                if any(k in line for k in ["level","status","health","temperature","voltage","technology"]):
                    self._log(self.health_log,f"  {line.strip()}\n")
            for p in ["/sys/class/power_supply/battery/cycle_count",
                      "/sys/class/power_supply/bms/cycle_count"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().isdigit():
                    self._log(self.health_log,f"\n  🔄 Cycle Count: {out.strip()}\n",YELLOW); break
            design=current=None
            for p in ["/sys/class/power_supply/battery/charge_full_design",
                      "/sys/class/power_supply/bms/charge_full_design"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().lstrip("-").isdigit():
                    design=abs(int(out.strip())); break
            for p in ["/sys/class/power_supply/battery/charge_full",
                      "/sys/class/power_supply/bms/charge_full"]:
                out,_,rc = self._adb(["shell",f"cat {p} 2>/dev/null"],timeout=6)
                if rc==0 and out.strip().lstrip("-").isdigit():
                    current=abs(int(out.strip())); break
            if design and current and design>0:
                hp=round(current/design*100,1); wear=round((1-current/design)*100,1)
                grade="A+" if hp>=95 else "A" if hp>=90 else "B" if hp>=80 else "C" if hp>=70 else "D" if hp>=60 else "F"
                self._log(self.health_log,
                    f"\n  📐 Design  : {round(design/1000)} mAh\n"
                    f"  ⚡ Current : {round(current/1000)} mAh\n"
                    f"  📉 Wear    : {wear}%\n"
                    f"  💚 Health  : {hp}%\n"
                    f"  🏆 Grade   : {grade}\n",SUCCESS)
                self.root.after(0, lambda g=grade: self.health_grade_var.set(g))
            else:
                self._log(self.health_log,"  ⚠️  Root access needed for capacity data\n",WARNING)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_storage(self):
        def _do():
            self._start_prog()
            self._log(self.health_log,"\n💾 STORAGE SPEED TEST\n"+"="*40+"\n",GREEN)
            self._log(self.health_log,"  Write test (64MB)...\n",YELLOW)
            out_w,_,_ = self._adb(["shell","dd if=/dev/zero of=/sdcard/_spd bs=1M count=64 2>&1; rm /sdcard/_spd 2>/dev/null"],timeout=60)
            self._log(self.health_log,"  Read test...\n",YELLOW)
            out_r,_,_ = self._adb(["shell","dd if=/dev/zero of=/dev/null bs=1M count=128 2>&1"],timeout=30)
            def parse(out):
                m=re.search(r"(\d+\.?\d*)\s+(MB|GB|KB)/s",out)
                if m:
                    v=float(m.group(1))
                    if m.group(2)=="KB": v/=1024
                    if m.group(2)=="GB": v*=1024
                    return round(v,1)
                m2=re.search(r"(\d+) bytes.*?(\d+\.?\d*) s",out)
                if m2: return round(int(m2.group(1))/1024/1024/float(m2.group(2)),1)
                return None
            ws=parse(out_w); rs=parse(out_r)
            if ws:
                g="A" if ws>100 else "B" if ws>50 else "C" if ws>20 else "D"
                self._log(self.health_log,f"  ✍️  Write: {ws} MB/s [{g}]\n",SUCCESS)
            if rs:
                g="A" if rs>200 else "B" if rs>100 else "C" if rs>50 else "D"
                self._log(self.health_log,f"  📖 Read : {rs} MB/s [{g}]\n",SUCCESS)
            out,_,_ = self._adb(["shell","df -h /data /sdcard 2>/dev/null"],timeout=10)
            self._log(self.health_log,f"\n{out}\n")
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_root(self):
        def _do():
            self._start_prog()
            self._log(self.health_log,"\n🔓 ROOT SCAN\n"+"="*40+"\n",GREEN)
            for name,args in [("su binary",["shell","which su"]),
                               ("Magisk",["shell","which magisk"]),
                               ("Magisk ver",["shell","magisk --version"]),
                               ("SELinux",["shell","getenforce"]),
                               ("Build type",["shell","getprop ro.build.type"]),
                               ("Verified boot",["shell","getprop ro.boot.verifiedbootstate"]),
                               ("ADB id",["shell","id"])]:
                out,err,rc = self._adb(args,timeout=8)
                result=(out or err or "").strip()
                sym="✅" if result and rc==0 else "❌"
                self._log(self.health_log,f"  {sym} {name:<20}: {result or 'Not found'}\n",
                          SUCCESS if sym=="✅" else SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_temp(self):
        def _do():
            self._start_prog()
            self._log(self.health_log,"\n🌡 TEMPERATURE SCAN\n"+"="*40+"\n",GREEN)
            out,_,_ = self._adb(["shell",
                'for f in /sys/class/thermal/thermal_zone*/temp; do echo "$f: $(cat $f 2>/dev/null)"; done'],
                timeout=15)
            found=0
            for line in out.strip().splitlines():
                if ":" in line:
                    path,_,val = line.partition(":")
                    try:
                        t=int(val.strip()); tc=round(t/1000 if t>1000 else t,1)
                        zone=path.strip().split("/")[-2].replace("thermal_zone","Zone ")
                        icon="🔴" if tc>60 else "🟡" if tc>45 else "🟢"
                        self._log(self.health_log,f"  {icon} {zone:<15}: {tc} °C\n"); found+=1
                    except ValueError: pass
            if found==0: self._log(self.health_log,"  ⚠️  No thermal zones accessible\n",SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _health_full_report(self):
        self._health_battery()
        self.root.after(3000,self._health_storage)
        self.root.after(8000,self._health_root)
        self.root.after(10000,self._health_temp)

    def _health_save_report(self):
        dest=os.path.join(os.path.expanduser("~"),"Desktop",f"health_{int(time.time())}.txt")
        with open(dest,"w",encoding="utf-8") as f:
            f.write(f"MegaADB V5 Health Report\n{time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(self.health_log.get("1.0","end"))
        messagebox.showinfo("💾",f"Saved:\n{dest}")
