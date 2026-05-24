"""MTK BROM tab — MediaTek BROM/Preloader operations via mtkclient.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, BG3, PANEL, BLUE, GREEN, ORANGE, PURPLE, RED, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class MtkBromTabMixin(TabMixinBase):
    """Adds the '🟣 MTK BROM' tab to MegaADB."""

    def _tab_mtk_brom(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🟣 MTK BROM")

        tk.Label(frame, text="🟣 MediaTek BROM / Preloader (mtkclient)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="⚠ MTK flashing requires correct DA file — wrong DA = brick.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        st_card = tk.Frame(frame, bg=PANEL,
                           highlightbackground=PURPLE, highlightthickness=1,
                           padx=10, pady=8)
        st_card.pack(fill="x", padx=10, pady=4)
        self.mtk_status = tk.Label(st_card, text="⏳ Scanning for MTK port…",
                                    bg=PANEL, fg=YELLOW,
                                    font=("Consolas", 10, "bold"))
        self.mtk_status.pack(side="left")
        self._btn(st_card, "🔄 Refresh",
                  lambda: self._mtk_refresh_status(), "B.TButton").pack(side="right", padx=4)

        ent = tk.Frame(frame, bg=BG3, pady=4)
        ent.pack(fill="x", padx=10, pady=4)
        tk.Label(ent, text="ENTER BROM:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ent, "📖 Hardware Combo",
                  lambda: self._mtk_hw_guide(), "B.TButton").pack(side="left", padx=4)
        self._btn(ent, "📦 Install mtkclient",
                  lambda: self._mtk_install_guide(), "Y.TButton").pack(side="left", padx=4)

        ops = tk.Frame(frame, bg=BG3, pady=4)
        ops.pack(fill="x", padx=10, pady=4)
        tk.Label(ops, text="mtkclient:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ops, "🔍 printgpt",
                  lambda: self._mtk_printgpt(), "G.TButton").pack(side="left", padx=4)
        self._btn(ops, "🆔 Device Info (meta)",
                  lambda: self._mtk_meta(), "B.TButton").pack(side="left", padx=4)
        self._btn(ops, "🔓 Unlock Bootloader",
                  lambda: self._mtk_unlock(), "R.TButton").pack(side="left", padx=4)
        self._btn(ops, "🔒 Lock Bootloader",
                  lambda: self._mtk_lock(), "O.TButton").pack(side="left", padx=4)
        self._btn(ops, "🔄 Reset",
                  lambda: self._mtk_reset(), "Y.TButton").pack(side="left", padx=4)

        part = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        part.pack(fill="x", padx=10, pady=6)
        tk.Label(part, text="🔥 Partition Operations",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")

        self.mtk_da_var = tk.StringVar(value="(optional — use stock DA)")
        da_row = tk.Frame(part, bg=PANEL)
        da_row.pack(fill="x", pady=4)
        tk.Label(da_row, text="  Custom DA file (optional):",
                 bg=PANEL, fg=TEXT, font=FONT, width=28,
                 anchor="w").pack(side="left")
        tk.Label(da_row, textvariable=self.mtk_da_var, bg=PANEL, fg=SUBTEXT,
                 font=("Consolas", 8), width=44,
                 anchor="w").pack(side="left", padx=4)
        self._btn(da_row, "Browse",
                  lambda: self._mtk_browse_da(), "B.TButton").pack(side="left")

        pbtn = tk.Frame(part, bg=PANEL)
        pbtn.pack(fill="x", pady=(6,2))
        self._btn(pbtn, "📂 Read Partition",
                  lambda: self._mtk_read_part(), "P.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "✏ Write Partition",
                  lambda: self._mtk_write_part(), "O.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "🗑 Erase (format)",
                  lambda: self._mtk_erase_part(), "R.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "🔄 Reset FRP",
                  lambda: self._mtk_erase_frp(), "Y.TButton").pack(side="left", padx=4)
        self._btn(pbtn, "💾 Backup All",
                  lambda: self._mtk_backup_all(), "G.TButton").pack(side="left", padx=4)

        lf, self.mtk_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        self._mtk_refresh_status()

    def _mtk_refresh_status(self):
        def _do():
            specials = self._usb_detect_special_modes()
            brom = [s for s in specials if s[0] == "mtk_brom"]
            pre = [s for s in specials if s[0] == "mtk_preloader"]
            def _ui():
                try:
                    if brom:
                        _, vp, _, fn = brom[0]
                        self.mtk_status.configure(
                            text=f"✅ MTK BROM detected [{vp}] — ready",
                            fg=GREEN)
                    elif pre:
                        _, vp, _, fn = pre[0]
                        self.mtk_status.configure(
                            text=f"✅ MTK Preloader detected [{vp}]",
                            fg=GREEN)
                    else:
                        self.mtk_status.configure(
                            text="○ No MTK port — trigger BROM via hardware combo",
                            fg=SUBTEXT)
                except Exception:
                    pass
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_check_tool(self):
        for cmd in ("mtk", "mtkclient"):
            if shutil.which(cmd):
                return cmd
        return None

    def _mtk_install_guide(self):
        guide = """📦 mtkclient — MediaTek BROM/Preloader Tool
═══════════════════════════════════════════════

Open-source Python tool for MediaTek devices.
Source: https://github.com/bkerler/mtkclient

━━━ INSTALL ━━━
  git clone https://github.com/bkerler/mtkclient
  cd mtkclient
  pip install -r requirements.txt
  python setup.py install

━━━ LINUX UDEV RULES ━━━
  cd mtkclient
  sudo cp Setup/Linux/*.rules /etc/udev/rules.d/
  sudo udevadm control --reload-rules
  sudo usermod -aG plugdev,dialout $USER
  (logout/login or reboot)

━━━ WINDOWS DRIVER ━━━
  Install MediaTek USB driver:
    Setup/Drivers/Windows/setup.exe
  Or use Zadig to install libusb-win32 for
  "MediaTek PreLoader USB VCOM" device.

━━━ VERIFY ━━━
  mtk --help

━━━ COMMON COMMANDS ━━━
  mtk printgpt                  # show partition table
  mtk r boot boot.img           # read boot partition
  mtk w boot boot.img           # write boot.img
  mtk e userdata                # erase userdata
  mtk e frp                     # erase FRP partition
  mtk reset                     # reboot device
  mtk da seccfg unlock          # unlock bootloader (newer SoCs)
  mtk da seccfg lock            # re-lock bootloader

━━━ SUPPORTED CHIPSETS ━━━
  • MT67xx, MT68xx (most modern phones)
  • MT81xx (older tablets)
  • Helio P/G/X/A series
  • Dimensity 700/800/900/1000/1100/1200/8000/9000

━━━ DAA / SLA Bypass ━━━
  mtkclient includes 'pico' payload that bypasses
  authentication on many MT67xx/MT68xx chipsets,
  even if BROM is "secured".

⚠ For locked DAA chipsets (newer Dimensity),
  you need leaked DA file + auth file.
"""
        self._show_popup("📦 mtkclient Install Guide", guide)

    def _mtk_hw_guide(self):
        guide = """📖 MediaTek BROM / Preloader Mode — Hardware
═══════════════════════════════════════════════

MTK has TWO modes:
  • PRELOADER (USB 0e8d:2000 or 0e8d:0003)
    Entered briefly when phone is powered off + plugged in.
    Window is ~1-2 seconds.
  • BROM (USB 0e8d:0003)
    Reached when preloader fails to boot.
    More powerful — used for unbrick.

━━━ Method 1: Preloader (most reliable) ━━━
  1. Phone OFF (hold POWER 10s if needed)
  2. Remove battery if removable
  3. Plug USB cable into PC (no phone yet)
  4. Run mtkclient command (e.g. mtk printgpt)
  5. While tool waits, plug cable into phone
  6. Tool catches preloader handshake

━━━ Method 2: BROM via VOL button ━━━
  1. Phone OFF
  2. Hold VOLUME UP (or VOL DOWN — varies)
  3. While holding, plug USB
  4. Watch for "MediaTek PreLoader USB VCOM"

━━━ Method 3: Test Point (deep brick) ━━━
  1. Open back cover
  2. Locate "BROM" or "EMMC" test points (model-specific)
  3. Short the two pads with tweezers
  4. While shorted, plug USB
  5. Release short after 2-3 sec
  6. Device enters BROM mode

━━━ Method 4: Short EMMC (last resort) ━━━
  • Disable preloader by shorting CLK/DAT0 on EMMC
  • Forces BROM mode even on bricked phones

━━━ Detection ━━━
  Linux:   lsusb | grep 0e8d
  Windows: Device Manager → Ports → "MediaTek PreLoader USB VCOM"

━━━ Common Tools ━━━
  • mtkclient (bkerler) — open source, cross-platform
  • SP Flash Tool — official MediaTek (Windows)
  • MTK Bypass Tool — Windows GUI
  • MTKClient (GUI fork) — graphical

⚠ Some 2022+ Dimensity chips have SLA (Serial Link
  Authentication) — require leaked auth files.
"""
        self._show_popup("📖 MTK BROM Hardware Methods", guide)

    def _mtk_run(self, args, timeout=600):
        tool = self._mtk_check_tool()
        if not tool:
            self._log(self.mtk_log, "❌ mtkclient not installed. See 'Install mtkclient'.\n", RED)
            return False
        cmd = [tool] + list(args)
        da = self.mtk_da_var.get()
        if da and da != "(optional — use stock DA)" and os.path.exists(da):
            cmd += ["--loader", da]
        self._log(self.mtk_log, "▶ " + " ".join(cmd) + "\n", BLUE)
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, creationflags=NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.mtk_log, line)
            p.wait(timeout=timeout)
            return p.returncode == 0
        except Exception as e:
            self._log(self.mtk_log, f"❌ {e}\n", RED)
            return False

    def _mtk_browse_da(self):
        f = filedialog.askopenfilename(
            title="Select Download Agent (DA) file",
            filetypes=[("DA / BIN", "*.bin *.dat"), ("All", "*.*")])
        if f:
            self.mtk_da_var.set(f)

    def _mtk_printgpt(self):
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["printgpt"], 120), self._stop_prog()),
            daemon=True).start()

    def _mtk_meta(self):
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["meta"], 60), self._stop_prog()),
            daemon=True).start()

    def _mtk_unlock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        if not messagebox.askyesno("⚠ DANGER",
            "Unlock MTK bootloader (seccfg)?\n\n"
            "THIS WILL WIPE DEVICE on next boot!\n"
            "Only works on supported chipsets.\n\nContinue?"):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["da", "seccfg", "unlock"], 120), self._stop_prog()),
            daemon=True).start()

    def _mtk_lock(self):
        if not messagebox.askyesno("⚠", "Re-lock bootloader (seccfg)? May wipe device."):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["da", "seccfg", "lock"], 120), self._stop_prog()),
            daemon=True).start()

    def _mtk_reset(self):
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["reset"], 20), self._stop_prog(),
            self.root.after(3000, self._mtk_refresh_status)),
            daemon=True).start()

    def _mtk_read_part(self):
        part = simpledialog.askstring("Read Partition", "Partition name (e.g. boot, recovery, userdata):", parent=self.root)
        if not part:
            return
        dest = filedialog.asksaveasfilename(
            title=f"Save {part}", defaultextension=".bin",
            initialfile=f"{part}.bin")
        if not dest:
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["r", part, dest], 600), self._stop_prog()),
            daemon=True).start()

    def _mtk_write_part(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        part = simpledialog.askstring("Write Partition", "Partition name:", parent=self.root)
        if not part:
            return
        src = filedialog.askopenfilename(title=f"Image for {part}")
        if not src:
            return
        if not messagebox.askyesno("⚠", f"OVERWRITE {part} with {os.path.basename(src)}?"):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["w", part, src], 600), self._stop_prog()),
            daemon=True).start()

    def _mtk_erase_part(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        part = simpledialog.askstring("Erase Partition", "Partition name (e.g. userdata, cache, frp):", parent=self.root)
        if not part:
            return
        if not messagebox.askyesno("⚠ ERASE", f"FORMAT partition '{part}'?\nData will be permanently destroyed."):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["e", part], 300), self._stop_prog()),
            daemon=True).start()

    def _mtk_erase_frp(self):
        if not messagebox.askyesno("🔄 Reset FRP",
            "Erase FRP partition?\nUseful for bypassing Factory Reset Protection.\n\nContinue?"):
            return
        threading.Thread(target=lambda: (self._start_prog(),
            self._mtk_run(["e", "frp"], 60), self._stop_prog()),
            daemon=True).start()

    def _mtk_backup_all(self):
        dest = filedialog.askdirectory(title="Backup destination folder")
        if not dest:
            return
        if not messagebox.askyesno("💾 Backup All",
            f"Dump ALL partitions to:\n{dest}\n\nThis can take 5-30 minutes."):
            return
        def _do():
            self._start_prog()
            self._log(self.mtk_log, f"💾 Starting full backup to {dest}\n", BLUE)
            self._mtk_run(["rf", dest], timeout=3600)
            self._log(self.mtk_log, "✅ Backup complete (if no errors above).\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
