"""Battery Health Lab tab — live monitoring + cycle count + watts + per-app drain.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import re
import threading
import time
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import BG, BG3, GREEN, RED, FONT_BIG
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class BatteryLabTabMixin(TabMixinBase):
    """Adds the '🔋 Battery Lab' tab to MegaADB."""

    def _tab_battery_lab(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔋 Battery Lab")
        tk.Label(frame, text="🔋 Battery Health Lab",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        b1 = tk.Frame(frame, bg=BG3, pady=4); b1.pack(fill="x", padx=10, pady=4)
        self._btn(b1, "🔋 Live battery", lambda: self._bl_live(), "G.TButton").pack(side="left", padx=2)
        self._btn(b1, "♻ Cycle count", lambda: self._bl_cycles(), "B.TButton").pack(side="left", padx=2)
        self._btn(b1, "⚡ Charge speed (watts)", lambda: self._bl_watts(), "P.TButton").pack(side="left", padx=2)
        self._btn(b1, "🌡 Temperature live", lambda: self._bl_temp_live(), "R.TButton").pack(side="left", padx=2)
        self._btn(b1, "💯 Health %", lambda: self._bl_health(), "Y.TButton").pack(side="left", padx=2)
        self._btn(b1, "📊 Per-app drain (24h)", lambda: self._bl_drain_per_app(), "O.TButton").pack(side="left", padx=2)

        self.bl_canvas = tk.Canvas(frame, height=140, bg="#000005",
                                    highlightthickness=1, highlightbackground=GREEN)
        self.bl_canvas.pack(fill="x", padx=10, pady=4)
        self.bl_history = []

        lf, self.bl_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._bl_live_running = False

    def _bl_live(self):
        if self._bl_live_running:
            return
        self._bl_live_running = True

        def _loop():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            while self._bl_live_running:
                out, _, _ = self._adb(["shell", "dumpsys", "battery"], timeout=8)
                lvl = re.search(r"level:\s*(\d+)", out or "")
                vol = re.search(r"voltage:\s*(\d+)", out or "")
                temp = re.search(r"temperature:\s*(\d+)", out or "")
                cur = re.search(r"current now:\s*(-?\d+)", out or "")
                if lvl and vol:
                    L = int(lvl.group(1)); V = int(vol.group(1)) / 1000
                    T = int(temp.group(1)) / 10 if temp else 0
                    I = int(cur.group(1)) / 1000 if cur else 0
                    W = abs(V * I / 1000)
                    self.bl_history.append((L, V, T, W))
                    if len(self.bl_history) > 100:
                        self.bl_history.pop(0)
                    self._log(self.bl_log, f"{L}% {V:.2f}V {T:.1f}°C {W:.2f}W\n", GREEN)
                    self._bl_draw()
                time.sleep(3)
        threading.Thread(target=_loop, daemon=True).start()
        self.root.after(60000, lambda: setattr(self, "_bl_live_running", False))

    def _bl_draw(self):
        c = self.bl_canvas
        try:
            c.delete("all")
        except Exception:
            return
        if not self.bl_history:
            return
        w = c.winfo_width() or 800
        h = 140
        n = len(self.bl_history)
        pts = []
        for i, (L, _, _, _) in enumerate(self.bl_history):
            x = int(w * i / max(1, n - 1))
            y = int(h - (L / 100) * (h - 20))
            pts += [x, y]
        if len(pts) >= 4:
            c.create_line(*pts, fill=GREEN, width=2)
        pts = []
        mxT = max((t for _, _, t, _ in self.bl_history), default=40) or 40
        for i, (_, _, T, _) in enumerate(self.bl_history):
            x = int(w * i / max(1, n - 1))
            y = int(h - (T / mxT) * (h - 20))
            pts += [x, y]
        if len(pts) >= 4:
            c.create_line(*pts, fill=RED, width=1, dash=(2, 2))
        c.create_text(8, 8, anchor="w",
                       text=f"%{self.bl_history[-1][0]}  T{self.bl_history[-1][2]:.1f}°C  {self.bl_history[-1][3]:.2f}W",
                       fill=GREEN, font=("Consolas", 8, "bold"))

    def _bl_cycles(self):
        for path in ("/sys/class/power_supply/battery/cycle_count",
                      "/sys/class/power_supply/bms/cycle_count"):
            out, _, _ = self._adb(["shell", "su", "-c", f"cat {path}"], timeout=8)
            if out.strip().isdigit():
                self._log(self.bl_log, f"♻ Cycles: {out.strip()}\n", GREEN); return
        self._log(self.bl_log, "❌ Cycle count unavailable (needs root + supported kernel)\n", RED)

    def _bl_watts(self):
        def _do():
            samples = []
            for _ in range(5):
                out, _, _ = self._shell("dumpsys battery | grep -E 'voltage|current'", timeout=8)
                v = re.search(r"voltage:\s*(\d+)", out or "")
                i = re.search(r"current now:\s*(-?\d+)", out or "")
                if v and i:
                    V = int(v.group(1)) / 1000
                    I = abs(int(i.group(1))) / 1000
                    W = V * I / 1000
                    samples.append(W)
                time.sleep(2)
            if samples:
                avg = sum(samples) / len(samples)
                self._log(self.bl_log, f"⚡ Charge: ~{avg:.2f} W (5s avg)\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _bl_temp_live(self):
        self._bl_live()

    def _bl_health(self):
        for path in ("/sys/class/power_supply/battery/health",
                      "/sys/class/power_supply/battery/capacity"):
            out, _, _ = self._adb(["shell", "su", "-c", f"cat {path}"], timeout=8)
            self._log(self.bl_log, f"{path}: {out.strip()}\n", GREEN)

    def _bl_drain_per_app(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            out, _, _ = self._adb(["shell", "dumpsys", "batterystats", "--charged"], timeout=30)
            self._show_popup("📊 Battery drain per app", (out or "")[:8000])
        threading.Thread(target=_do, daemon=True).start()
