"""Cell Radar tab — visualize serving cell + neighbors + WiFi APs + BT on a radar.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import math
import re
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, BLUE, GREEN, ORANGE, RED, SUBTEXT, TEAL, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class CellRadarTabMixin(TabMixinBase):
    """Adds the '📡 Cell Radar' tab to MegaADB."""

    def _tab_cell_radar(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📡 Cell Radar")

        tk.Label(frame, text="📡 Cell Radar — RF Environment Scanner",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Apne phone ke around: serving cell + neighbor cells + WiFi APs + BT devices live radar pe",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self.cr_running = tk.BooleanVar(value=True)
        self.cr_interval = tk.IntVar(value=3)
        self.cr_show_cell = tk.BooleanVar(value=True)
        self.cr_show_wifi = tk.BooleanVar(value=True)
        self.cr_show_bt = tk.BooleanVar(value=True)

        self._btn(ctrl, "🔄 Scan Now",
                  lambda: self._cr_scan(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🔑 Fix Permissions",
                  lambda: self._cr_grant_perms(), "Y.TButton").pack(side="left", padx=2)
        tk.Checkbutton(ctrl, text="Auto-scan", variable=self.cr_running,
                       bg=BG3, fg=GREEN, selectcolor=BG3,
                       activebackground=BG3, font=FONT_B).pack(side="left", padx=6)
        tk.Label(ctrl, text="Interval(s):", bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=(8,2))
        tk.Spinbox(ctrl, from_=2, to=60, width=4, textvariable=self.cr_interval,
                   bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
        for label, var, color in (("📱 Cell", self.cr_show_cell, GREEN),
                                    ("📶 WiFi", self.cr_show_wifi, ORANGE),
                                    ("🔵 BT", self.cr_show_bt, BLUE)):
            tk.Checkbutton(ctrl, text=label, variable=var,
                           bg=BG3, fg=color, selectcolor=BG3,
                           activebackground=BG3, font=FONT_B,
                           command=lambda: self._cr_draw()).pack(side="left", padx=4)
        self._btn(ctrl, "💾 Export CSV",
                  lambda: self._cr_export_csv(), "P.TButton").pack(side="right", padx=2)
        self._btn(ctrl, "🌍 Export KML",
                  lambda: self._cr_export_kml(), "Y.TButton").pack(side="right", padx=2)

        st = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=6)
        st.pack(fill="x", padx=10, pady=4)
        tk.Label(st, text="📱 Serving Cell:",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(side="left", padx=4)
        self.cr_serving_var = tk.StringVar(value="(scanning...)")
        tk.Label(st, textvariable=self.cr_serving_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w").pack(side="left", padx=8, fill="x", expand=True)

        body = tk.Frame(frame, bg=BG); body.pack(fill="both", expand=True, padx=10, pady=4)

        self.cr_canvas_size = 500
        self.cr_canvas = tk.Canvas(body, width=self.cr_canvas_size,
                                    height=self.cr_canvas_size,
                                    bg="#000005", highlightthickness=1,
                                    highlightbackground=GREEN)
        self.cr_canvas.pack(side="left", padx=(0,8))
        self.cr_canvas.bind("<Button-1>", self._cr_canvas_click)

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="📋 Detected (click radar dot for details)",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w")
        lf, self.cr_log = self._log_widget(right)
        lf.pack(fill="both", expand=True, pady=4)

        lg = tk.Frame(frame, bg=BG); lg.pack(fill="x", padx=10, pady=4)
        for color, label in ((GREEN,"● Serving cell"), (TEAL,"● Neighbor cell"),
                              (ORANGE,"● WiFi AP"), (BLUE,"● BT device"),
                              (RED,"○ Concentric ring = -dBm (signal)")):
            tk.Label(lg, text=label, bg=BG, fg=color, font=("Consolas",8)).pack(side="left", padx=8)

        self._cr_items = []
        self._cr_sweep_angle = 0
        self._cr_draw()
        self._cr_grant_perms()
        self._cr_loop()

    def _cr_loop(self):
        try:
            if self.cr_running.get():
                self._cr_scan()
        except Exception: pass
        try:
            self._cr_sweep_angle = (self._cr_sweep_angle + 6) % 360
            self._cr_draw()
        except Exception: pass
        try:
            ms = max(2, int(self.cr_interval.get())) * 1000 // 60
            if hasattr(self, "cr_canvas") and self.cr_canvas.winfo_exists():
                self.root.after(max(50, ms), self._cr_loop)
        except Exception: pass

    def _cr_grant_perms(self):
        def _do():
            perms = [
                "android.permission.READ_PHONE_STATE",
                "android.permission.ACCESS_FINE_LOCATION",
                "android.permission.ACCESS_COARSE_LOCATION",
                "android.permission.BLUETOOTH_SCAN",
                "android.permission.BLUETOOTH_CONNECT",
            ]
            ok = []
            for p in perms:
                _, _, rc = self._adb(["shell", "pm", "grant", "com.android.shell", p], timeout=8)
                if rc == 0:
                    ok.append(p.split(".")[-1])
            self._log(self.cr_log,
                      f"🔑 Permissions granted: {', '.join(ok) or 'none (may need root or Android ≤9)'}\n",
                      GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _cr_scan(self):
        def _do():
            cells = self._cr_get_cells()
            wifis = self._cr_get_wifis() if self.cr_show_wifi.get() else []
            bts = self._cr_get_bts() if self.cr_show_bt.get() else []
            items = []
            for c in cells:
                ang = (hash(c.get("id","?")) % 360)
                items.append({**c, "angle": ang})
            for w in wifis:
                ang = (hash(w.get("bssid","?")) % 360)
                items.append({**w, "angle": ang})
            for b in bts:
                ang = (hash(b.get("mac","?")) % 360)
                items.append({**b, "angle": ang})
            self._cr_items = items
            serving = next((c for c in cells if c.get("serving")), None)
            if serving:
                txt = (f"{serving.get('tech','?')} | "
                       f"MCC-MNC {serving.get('mcc','?')}-{serving.get('mnc','?')} | "
                       f"Cell {serving.get('id','?')} | "
                       f"LAC/TAC {serving.get('lac','?')} | "
                       f"{serving.get('signal','?')} dBm")
            else:
                txt = "(no serving cell detected — needs ADB + READ_PHONE_STATE)"
            self.root.after(0, lambda: self.cr_serving_var.set(txt))
            self._log(self.cr_log,
                      f"━ scan ━ cells:{len(cells)} wifi:{len(wifis)} bt:{len(bts)}\n",
                      BLUE)
            self._cr_draw()
        threading.Thread(target=_do, daemon=True).start()

    def _cr_get_cells(self):
        """Parse dumpsys telephony.registry for serving + neighbor cells."""
        cells = []
        try:
            out, _, _ = self._adb(["shell","dumpsys","telephony.registry"], timeout=15)
            mcc = mnc = "?"
            m = re.search(r"mServiceState=.*?mOperatorAlphaLong=(\S+).*?mOperatorNumeric=(\d+)", out, re.S)
            if m:
                num = m.group(2)
                if len(num) >= 5:
                    mcc, mnc = num[:3], num[3:]
            ci = re.search(r"mCellIdentity.*?(CellIdentityLte|CellIdentityGsm|CellIdentityWcdma|CellIdentityNr).*?({[^}]+})", out, re.S)
            cell_id = lac = pci = "?"
            tech = "?"
            if ci:
                tech_raw = ci.group(1)
                tech = {"CellIdentityLte":"LTE","CellIdentityGsm":"GSM",
                         "CellIdentityWcdma":"WCDMA","CellIdentityNr":"5G NR"}.get(tech_raw,"?")
                fields = ci.group(2)
                idm = re.search(r"(?:mCi|mCid|mNci)=(-?\d+)", fields)
                if idm: cell_id = idm.group(1)
                lacm = re.search(r"(?:mTac|mLac)=(-?\d+)", fields)
                if lacm: lac = lacm.group(1)
                pcim = re.search(r"mPci=(-?\d+)", fields)
                if pcim: pci = pcim.group(1)
            sig = "?"
            sigm = re.search(r"mSignalStrength.*?\bSS=(-?\d+)", out, re.S)
            if not sigm: sigm = re.search(r"rsrp=(-?\d+)", out)
            if not sigm: sigm = re.search(r"dbm=(-?\d+)", out)
            if sigm: sig = sigm.group(1)
            serv = {
                "type":"cell", "tech":tech, "id":cell_id, "lac":lac, "pci":pci,
                "mcc":mcc, "mnc":mnc, "signal":sig, "serving":True,
                "label":f"{tech} cell {cell_id}",
            }
            cells.append(serv)
            for nm in re.finditer(r"CellInfo(Lte|Gsm|Wcdma|Nr).*?registered=(true|false).*?ci=(-?\d+).*?(?:rsrp|rssi|ss)=(-?\d+)", out, re.S|re.I):
                if nm.group(2).lower() == "true": continue
                cells.append({
                    "type":"cell", "tech":nm.group(1).upper(), "id":nm.group(3),
                    "signal":nm.group(4), "lac":"?","pci":"?","mcc":mcc,"mnc":mnc,
                    "serving":False, "label":f"neighbor {nm.group(1)} {nm.group(3)}",
                })
        except Exception: pass
        return cells

    def _cr_get_wifis(self):
        """Get visible WiFi APs."""
        out_list = []
        try:
            self._adb(["shell","cmd","wifi","start-scan"], timeout=8)
            time.sleep(1)
            out, _, _ = self._adb(["shell","cmd","wifi","list-scan-results"], timeout=15)
            for line in (out or "").splitlines():
                m = re.search(r"([0-9a-f]{2}(?::[0-9a-f]{2}){5}).*?(-?\d+).*?(\d{4})", line, re.I)
                if not m: continue
                bssid = m.group(1)
                rssi = m.group(2)
                freq = m.group(3)
                ssid_m = re.match(r"^\s*(\S+)", line)
                ssid = ssid_m.group(1) if ssid_m else "?"
                out_list.append({
                    "type":"wifi","bssid":bssid,"ssid":ssid,"signal":rssi,"freq":freq,
                    "label":f"WiFi {ssid}",
                })
            if not out_list:
                out2, _, _ = self._adb(["shell","dumpsys","wifi"], timeout=15)
                ssids = set(re.findall(r"SSID:\s*\"?([^\"\n,]+)", out2 or ""))
                for s in list(ssids)[:30]:
                    out_list.append({
                        "type":"wifi","bssid":"?","ssid":s,
                        "signal":"-65","freq":"?","label":f"WiFi {s}",
                    })
        except Exception: pass
        return out_list

    def _cr_get_bts(self):
        """Get visible Bluetooth devices."""
        out_list = []
        try:
            self._adb(["shell","cmd","bluetooth","scan","on"], timeout=8)
            time.sleep(3)
            out, _, _ = self._adb(["shell","dumpsys","bluetooth_manager"], timeout=15)
            seen = set()
            for m in re.finditer(r"([0-9A-F]{2}(?::[0-9A-F]{2}){5})", out or ""):
                mac = m.group(1)
                if mac in seen: continue
                seen.add(mac)
                name_m = re.search(rf"{mac}.*?name=([^,\s]+)", out)
                name = name_m.group(1) if name_m else "?"
                out_list.append({
                    "type":"bt","mac":mac,"name":name,
                    "signal":"-70","label":f"BT {name}",
                })
        except Exception: pass
        return out_list

    def _cr_draw(self):
        c = self.cr_canvas
        try:
            c.delete("all")
        except Exception: return
        size = self.cr_canvas_size
        cx, cy = size//2, size//2
        max_r = size // 2 - 20
        for i in range(1, 5):
            r = int(max_r * i / 4)
            c.create_oval(cx-r, cy-r, cx+r, cy+r, outline="#1a3a1a", width=1)
            dbm = -50 - (i-1) * 20
            c.create_text(cx + r - 8, cy - 6, text=f"{dbm}", fill="#2a5a2a",
                          font=("Consolas", 7))
        c.create_line(cx, 10, cx, size-10, fill="#1a3a1a")
        c.create_line(10, cy, size-10, cy, fill="#1a3a1a")
        for label, x, y in (("N",cx,12),("S",cx,size-12),("E",size-12,cy),("W",12,cy)):
            c.create_text(x, y, text=label, fill="#0a5a0a",
                          font=("Consolas", 9, "bold"))
        sa = math.radians(self._cr_sweep_angle - 90)
        sx = cx + max_r * math.cos(sa)
        sy = cy + max_r * math.sin(sa)
        c.create_line(cx, cy, sx, sy, fill="#003a00", width=2)
        for off in range(-30, 0, 5):
            sa2 = math.radians(self._cr_sweep_angle - 90 + off)
            sx2 = cx + max_r * math.cos(sa2)
            sy2 = cy + max_r * math.sin(sa2)
            shade = 0x1a - int(abs(off)*0.4)
            shade = max(0, min(0x1a, shade))
            c.create_line(cx, cy, sx2, sy2,
                          fill=f"#00{shade:02x}00", width=1)
        c.create_oval(cx-5, cy-5, cx+5, cy+5, fill=YELLOW, outline=YELLOW)
        c.create_text(cx, cy+12, text="YOU", fill=YELLOW, font=("Consolas",7,"bold"))
        self._cr_canvas_dots = []
        for item in self._cr_items:
            t = item["type"]
            if t == "cell" and not self.cr_show_cell.get(): continue
            if t == "wifi" and not self.cr_show_wifi.get(): continue
            if t == "bt"   and not self.cr_show_bt.get(): continue
            try: sig = int(item.get("signal","-90"))
            except Exception: sig = -90
            sig = max(-115, min(-30, sig))
            radius_frac = (-30 - sig) / -85
            r = int(max_r * radius_frac)
            ang = math.radians(item.get("angle", 0) - 90)
            x = cx + r * math.cos(ang)
            y = cy + r * math.sin(ang)
            color = {"cell":(GREEN if item.get("serving") else TEAL),
                      "wifi":ORANGE, "bt":BLUE}.get(t, TEXT)
            sz = 8 if item.get("serving") else 5
            c.create_oval(x-sz, y-sz, x+sz, y+sz, fill=color, outline="white", width=1)
            short = item.get("label","?")[:18]
            c.create_text(x, y - sz - 8, text=short, fill=color,
                          font=("Consolas", 7))
            self._cr_canvas_dots.append((x, y, item))

    def _cr_canvas_click(self, event):
        if not getattr(self, "_cr_canvas_dots", None): return
        best = None; best_d = 999
        for x, y, item in self._cr_canvas_dots:
            d = ((x-event.x)**2 + (y-event.y)**2) ** 0.5
            if d < best_d:
                best_d = d; best = item
        if not best or best_d > 20: return
        text = f"━━━ {best.get('label','?')} ━━━\n"
        for k, v in best.items():
            if k in ("angle","label"): continue
            text += f"  {k:8}: {v}\n"
        if best.get("type") == "cell" and all(
                str(best.get(k,"?")) != "?" for k in ("mcc","mnc","id")):
            text += f"\n💡 OpenCellID lookup (browser):\n  https://opencellid.org/?mcc={best['mcc']}&mnc={best['mnc']}&cellid={best['id']}\n"
        self._show_popup(f"📋 {best.get('label','?')}", text)

    def _cr_export_csv(self):
        dest = filedialog.asksaveasfilename(defaultextension=".csv",
                                             initialfile=f"cell_radar_{int(time.time())}.csv")
        if not dest: return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write("type,label,id,mcc,mnc,lac,bssid,ssid,mac,name,signal,tech\n")
                for it in self._cr_items:
                    row = [it.get("type",""), it.get("label",""), it.get("id",""),
                           it.get("mcc",""), it.get("mnc",""), it.get("lac",""),
                           it.get("bssid",""), it.get("ssid",""), it.get("mac",""),
                           it.get("name",""), it.get("signal",""), it.get("tech","")]
                    f.write(",".join(f'"{c}"' for c in row) + "\n")
            messagebox.showinfo("💾","CSV saved")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _cr_export_kml(self):
        dest = filedialog.asksaveasfilename(defaultextension=".kml",
                                             initialfile=f"cell_radar_{int(time.time())}.kml")
        if not dest: return
        try:
            kml = ['<?xml version="1.0" encoding="UTF-8"?>',
                   '<kml xmlns="http://www.opengis.net/kml/2.2"><Document>']
            for it in self._cr_items:
                if it.get("type") != "cell": continue
                kml.append(f'<Placemark><name>{it.get("label","cell")}</name>')
                kml.append(f'<description>id={it.get("id","?")} mcc={it.get("mcc","?")} mnc={it.get("mnc","?")} signal={it.get("signal","?")}dBm\n')
                kml.append(f'OpenCellID lookup: https://opencellid.org/?mcc={it.get("mcc","")}&amp;mnc={it.get("mnc","")}&amp;cellid={it.get("id","")}\n')
                kml.append('</description><Point><coordinates>0,0,0</coordinates></Point></Placemark>')
            kml.append('</Document></kml>')
            with open(dest, "w", encoding="utf-8") as f: f.write("\n".join(kml))
            messagebox.showinfo("🌍","KML saved (with OpenCellID lookup links)")
        except Exception as e:
            messagebox.showerror("❌", str(e))
