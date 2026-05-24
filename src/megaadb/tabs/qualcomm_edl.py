"""Qualcomm EDL 9008 tab — edlclient-based firmware flash / unbrick.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, FASTBOOT_PATH,
    BG, BG3, PANEL, BLUE, GREEN, ORANGE, RED, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class QualcommEdlTabMixin(TabMixinBase):
    """Adds the '🔴 EDL 9008' tab to MegaADB."""

    def _tab_qualcomm_edl(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔴 EDL 9008")

        tk.Label(frame, text="🔴 Qualcomm EDL 9008 — Firmware Flash / Unbrick",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="⚠ EDL flashing is for advanced users — wrong firehose/loader = permanent brick.",
                 bg=BG, fg=RED, font=FONT_B).pack(pady=(0,8))

        # Status
        st_card = tk.Frame(frame, bg=PANEL,
                           highlightbackground=RED, highlightthickness=1,
                           padx=10, pady=8)
        st_card.pack(fill="x", padx=10, pady=4)
        self.edl_status = tk.Label(st_card, text="⏳ Scanning for 9008…",
                                    bg=PANEL, fg=YELLOW,
                                    font=("Consolas", 10, "bold"))
        self.edl_status.pack(side="left")
        self._btn(st_card, "🔄 Refresh",
                  lambda: self._edl_refresh_status(), "B.TButton").pack(side="right", padx=4)

        # Enter EDL row
        ent = tk.Frame(frame, bg=BG3, pady=4)
        ent.pack(fill="x", padx=10, pady=4)
        tk.Label(ent, text="ENTER EDL MODE:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(ent, "📥 adb reboot edl",
                  lambda: self._edl_enter(), "R.TButton").pack(side="left", padx=4)
        self._btn(ent, "📥 fastboot oem edl",
                  lambda: self._edl_enter_fastboot(), "O.TButton").pack(side="left", padx=4)
        self._btn(ent, "📖 Hardware Methods",
                  lambda: self._edl_hw_guide(), "B.TButton").pack(side="left", padx=4)

        # edl.py tool row
        tool = tk.Frame(frame, bg=BG3, pady=4)
        tool.pack(fill="x", padx=10, pady=4)
        tk.Label(tool, text="edl.py (bkerler):",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(tool, "🔍 printgpt",
                  lambda: self._edl_printgpt(), "G.TButton").pack(side="left", padx=4)
        self._btn(tool, "📡 Read Modemst1/2 (IMEI)",
                  lambda: self._edl_read_modemst(), "P.TButton").pack(side="left", padx=4)
        self._btn(tool, "🔄 Reset Device",
                  lambda: self._edl_reset(), "Y.TButton").pack(side="left", padx=4)
        self._btn(tool, "📦 Install edl.py",
                  lambda: self._edl_install_guide(), "B.TButton").pack(side="left", padx=4)

        # Loader + flash
        load = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        load.pack(fill="x", padx=10, pady=6)
        tk.Label(load, text="🔥 Flash Firmware (QFIL-style)",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")

        self.edl_files = {}
        files = [
            ("Firehose Loader (prog_firehose_*.elf/mbn)", "loader"),
            ("rawprogram*.xml",                          "rawprogram"),
            ("patch*.xml",                               "patch"),
        ]
        for label, key in files:
            row = tk.Frame(load, bg=PANEL)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"  {label}:",
                     bg=PANEL, fg=TEXT, font=FONT,
                     width=42, anchor="w").pack(side="left")
            var = tk.StringVar(value="(not selected)")
            self.edl_files[key] = var
            tk.Label(row, textvariable=var, bg=PANEL, fg=SUBTEXT,
                     font=("Consolas", 8), width=36,
                     anchor="w").pack(side="left", padx=4)
            self._btn(row, "Browse",
                      lambda k=key: self._edl_browse(k), "B.TButton").pack(side="left")

        fbtn = tk.Frame(load, bg=PANEL)
        fbtn.pack(fill="x", pady=(6,2))
        self._btn(fbtn, "🔥 FLASH Firmware",
                  lambda: self._edl_flash(), "R.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "📂 Read Partition",
                  lambda: self._edl_read_partition_prompt(), "P.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "✏ Write Partition",
                  lambda: self._edl_write_partition_prompt(), "O.TButton").pack(side="left", padx=4)
        self._btn(fbtn, "🔍 Brand EDL Methods",
                  lambda: self._edl_brand_methods(), "Y.TButton").pack(side="left", padx=4)

        # Log
        lf, self.edl_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        self._edl_refresh_status()

    def _edl_refresh_status(self):
        def _do():
            specials = self._usb_detect_special_modes()
            edl_devs = [s for s in specials if s[0] == "qualcomm_edl"]
            diag = [s for s in specials if s[0] == "qualcomm_diag"]
            def _ui():
                try:
                    if edl_devs:
                        _, vp, desc, friendly = edl_devs[0]
                        self.edl_status.configure(
                            text=f"✅ EDL 9008 DETECTED [{vp}] — ready to flash",
                            fg=GREEN)
                    elif diag:
                        _, vp, _, friendly = diag[0]
                        self.edl_status.configure(
                            text=f"⚠ Diag mode detected [{vp}] (not 9008 EDL)",
                            fg=YELLOW)
                    else:
                        self.edl_status.configure(
                            text="○ No EDL 9008 device — connect device or trigger EDL",
                            fg=SUBTEXT)
                except Exception:
                    pass
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_enter(self):
        if not self._dev():
            messagebox.showwarning("📱", "No ADB device — use 'fastboot oem edl' or hardware method.")
            return
        if not messagebox.askyesno("🔴 EDL", "Trigger EDL via 'adb reboot edl'?\n\nDevice will enter 9008 mode."):
            return
        def _do():
            self._start_prog()
            self._log(self.edl_log, "🔴 adb reboot edl\n", RED)
            out, err, rc = self._adb(["reboot", "edl"])
            self._log(self.edl_log, (out or err or "Command sent.") + "\n")
            self._stop_prog()
            self.root.after(3000, self._edl_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_enter_fastboot(self):
        if not messagebox.askyesno("🔴 EDL via Fastboot",
            "Trigger EDL via 'fastboot oem edl'?\n\nDevice must currently be in Fastboot/Bootloader mode."):
            return
        def _do():
            self._start_prog()
            self._log(self.edl_log, "🔴 fastboot oem edl\n", RED)
            try:
                r = subprocess.run([FASTBOOT_PATH, "oem", "edl"],
                                   capture_output=True, text=True, timeout=15,
                                   creationflags=NO_WINDOW)
                self._log(self.edl_log, (r.stdout or r.stderr or "Sent.") + "\n")
            except Exception as e:
                self._log(self.edl_log, f"❌ {e}\n", RED)
            self._stop_prog()
            self.root.after(3000, self._edl_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_check_tool(self):
        return shutil.which("edl") is not None

    def _edl_install_guide(self):
        guide = """📦 edl.py — Qualcomm EDL Flash Tool (bkerler)
═══════════════════════════════════════════════

Open-source cross-platform Sahara/Firehose client.

━━━ INSTALL (Python pip) ━━━
  pip install edlclient

  Or from source:
    git clone https://github.com/bkerler/edl
    cd edl
    pip install -r requirements.txt
    python setup.py install

━━━ LINUX UDEV RULES (important!) ━━━
  cd edl/Drivers/Linux
  sudo ./install.sh
  (logout/login or reboot)

━━━ WINDOWS DRIVER ━━━
  Install Qualcomm USB Driver (QUD) or
  use Zadig to install WinUSB for QDLoader 9008.

━━━ VERIFY ━━━
  edl --help

━━━ COMMON COMMANDS ━━━
  edl printgpt                       # show partition table
  edl r boot boot.img                # read boot partition
  edl w boot boot.img                # write boot.img to boot
  edl e userdata                     # erase userdata
  edl reset                          # reboot device
  edl --loader=prog.elf w boot boot.img  # use custom firehose

━━━ FIREHOSE LOADER FILE ━━━
  Most operations require a signed Firehose loader (.elf/.mbn)
  matched to your specific chipset (SDM670, SDM845, SM8250, etc).
  Get from official firmware package or trusted source.

⚠ Wrong loader = device stays bricked.
⚠ Always backup partitions before writing.
"""
        self._show_popup("📦 edl.py Install Guide", guide)

    def _edl_browse(self, key):
        ftypes = {
            "loader":     [("Firehose loader","*.elf *.mbn *.bin"),("All","*.*")],
            "rawprogram": [("XML","*.xml"),("All","*.*")],
            "patch":      [("XML","*.xml"),("All","*.*")],
        }
        f = filedialog.askopenfilename(
            title=f"Select {key}",
            filetypes=ftypes.get(key, [("All","*.*")]))
        if f:
            self.edl_files[key].set(f)

    def _edl_run(self, args, timeout=120):
        """Run edl.py with given args, stream output to log."""
        if not self._edl_check_tool():
            self._log(self.edl_log, "❌ edl not installed. See 'Install edl.py'.\n", RED)
            return False
        loader = self.edl_files.get("loader", tk.StringVar()).get()
        cmd = ["edl"]
        if loader and loader != "(not selected)" and os.path.exists(loader):
            cmd += [f"--loader={loader}"]
        cmd += args
        self._log(self.edl_log, "▶ " + " ".join(cmd) + "\n", BLUE)
        try:
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, creationflags=NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.edl_log, line)
            p.wait(timeout=timeout)
            return p.returncode == 0
        except Exception as e:
            self._log(self.edl_log, f"❌ {e}\n", RED)
            return False

    def _edl_printgpt(self):
        def _do():
            self._start_prog()
            self._edl_run(["printgpt"], timeout=60)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_read_modemst(self):
        dest = filedialog.askdirectory(title="Save modemst1/2 backup folder")
        if not dest:
            return
        def _do():
            self._start_prog()
            self._log(self.edl_log, "📡 Backing up modemst1/modemst2 (IMEI region)...\n", YELLOW)
            self._edl_run(["r", "modemst1", os.path.join(dest, "modemst1.bin")], timeout=60)
            self._edl_run(["r", "modemst2", os.path.join(dest, "modemst2.bin")], timeout=60)
            self._log(self.edl_log, f"✅ Backup saved to {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_reset(self):
        def _do():
            self._start_prog()
            self._edl_run(["reset"], timeout=15)
            self._stop_prog()
            self.root.after(3000, self._edl_refresh_status)
        threading.Thread(target=_do, daemon=True).start()

    def _edl_flash(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        loader = self.edl_files["loader"].get()
        raw = self.edl_files["rawprogram"].get()
        patch = self.edl_files["patch"].get()
        if loader == "(not selected)":
            messagebox.showwarning("⚠", "Select a Firehose loader file first.")
            return
        if raw == "(not selected)":
            messagebox.showwarning("⚠", "Select a rawprogram XML file.")
            return
        msg = (f"🔥 EDL FLASH WARNING 🔥\n\n"
               f"Loader: {os.path.basename(loader)}\n"
               f"Raw:    {os.path.basename(raw)}\n"
               f"Patch:  {os.path.basename(patch) if patch != '(not selected)' else '(none)'}\n\n"
               "Wrong loader/firmware = PERMANENT BRICK.\n"
               "Device must be in 9008 EDL mode.\n\nContinue?")
        if not messagebox.askyesno("🔥 Confirm EDL Flash", msg):
            return
        if not messagebox.askyesno("⚠ FINAL", "Last chance — really flash via EDL?"):
            return
        def _do():
            self._start_prog()
            args = ["wf", raw]
            if patch and patch != "(not selected)":
                args += ["--patchxml", patch]
            self._edl_run(args, timeout=1800)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_read_partition_prompt(self):
        part = simpledialog.askstring("Read Partition", "Partition name (e.g. boot, system, modemst1):", parent=self.root)
        if not part:
            return
        dest = filedialog.asksaveasfilename(
            title=f"Save {part} dump",
            defaultextension=".bin",
            initialfile=f"{part}.bin")
        if not dest:
            return
        def _do():
            self._start_prog()
            self._edl_run(["r", part, dest], timeout=600)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_write_partition_prompt(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode", "Safe Mode is ON.")
            return
        part = simpledialog.askstring("Write Partition", "Partition name (e.g. boot, recovery):", parent=self.root)
        if not part:
            return
        src = filedialog.askopenfilename(title=f"Image file to flash to {part}")
        if not src:
            return
        if not messagebox.askyesno("⚠", f"Write {os.path.basename(src)} → {part}?\nThis OVERWRITES the partition."):
            return
        def _do():
            self._start_prog()
            self._edl_run(["w", part, src], timeout=600)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _edl_hw_guide(self):
        guide = """📖 Qualcomm EDL 9008 — Hardware Trigger Methods
═══════════════════════════════════════════════════

━━━ Software (device ON & ADB working) ━━━
  adb reboot edl

━━━ Software (device in Fastboot) ━━━
  fastboot oem edl

━━━ Hardware (device DEAD / bricked) ━━━
  Method 1 — Volume button combo:
    1. Phone OFF & unplugged
    2. Hold VOLUME UP + VOLUME DOWN simultaneously
    3. While holding, plug in USB cable to PC
    4. Keep holding 3-5 seconds → release
    5. Check Device Manager / lsusb for 05c6:9008

  Method 2 — Test Point (TP) short:
    1. Open back cover / shield (varies by model)
    2. Identify EDL test points on motherboard (search by model)
    3. Short the two TP pads with tweezers / wire
    4. While shorted, plug in USB
    5. Release short after 2-3 seconds

  Method 3 — Deep Flash Cable (Xiaomi/Realme):
    1. Special USB-C cable with PIN 4-5 shorted
    2. Plug into dead phone → auto-enters EDL

━━━ Detection ━━━
  Linux:   lsusb | grep 05c6:9008
           dmesg | tail -20   (after plug-in)
  Windows: Device Manager → Ports →
           "Qualcomm HS-USB QDLoader 9008"

━━━ Driver Setup ━━━
  Windows:  Install Qualcomm USB Driver (QUD) +
            "Qualcomm HS-USB QDLoader 9008" specifically
  Linux:    sudo ./edl/Drivers/Linux/install.sh

━━━ Compatible Tools ━━━
  • edl.py (bkerler) — cross-platform, open source
  • QFIL / QPST — Qualcomm official (Windows)
  • MiFlash (Xiaomi) — wraps QFIL
  • MSM Download Tool (OnePlus) — official
  • Pegasus / UMT / Octopus — paid forensic tools

⚠ EDL flashing requires a SIGNED firehose loader
   matched to your exact chipset. Generic loaders fail.
"""
        self._show_popup("📖 EDL 9008 — Hardware Methods", guide)

    def _edl_brand_methods(self):
        guide = """🔍 Brand-Specific EDL Entry Methods
═══════════════════════════════════════════

━━━ Xiaomi / Redmi / POCO ━━━
  • Software: adb reboot edl  OR  fastboot oem edl
  • Hardware: VOL UP + VOL DOWN + USB plug
  • Deep Flash Cable supported
  • Tool: MiFlash or edl.py

━━━ Realme / OPPO ━━━
  • Software: adb reboot edl
  • Hardware (some models): VOL UP + VOL DOWN + USB
  • Realme uses MTK on newer models — check first
  • Tool: edl.py or MSM Download Tool

━━━ OnePlus ━━━
  • Software: adb reboot edl
  • Hardware: VOL UP + VOL DOWN + USB
  • Tool: MSM Download Tool (official, for unbrick)
  • edl.py also works on most models

━━━ Vivo / iQOO ━━━
  • Most need test point (TP) short
  • Locked bootloader makes EDL difficult
  • Tool: edl.py with model-specific loader

━━━ Samsung ━━━
  • Samsung uses DOWNLOAD MODE, not EDL
  • Even on Qualcomm Samsung devices
  • Use 'Samsung Download' tab instead

━━━ Motorola ━━━
  • Software: adb reboot edl (if Qualcomm)
  • Hardware: VOL DOWN + USB on most models
  • Tool: RSDLite or edl.py

━━━ Nokia / HMD ━━━
  • Software: adb reboot edl
  • Hardware: VOL UP + USB
  • Tool: Best Flash Tool or edl.py

━━━ Asus / ROG Phone ━━━
  • Software: adb reboot edl
  • Hardware: VOL UP + VOL DOWN + Power 10s
  • Tool: ASUS Flash Tool or edl.py

━━━ LG ━━━
  • LG uses LG Download Mode (different USB ID)
  • Tool: LGUP or LG Flash Tool

━━━ Note ━━━
  Many newer phones (2023+) have closed EDL via fuse blowing
  ("anti-rollback") — EDL still enters but firehose is rejected.
"""
        self._show_popup("🔍 Brand EDL Methods", guide)
