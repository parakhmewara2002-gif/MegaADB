"""Performance tab — RAM/CPU/cache controls and live stats.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import BG3, GREEN
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class PerformanceTabMixin(TabMixinBase):
    """Adds the '⚡ Performance' tab to MegaADB."""

    def _tab_performance(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="⚡ Performance")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("🔄 Refresh", self._load_perf, "B.TButton"),
            ("🧹 Clear RAM", self._clear_ram, "R.TButton"),
            ("🗑 Clear Cache", self._clear_all_cache, "Y.TButton"),
            ("📊 CPU Info", self._cpu_info, "TButton"),
            ("📊 RAM Info", self._ram_info, "TButton"),
            ("🌡 CPU Temp", self._cpu_temp, "O.TButton"),
            ("📈 Running Procs", self._running_procs, "TButton"),
            ("🎯 GPU Info", self._gpu_info, "TButton"),
            ("⚡ Battery Saver", self._battery_saver, "G.TButton"),
            ("🚀 Speed Hack", self._speed_hack, "P.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=2)

        self.perf_text = scrolledtext.ScrolledText(frame, bg="#07070f", fg=GREEN, font=("Consolas",9),
                                                   relief="flat", state="disabled")
        self.perf_text.pack(fill="both", expand=True, padx=4, pady=4)

    # ─────────────────────────────────────────
    #  PERFORMANCE helpers
    # ─────────────────────────────────────────
    def _load_perf(self):
        threading.Thread(target=self._perf_thread, daemon=True).start()

    def _perf_thread(self):
        self._start_prog()
        out = ""
        for label,cmd in [
            ("CPU","cat /proc/cpuinfo | grep -E 'processor|model name|cpu MHz' | head -20"),
            ("RAM","cat /proc/meminfo | head -10"),
            ("CPU Freq","cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq 2>/dev/null"),
            ("Load","uptime"),
            ("Top Procs","top -n 1 -b | head -20"),
        ]:
            o,_,_ = self._shell(cmd)
            out += f"{'─'*50}\n{label}:\n{o}\n"
        self.root.after(0, lambda: self._set_text(self.perf_text, out))
        self._stop_prog()

    def _clear_ram(self):
        def _do():
            self._shell("am kill-all")
            out, _, _ = self._shell("cat /proc/meminfo | grep MemAvailable")
            self.root.after(0, lambda: messagebox.showinfo("✅", f"Background apps killed!\n{out}"))
        threading.Thread(target=_do, daemon=True).start()

    def _clear_all_cache(self):
        if messagebox.askyesno("Confirm","Clear cache for ALL apps?"):
            out,_,_ = self._shell("pm trim-caches 1G 2>/dev/null")
            messagebox.showinfo("✅",f"Cache cleared!\n{out or 'Done'}")

    def _cpu_info(self):
        out,_,_ = self._shell("cat /proc/cpuinfo")
        self._show_popup("📊 CPU Info", out)

    def _ram_info(self):
        out,_,_ = self._shell("cat /proc/meminfo")
        self._show_popup("📊 RAM Info", out)

    def _cpu_temp(self):
        out,_,_ = self._shell("for f in /sys/class/thermal/thermal_zone*/temp; do echo $f: $(cat $f); done 2>/dev/null | head -20")
        self._show_popup("🌡 CPU Temps", out)

    def _running_procs(self):
        out,_,_ = self._shell("ps -A | head -40")
        self._show_popup("⚙ Running Processes", out)

    def _gpu_info(self):
        out,_,_ = self._shell("cat /sys/class/kgsl/kgsl-3d0/gpu_busy_percentage 2>/dev/null && dumpsys SurfaceFlinger | grep 'GPU' | head -5")
        self._show_popup("🎯 GPU Info", out or "GPU info not accessible")

    def _battery_saver(self):
        def _do():
            cur, _, _ = self._shell("settings get global low_power")
            new = "0" if cur.strip() == "1" else "1"
            self._shell(f"settings put global low_power {new}")
            self.root.after(0, lambda: messagebox.showinfo("✅", f"Battery saver {'ON' if new == '1' else 'OFF'}!"))
        threading.Thread(target=_do, daemon=True).start()

    def _speed_hack(self):
        if messagebox.askyesno("⚡ Speed Hack", "Kill background apps + clear cache?\n(Frees up RAM & storage)"):
            def _do():
                self._shell("am kill-all")
                self._shell("pm trim-caches 1G 2>/dev/null")
                out, _, _ = self._shell("cat /proc/meminfo | grep MemAvailable")
                self.root.after(0, lambda: messagebox.showinfo("✅", f"Done!\n{out}"))
            threading.Thread(target=_do, daemon=True).start()
