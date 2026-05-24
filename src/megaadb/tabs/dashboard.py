"""Dashboard tab — real-time live monitor (battery/RAM/CPU/storage/net/temp).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, GREEN, YELLOW, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class DashboardTabMixin(TabMixinBase):
    """Adds the '📊 Dashboard' tab to MegaADB."""

    def _tab_dashboard(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📊 Dashboard")
        tk.Label(frame, text="📊 Real-Time Device Dashboard",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))
        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=8)
        self.dash_running  = False
        self.dash_btn_var  = tk.StringVar(value="▶ Start Live Monitor")
        self.dash_interval = tk.IntVar(value=2)
        self._btn(ctrl, "Live Monitor", self._dash_toggle, "G.TButton",
                  textvariable=self.dash_btn_var).pack(side="left", padx=6)
        tk.Label(ctrl, text="Refresh:", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=4)
        ttk.Combobox(ctrl, textvariable=self.dash_interval,
                     values=[1,2,3,5,10], width=4, state="readonly").pack(side="left")
        tk.Label(ctrl, text="sec", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=2)
        self._btn(ctrl, "📸 Snapshot", self._dash_snapshot, "B.TButton").pack(side="left", padx=8)
        self._btn(ctrl, "🔔 Alert Log", self._show_alert_history, "Y.TButton").pack(side="left", padx=8)

        cards = tk.Frame(frame, bg=BG); cards.pack(fill="x", padx=8, pady=6)
        def card(r, c, title):
            outer = tk.Frame(cards, bg=BG, padx=3, pady=3)
            outer.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")
            cards.grid_columnconfigure(c, weight=1); cards.grid_rowconfigure(r, weight=1)
            f = tk.Frame(outer, bg=PANEL, padx=12, pady=8); f.pack(fill="both", expand=True)
            tk.Label(f, text=title, bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
            ttk.Separator(f, orient="horizontal").pack(fill="x", pady=3)
            return f

        bc = card(0,0,"🔋 Battery")
        self.dash_batt_pct  = tk.StringVar(value="---%")
        self.dash_batt_stat = tk.StringVar(value="---")
        self.dash_batt_temp = tk.StringVar(value="--- °C")
        self.dash_batt_bar  = ttk.Progressbar(bc, length=160, maximum=100, value=0)
        self.dash_batt_bar.pack(pady=4)
        for sv, fg in [(self.dash_batt_pct,GREEN),(self.dash_batt_stat,SUBTEXT),(self.dash_batt_temp,YELLOW)]:
            tk.Label(bc, textvariable=sv, bg=PANEL, fg=fg, font=FONT).pack()

        rc = card(0,1,"🧠 RAM")
        self.dash_ram_pct  = tk.StringVar(value="---%")
        self.dash_ram_used = tk.StringVar(value="--- MB")
        self.dash_ram_bar  = ttk.Progressbar(rc, length=160, maximum=100, value=0)
        self.dash_ram_bar.pack(pady=4)
        for sv, fg in [(self.dash_ram_pct,GREEN),(self.dash_ram_used,TEXT)]:
            tk.Label(rc, textvariable=sv, bg=PANEL, fg=fg, font=FONT).pack()

        cc = card(0,2,"⚡ CPU")
        self.dash_cpu_freq = tk.StringVar(value="--- MHz")
        self.dash_cpu_temp = tk.StringVar(value="--- °C")
        self.dash_cpu_bar  = ttk.Progressbar(cc, length=160, maximum=100, value=0)
        self.dash_cpu_bar.pack(pady=4)
        for sv, fg in [(self.dash_cpu_freq,GREEN),(self.dash_cpu_temp,YELLOW)]:
            tk.Label(cc, textvariable=sv, bg=PANEL, fg=fg, font=FONT).pack()

        sc = card(1,0,"💾 Storage")
        self.dash_stor_pct  = tk.StringVar(value="---%")
        self.dash_stor_info = tk.StringVar(value="---")
        self.dash_stor_bar  = ttk.Progressbar(sc, length=160, maximum=100, value=0)
        self.dash_stor_bar.pack(pady=4)
        for sv, fg in [(self.dash_stor_pct,GREEN),(self.dash_stor_info,TEXT)]:
            tk.Label(sc, textvariable=sv, bg=PANEL, fg=fg, font=FONT).pack()

        nc = card(1,1,"🌐 Network")
        self.dash_net_ip   = tk.StringVar(value="IP: ---")
        self.dash_net_ssid = tk.StringVar(value="WiFi: ---")
        for sv, fg in [(self.dash_net_ip,GREEN),(self.dash_net_ssid,TEXT)]:
            tk.Label(nc, textvariable=sv, bg=PANEL, fg=fg, font=FONT).pack(pady=3)

        tc = card(1,2,"🌡 Temperature")
        self.dash_temp_status = tk.StringVar(value="🟢 Normal")
        self.dash_temp_cpu    = tk.StringVar(value="CPU: --- °C")
        self.dash_temp_batt   = tk.StringVar(value="Batt: --- °C")
        for sv, fg in [(self.dash_temp_status,GREEN),(self.dash_temp_cpu,TEXT),(self.dash_temp_batt,YELLOW)]:
            tk.Label(tc, textvariable=sv, bg=PANEL, fg=fg, font=FONT).pack(pady=2)

        gf = tk.Frame(frame, bg=PANEL); gf.pack(fill="x", padx=8, pady=4)
        tk.Label(gf, text="📈 Battery History", bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w", padx=8, pady=2)
        self.dash_graph = tk.Canvas(gf, bg="#0a0a1a", height=65, highlightthickness=0)
        self.dash_graph.pack(fill="x", padx=8, pady=(0,4))
        self.dash_batt_history = []; self.dash_after_id = None

    # ─────────────────────────────────────────
    #  DASHBOARD helpers
    # ─────────────────────────────────────────
    def _dash_toggle(self):
        if not self.dash_running:
            if not self._dev():
                messagebox.showwarning("📱","Device connect karo!"); return
            self.dash_running = True
            self.dash_btn_var.set("⏹ Stop Monitor")
            self._dash_update()
        else:
            self.dash_running = False
            self.dash_btn_var.set("▶ Start Live Monitor")
            if self.dash_after_id: self.root.after_cancel(self.dash_after_id)

    def _dash_update(self):
        if not self.dash_running: return
        def _fetch():
            r = {}
            out,_,_ = self._adb(["shell","dumpsys battery"], timeout=8)
            batt = {}
            for line in out.splitlines():
                if ":" in line:
                    k,_,v = line.partition(":"); batt[k.strip()] = v.strip()
            r["bl"] = int(batt.get("level","0") or 0)
            r["bt"] = round(int(batt.get("temperature","0") or 0)/10, 1)
            r["bs"] = {"2":"Charging","3":"Discharging","4":"Not charging","5":"Full"}.get(batt.get("status","1"),"?")
            out,_,_ = self._adb(["shell","cat /proc/meminfo"], timeout=8)
            mem = {}
            for line in out.splitlines():
                if ":" in line:
                    k,_,v = line.partition(":"); mem[k.strip()] = v.strip().split()[0] if v.strip() else "0"
            tot = int(mem.get("MemTotal","0")); avl = int(mem.get("MemAvailable","0")); usd = tot-avl
            r["rp"] = round(usd/max(tot,1)*100); r["ru"] = round(usd/1024); r["rf"] = round(avl/1024)
            out,_,_ = self._adb(["shell","cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq 2>/dev/null || echo 0"],timeout=6)
            freq = int(out.strip() or 0)
            r["cf"] = round(freq/1000)
            out,_,_ = self._adb(["shell","cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo 0"],timeout=6)
            t = int(out.strip() or 0); r["ct"] = round(t/1000 if t>1000 else t, 1)
            out,_,_ = self._adb(["shell","df /data 2>/dev/null | tail -1"],timeout=8)
            pts = out.split()
            if len(pts)>=4:
                try:
                    tk2=int(pts[1]); uk=int(pts[2]); fk=int(pts[3])
                    r["sp"]=round(uk/max(tk2,1)*100); r["su"]=round(uk/1024/1024,1); r["sf"]=round(fk/1024/1024,1)
                except ValueError: r["sp"]=0; r["su"]=0; r["sf"]=0
            else: r["sp"]=0; r["su"]=0; r["sf"]=0
            out,_,_ = self._adb(["shell","getprop dhcp.wlan0.ipaddress"],timeout=6)
            r["ip"] = out.strip() or "---"
            out,_,_ = self._adb(["shell","dumpsys wifi 2>/dev/null | grep 'SSID:' | head -1"],timeout=6)
            r["ssid"] = out.strip().replace("SSID:","").strip() or "---"
            return r

        def _upd(r):
            try:
                bl = r["bl"]
                self.dash_batt_bar["value"]=bl; self.dash_batt_pct.set(f"{bl}%")
                self.dash_batt_stat.set(r["bs"]); self.dash_batt_temp.set(f"{r['bt']} °C")
                rp = r["rp"]
                self.dash_ram_bar["value"]=rp; self.dash_ram_pct.set(f"{rp}%")
                self.dash_ram_used.set(f"{r['ru']} MB used ({r['rf']} MB free)")
                cf = r["cf"]
                self.dash_cpu_bar["value"]=min(cf//30,100)
                self.dash_cpu_freq.set(f"{round(cf/1000,1)} GHz" if cf>1000 else f"{cf} MHz")
                self.dash_cpu_temp.set(f"{r['ct']} °C")
                sp=r["sp"]; self.dash_stor_bar["value"]=sp; self.dash_stor_pct.set(f"{sp}%")
                self.dash_stor_info.set(f"{r['su']} GB used / {r['sf']} GB free")
                self.dash_net_ip.set(f"IP: {r['ip']}"); self.dash_net_ssid.set(f"WiFi: {r['ssid']}")
                ct=r["ct"]
                self.dash_temp_status.set("🔴 HOT!" if ct>60 else "🟡 Warm" if ct>45 else "🟢 Normal")
                self.dash_temp_cpu.set(f"CPU: {ct} °C"); self.dash_temp_batt.set(f"Batt: {r['bt']} °C")
                self.dash_batt_history.append(bl)
                if len(self.dash_batt_history)>30: self.dash_batt_history.pop(0)
                self._draw_sparkline(self.dash_graph, self.dash_batt_history, GREEN, 0, 100)
                if bl<=self.alert_battery_pct and r["bs"]=="Discharging":
                    self.root.after(0, lambda: self._show_alert("🔋 Battery Low!",f"Battery {bl}% — charge karo!"))
            except Exception: pass
            if self.dash_running:
                self.dash_after_id = self.root.after(self.dash_interval.get()*1000, self._dash_update)

        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.ACCESS_FINE_LOCATION"], timeout=8)
            r = _fetch()
            self.root.after(0, lambda: _upd(r))
        threading.Thread(target=_do, daemon=True).start()

    def _draw_sparkline(self, canvas, data, color, ymin, ymax):
        canvas.delete("all")
        if len(data)<2: return
        w=canvas.winfo_width() or 400; h=canvas.winfo_height() or 65; pad=8
        step=(w-pad*2)/max(len(data)-1,1)
        pts=[(pad+i*step, h-pad-(v-ymin)/max(ymax-ymin,1)*(h-pad*2)) for i,v in enumerate(data)]
        for i in range(len(pts)-1):
            canvas.create_line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],fill=color,width=2,smooth=True)
        if pts:
            lx,ly=pts[-1]; canvas.create_oval(lx-3,ly-3,lx+3,ly+3,fill=color,outline="")
            canvas.create_text(lx,ly-10,text=f"{data[-1]}%",fill=color,font=("Consolas",8))

    def _dash_snapshot(self):
        if not self._dev(): messagebox.showwarning("📱","Connect device!"); return
        dest=os.path.join(os.path.expanduser("~"),"Desktop",f"dash_{int(time.time())}.txt")
        with open(dest, "w", encoding="utf-8") as f:
            f.write(f"MegaADB Dashboard Snapshot — {time.strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"Battery:{self.dash_batt_pct.get()} {self.dash_batt_stat.get()}\n"
                    f"RAM:{self.dash_ram_pct.get()} {self.dash_ram_used.get()}\n"
                    f"CPU:{self.dash_cpu_freq.get()} {self.dash_cpu_temp.get()}\n"
                    f"Storage:{self.dash_stor_pct.get()} {self.dash_stor_info.get()}\n"
                    f"Net:{self.dash_net_ip.get()} {self.dash_net_ssid.get()}\n")
        messagebox.showinfo("📸",f"Saved:\n{dest}")
