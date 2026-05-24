"""Device Info tab — phone fingerprint, screenshots, reboot/power actions.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import threading
import time
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import BG3, TEXT
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class DeviceInfoTabMixin(TabMixinBase):
    """Adds the '📊 Device' tab to MegaADB."""

    def _tab_device_info(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📊 Device")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("🔄 Refresh", self._load_device_info, "B.TButton"),
            ("📋 Copy", self._copy_device_info, "TButton"),
            ("📸 Screenshot", self._take_screenshot, "G.TButton"),
            ("📹 Record Screen", self._record_screen, "P.TButton"),
            ("🔋 Battery Detail", self._battery_detail, "Y.TButton"),
            ("💾 Storage Detail", self._storage_detail, "G.TButton"),
            ("🔁 Reboot", self._reboot, "R.TButton"),
            ("🔁 Recovery", self._reboot_recovery, "O.TButton"),
            ("🔁 Bootloader", self._reboot_bootloader, "O.TButton"),
            ("📴 Power Off", self._power_off, "R.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=2)

        self.info_text = scrolledtext.ScrolledText(frame, bg="#07070f", fg=TEXT, font=("Consolas",10),
                                                   relief="flat", state="disabled", padx=12, pady=12)
        self.info_text.pack(fill="both", expand=True, padx=4, pady=4)

    # ─────────────────────────────────────────
    #  DEVICE INFO helpers
    # ─────────────────────────────────────────
    def _load_device_info(self):
        if not self._dev(): return
        threading.Thread(target=self._device_info_thread, daemon=True).start()

    def _device_info_thread(self):
        self._start_prog()
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
        # Phase 4: Single getprop call instead of 12 separate ADB round-trips
        prop_keys = [
            "ro.product.model", "ro.product.brand", "ro.product.manufacturer",
            "ro.build.version.release", "ro.build.version.sdk", "ro.build.display.id",
            "ro.serialno", "ro.product.cpu.abi", "ro.build.fingerprint",
            "os.version", "persist.sys.locale", "persist.sys.timezone",
        ]
        prop_labels = [
            "Model", "Brand", "Manufacturer", "Android", "SDK", "Build",
            "Serial", "CPU ABI", "Fingerprint", "Kernel", "Language", "Timezone",
        ]
        # Fetch all props in one shell call
        prop_script = "; ".join(f"echo {k}=$(getprop {k})" for k in prop_keys)
        raw, _, _ = self._shell(prop_script)
        prop_map = {}
        for line in raw.splitlines():
            if "=" in line:
                k, _, v = line.partition("=")
                prop_map[k.strip()] = v.strip()

        info = f"{'═'*55}\n  DEVICE INFORMATION\n{'═'*55}\n\n"
        for label, key in zip(prop_labels, prop_keys):
            info += f"  {label:<22}: {prop_map.get(key, '—')}\n"

        # Secondary info — batched into one shell call
        batch = (
            "echo ---SIZE---; wm size; "
            "echo ---DPI---; wm density; "
            "echo ---STORAGE---; df -h /sdcard 2>/dev/null | tail -1; "
            "echo ---RAM---; grep MemTotal /proc/meminfo; "
            "echo ---CPU---; grep 'model name' /proc/cpuinfo | head -1; "
            "echo ---BATTERY---; dumpsys battery | grep -E 'level|health|voltage|temperature'; "
            "echo ---UPTIME---; uptime; "
            "echo ---TEMP---; cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null"
        )
        bout, _, _ = self._shell(batch)
        sections = {}
        cur = None
        for line in bout.splitlines():
            if line.startswith("---") and line.endswith("---"):
                cur = line.strip("-")
                sections[cur] = []
            elif cur:
                sections[cur].append(line)

        label_map = [("SIZE","Screen Size"),("DPI","Screen DPI"),("STORAGE","Storage"),
                     ("RAM","RAM"),("CPU","CPU"),("BATTERY","Battery"),
                     ("UPTIME","Uptime"),("TEMP","Thermal")]
        for key, display in label_map:
            val = "\n  ".join(sections.get(key, ["—"]))
            info += f"\n{'─'*55}\n  {display}:\n  {val}\n"

        info += f"\n{'═'*55}\n  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n{'═'*55}\n"
        self.root.after(0, lambda: self._set_text(self.info_text, info))
        self._stop_prog()

    def _copy_device_info(self):
        content = self.info_text.get("1.0","end")
        self.root.clipboard_clear(); self.root.clipboard_append(content)
        self._setstatus("📋 Device info copied!")

    def _take_screenshot(self):
        dest = filedialog.askdirectory(title="Save screenshot to:")
        if not dest: return
        def _do():
            self._start_prog()
            ts = int(time.time())
            self._shell(f"screencap /sdcard/ss_{ts}.png")
            self._adb(["pull", f"/sdcard/ss_{ts}.png", os.path.join(dest, f"screenshot_{ts}.png")], timeout=30)
            self._shell(f"rm /sdcard/ss_{ts}.png")
            self._stop_prog()
            self.root.after(0, lambda: messagebox.showinfo("✅",f"Screenshot saved!\n{dest}"))
        threading.Thread(target=_do, daemon=True).start()

    def _record_screen(self):
        dur = simpledialog.askinteger("Record Screen","Duration (seconds, max 180):", minvalue=5, maxvalue=180, parent=self.root)
        if not dur: return
        dest = filedialog.askdirectory(title="Save video to:")
        if not dest: return
        def _do():
            self._start_prog(); self._setstatus(f"🎬 Recording {dur}s…")
            self._shell(f"screenrecord --time-limit {dur} /sdcard/record_tmp.mp4")
            self._adb(["pull","/sdcard/record_tmp.mp4", os.path.join(dest,f"record_{int(time.time())}.mp4")], timeout=120)
            self._shell("rm /sdcard/record_tmp.mp4")
            self._stop_prog(); self._setstatus("✅ Recording saved!")
            self.root.after(0, lambda: messagebox.showinfo("✅","Screen recording saved!"))
        threading.Thread(target=_do, daemon=True).start()

    def _battery_detail(self):
        out,_,_ = self._shell("dumpsys battery")
        self._show_popup("🔋 Battery Detail", out)

    def _storage_detail(self):
        out,_,_ = self._shell("df -h")
        out2,_,_ = self._shell("df -h /data")
        self._show_popup("💾 Storage Detail", out+"\n\n"+out2)

    def _reboot(self):
        if not self._require_device(): return
        if messagebox.askyesno("Confirm","Reboot phone?"):
            self._adb(["reboot"])

    def _reboot_recovery(self):
        if not self._require_device(): return
        if messagebox.askyesno("Confirm","Reboot to Recovery?"):
            self._adb(["reboot","recovery"])

    def _reboot_bootloader(self):
        if not self._require_device(): return
        if messagebox.askyesno("Confirm","Reboot to Bootloader?"):
            self._adb(["reboot","bootloader"])

    def _power_off(self):
        if messagebox.askyesno("⚠ Confirm","Power off phone?"):
            self._shell("reboot -p")
