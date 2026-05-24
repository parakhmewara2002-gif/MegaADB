"""Live CPU/RAM/Battery Monitor tab with canvas graph.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import re
import threading
import time
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, BLUE, GREEN, ORANGE, SUBTEXT, TEAL, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class LiveMonitorTabMixin(TabMixinBase):
    """Adds the '📈 Live Monitor' tab to MegaADB."""

    def _tab_live_monitor(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📈 Live Monitor")
        tk.Label(frame, text="📈 Live CPU / RAM / Battery Monitor", bg=BG, fg=TEAL, font=FONT_BIG).pack(pady=(8,4))

        top = tk.Frame(frame, bg=BG3, padx=10, pady=6)
        top.pack(fill="x", padx=8, pady=4)

        self.live_interval_var = tk.IntVar(value=3)
        tk.Label(top, text="Interval (s):", bg=BG3, fg=TEXT, font=FONT_B).pack(side="left")
        tk.Spinbox(top, from_=1, to=30, textvariable=self.live_interval_var,
                   width=4, bg=BG2, fg=TEXT, font=FONT, relief="flat",
                   buttonbackground=BG2).pack(side="left", padx=4)

        for txt, cmd, sty in [
            ("▶ Start", self._live_start, "G.TButton"),
            ("⏹ Stop", self._live_stop, "R.TButton"),
            ("🗑 Clear", self._live_clear, "TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=3)

        stat_f = tk.Frame(frame, bg=BG2, pady=6)
        stat_f.pack(fill="x", padx=8, pady=2)
        self.live_cpu_var  = tk.StringVar(value="CPU: --")
        self.live_ram_var  = tk.StringVar(value="RAM: --")
        self.live_batt_var = tk.StringVar(value="BATT: --")
        self.live_temp_var = tk.StringVar(value="TEMP: --")
        for var, color in [(self.live_cpu_var, BLUE), (self.live_ram_var, GREEN),
                           (self.live_batt_var, YELLOW), (self.live_temp_var, ORANGE)]:
            tk.Label(stat_f, textvariable=var, bg=BG2, fg=color,
                     font=("Consolas", 13, "bold"), width=18).pack(side="left", padx=12)

        self.live_canvas = tk.Canvas(frame, bg="#020210", height=220, relief="flat",
                                     highlightthickness=1, highlightbackground=SUBTEXT)
        self.live_canvas.pack(fill="x", padx=8, pady=6)

        lf, self.live_log = self._log_widget(frame)
        lf.pack(fill="x", padx=8, pady=4)

    def _live_draw_graph(self):
        c = self.live_canvas
        c.delete("all")
        w = c.winfo_width() or 800
        h = c.winfo_height() or 220
        pad = 40

        def draw_series(data, color, label, yoffset=0):
            if len(data) < 2:
                return
            n = len(data)
            xs = [pad + (w - 2*pad) * i / max(n-1, 1) for i in range(n)]
            ys = [h - pad - (h - 2*pad) * (v/100.0) for v in data]
            points = []
            for x, y in zip(xs, ys):
                points += [x, y]
            if len(points) >= 4:
                c.create_line(points, fill=color, width=2, smooth=True)
            if data:
                c.create_text(xs[-1], ys[-1]-8, text=f"{label}:{data[-1]:.0f}%",
                              fill=color, font=("Consolas", 8))

        for pct in [0, 25, 50, 75, 100]:
            y = h - pad - (h - 2*pad) * pct/100
            c.create_line(pad, y, w-pad, y, fill="#1a1a3a", dash=(4,4))
            c.create_text(pad-5, y, text=f"{pct}", fill=SUBTEXT, font=("Consolas", 7), anchor="e")

        draw_series(self.live_mon_data["cpu"],  BLUE,   "CPU")
        draw_series(self.live_mon_data["ram"],  GREEN,  "RAM")
        draw_series(self.live_mon_data["batt"], YELLOW, "BAT")

        for i, (lbl, col) in enumerate([("CPU", BLUE), ("RAM", GREEN), ("BATT", YELLOW)]):
            c.create_rectangle(pad + i*70, 6, pad + i*70+10, 16, fill=col, outline="")
            c.create_text(pad + i*70+14, 11, text=lbl, fill=col, font=("Consolas", 8), anchor="w")

    def _live_start(self):
        if self.live_mon_running:
            return
        if not self._dev():
            return
        self.live_mon_running = True
        def _loop():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            while self.live_mon_running:
                try:
                    out_cpu, _, _ = self._adb(
                        ["shell", "top -bn1 | grep -E '^\\s*[0-9]+.*%cpu' | head -1"], timeout=6)
                    cpu_pct = 0.0
                    m = re.search(r'(\d+\.?\d*)\s*%?usr', out_cpu)
                    if not m:
                        m2 = re.search(r'(\d+)%cpu.*?(\d+)%user.*?(\d+)%sys', out_cpu)
                        if m2:
                            cpu_pct = float(m2.group(2)) + float(m2.group(3))
                    else:
                        cpu_pct = float(m.group(1))

                    out_mem, _, _ = self._adb(
                        ["shell", "cat /proc/meminfo | grep -E 'MemTotal|MemAvailable'"], timeout=6)
                    total_kb = avail_kb = 0
                    for line in out_mem.splitlines():
                        if "MemTotal" in line:
                            total_kb = int(re.search(r'(\d+)', line).group(1))
                        elif "MemAvailable" in line:
                            avail_kb = int(re.search(r'(\d+)', line).group(1))
                    ram_pct = ((total_kb - avail_kb) / total_kb * 100) if total_kb else 0

                    out_batt, _, _ = self._adb(
                        ["shell", "dumpsys battery | grep -E 'level|temperature'"], timeout=6)
                    batt_lvl = 0
                    batt_temp = 0.0
                    for line in out_batt.splitlines():
                        if "level" in line:
                            try: batt_lvl = int(re.search(r'(\d+)', line).group(1))
                            except Exception: pass
                        if "temperature" in line:
                            try: batt_temp = round(int(re.search(r'(\d+)', line).group(1)) / 10, 1)
                            except Exception: pass

                    MAX = 60
                    self.live_mon_data["cpu"].append(cpu_pct)
                    self.live_mon_data["ram"].append(ram_pct)
                    self.live_mon_data["batt"].append(batt_lvl)
                    for key in ("cpu", "ram", "batt"):
                        if len(self.live_mon_data[key]) > MAX:
                            self.live_mon_data[key] = self.live_mon_data[key][-MAX:]

                    total_mb = total_kb // 1024
                    used_mb  = (total_kb - avail_kb) // 1024

                    def _update(c=cpu_pct, r=ram_pct, b=batt_lvl, t=batt_temp,
                                tm=total_mb, um=used_mb):
                        self.live_cpu_var.set(f"CPU:  {c:.1f}%")
                        self.live_ram_var.set(f"RAM:  {um}/{tm} MB")
                        self.live_batt_var.set(f"BATT: {b}%")
                        self.live_temp_var.set(f"TEMP: {t}°C")
                        self._live_draw_graph()
                    self.root.after(0, _update)
                    self._log(self.live_log,
                        f"CPU:{cpu_pct:.1f}% RAM:{used_mb}MB BAT:{batt_lvl}% TEMP:{batt_temp}°C\n")

                except Exception:
                    pass
                interval = max(1, self.live_interval_var.get())
                time.sleep(interval)
        threading.Thread(target=_loop, daemon=True).start()
        self._log(self.live_log, "▶ Live monitor started\n", GREEN)

    def _live_stop(self):
        self.live_mon_running = False
        self._log(self.live_log, "⏹ Monitor stopped\n", YELLOW)

    def _live_clear(self):
        self.live_mon_data = {"cpu": [], "ram": [], "batt": []}
        self.live_canvas.delete("all")
        self.live_cpu_var.set("CPU: --")
        self.live_ram_var.set("RAM: --")
        self.live_batt_var.set("BATT: --")
        self.live_temp_var.set("TEMP: --")
