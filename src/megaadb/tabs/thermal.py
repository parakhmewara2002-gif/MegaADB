"""Thermal Monitor tab — per-zone temps + per-CPU-core freq + throttling.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, BLUE, GREEN, RED, ORANGE,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class ThermalTabMixin(TabMixinBase):
    """Adds the '🌡 Thermal' tab to MegaADB."""

    def _tab_thermal(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🌡 Thermal")
        tk.Label(frame, text="🌡 Thermal Monitor — per-zone temps + CPU throttling",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self.th_running = tk.BooleanVar(value=False)
        tk.Checkbutton(ctrl, text="🔴 Auto-refresh (2s)", variable=self.th_running,
                       bg=BG3, fg=GREEN, selectcolor=BG3, activebackground=BG3,
                       font=FONT_B, command=lambda: self._th_tick()).pack(side="left", padx=4)
        self._btn(ctrl, "🔄 Refresh", lambda: self._th_refresh(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🏁 Stress test (10s)", lambda: self._th_stress(), "R.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📋 Throttle status",
                  lambda: self._th_throttle_status(), "Y.TButton").pack(side="left", padx=2)

        sm = tk.Frame(frame, bg=PANEL,
                      highlightbackground=ORANGE, highlightthickness=1,
                      padx=10, pady=6)
        sm.pack(fill="x", padx=10, pady=4)
        self.th_summary = tk.StringVar(value="(refresh karo)")
        tk.Label(sm, textvariable=self.th_summary,
                 bg=PANEL, fg=ORANGE, font=("Consolas", 10, "bold"),
                 anchor="w", justify="left").pack(fill="x")

        tk.Label(frame, text="🌡 Thermal Zones:",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w", padx=10, pady=(8, 2))
        zf, self.th_zones = self._make_tree(frame, ("Zone", "Type", "Temp", "Status"),
                                              (80, 240, 100, 200))
        zf.pack(fill="both", expand=True, padx=10, pady=2)

        tk.Label(frame, text="🔥 CPU Cores:",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w", padx=10, pady=(8, 2))
        cf, self.th_cpus = self._make_tree(frame, ("Core", "Cur freq", "Min/Max", "Governor", "Online"),
                                             (60, 120, 160, 140, 80))
        cf.pack(fill="both", expand=True, padx=10, pady=2)

        self.th_canvas = tk.Canvas(frame, height=120, bg="#000005",
                                    highlightthickness=1, highlightbackground=RED)
        self.th_canvas.pack(fill="x", padx=10, pady=(4, 8))
        self._th_history = []

    def _th_tick(self):
        if self.th_running.get():
            self._th_refresh()
            self.root.after(2000, self._th_tick)

    def _th_refresh(self):
        def _do():
            out, _, _ = self._adb(
                ["shell",
                 "for z in /sys/class/thermal/thermal_zone*; do "
                 "echo \"$z|$(cat $z/type 2>/dev/null)|$(cat $z/temp 2>/dev/null)\"; done"],
                timeout=15)
            zones = []
            max_temp = 0
            for line in (out or "").splitlines():
                parts = line.strip().split("|")
                if len(parts) != 3:
                    continue
                zname = os.path.basename(parts[0])
                ztype = parts[1]
                try:
                    raw = int(parts[2])
                    temp = raw / 1000 if raw > 1000 else raw
                except Exception:
                    temp = 0
                status = ("🟢 Cool" if temp < 40
                          else ("🟡 Warm" if temp < 60
                                else ("🟠 Hot" if temp < 80 else "🔴 CRITICAL")))
                zones.append((zname, ztype, f"{temp:.1f}°C", status))
                if temp > max_temp:
                    max_temp = temp
            try:
                self.th_zones.delete(*self.th_zones.get_children())
            except Exception:
                return
            for z in zones:
                self.th_zones.insert("", "end", values=z)
            out2, _, _ = self._adb(
                ["shell",
                 "for c in /sys/devices/system/cpu/cpu*/cpufreq; do "
                 "echo \"$c|$(cat $c/scaling_cur_freq 2>/dev/null)|"
                 "$(cat $c/scaling_min_freq 2>/dev/null)|"
                 "$(cat $c/scaling_max_freq 2>/dev/null)|"
                 "$(cat $c/scaling_governor 2>/dev/null)\"; done"],
                timeout=15)
            cpus = []
            for line in (out2 or "").splitlines():
                parts = line.strip().split("|")
                if len(parts) != 5:
                    continue
                core_path = parts[0]
                core_id = core_path.split("/cpu")[1].split("/")[0] if "/cpu" in core_path else "?"
                try:
                    cur = int(parts[1]) // 1000
                    mn = int(parts[2]) // 1000
                    mx = int(parts[3]) // 1000
                except Exception:
                    cur = mn = mx = 0
                gov = parts[4]
                cpus.append((core_id, f"{cur} MHz", f"{mn}-{mx}", gov, "✅"))
            try:
                self.th_cpus.delete(*self.th_cpus.get_children())
            except Exception:
                return
            for c in cpus:
                self.th_cpus.insert("", "end", values=c)
            avg_freq = sum(int(c[1].split()[0]) for c in cpus) / len(cpus) if cpus else 0
            self.th_summary.set(
                f"🌡 Max temp: {max_temp:.1f}°C   "
                f"🔥 Avg CPU freq: {avg_freq:.0f} MHz   "
                f"📊 {len(zones)} zones, {len(cpus)} cores")
            self._th_history.append(max_temp)
            if len(self._th_history) > 60:
                self._th_history.pop(0)
            self._th_draw_graph()
        threading.Thread(target=_do, daemon=True).start()

    def _th_draw_graph(self):
        c = self.th_canvas
        try:
            c.delete("all")
        except Exception:
            return
        if not self._th_history:
            return
        w = c.winfo_width() or 800
        h = 120
        mx = max(self._th_history) * 1.2 or 100
        for thresh, color, label in ((40, "#0a4", "warm"), (60, "#a80", "hot"), (80, "#a00", "critical")):
            y = int(h - (thresh / mx) * (h - 15))
            c.create_line(0, y, w, y, fill=color, dash=(2, 2))
            c.create_text(w - 50, y - 6, anchor="w", text=f"{thresh}°C",
                          fill=color, font=("Consolas", 7))
        pts = []
        for i, v in enumerate(self._th_history):
            x = int(w * i / max(1, len(self._th_history) - 1))
            y = int(h - (v / mx) * (h - 15))
            pts += [x, y]
        if len(pts) >= 4:
            c.create_line(*pts, fill=RED, width=2)
        c.create_text(8, 8, anchor="w",
                       text=f"🌡 max temp: {self._th_history[-1]:.1f}°C",
                       fill=RED, font=("Consolas", 9, "bold"))

    def _th_stress(self):
        if not messagebox.askyesno("🏁", "Run 10s CPU stress test? Phone will heat up briefly."):
            return

        def _do():
            self._start_prog()
            self._adb(["shell", "timeout", "10", "sh", "-c",
                       "for i in 1 2 3 4 5 6 7 8; do (while :; do :; done) & done; wait"],
                      timeout=15)
            self._stop_prog()
            self._th_refresh()
        threading.Thread(target=_do, daemon=True).start()

    def _th_throttle_status(self):
        def _do():
            out, _, _ = self._adb(
                ["shell", "cat", "/sys/devices/system/cpu/cpu0/thermal_throttle/*", "2>/dev/null"], timeout=10)
            out2, _, _ = self._adb(
                ["shell", "dumpsys", "thermalservice", "|", "head", "-50"], timeout=10)
            self._show_popup("📋 Throttle status",
                              (out or "(no kernel throttle stats)\n\n")
                              + "\n=== thermalservice ===\n" + (out2 or "(empty)"))
        threading.Thread(target=_do, daemon=True).start()
