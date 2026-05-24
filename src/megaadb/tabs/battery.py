"""Battery tab — battery info, charge controls, temperature, history.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import re
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import BG3, WARNING
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class BatteryTabMixin(TabMixinBase):
    """Adds the '🔋 Battery' tab to MegaADB."""

    def _tab_battery(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔋 Battery")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("🔄 Refresh", self._load_battery, "B.TButton"),
            ("🔌 USB Charge ON", lambda: self._set_usb_charge(True), "G.TButton"),
            ("🔌 USB Charge OFF", lambda: self._set_usb_charge(False), "R.TButton"),
            ("🔋 Set Level (Test)", self._set_battery_level, "Y.TButton"),
            ("🔌 Set Plugged", self._set_battery_plugged, "O.TButton"),
            ("♻ Reset Battery", self._reset_battery, "TButton"),
            ("⚡ Power Stats", self._power_stats, "P.TButton"),
            ("🌡 Temperature", self._battery_temp, "TButton"),
            ("📈 History", self._show_batt_history, "G.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=2)

        self.batt_text = scrolledtext.ScrolledText(frame, bg="#07070f", fg=WARNING, font=("Consolas",10),
                                                   relief="flat", state="disabled", padx=12, pady=12)
        self.batt_text.pack(fill="both", expand=True, padx=4, pady=4)

    # ─────────────────────────────────────────
    #  BATTERY helpers
    # ─────────────────────────────────────────
    def _load_battery(self):
        def _do():
            out, _, _ = self._shell("dumpsys battery")
            self.root.after(0, lambda: self._set_text(self.batt_text, out))
            lvl_m = re.search(r"level:\s*(\d+)", out)
            tmp_m = re.search(r"temperature:\s*(\d+)", out)
            vol_m = re.search(r"voltage:\s*(\d+)", out)
            if lvl_m:
                lvl = lvl_m.group(1)
                tmp = int(tmp_m.group(1)) / 10 if tmp_m else 0
                vol = vol_m.group(1) if vol_m else 0
                self._record_batt_reading(lvl, tmp, vol)
        threading.Thread(target=_do, daemon=True).start()

    def _set_usb_charge(self, enable):
        # Try multiple methods — different ROMs support different ones
        flag = '1' if enable else '0'
        results = []
        # Method 1: dumpsys battery (needs no root, but may not persist on all devices)
        out1,_,_ = self._shell(f"dumpsys battery set usb {flag}")
        results.append(("dumpsys", out1))
        # Method 2: sysfs path (works on many Qualcomm/MTK devices)
        sysfs_paths = [
            "/sys/class/power_supply/battery/charging_enabled",
            "/sys/class/power_supply/battery/input_suspend",
            "/sys/class/power_supply/battery/batt_slate_mode",
            "/sys/devices/platform/battery/power_supply/battery/input_suspend",
        ]
        for p in sysfs_paths:
            self._shell(f"echo {flag} > {p} 2>/dev/null")
        # Method 3: Settings put
        self._shell(f"settings put system charging_state {'enabled' if enable else 'disabled'} 2>/dev/null")
        label = "enabled ✅" if enable else "disabled ✅"
        messagebox.showinfo("🔌 USB Charging", f"USB charging {label}\n\n(Multiple methods tried — effect depends on device/ROM)")

    def _set_battery_level(self):
        lvl = simpledialog.askinteger("Set Battery Level","Level (0-100) [for testing]:", minvalue=0, maxvalue=100, parent=self.root)
        if lvl is not None:
            self._shell(f"dumpsys battery set level {lvl}")
            messagebox.showinfo("✅",f"Battery level set to {lvl}% (test mode)")

    def _set_battery_plugged(self):
        val = simpledialog.askinteger("Set Plugged","1=AC, 2=USB, 4=Wireless, 0=Unplugged:", minvalue=0, maxvalue=4, parent=self.root)
        if val is not None:
            self._shell(f"dumpsys battery set plugged {val}")

    def _reset_battery(self):
        self._shell("dumpsys battery reset")
        messagebox.showinfo("✅","Battery stats reset!")

    def _power_stats(self):
        out,_,_ = self._shell("dumpsys batterystats | head -50")
        self._show_popup("⚡ Power Stats", out)

    def _battery_temp(self):
        out,_,_ = self._shell("cat /sys/class/thermal/thermal_zone*/temp 2>/dev/null | head -10")
        temp = self._shell("dumpsys battery | grep temperature")[0]
        self._show_popup("🌡 Temperature", f"Battery: {temp}\n\nThermal zones:\n{out}")
