"""Device Farm tab — grid view of all connected devices + broadcast ops."""

from __future__ import annotations

import os
import threading
import time
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, BLUE, GREEN, RED, YELLOW, ORANGE, TEXT, SUBTEXT,
    FONT, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class DeviceFarmTabMixin(TabMixinBase):
    """Adds the '🌐 Device Farm' tab to MegaADB."""

    def _tab_device_farm(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🌐 Device Farm")
        tk.Label(frame, text="🌐 Multi-Device Farm Dashboard",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="View all connected devices as a grid, broadcast commands, group ops.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self._btn(ctrl, "🔄 Refresh", lambda: self._df_refresh(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📸 Group Screenshot", lambda: self._df_group_shot(), "G.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📦 Group Install APK", lambda: self._df_group_install(), "P.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🔄 Group Reboot", lambda: self._df_group_reboot(), "R.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "▶ Broadcast Shell", lambda: self._df_broadcast(), "Y.TButton").pack(side="left", padx=2)

        canvas_outer = tk.Frame(frame, bg=BG)
        canvas_outer.pack(fill="both", expand=True, padx=10, pady=4)
        self.df_canvas = tk.Canvas(canvas_outer, bg=BG, highlightthickness=0)
        df_scroll = ttk.Scrollbar(canvas_outer, orient="vertical", command=self.df_canvas.yview)
        self.df_canvas.configure(yscrollcommand=df_scroll.set)
        self.df_canvas.pack(side="left", fill="both", expand=True)
        df_scroll.pack(side="right", fill="y")
        self.df_grid = tk.Frame(self.df_canvas, bg=BG)
        self.df_canvas.create_window((0, 0), window=self.df_grid, anchor="nw")
        self.df_grid.bind("<Configure>",
            lambda e: self.df_canvas.configure(scrollregion=self.df_canvas.bbox("all")))

        lf, self.df_log = self._log_widget(frame)
        lf.pack(fill="x", padx=10, pady=(4, 8), ipady=4)
        self._df_refresh()

    def _df_refresh(self):
        for w in self.df_grid.winfo_children():
            w.destroy()

        def _do():
            devs = self._detect_adb_devices()
            fbs = self._detect_fastboot_devices()
            specials = self._usb_detect_special_modes()
            all_devs = []
            for s, st in devs:
                all_devs.append((s, f"ADB · {st}", GREEN if st == "device" else YELLOW))
            for s, m in fbs:
                all_devs.append((s, f"FASTBOOT · {m}", BLUE))
            for _, vp, __, fn in specials:
                all_devs.append((vp, fn, ORANGE))

            def _ui():
                if not all_devs:
                    tk.Label(self.df_grid, text="○ No devices connected.",
                             bg=BG, fg=SUBTEXT, font=FONT_BIG).pack(pady=20)
                    return
                cols = 3
                for i, (serial, status, color) in enumerate(all_devs):
                    r, c = i // cols, i % cols
                    card = tk.Frame(self.df_grid, bg=PANEL,
                                     highlightbackground=color, highlightthickness=2,
                                     padx=10, pady=8)
                    card.grid(row=r, column=c, padx=4, pady=4, sticky="nsew")
                    tk.Label(card, text=serial, bg=PANEL, fg=color,
                             font=("Consolas", 10, "bold")).pack(anchor="w")
                    tk.Label(card, text=status, bg=PANEL, fg=TEXT, font=FONT).pack(anchor="w")
                    if status.startswith("ADB · device"):
                        info_var = tk.StringVar(value="loading...")
                        tk.Label(card, textvariable=info_var, bg=PANEL,
                                 fg=SUBTEXT, font=("Consolas", 8),
                                 justify="left", anchor="w").pack(anchor="w", pady=2)

                        def _load(s=serial, v=info_var):
                            try:
                                self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
                                m, _, _ = self._adb(["-s", s, "shell", "getprop", "ro.product.model"], timeout=8)
                                b, _, _ = self._adb(["shell", "dumpsys battery | grep level"],
                                                     device=s, timeout=8)
                                v.set(f"{m.strip()}\n{b.strip()}")
                            except Exception:
                                pass
                        threading.Thread(target=_load, daemon=True).start()
                    bb = tk.Frame(card, bg=PANEL); bb.pack(fill="x", pady=4)
                    tk.Button(bb, text="📸", command=lambda s=serial: self._df_shot_one(s),
                              bg=BG3, fg=GREEN, font=("Consolas", 8), relief="flat").pack(side="left", padx=2)
                    tk.Button(bb, text="🔄", command=lambda s=serial: self._df_reboot_one(s),
                              bg=BG3, fg=YELLOW, font=("Consolas", 8), relief="flat").pack(side="left", padx=2)
                    tk.Button(bb, text="🔌", command=lambda s=serial: self._df_disconnect_one(s),
                              bg=BG3, fg=RED, font=("Consolas", 8), relief="flat").pack(side="left", padx=2)
                for c in range(cols):
                    self.df_grid.columnconfigure(c, weight=1)
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _df_all_serials(self):
        return [s for s, st in self._detect_adb_devices() if st == "device"]

    def _df_group_shot(self):
        dest = filedialog.askdirectory(title="Folder for group screenshots")
        if not dest:
            return

        def _do():
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            for s in self._df_all_serials():
                self._adb(["-s", s, "shell", "screencap", "/sdcard/_gshot.png"], timeout=15)
                local = os.path.join(dest, f"{s}_{ts}.png")
                self._adb(["-s", s, "pull", "/sdcard/_gshot.png", local], timeout=30)
                self._adb(["-s", s, "shell", "rm", "/sdcard/_gshot.png"], timeout=5)
                self._log(self.df_log, f"📸 {s} → {os.path.basename(local)}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _df_group_install(self):
        f = filedialog.askopenfilename(filetypes=[("APK", "*.apk")])
        if not f:
            return
        if not messagebox.askyesno("📦", f"Install {os.path.basename(f)} on ALL connected devices?"):
            return

        def _do():
            for s in self._df_all_serials():
                out, err, rc = self._adb(["-s", s, "install", "-r", f], timeout=300)
                self._log(self.df_log,
                          f"📦 {s}: {'✅' if rc == 0 else '❌'} {out.strip() or err.strip()}\n",
                          GREEN if rc == 0 else RED)
        threading.Thread(target=_do, daemon=True).start()

    def _df_group_reboot(self):
        if not messagebox.askyesno("⚠", "Reboot ALL connected devices?"):
            return

        def _do():
            for s in self._df_all_serials():
                self._adb(["-s", s, "reboot"], timeout=10)
                self._log(self.df_log, f"🔄 {s} reboot sent\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()

    def _df_broadcast(self):
        cmd = simpledialog.askstring("Broadcast", "Shell command to run on ALL:",
                                      parent=self.root,
                                      initialvalue="getprop ro.build.version.release")
        if not cmd:
            return

        def _do():
            for s in self._df_all_serials():
                out, err, _ = self._adb(["-s", s, "shell"] + cmd.split(), timeout=30)
                self._log(self.df_log, f"━━ {s} ━━\n{out or err}\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _df_shot_one(self, s):
        dest = filedialog.asksaveasfilename(defaultextension=".png",
                                             initialfile=f"{s}_{int(time.time())}.png")
        if not dest:
            return

        def _do():
            self._adb(["-s", s, "shell", "screencap", "/sdcard/_s.png"], timeout=15)
            self._adb(["-s", s, "pull", "/sdcard/_s.png", dest], timeout=30)
            self._adb(["-s", s, "shell", "rm", "/sdcard/_s.png"], timeout=5)
            self._log(self.df_log, f"📸 {s} → {dest}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _df_reboot_one(self, s):
        if not messagebox.askyesno("⚠", f"Reboot {s}?"):
            return
        self._adb(["-s", s, "reboot"], timeout=10)
        self._log(self.df_log, f"🔄 {s} reboot sent\n", YELLOW)

    def _df_disconnect_one(self, s):
        self._adb(["disconnect", s], timeout=10)
        self._log(self.df_log, f"🔌 {s} disconnected\n", RED)
        self._df_refresh()
