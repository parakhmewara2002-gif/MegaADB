"""Performance Profiler Suite tab — per-app FPS/CPU/RAM/battery/network/disk/wakelocks."""

from __future__ import annotations

import re
import threading
import time
import tkinter as tk
from tkinter import ttk, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, ENTRY_BG, BLUE, GREEN, RED, YELLOW, PURPLE, TEXT, SUBTEXT,
    FONT, FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class ProfilerTabMixin(TabMixinBase):
    """Adds the '📊 Profiler' tab to MegaADB."""

    def _tab_profiler(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📊 Profiler")
        tk.Label(frame, text="📊 Performance Profiler Suite",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Per-app: FPS / CPU / RAM / battery / network / disk / wakelocks",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        sel = tk.Frame(frame, bg=PANEL, padx=10, pady=6); sel.pack(fill="x", padx=10, pady=4)
        tk.Label(sel, text="Target package:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.pf_pkg = tk.StringVar(value="com.android.systemui")
        tk.Entry(sel, textvariable=self.pf_pkg, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=4)
        self._btn(sel, "🎯 Pick top app", lambda: self._pf_pick_top(), "B.TButton").pack(side="left", padx=2)
        self._btn(sel, "📋 List packages", lambda: self._pf_list_pkgs(), "G.TButton").pack(side="left", padx=2)

        m1 = tk.Frame(frame, bg=BG3, pady=4); m1.pack(fill="x", padx=10, pady=4)
        tk.Label(m1, text="📈 Metrics:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(m1, "FPS (gfxinfo)", lambda: self._pf_fps(), "G.TButton").pack(side="left", padx=2)
        self._btn(m1, "CPU + RAM (top)", lambda: self._pf_cpu_ram(), "B.TButton").pack(side="left", padx=2)
        self._btn(m1, "Battery drain", lambda: self._pf_battery(), "Y.TButton").pack(side="left", padx=2)
        self._btn(m1, "Network usage", lambda: self._pf_network(), "P.TButton").pack(side="left", padx=2)
        self._btn(m1, "Disk I/O", lambda: self._pf_diskio(), "O.TButton").pack(side="left", padx=2)
        self._btn(m1, "Wakelocks", lambda: self._pf_wakelocks(), "R.TButton").pack(side="left", padx=2)

        m2 = tk.Frame(frame, bg=BG3, pady=4); m2.pack(fill="x", padx=10, pady=4)
        tk.Label(m2, text="🔴 Live:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(m2, "▶ Start live CPU+RAM graph",
                  lambda: self._pf_live_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(m2, "⏹ Stop", lambda: self._pf_live_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(m2, "📊 Systrace (5s)", lambda: self._pf_systrace(), "P.TButton").pack(side="left", padx=2)
        self._btn(m2, "📊 Perfetto (5s)", lambda: self._pf_perfetto(), "B.TButton").pack(side="left", padx=2)

        self.pf_graph_canvas = tk.Canvas(frame, height=120, bg="#000005",
                                          highlightthickness=1, highlightbackground=GREEN)
        self.pf_graph_canvas.pack(fill="x", padx=10, pady=4)
        self.pf_cpu_history = []
        self.pf_ram_history = []

        lf, self.pf_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._pf_live_running = False

    def _pf_pick_top(self):
        def _do():
            out, _, _ = self._adb(["shell", "dumpsys", "activity", "activities",
                                    "|", "grep", "mResumedActivity"], timeout=10)
            m = re.search(r"([\w.]+)/[\w.]+", out or "")
            if m:
                self.pf_pkg.set(m.group(1))
                self._log(self.pf_log, f"🎯 Top app: {m.group(1)}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _pf_list_pkgs(self):
        def _do():
            out, _, _ = self._adb(["shell", "pm", "list", "packages", "-3"], timeout=15)
            pkgs = [ln.replace("package:", "").strip() for ln in (out or "").splitlines() if ln.strip()]
            self._show_popup(f"📦 {len(pkgs)} user packages", "\n".join(pkgs))
        threading.Thread(target=_do, daemon=True).start()

    def _pf_fps(self):
        pkg = self.pf_pkg.get().strip()

        def _do():
            self._start_prog()
            self._adb(["shell", "dumpsys", "gfxinfo", pkg, "reset"], timeout=10)
            time.sleep(3)
            out, _, _ = self._adb(["shell", "dumpsys", "gfxinfo", pkg], timeout=15)
            jank = re.search(r"Janky frames: (\d+)", out or "")
            total = re.search(r"Total frames rendered: (\d+)", out or "")
            p50 = re.search(r"50th percentile: (\d+)ms", out or "")
            p90 = re.search(r"90th percentile: (\d+)ms", out or "")
            p99 = re.search(r"99th percentile: (\d+)ms", out or "")
            txt = f"📊 FPS report for {pkg}\n"
            if total: txt += f"  Frames    : {total.group(1)}\n"
            if jank:  txt += f"  Janky     : {jank.group(1)}\n"
            if p50:   txt += f"  50th %ile : {p50.group(1)} ms (target <16ms for 60fps)\n"
            if p90:   txt += f"  90th %ile : {p90.group(1)} ms\n"
            if p99:   txt += f"  99th %ile : {p99.group(1)} ms\n"
            self._log(self.pf_log, txt, GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _pf_cpu_ram(self):
        pkg = self.pf_pkg.get().strip()

        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell", "top", "-n", "1", "-b", "|", "grep", pkg], timeout=15)
            self._log(self.pf_log, f"📊 CPU+RAM for {pkg}:\n{out or '(not running)'}\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _pf_battery(self):
        pkg = self.pf_pkg.get().strip()

        def _do():
            out, _, _ = self._adb(["shell", "dumpsys", "batterystats", pkg], timeout=30)
            self._log(self.pf_log, f"🔋 Battery for {pkg}:\n{(out or '')[:4000]}\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()

    def _pf_network(self):
        pkg = self.pf_pkg.get().strip()

        def _do():
            out, _, _ = self._adb(["shell", "dumpsys", "netstats", "|", "grep", "-A", "5", pkg], timeout=15)
            self._log(self.pf_log, f"🌐 Net for {pkg}:\n{out or '(no data)'}\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _pf_diskio(self):
        def _do():
            out, _, _ = self._adb(["shell", "cat", "/proc/diskstats"], timeout=10)
            self._log(self.pf_log, f"💾 Disk stats:\n{(out or '')[:2000]}\n", PURPLE)
        threading.Thread(target=_do, daemon=True).start()

    def _pf_wakelocks(self):
        def _do():
            out, _, _ = self._adb(["shell", "dumpsys", "power", "|", "grep", "-A", "30", "Wake Locks"], timeout=15)
            self._log(self.pf_log, f"⏰ Wakelocks:\n{(out or '')[:3000]}\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _pf_live_start(self):
        if self._pf_live_running:
            return
        self._pf_live_running = True
        self.pf_cpu_history.clear()
        self.pf_ram_history.clear()
        self._log(self.pf_log, "🔴 Live mode started\n", GREEN)

        def _loop():
            while self._pf_live_running:
                pkg = self.pf_pkg.get().strip()
                out, _, _ = self._adb(["shell", "top", "-n", "1", "-b", "|", "grep", "-E", "Mem:|" + pkg],
                                       timeout=15)
                cpum = re.search(rf"{re.escape(pkg)}.*?(\d+)%", out or "")
                memm = re.search(rf"{re.escape(pkg)}.*?(\d+)K", out or "")
                cpu = int(cpum.group(1)) if cpum else 0
                ram = int(memm.group(1)) // 1024 if memm else 0
                self.pf_cpu_history.append(cpu)
                self.pf_ram_history.append(ram)
                if len(self.pf_cpu_history) > 120:
                    self.pf_cpu_history.pop(0); self.pf_ram_history.pop(0)
                self._pf_draw_graph()
                time.sleep(2)
        threading.Thread(target=_loop, daemon=True).start()

    def _pf_live_stop(self):
        self._pf_live_running = False
        self._log(self.pf_log, "⏹ Live stopped\n", RED)

    def _pf_draw_graph(self):
        c = self.pf_graph_canvas
        try:
            c.delete("all")
        except Exception:
            return
        w = c.winfo_width() or 800
        h = 120
        if self.pf_cpu_history:
            mx = max(self.pf_cpu_history) or 1
            pts = []
            for i, v in enumerate(self.pf_cpu_history):
                x = int(w * i / max(1, len(self.pf_cpu_history) - 1))
                y = int(h - (v / max(mx, 100)) * (h - 10))
                pts += [x, y]
            if len(pts) >= 4:
                c.create_line(*pts, fill=GREEN, width=2)
            c.create_text(8, 10, anchor="w",
                          text=f"CPU {self.pf_cpu_history[-1]}% (max {mx})",
                          fill=GREEN, font=("Consolas", 8, "bold"))
        if self.pf_ram_history:
            mx = max(self.pf_ram_history) or 1
            pts = []
            for i, v in enumerate(self.pf_ram_history):
                x = int(w * i / max(1, len(self.pf_ram_history) - 1))
                y = int(h - (v / mx) * (h - 10))
                pts += [x, y]
            if len(pts) >= 4:
                c.create_line(*pts, fill=BLUE, width=1, dash=(2, 2))
            c.create_text(8, 24, anchor="w", text=f"RAM {self.pf_ram_history[-1]} MB",
                          fill=BLUE, font=("Consolas", 8))

    def _pf_systrace(self):
        dest = filedialog.asksaveasfilename(defaultextension=".html",
                                             initialfile=f"systrace_{int(time.time())}.html")
        if not dest:
            return

        def _do():
            self._start_prog()
            self._log(self.pf_log, "📊 Collecting systrace 5s...\n", BLUE)
            self._adb(["shell", "atrace", "--async_start", "-c", "-b", "16000", "-t", "5",
                       "sched", "gfx", "input", "view"], timeout=10)
            time.sleep(6)
            out, _, _ = self._adb(["shell", "atrace", "--async_stop", "-z"], timeout=15)
            try:
                with open(dest, "w", encoding="utf-8", errors="replace") as f:
                    f.write(out)
                self._log(self.pf_log, f"💾 Saved: {dest} (open in Perfetto UI)\n", GREEN)
            except Exception as e:
                self._log(self.pf_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _pf_perfetto(self):
        self._log(self.pf_log,
                   "ℹ Perfetto requires record_android_trace script — "
                   "see https://perfetto.dev/docs/quickstart/android-tracing\n",
                   BLUE)
