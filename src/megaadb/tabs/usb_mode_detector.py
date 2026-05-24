"""USB Mode Detector tab — auto-poll USB devices and detect their mode.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, BLUE, GREEN, ORANGE, PINK, PURPLE, RED, SUBTEXT, TEAL,
    TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class UsbModeDetectorTabMixin(TabMixinBase):
    """Adds the '🔎 Mode Detector' tab to MegaADB."""

    def _tab_usb_mode_detector(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔎 Mode Detector")

        tk.Label(frame, text="🔎 Universal USB Mode Detector",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Live status: connected devices kis mode mein hain — Normal / Fastboot / Download / EDL 9008 / MTK BROM / Sideload",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        ctrl = tk.Frame(frame, bg=BG3, pady=4)
        ctrl.pack(fill="x", padx=10, pady=4)

        self.umd_running = tk.BooleanVar(value=True)
        self.umd_interval = tk.IntVar(value=2)

        self._btn(ctrl, "🔄 Refresh Now", lambda: self._umd_refresh(), "B.TButton").pack(side="left", padx=4)
        tk.Checkbutton(ctrl, text="Auto-Refresh",
                       variable=self.umd_running,
                       bg=BG3, fg=GREEN, font=FONT_B,
                       selectcolor=BG3, activebackground=BG3,
                       activeforeground=GREEN).pack(side="left", padx=8)
        tk.Label(ctrl, text="Interval (s):", bg=BG3, fg=TEXT,
                 font=FONT).pack(side="left", padx=(8,2))
        tk.Spinbox(ctrl, from_=1, to=30, width=4,
                   textvariable=self.umd_interval, bg=PANEL, fg=TEXT,
                   font=FONT).pack(side="left")
        self._btn(ctrl, "📋 Copy Report",
                  lambda: self._umd_copy_report(), "P.TButton").pack(side="right", padx=4)

        status_outer = tk.Frame(frame, bg=BG)
        status_outer.pack(fill="x", padx=10, pady=8)
        tk.Label(status_outer, text="📡 Live Device Status",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.umd_card = tk.Frame(status_outer, bg=PANEL,
                                  highlightbackground=BLUE,
                                  highlightthickness=1, padx=10, pady=10)
        self.umd_card.pack(fill="x", pady=4)
        self.umd_summary = tk.Label(self.umd_card,
                                     text="⏳ Scanning…",
                                     bg=PANEL, fg=YELLOW,
                                     font=("Consolas", 11, "bold"),
                                     anchor="w", justify="left")
        self.umd_summary.pack(fill="x")

        lf, self.umd_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        help_text = (
            "💡 Tips:\n"
            "  • Normal / Recovery / Sideload mode → use ADB tab\n"
            "  • Fastboot / Bootloader → use Bootloader / ROM Flash tab\n"
            "  • Samsung Download Mode → use 'Samsung Download' tab\n"
            "  • Qualcomm 9008 EDL → use 'Qualcomm EDL' tab\n"
            "  • MediaTek BROM/Preloader → use 'MTK BROM' tab\n"
            "  • Detection uses USB VID:PID — Linux: lsusb, Windows: PnpDevice"
        )
        tk.Label(frame, text=help_text, bg=BG, fg=SUBTEXT,
                 font=("Consolas", 8), anchor="w", justify="left").pack(
                 fill="x", padx=12, pady=(0,8))

        self._umd_last_signature = None
        self._umd_tick()

    def _umd_tick(self):
        """Periodic refresh loop. Schedules itself via root.after."""
        try:
            if self.umd_running.get():
                self._umd_refresh()
        except Exception:
            pass
        try:
            ms = max(1, int(self.umd_interval.get())) * 1000
        except Exception:
            ms = 2000
        try:
            if hasattr(self, "umd_card") and self.umd_card.winfo_exists():
                self.root.after(ms, self._umd_tick)
        except Exception:
            pass

    def _umd_refresh(self):
        """Scan all USB + adb + fastboot states and update UI in background."""
        def _scan():
            adb_devs = self._detect_adb_devices()
            fb_devs = self._detect_fastboot_devices()
            specials = self._usb_detect_special_modes()

            color_lines = []

            total = len(adb_devs) + len(fb_devs) + len(specials)
            if total == 0:
                summary = "○ No devices detected"
                summary_color = SUBTEXT
            else:
                summary = f"● {total} device(s) detected"
                summary_color = GREEN

            for serial, state in adb_devs:
                emoji = {"device":"✅","recovery":"🛠","sideload":"📲",
                         "unauthorized":"⚠","offline":"💤"}.get(state,"●")
                color = {"device":GREEN,"recovery":YELLOW,"sideload":PURPLE,
                         "unauthorized":ORANGE,"offline":SUBTEXT}.get(state,TEXT)
                color_lines.append((f"{emoji} ADB: {serial} → {state}", color))

            for serial, mode in fb_devs:
                color_lines.append((f"⚡ FASTBOOT: {serial} → {mode}", BLUE))

            for mode_key, vidpid, desc, friendly in specials:
                color = {
                    "samsung_download": ORANGE,
                    "qualcomm_edl":     RED,
                    "qualcomm_diag":    PINK,
                    "mtk_preloader":    PURPLE,
                    "mtk_brom":         PURPLE,
                    "spd_bootrom":      TEAL,
                    "lg_download":      ORANGE,
                    "huawei_dload":     ORANGE,
                    "sony_flash":       BLUE,
                }.get(mode_key, YELLOW)
                color_lines.append((f"🔌 [{vidpid}] {friendly}", color))
                if desc:
                    color_lines.append((f"        └─ {desc}", SUBTEXT))

            sig = repr(adb_devs) + repr(fb_devs) + repr(specials)
            changed = (sig != self._umd_last_signature)
            self._umd_last_signature = sig

            def _ui():
                try:
                    self.umd_summary.configure(text=summary, fg=summary_color)
                except Exception:
                    return
                if changed:
                    ts = datetime.now().strftime("%H:%M:%S")
                    self._log(self.umd_log, f"━━━ [{ts}] State Changed ━━━\n", BLUE)
                    if not color_lines:
                        self._log(self.umd_log, "  (no devices)\n", SUBTEXT)
                    for txt, col in color_lines:
                        self._log(self.umd_log, f"  {txt}\n", col)
            self.root.after(0, _ui)

        threading.Thread(target=_scan, daemon=True).start()

    def _umd_copy_report(self):
        try:
            adb_devs = self._detect_adb_devices()
            fb_devs = self._detect_fastboot_devices()
            specials = self._usb_detect_special_modes()
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            rep = [f"MegaADB USB Mode Report — {ts}", "=" * 50]
            rep.append(f"\nADB devices ({len(adb_devs)}):")
            for s, st in adb_devs: rep.append(f"  • {s} → {st}")
            rep.append(f"\nFastboot devices ({len(fb_devs)}):")
            for s, m in fb_devs: rep.append(f"  • {s} → {m}")
            rep.append(f"\nSpecial USB modes ({len(specials)}):")
            for mk, vp, d, fn in specials:
                rep.append(f"  • [{vp}] {fn}  ({d or 'no description'})")
            text = "\n".join(rep)
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            messagebox.showinfo("📋 Copied", "Mode report copied to clipboard.")
        except Exception as e:
            messagebox.showerror("Error", str(e))
