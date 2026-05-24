"""Bootloader tab — bootloader unlock guide + tools (per-brand).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, FASTBOOT_PATH,
    BG, BG3,
    GREEN, RED, YELLOW,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class BootloaderTabMixin(TabMixinBase):
    """Adds the '🔑 Bootloader' tab to MegaADB."""

    def _tab_bootloader(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔑 Bootloader")

        tk.Label(frame, text="🔑 Bootloader Unlock Guide & Tools", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)
        tk.Label(frame, text="⚠ Unlocking bootloader WILL WIPE your device! Backup everything first.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        btn_row = tk.Frame(frame, bg=BG3)
        btn_row.pack(fill="x", padx=10, pady=5)
        actions = [
            ("🔍 BL Status", self._bl_check_status, "B.TButton"),
            ("🔓 Unlock BL", self._bl_unlock, "R.TButton"),
            ("🔒 Re-Lock BL", self._bl_relock, "Y.TButton"),
            ("📱 OEM Unlock", self._bl_oem_unlock, "O.TButton"),
            ("🚀 Reboot Fastboot", self._bl_reboot_fastboot, "G.TButton"),
            ("🔄 Reboot Normal", self._bl_reboot_normal, "TButton"),
            ("📋 Fastboot Devices", self._bl_fastboot_devices, "B.TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(btn_row, txt, cmd, sty).pack(side="left", padx=3, pady=4)

        # Guide text
        guide_frame = tk.Frame(frame, bg=BG)
        guide_frame.pack(fill="x", padx=15, pady=5)
        brands = ["Samsung", "Xiaomi", "OnePlus", "Google Pixel", "Motorola", "Realme", "OPPO"]
        tk.Label(guide_frame, text="📖 Brand-specific guide:", bg=BG, fg=GREEN, font=FONT_B).pack(side="left", padx=5)
        brand_var = tk.StringVar(value="Google Pixel")
        cb = ttk.Combobox(guide_frame, textvariable=brand_var, values=brands, state="readonly", width=16)
        cb.pack(side="left", padx=5)
        self._btn(guide_frame, "Show Guide", lambda: self._bl_show_guide(brand_var.get()), "G.TButton").pack(side="left", padx=5)

        lf, self.bl_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=5)

    def _bl_check_status(self):
        def _do():
            self._start_prog()
            self._log(self.bl_log, "🔍 Checking bootloader status...\n", GREEN)
            out, _, _ = self._adb(["shell", "getprop ro.boot.flash.locked"])
            locked = out.strip()
            out2, _, _ = self._adb(["shell", "getprop ro.boot.verifiedbootstate"])
            vbs = out2.strip()
            out3, _, _ = self._adb(["shell", "getprop ro.oem_unlock_supported"])
            oem = out3.strip()
            self._log(self.bl_log, f"  🔒 flash.locked: {locked} ({'Locked' if locked=='1' else 'Unlocked/Unknown'})\n")
            self._log(self.bl_log, f"  ✅ verifiedbootstate: {vbs}\n")
            self._log(self.bl_log, f"  🔑 OEM unlock supported: {oem}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_unlock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ DANGER", "THIS WILL WIPE YOUR DEVICE!\n\nAre you absolutely sure you want to unlock the bootloader?"):
            return
        if not messagebox.askyesno("⚠ FINAL WARNING", "All data will be erased. Proceed?"):
            return
        def _do():
            self._start_prog()
            self._log(self.bl_log, "🔓 Sending fastboot oem unlock...\n", RED)
            r = subprocess.run([FASTBOOT_PATH, "oem", "unlock"], capture_output=True, text=True, timeout=30,
                creationflags=NO_WINDOW)
            self._log(self.bl_log, (r.stdout or r.stderr or "Check device screen to confirm.") + "\n")
            r2 = subprocess.run([FASTBOOT_PATH, "flashing", "unlock"], capture_output=True, text=True, timeout=30,
                creationflags=NO_WINDOW)
            self._log(self.bl_log, (r2.stdout or r2.stderr) + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_relock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ Confirm", "Re-lock bootloader? This may also wipe device."):
            return
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "flashing", "lock"], capture_output=True, text=True, timeout=30,
                creationflags=NO_WINDOW)
            self._log(self.bl_log, (r.stdout or r.stderr or "Done.") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_oem_unlock(self):
        self._log(self.bl_log, "📱 Enable: Settings → Developer Options → OEM Unlock\n", YELLOW)
        messagebox.showinfo("📱 OEM Unlock", "Go to:\nSettings → About Phone → tap Build Number 7 times\nThen: Settings → Developer Options → Enable OEM Unlocking\n\nAfter that, use 'Reboot Fastboot' and then 'Unlock BL'.")

    def _bl_reboot_fastboot(self):
        def _do():
            self._start_prog()
            self._log(self.bl_log, "🚀 Rebooting to fastboot/bootloader...\n", YELLOW)
            self._adb(["reboot", "bootloader"])
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_reboot_normal(self):
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "reboot"], capture_output=True, text=True, timeout=30,
                creationflags=NO_WINDOW)
            self._log(self.bl_log, (r.stdout or r.stderr or "Rebooting...") + "\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_fastboot_devices(self):
        def _do():
            self._start_prog()
            r = subprocess.run([FASTBOOT_PATH, "devices"], capture_output=True, text=True, timeout=15,
                creationflags=NO_WINDOW)
            self._log(self.bl_log, f"Fastboot devices:\n{r.stdout or 'None found'}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bl_show_guide(self, brand):
        guides = {
            "Samsung": "1. Enable Developer Options → OEM Unlock\n2. Reboot to Download Mode (Vol Down + Power)\n3. Use Odin to flash TWRP or use 'adb reboot download'\n4. Samsung does NOT support fastboot unlock — use Odin",
            "Xiaomi": "1. Apply for unlock permission at mi.unlockbootloader.com\n2. Wait (72 hrs to 30 days)\n3. Download Mi Unlock Tool\n4. Login and click Unlock\n5. Bootloader unlocked!",
            "OnePlus": "1. Enable Developer Options → OEM Unlock\n2. adb reboot bootloader\n3. fastboot oem unlock\n4. Confirm on device",
            "Google Pixel": "1. Enable Developer Options → OEM Unlock\n2. adb reboot bootloader\n3. fastboot flashing unlock\n4. Use volume keys to confirm on device\n5. Device wipes and reboots",
            "Motorola": "1. Get unlock code from motorola.com/us/unlockr\n2. adb reboot bootloader\n3. fastboot oem get_unlock_data\n4. Submit data to Moto website\n5. fastboot oem unlock <CODE>",
            "Realme": "1. Apply at: realme.com/in/support/bootloader-unlock\n2. Wait 7 days after applying\n3. Enter unlock code in settings\n4. adb reboot bootloader\n5. fastboot oem unlock",
            "OPPO": "1. OPPO generally does NOT support bootloader unlock officially\n2. Some older models: Settings → About → Software Version → tap 7 times\n3. Then Developer Options → Bootloader Unlock\n4. fastboot oem unlock",
        }
        guide = guides.get(brand, "Guide not available for this brand.")
        self._show_popup(f"📖 {brand} Bootloader Guide", guide)
        self._log(self.bl_log, f"\n📖 {brand} Guide loaded in popup.\n", GREEN)
