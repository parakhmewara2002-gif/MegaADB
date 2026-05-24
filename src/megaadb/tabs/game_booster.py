"""Game Booster + FPS Overlay tab.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import BG, BG3, BLUE, GREEN, FONT_B, FONT_BIG
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class GameBoosterTabMixin(TabMixinBase):
    """Adds the '🎮 Game Booster' tab to MegaADB."""

    def _tab_game_booster(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🎮 Game Booster")
        tk.Label(frame, text="🎮 Game Booster + FPS Overlay",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        b1 = tk.Frame(frame, bg=BG3, pady=4); b1.pack(fill="x", padx=10, pady=4)
        tk.Label(b1, text="🚀 Boost:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(b1, "💥 Kill all background apps",
                  lambda: self._gb_kill_bg(), "R.TButton").pack(side="left", padx=2)
        self._btn(b1, "⚡ Set CPU governor → performance",
                  lambda: self._gb_governor("performance"), "G.TButton").pack(side="left", padx=2)
        self._btn(b1, "🔋 Restore governor → schedutil",
                  lambda: self._gb_governor("schedutil"), "Y.TButton").pack(side="left", padx=2)
        self._btn(b1, "🚫 Disable WiFi scan throttling",
                  lambda: self._gb_no_throttle(), "P.TButton").pack(side="left", padx=2)

        b2 = tk.Frame(frame, bg=BG3, pady=4); b2.pack(fill="x", padx=10, pady=4)
        tk.Label(b2, text="📊 Info:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(b2, "🖥 GPU info", lambda: self._gb_gpu_info(), "B.TButton").pack(side="left", padx=2)
        self._btn(b2, "🌡 CPU governors available",
                  lambda: self._gb_governors_avail(), "G.TButton").pack(side="left", padx=2)
        self._btn(b2, "📈 FPS overlay ON",
                  lambda: self._gb_fps_overlay(True), "P.TButton").pack(side="left", padx=2)
        self._btn(b2, "📉 FPS overlay OFF",
                  lambda: self._gb_fps_overlay(False), "R.TButton").pack(side="left", padx=2)
        self._btn(b2, "⏱ GPU profile bars ON/OFF",
                  lambda: self._gb_gpu_bars(), "Y.TButton").pack(side="left", padx=2)

        b3 = tk.Frame(frame, bg=BG3, pady=4); b3.pack(fill="x", padx=10, pady=4)
        tk.Label(b3, text="🎯 Benchmark:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(b3, "🏁 CPU stress (10s)",
                  lambda: self._gb_cpu_stress(), "G.TButton").pack(side="left", padx=2)
        self._btn(b3, "💾 Storage speed test",
                  lambda: self._gb_storage_speed(), "B.TButton").pack(side="left", padx=2)

        lf, self.gb_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _gb_kill_bg(self):
        def _do():
            out, _, _ = self._adb(["shell", "pm", "list", "packages", "-3"], timeout=15)
            pkgs = [ln.replace("package:", "").strip() for ln in (out or "").splitlines() if ln.strip()]
            for p in pkgs:
                self._adb(["shell", "am", "force-stop", p], timeout=8)
            self._log(self.gb_log, f"💥 Killed {len(pkgs)} bg apps\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _gb_governor(self, gov):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "ON"); return

        def _do():
            for cpu in range(8):
                self._adb(["shell", "su", "-c",
                           f"echo {gov} > /sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_governor 2>/dev/null"],
                          timeout=8)
            self._log(self.gb_log, f"⚡ Governor → {gov}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _gb_no_throttle(self):
        self._adb(["shell", "settings", "put", "global", "wifi_scan_throttle_enabled", "0"], timeout=8)
        self._log(self.gb_log, "🚫 WiFi scan throttle disabled\n", GREEN)

    def _gb_gpu_info(self):
        def _do():
            for prop in ("ro.hardware.vulkan", "ro.opengles.version", "ro.vendor.qti.gpu", "ro.hardware.egl"):
                o, _, _ = self._adb(["shell", "getprop", prop], timeout=5)
                self._log(self.gb_log, f"  {prop}: {o.strip() or '?'}\n")
            out, _, _ = self._adb(["shell", "dumpsys", "SurfaceFlinger", "|", "grep", "-i",
                                    "gles\\|gpu\\|vendor"], timeout=10)
            self._log(self.gb_log, "\n" + (out or "(empty)")[:1000] + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _gb_governors_avail(self):
        out, _, _ = self._adb(["shell", "cat", "/sys/devices/system/cpu/cpu0/cpufreq/scaling_available_governors"],
                               timeout=8)
        self._log(self.gb_log, f"🌡 Available: {out.strip()}\n", BLUE)

    def _gb_fps_overlay(self, on):
        v = "1" if on else "0"
        self._adb(["shell", "settings", "put", "system", "show_fps", "" + v], timeout=8)
        self._adb(["shell", "setprop", "debug.sf.showfps", "" + v], timeout=8)
        self._log(self.gb_log, f"📊 FPS overlay {'ON' if on else 'OFF'} (reboot may be needed)\n", GREEN)

    def _gb_gpu_bars(self):
        out, _, _ = self._adb(["shell", "getprop", "debug.hwui.profile"], timeout=5)
        new = "false" if "true" in (out or "") else "visual_bars"
        self._adb(["shell", "setprop", "debug.hwui.profile", new], timeout=8)
        self._log(self.gb_log, f"⏱ GPU bars → {new}\n", GREEN)

    def _gb_cpu_stress(self):
        def _do():
            self._start_prog()
            self._log(self.gb_log, "🏁 Stressing 10s...\n", BLUE)
            self._adb(["shell", "timeout", "10", "sh", "-c",
                       "for i in 1 2 3 4 5 6 7 8; do (while :; do :; done) & done; wait"],
                      timeout=15)
            self._log(self.gb_log, "✅ Done\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _gb_storage_speed(self):
        def _do():
            self._start_prog()
            self._log(self.gb_log, "💾 Storage test (100 MB write/read)...\n", BLUE)
            self._adb(["shell", "dd", "if=/dev/zero", "of=/sdcard/_speed.tmp",
                       "bs=1M", "count=100", "conv=fsync"], timeout=120)
            out, _, _ = self._adb(["shell", "dd", "if=/sdcard/_speed.tmp",
                                    "of=/dev/null", "bs=1M"], timeout=120)
            self._adb(["shell", "rm", "/sdcard/_speed.tmp"], timeout=5)
            self._log(self.gb_log, f"💾 Read result:\n{out}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
