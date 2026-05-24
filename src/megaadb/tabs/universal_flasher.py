"""Universal Firmware Flasher tab — detect any firmware, pick flash method, one-click flash.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tarfile
import threading
import time
import zipfile
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_PATH, FASTBOOT_PATH,
    BG, BG3, PANEL, ENTRY_BG,
    BLUE, GREEN, ORANGE, PURPLE, RED, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class UniversalFlasherTabMixin(TabMixinBase):
    """Adds the '🔥 Flash Any FW' tab to MegaADB."""

    def _tab_universal_flasher(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔥 Flash Any FW")

        tk.Label(frame, text="🔥 Universal Firmware Flasher",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Drop any firmware → app auto-detects format + device mode → one-click flash",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Step 1: firmware selector
        s1 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=BLUE, highlightthickness=1,
                      padx=10, pady=10)
        s1.pack(fill="x", padx=10, pady=4)
        tk.Label(s1, text="① Select Firmware",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.uf_fw_path = tk.StringVar(value="(no firmware selected)")
        tk.Label(s1, textvariable=self.uf_fw_path,
                 bg=ENTRY_BG, fg=YELLOW, font=("Consolas", 9),
                 padx=8, pady=6, anchor="w").pack(fill="x", pady=4)
        b1 = tk.Frame(s1, bg=PANEL); b1.pack(fill="x", pady=4)
        self._btn(b1, "📂 Pick File (zip/tar/img/...)",
                  lambda: self._uf_pick_file(), "G.TButton").pack(side="left", padx=2)
        self._btn(b1, "📁 Pick Folder (extracted FW)",
                  lambda: self._uf_pick_folder(), "B.TButton").pack(side="left", padx=2)
        self._btn(b1, "🔍 Re-Detect",
                  lambda: self._uf_detect_firmware(), "P.TButton").pack(side="left", padx=2)
        self._btn(b1, "📖 Supported Formats",
                  lambda: self._uf_formats_guide(), "Y.TButton").pack(side="left", padx=2)

        # Step 2: detection results
        s2 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=10)
        s2.pack(fill="x", padx=10, pady=4)
        tk.Label(s2, text="② Detection Results",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        self.uf_detect_var = tk.StringVar(value="(select firmware first)")
        tk.Label(s2, textvariable=self.uf_detect_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)

        # Step 3: device status
        s3 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=10)
        s3.pack(fill="x", padx=10, pady=4)
        tk.Label(s3, text="③ Device Status",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        self.uf_dev_var = tk.StringVar(value="(scanning...)")
        tk.Label(s3, textvariable=self.uf_dev_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)
        b3 = tk.Frame(s3, bg=PANEL); b3.pack(fill="x")
        self._btn(b3, "🔄 Refresh device",
                  lambda: self._uf_detect_device(), "B.TButton").pack(side="left", padx=2)
        self._btn(b3, "📥 Enter required mode",
                  lambda: self._uf_enter_required_mode(), "G.TButton").pack(side="left", padx=2)

        # Step 4: safety + plan
        s4 = tk.Frame(frame, bg=PANEL,
                      highlightbackground=ORANGE, highlightthickness=1,
                      padx=10, pady=10)
        s4.pack(fill="x", padx=10, pady=4)
        tk.Label(s4, text="④ Safety Checks + Flash Plan",
                 bg=PANEL, fg=ORANGE, font=FONT_B).pack(anchor="w")
        self.uf_plan_var = tk.StringVar(value="(run detection first)")
        tk.Label(s4, textvariable=self.uf_plan_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)

        opts = tk.Frame(s4, bg=PANEL); opts.pack(fill="x", pady=4)
        self.uf_opt_backup = tk.BooleanVar(value=True)
        self.uf_opt_wipe   = tk.BooleanVar(value=False)
        self.uf_opt_reboot = tk.BooleanVar(value=True)
        tk.Checkbutton(opts, text="📥 Backup partitions before flash",
                       variable=self.uf_opt_backup,
                       bg=PANEL, fg=GREEN, selectcolor=PANEL,
                       activebackground=PANEL, font=FONT).pack(side="left", padx=4)
        tk.Checkbutton(opts, text="🗑 Wipe userdata/cache",
                       variable=self.uf_opt_wipe,
                       bg=PANEL, fg=RED, selectcolor=PANEL,
                       activebackground=PANEL, font=FONT).pack(side="left", padx=4)
        tk.Checkbutton(opts, text="🔄 Auto-reboot after flash",
                       variable=self.uf_opt_reboot,
                       bg=PANEL, fg=BLUE, selectcolor=PANEL,
                       activebackground=PANEL, font=FONT).pack(side="left", padx=4)

        # Step 5: FLASH button
        s5 = tk.Frame(frame, bg=BG3, pady=8); s5.pack(fill="x", padx=10, pady=6)
        self.uf_flash_btn = tk.Button(s5,
            text="🔥 FLASH NOW",
            command=lambda: self._uf_execute(),
            bg="#2a0010", fg=RED, font=("Consolas", 14, "bold"),
            relief="flat", padx=24, pady=8, cursor="hand2",
            activebackground=RED, activeforeground="#fff")
        self.uf_flash_btn.pack(side="left", padx=4)
        self._btn(s5, "⛨ Dry Run (preview only)",
                  lambda: self._uf_dry_run(), "B.TButton").pack(side="left", padx=4)
        self._btn(s5, "⏹ Cancel",
                  lambda: setattr(self, "_uf_cancel", True), "R.TButton").pack(side="left", padx=4)

        # Log
        lf, self.uf_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        # internal state
        self._uf_fw_meta  = None    # detected firmware metadata
        self._uf_dev_meta = None    # detected device metadata
        self._uf_plan     = None    # ordered list of operations
        self._uf_cancel   = False

        self._uf_detect_device()

    # ─── firmware selection + detection ───
    def _uf_pick_file(self):
        f = filedialog.askopenfilename(
            title="Select firmware",
            filetypes=[
                ("All firmware","*.zip *.tar *.tar.md5 *.img *.bin *.kdz *.ozip *.pac"),
                ("ZIP","*.zip"),
                ("Samsung TAR","*.tar *.tar.md5"),
                ("Partition image","*.img *.bin"),
                ("LG","*.kdz *.dz"),
                ("OPPO/Realme","*.ozip"),
                ("Spreadtrum","*.pac"),
                ("All","*.*"),
            ])
        if not f: return
        self.uf_fw_path.set(f)
        self._uf_detect_firmware()

    def _uf_pick_folder(self):
        d = filedialog.askdirectory(title="Select extracted firmware folder")
        if not d: return
        self.uf_fw_path.set(d)
        self._uf_detect_firmware()

    def _uf_detect_firmware(self):
        p = self.uf_fw_path.get()
        if not p or p == "(no firmware selected)" or not os.path.exists(p):
            self.uf_detect_var.set("⚠ No valid firmware path")
            return
        def _do():
            self._log(self.uf_log, f"🔍 Inspecting {os.path.basename(p)}...\n", BLUE)
            meta = self._uf_inspect(p)
            self._uf_fw_meta = meta
            txt = self._uf_format_meta(meta)
            self.root.after(0, lambda: self.uf_detect_var.set(txt))
            self._log(self.uf_log, txt + "\n", GREEN)
            # Build plan
            self._uf_build_plan()
        threading.Thread(target=_do, daemon=True).start()

    def _uf_inspect(self, path):
        """Detect firmware format. Returns dict with keys:
           type, method, target_mode, files, size, notes"""
        meta = {
            "path": path,
            "size": 0,
            "type": "unknown",
            "method": "unknown",
            "target_mode": "unknown",
            "files": {},
            "notes": [],
        }
        try:
            if os.path.isdir(path):
                meta["size"] = sum(os.path.getsize(os.path.join(p,f))
                                    for p,_,fs in os.walk(path) for f in fs)
                meta.update(self._uf_inspect_dir(path))
            elif path.endswith((".tar",".tar.md5")):
                meta["size"] = os.path.getsize(path)
                meta.update(self._uf_inspect_tar(path))
            elif path.endswith(".zip"):
                meta["size"] = os.path.getsize(path)
                meta.update(self._uf_inspect_zip(path))
            elif path.endswith(".img") or path.endswith(".bin"):
                meta["size"] = os.path.getsize(path)
                meta.update(self._uf_inspect_img(path))
            elif path.endswith(".ozip"):
                meta.update({"type":"OPPO/Realme OZIP",
                              "method":"decrypt+fastboot",
                              "target_mode":"fastboot",
                              "notes":["Run ozip_decrypt first, then flash"]})
            elif path.endswith((".kdz",".dz")):
                meta.update({"type":"LG firmware",
                              "method":"lguptool",
                              "target_mode":"download (LG)",
                              "notes":["Use LG UP / Salt's KDZ Extractor"]})
            elif path.endswith(".pac"):
                meta.update({"type":"Spreadtrum PAC",
                              "method":"ResearchDownload",
                              "target_mode":"spd_bootrom",
                              "notes":["Use SPD ResearchDownload Tool"]})
        except Exception as e:
            meta["notes"].append(f"Inspection error: {e}")
        return meta

    def _uf_inspect_dir(self, d):
        files = set(os.listdir(d))
        # Lowercase set for matching
        lowf = {f.lower() for f in files}
        if "scatter.txt" in lowf or any("scatter" in f for f in lowf):
            return {"type":"MediaTek scatter firmware",
                    "method":"mtkclient",
                    "target_mode":"mtk_brom",
                    "files":{"scatter": next(f for f in files if "scatter" in f.lower())},
                    "notes":["Place device in BROM/Preloader mode"]}
        if any(f.startswith("rawprogram") and f.endswith(".xml") for f in lowf):
            raw = next(f for f in files if f.lower().startswith("rawprogram") and f.lower().endswith(".xml"))
            patch = next((f for f in files if f.lower().startswith("patch") and f.lower().endswith(".xml")), None)
            firehose = next((f for f in files if "firehose" in f.lower() and f.lower().endswith((".elf",".mbn",".bin"))), None)
            return {"type":"Qualcomm EDL firmware (QFIL-style)",
                    "method":"edl.py",
                    "target_mode":"qualcomm_edl",
                    "files":{"rawprogram":raw, "patch":patch, "firehose":firehose},
                    "notes":["Place device in EDL 9008 mode",
                            "Firehose loader REQUIRED + must match chipset"]}
        if "flashall.sh" in lowf or "flash-all.bat" in lowf or "flash-all.sh" in lowf:
            return {"type":"Pixel/Generic fastboot zip",
                    "method":"fastboot script",
                    "target_mode":"fastboot",
                    "files":{"script": next(f for f in files if f.lower() in ("flashall.sh","flash-all.bat","flash-all.sh"))},
                    "notes":["Bootloader unlock required",
                            "Will reflash boot/system/vendor/etc"]}
        # Individual fastboot partition imgs
        partition_imgs = [f for f in files if f.lower().endswith(".img")
                          and any(p in f.lower() for p in ("boot","recovery","system","vendor","dtbo","vbmeta","userdata"))]
        if partition_imgs:
            return {"type":"Fastboot partition images",
                    "method":"fastboot flash",
                    "target_mode":"fastboot",
                    "files":{p.split(".")[0]: p for p in partition_imgs},
                    "notes":[f"Will flash {len(partition_imgs)} partition(s)"]}
        return {"type":"Unknown folder structure",
                "method":"unknown",
                "target_mode":"unknown",
                "notes":["Contents: " + ", ".join(sorted(files)[:10]) + ("..." if len(files)>10 else "")]}

    def _uf_inspect_tar(self, path):
        try:
            with tarfile.open(path, "r") as t:
                names = t.getnames()
                lownames = [n.lower() for n in names]
                samsung = any(n in lownames for n in
                              ["ap_","bl_","cp_","csc_","home_csc_","userdata.img.ext4"]) or \
                          any(n.endswith(".lz4") for n in lownames) or \
                          any(n.endswith(".tar.md5") for n in lownames) or \
                          any(n.endswith(".img") and ("boot" in n or "recovery" in n or "system" in n) for n in lownames)
                if samsung or path.endswith(".tar.md5"):
                    return {"type":"Samsung firmware (TAR/MD5)",
                            "method":"heimdall",
                            "target_mode":"samsung_download",
                            "files":{n: n for n in names[:20]},
                            "notes":[f"{len(names)} files inside",
                                    "Place device in Download Mode"]}
                return {"type":"Generic TAR archive",
                        "method":"manual",
                        "target_mode":"unknown",
                        "files":{n: n for n in names[:20]}}
        except Exception as e:
            return {"type":"TAR (unreadable)", "notes":[str(e)]}

    def _uf_inspect_zip(self, path):
        try:
            with zipfile.ZipFile(path) as z:
                names = z.namelist()
                lownames = [n.lower() for n in names]
                # OTA / Recovery sideload
                if any("meta-inf/com/google/android/update-binary" in n for n in lownames):
                    return {"type":"Recovery OTA/Custom ROM zip",
                            "method":"adb sideload",
                            "target_mode":"sideload",
                            "files":{"zip":path},
                            "notes":["Reboot to Recovery → Apply Update from ADB"]}
                # A/B OTA payload
                if "payload.bin" in lownames:
                    return {"type":"A/B OTA payload (payload.bin)",
                            "method":"payload_dumper+fastboot",
                            "target_mode":"fastboot",
                            "files":{"payload":"payload.bin"},
                            "notes":["Extract payload.bin → fastboot flash images",
                                    "Needs payload_dumper.py or python-payload-dumper"]}
                # Pixel-style flash zip
                if any(n in lownames for n in ("flash-all.bat","flash-all.sh","flashall.sh")):
                    return {"type":"Pixel/Generic fastboot zip",
                            "method":"fastboot script",
                            "target_mode":"fastboot",
                            "files":{n: n for n in names[:30]},
                            "notes":["Extract then run flash-all script"]}
                # Magisk module
                if "module.prop" in lownames:
                    return {"type":"Magisk module zip",
                            "method":"magisk install-module",
                            "target_mode":"adb (rooted)",
                            "files":{"zip":path}}
                # Just partition imgs in zip
                if any(n.endswith(".img") for n in lownames):
                    imgs = [n for n in names if n.lower().endswith(".img")]
                    return {"type":"ZIP with partition images",
                            "method":"extract+fastboot",
                            "target_mode":"fastboot",
                            "files":{i.split('.')[0]: i for i in imgs}}
                # Xiaomi MIUI fastboot ROM (has flash_all*.sh + images/)
                if any("flash_all" in n.lower() for n in lownames):
                    return {"type":"Xiaomi MIUI fastboot ROM",
                            "method":"fastboot flash_all",
                            "target_mode":"fastboot",
                            "files":{"script": next(n for n in names if "flash_all" in n.lower())},
                            "notes":["Bootloader unlock + MiFlash compatible"]}
                return {"type":"Unknown ZIP archive",
                        "method":"manual",
                        "target_mode":"unknown",
                        "files":{n: n for n in names[:10]}}
        except Exception as e:
            return {"type":"ZIP (unreadable)", "notes":[str(e)]}

    def _uf_inspect_img(self, path):
        # Read magic
        try:
            with open(path, "rb") as f:
                magic = f.read(8)
        except Exception:
            magic = b""
        name = os.path.basename(path).lower()
        if magic.startswith(b"ANDROID!"):
            return {"type":"Android boot/recovery image (magic ANDROID!)",
                    "method":"fastboot flash boot",
                    "target_mode":"fastboot",
                    "files":{"boot": path},
                    "notes":["Will flash to 'boot' partition"]}
        if name.startswith("recovery"):
            return {"type":"Recovery image",
                    "method":"fastboot flash recovery",
                    "target_mode":"fastboot",
                    "files":{"recovery": path}}
        if name.startswith("system"):
            return {"type":"System image",
                    "method":"fastboot flash system",
                    "target_mode":"fastboot",
                    "files":{"system": path},
                    "notes":["⚠ Large flash; ensure fastbootd if A/B+dynamic"]}
        if magic == b"\x1f\x8b\x08\x08\x00\x00\x00\x00":
            return {"type":"GZIP'd image", "notes":["Decompress before flashing"]}
        return {"type":f"Raw image: {name}",
                "method":"fastboot flash <part>",
                "target_mode":"fastboot",
                "files":{"img": path},
                "notes":["Choose target partition when flashing"]}

    def _uf_format_meta(self, meta):
        lines = []
        lines.append(f"📦 Type   : {meta.get('type','?')}")
        lines.append(f"🔧 Method : {meta.get('method','?')}")
        lines.append(f"📡 Target : {meta.get('target_mode','?')}")
        sz = meta.get("size",0)
        if sz: lines.append(f"📏 Size   : {self._fmt_bytes(sz)}")
        files = meta.get("files",{})
        if files:
            lines.append(f"📂 Files  : {len(files)} detected")
            for k, v in list(files.items())[:5]:
                lines.append(f"   - {k}: {v}")
            if len(files) > 5:
                lines.append(f"   ... +{len(files)-5} more")
        for n in meta.get("notes",[]):
            lines.append(f"💡 {n}")
        return "\n".join(lines)

    # ─── device detection ───
    def _uf_detect_device(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            adb = self._detect_adb_devices()
            fb = self._detect_fastboot_devices()
            sp = self._usb_detect_special_modes()
            mode = "none"
            details = []
            if adb:
                s, st = adb[0]
                if st == "device":  mode = "adb"
                elif st == "recovery": mode = "recovery"
                elif st == "sideload": mode = "sideload"
                details.append(f"ADB: {s} → {st}")
            if fb:
                s, m = fb[0]
                mode = "fastboot"
                details.append(f"FASTBOOT: {s} → {m}")
            for mk, vp, _, fn in sp:
                if mode == "none": mode = mk
                details.append(f"USB[{vp}]: {fn}")
            self._uf_dev_meta = {"mode":mode, "details":details}
            # Battery + chipset if possible
            extra = []
            if mode == "adb":
                bl, _, _ = self._shell("dumpsys battery | grep level", timeout=8)
                ch, _, _ = self._adb(["shell","getprop","ro.product.cpu.abi"], timeout=8)
                soc, _, _ = self._adb(["shell","getprop","ro.board.platform"], timeout=8)
                extra.append(f"Battery: {bl.strip() or '?'}")
                extra.append(f"CPU/SoC: {ch.strip() or '?'} / {soc.strip() or '?'}")
            txt = f"📡 Mode: {mode.upper()}\n"
            for d in details + extra:
                txt += f"   • {d}\n"
            if not details:
                txt += "   • No device detected. Connect device or trigger mode.\n"
            self._uf_dev_meta["text"] = txt
            self.root.after(0, lambda: self.uf_dev_var.set(txt))
        threading.Thread(target=_do, daemon=True).start()

    def _uf_enter_required_mode(self):
        if not self._uf_fw_meta:
            messagebox.showinfo("📦","Detect firmware first"); return
        want = self._uf_fw_meta.get("target_mode","unknown")
        cmds = {
            "fastboot":           [("adb reboot bootloader", ["reboot","bootloader"])],
            "samsung_download":   [("adb reboot download",   ["reboot","download"])],
            "qualcomm_edl":       [("adb reboot edl",         ["reboot","edl"])],
            "recovery":           [("adb reboot recovery",    ["reboot","recovery"])],
            "sideload":           [("adb reboot recovery (then choose ADB sideload manually)", ["reboot","recovery"])],
            "mtk_brom":           [("(hardware combo — see MTK BROM tab)", None)],
            "spd_bootrom":        [("(hardware combo — see EDL hardware guide)", None)],
            "adb (rooted)":       [],
        }.get(want, [])
        if not cmds:
            messagebox.showinfo("📥", f"Mode '{want}' must be entered manually via hardware combo.\nSee corresponding tab (MTK BROM, EDL 9008, etc.)")
            return
        for label, args in cmds:
            if args is None: continue
            if messagebox.askyesno("📥 Enter Mode", f"Run: {label}?"):
                self._adb(args)
                self._log(self.uf_log, f"📥 {label}\n", YELLOW)
                self.root.after(4000, self._uf_detect_device)

    # ─── plan + execute ───
    def _uf_build_plan(self):
        if not self._uf_fw_meta:
            return
        meta = self._uf_fw_meta
        steps = []
        # Safety
        if self.uf_opt_backup.get() and meta["target_mode"] in ("fastboot","qualcomm_edl","mtk_brom"):
            steps.append(("backup", "📥 Backup boot+recovery+modem to ./backup/"))
        # Mode prep
        steps.append(("ensure_mode", f"📡 Ensure device in '{meta['target_mode']}' mode"))
        # Method-specific operations
        m = meta["method"]
        if m == "fastboot flash":
            for k, v in meta.get("files",{}).items():
                steps.append(("fastboot_flash", f"🔥 fastboot flash {k} {os.path.basename(v)}"))
        elif m == "fastboot flash boot":
            steps.append(("fastboot_flash", f"🔥 fastboot flash boot {os.path.basename(meta['files']['boot'])}"))
        elif m == "fastboot flash recovery":
            steps.append(("fastboot_flash", f"🔥 fastboot flash recovery {os.path.basename(meta['files']['recovery'])}"))
        elif m == "fastboot flash system":
            steps.append(("fastboot_flash", f"🔥 fastboot flash system {os.path.basename(meta['files']['system'])}"))
        elif m == "fastboot flash <part>":
            steps.append(("fastboot_flash_prompt", f"🔥 fastboot flash <ask user> {os.path.basename(meta['files']['img'])}"))
        elif m == "fastboot script":
            steps.append(("fastboot_script", f"📜 Run {meta['files'].get('script','flash-all script')}"))
        elif m == "fastboot flash_all":
            steps.append(("fastboot_flash_all", "📜 Xiaomi flash_all"))
        elif m == "extract+fastboot":
            steps.append(("zip_extract_flash", "📦 Extract ZIP + flash each .img"))
        elif m == "adb sideload":
            steps.append(("adb_sideload", f"📲 adb sideload {os.path.basename(meta['path'])}"))
        elif m == "magisk install-module":
            steps.append(("magisk_module", "🪄 magisk --install-module"))
        elif m == "heimdall":
            steps.append(("heimdall_flash", "📲 Heimdall flash partitions from extracted TAR"))
        elif m == "edl.py":
            steps.append(("edl_flash", "🔴 edl wf rawprogram.xml [--patchxml patch.xml]"))
        elif m == "mtkclient":
            steps.append(("mtk_flash", "🟣 mtk wl with scatter file"))
        elif m == "payload_dumper+fastboot":
            steps.append(("payload_extract", "📦 Extract payload.bin → images"))
            steps.append(("fastboot_flash_all_imgs", "🔥 fastboot flash each image"))
        elif m == "decrypt+fastboot":
            steps.append(("ozip_decrypt", "🔓 Decrypt .ozip → .zip"))
            steps.append(("fastboot_script", "📜 Then flash extracted contents"))
        else:
            steps.append(("manual", f"⚠ Method '{m}' needs manual handling — see notes"))
        # Wipe
        if self.uf_opt_wipe.get():
            steps.append(("wipe", "🗑 fastboot -w (erase userdata + cache)"))
        # Reboot
        if self.uf_opt_reboot.get():
            steps.append(("reboot", "🔄 Reboot device"))

        self._uf_plan = steps
        # Render
        txt = f"📋 Plan ({len(steps)} steps):\n"
        for i, (_, desc) in enumerate(steps, 1):
            txt += f"  {i}. {desc}\n"
        self.uf_plan_var.set(txt)

    def _uf_dry_run(self):
        if not self._uf_plan:
            self._uf_build_plan()
        if not self._uf_plan:
            messagebox.showinfo("⛨","Detect firmware first"); return
        self._log(self.uf_log, "⛨ DRY RUN — would execute:\n", BLUE)
        for i, (_, desc) in enumerate(self._uf_plan, 1):
            self._log(self.uf_log, f"  {i}. {desc}\n")

    def _uf_execute(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode is ON — flash blocked."); return
        if not self._uf_fw_meta:
            messagebox.showwarning("📦","No firmware detected"); return
        if not self._uf_plan:
            self._uf_build_plan()
        if not self._uf_plan:
            messagebox.showerror("❌","No plan"); return
        # Confirm
        plan_text = "\n".join(f"{i}. {desc}" for i,(_,desc) in enumerate(self._uf_plan, 1))
        if not messagebox.askyesno("🔥 FINAL CONFIRM",
            f"About to execute {len(self._uf_plan)} step flash:\n\n{plan_text}\n\n"
            f"⚠ Wrong firmware = brick. Continue?"):
            return
        if not messagebox.askyesno("⚠ LAST CHANCE",
            "Last chance — really flash?\n\nBattery should be >50%.\nDo NOT unplug during flash."):
            return
        self._uf_cancel = False
        def _do():
            self._start_prog()
            for i, (op, desc) in enumerate(self._uf_plan, 1):
                if self._uf_cancel:
                    self._log(self.uf_log, "🛑 CANCELLED\n", RED); break
                self._log(self.uf_log, f"\n━━ Step {i}/{len(self._uf_plan)}: {desc} ━━\n", BLUE)
                try:
                    self._uf_run_op(op, desc)
                except Exception as e:
                    self._log(self.uf_log, f"❌ Step failed: {e}\n", RED)
                    import threading as _threading
                    _event = _threading.Event()
                    _resp = [False]
                    def _ask_main(_r=_resp, _ev=_event):
                        _r[0] = messagebox.askyesno("⚠","Step failed. Continue with next steps?")
                        _ev.set()
                    self.root.after(0, _ask_main)
                    _event.wait()
                    if not _resp[0]:
                        break
            self._log(self.uf_log, "\n━━━━━━━━━━━ COMPLETE ━━━━━━━━━━━\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _uf_run_op(self, op, desc):
        meta = self._uf_fw_meta
        fw_path = meta["path"]

        if op == "backup":
            bdir = os.path.join(_project_root(), "backup",
                                datetime.now().strftime("%Y%m%d_%H%M%S"))
            os.makedirs(bdir, exist_ok=True)
            for part in ("boot","recovery","modem"):
                local = os.path.join(bdir, f"{part}.img")
                # Try fastboot get_var (no read built-in); use dd via adb if possible
                self._adb(["shell","su","-c", f"dd if=/dev/block/by-name/{part} of=/sdcard/_{part}.img"], timeout=120)
                self._adb(["pull", f"/sdcard/_{part}.img", local], timeout=120)
            self._log(self.uf_log, f"📥 Backup folder: {bdir}\n", GREEN)

        elif op == "ensure_mode":
            want = meta["target_mode"]
            cur = (self._uf_dev_meta or {}).get("mode","none")
            if cur == want:
                self._log(self.uf_log, f"  ✅ already in {want}\n", GREEN); return
            # Auto-enter where possible
            if want == "fastboot" and cur == "adb":
                self._adb(["reboot","bootloader"]); time.sleep(5)
            elif want == "samsung_download" and cur == "adb":
                self._adb(["reboot","download"]); time.sleep(5)
            elif want == "qualcomm_edl" and cur == "adb":
                self._adb(["reboot","edl"]); time.sleep(5)
            elif want == "recovery" and cur == "adb":
                self._adb(["reboot","recovery"]); time.sleep(5)
            elif want == "sideload" and cur in ("adb","recovery"):
                self._adb(["reboot","sideload"]); time.sleep(5)
            else:
                self._log(self.uf_log, f"  ⚠ Cannot auto-enter '{want}' from '{cur}' — do manually\n", YELLOW)
            self._uf_detect_device()

        elif op == "fastboot_flash":
            # parse desc to extract partition + file
            m = re.search(r"fastboot flash (\S+) (\S+)", desc)
            if not m: return
            part, fname = m.group(1), m.group(2)
            full = fname if os.path.isabs(fname) else \
                   (os.path.join(fw_path, fname) if os.path.isdir(fw_path) else fname)
            full = full if os.path.exists(full) else \
                   meta["files"].get(part, fname)
            if not os.path.exists(full):
                # try in same dir as zip
                full = os.path.join(os.path.dirname(fw_path), fname)
            r = subprocess.run([FASTBOOT_PATH, "flash", part, full],
                                capture_output=True, text=True, timeout=900,
                                creationflags=NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "fastboot_flash_prompt":
            part = simpledialog.askstring("Partition","Flash to which partition?",
                                          parent=self.root, initialvalue="boot")
            if not part: return
            r = subprocess.run([FASTBOOT_PATH, "flash", part, fw_path],
                                capture_output=True, text=True, timeout=900,
                                creationflags=NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "fastboot_script":
            # Extract zip if needed, then run script
            workdir = fw_path
            script_name = meta["files"].get("script","")
            if fw_path.endswith(".zip"):
                workdir = os.path.join(_project_root(), "_extracted_fw")
                os.makedirs(workdir, exist_ok=True)
                self._log(self.uf_log, f"📦 Extracting to {workdir}...\n", BLUE)
                with zipfile.ZipFile(fw_path) as z: z.extractall(workdir)
            script = os.path.join(workdir, script_name)
            if not os.path.exists(script):
                # find any flash-all script
                for f in os.listdir(workdir):
                    if "flash" in f.lower() and (f.endswith(".sh") or f.endswith(".bat")):
                        script = os.path.join(workdir, f); break
            if not os.path.exists(script):
                self._log(self.uf_log, "❌ No flash script found\n", RED); return
            if script.endswith(".bat") and sys.platform != "win32":
                self._log(self.uf_log, "⚠ .bat script on non-Windows; need flash-all.sh\n", YELLOW); return
            if script.endswith(".sh"):
                os.chmod(script, 0o755)
                p = subprocess.Popen(["bash", script], cwd=workdir,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, creationflags=NO_WINDOW,
                                      env={**os.environ, "PATH": os.environ.get("PATH","") + os.pathsep + os.path.dirname(FASTBOOT_PATH)})
            else:
                p = subprocess.Popen([script], cwd=workdir, shell=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                      text=True, creationflags=NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                if self._uf_cancel: p.terminate(); break
                self._log(self.uf_log, line)
            p.wait(timeout=3600)

        elif op == "fastboot_flash_all":
            # Xiaomi flash_all.sh
            self._uf_run_op("fastboot_script", desc)

        elif op == "zip_extract_flash":
            workdir = os.path.join(_project_root(), "_extracted_fw")
            os.makedirs(workdir, exist_ok=True)
            with zipfile.ZipFile(fw_path) as z: z.extractall(workdir)
            for k, fname in meta["files"].items():
                full = os.path.join(workdir, fname)
                if os.path.exists(full):
                    r = subprocess.run([FASTBOOT_PATH, "flash", k, full],
                                        capture_output=True, text=True, timeout=600,
                                        creationflags=NO_WINDOW)
                    self._log(self.uf_log, f"  {k}: {r.returncode}\n  {r.stdout+r.stderr}\n",
                              GREEN if r.returncode==0 else RED)

        elif op == "adb_sideload":
            r = subprocess.run([ADB_PATH, "sideload", fw_path],
                                capture_output=True, text=True, timeout=1800,
                                creationflags=NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "magisk_module":
            remote = "/sdcard/_mod.zip"
            self._adb(["push", fw_path, remote], timeout=300)
            out,err,_ = self._adb(["shell","su","-c", f"magisk --install-module {remote}"], timeout=120)
            self._log(self.uf_log, (out+err)+"\n", GREEN)
            self._adb(["shell","rm",remote])

        elif op == "heimdall_flash":
            # Extract TAR contents to scratch, flash each .img
            scratch = os.path.join(_project_root(), "_heimdall_scratch")
            os.makedirs(scratch, exist_ok=True)
            with tarfile.open(fw_path) as t: t.extractall(scratch)
            cmd = ["heimdall","flash"]
            for f in os.listdir(scratch):
                low = f.lower()
                # Common Samsung partition names
                for part, sigs in (("BOOT",["boot.img"]),("RECOVERY",["recovery.img"]),
                                    ("SYSTEM",["system.img"]),("CACHE",["cache.img"])):
                    if any(s in low for s in sigs):
                        cmd += [f"--{part}", os.path.join(scratch, f)]
            if len(cmd) <= 2:
                self._log(self.uf_log, "❌ No known partitions found in TAR\n", RED); return
            self._log(self.uf_log, "▶ " + " ".join(cmd) + "\n", BLUE)
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=1800)

        elif op == "edl_flash":
            files = meta.get("files",{})
            firehose = os.path.join(fw_path, files.get("firehose","")) if files.get("firehose") else None
            raw = os.path.join(fw_path, files.get("rawprogram",""))
            patch = os.path.join(fw_path, files.get("patch","")) if files.get("patch") else None
            cmd = ["edl"]
            if firehose and os.path.exists(firehose):
                cmd += [f"--loader={firehose}"]
            cmd += ["wf", raw]
            if patch and os.path.exists(patch):
                cmd += ["--patchxml", patch]
            self._log(self.uf_log, "▶ " + " ".join(cmd) + "\n", BLUE)
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=3600)

        elif op == "mtk_flash":
            scatter = os.path.join(fw_path, meta["files"].get("scatter",""))
            tool = shutil.which("mtk") or "mtk"
            cmd = [tool, "wl", scatter]
            self._log(self.uf_log, "▶ " + " ".join(cmd) + "\n", BLUE)
            p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=3600)

        elif op == "payload_extract":
            # Use python payload-dumper if available
            dumper = shutil.which("payload_dumper") or shutil.which("payload-dumper-go")
            if not dumper:
                self._log(self.uf_log, "❌ payload_dumper not installed.\n  pip install payload-dumper\n  or get payload-dumper-go binary\n", RED)
                return
            out_dir = os.path.join(_project_root(), "_payload_out")
            os.makedirs(out_dir, exist_ok=True)
            # Need to extract payload.bin from the zip first
            with zipfile.ZipFile(fw_path) as z:
                z.extract("payload.bin", out_dir)
            p = subprocess.Popen([dumper, os.path.join(out_dir,"payload.bin"),
                                   "--out", out_dir],
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, creationflags=NO_WINDOW)
            for line in iter(p.stdout.readline, ""):
                self._log(self.uf_log, line)
            p.wait(timeout=1800)
            # Store extracted dir for next step
            self._uf_payload_dir = out_dir

        elif op == "fastboot_flash_all_imgs":
            d = getattr(self,"_uf_payload_dir",None)
            if not d: return
            for f in os.listdir(d):
                if f.endswith(".img"):
                    part = f.replace(".img","")
                    r = subprocess.run([FASTBOOT_PATH,"flash",part,os.path.join(d,f)],
                                        capture_output=True, text=True, timeout=900,
                                        creationflags=NO_WINDOW)
                    self._log(self.uf_log, f"  {part}: rc={r.returncode}\n",
                              GREEN if r.returncode==0 else RED)

        elif op == "ozip_decrypt":
            self._log(self.uf_log,
                "❌ OZIP decrypt needs external tool:\n"
                "  pip install ozipdecrypt\n"
                "  Or use: https://github.com/bkerler/oppo_ozip_decrypt\n"
                "  Then re-select decrypted .zip and flash.\n", RED)

        elif op == "wipe":
            r = subprocess.run([FASTBOOT_PATH,"-w"],
                                capture_output=True, text=True, timeout=120,
                                creationflags=NO_WINDOW)
            self._log(self.uf_log, (r.stdout+r.stderr)+"\n",
                      GREEN if r.returncode==0 else RED)

        elif op == "reboot":
            r = subprocess.run([FASTBOOT_PATH,"reboot"],
                                capture_output=True, text=True, timeout=30,
                                creationflags=NO_WINDOW)
            if r.returncode != 0:
                # Try adb reboot as fallback
                self._adb(["reboot"], timeout=10)
            self._log(self.uf_log, "🔄 Rebooting\n", GREEN)

        else:
            self._log(self.uf_log, "  ⚠ Manual step — not auto-executed\n", YELLOW)

    def _uf_formats_guide(self):
        guide = """📖 Supported Firmware Formats
═══════════════════════════════════════════════════

The Universal Flasher auto-detects these:

━━━ ARCHIVES ━━━
  • Samsung TAR / TAR.MD5   → Heimdall (Download Mode)
    Contains: AP_/BL_/CP_/CSC_ .img.lz4 files
  • Pixel/Generic Fastboot zip → fastboot script
    Contains: flash-all.sh / flash-all.bat + bootloader.img
  • Xiaomi MIUI Fastboot ROM → flash_all.sh
    Contains: images/ folder + flash_all*.sh
  • Recovery OTA / Custom ROM zip → ADB sideload
    Contains: META-INF/com/google/android/update-binary
  • A/B OTA payload (payload.bin) → payload_dumper → fastboot
  • Magisk module zip          → magisk --install-module

━━━ SCATTER / VENDOR-SPECIFIC ━━━
  • MediaTek scatter + .bin → mtkclient (BROM mode)
    Detect via: MT*Android_scatter.txt
  • Qualcomm EDL (rawprogram*.xml + firehose_*.elf) → edl.py
  • OPPO/Realme .ozip          → ozip_decrypt → fastboot
  • LG .kdz / .dz              → LG UP / LGUP guide
  • Spreadtrum .pac            → ResearchDownload guide

━━━ INDIVIDUAL PARTITION IMAGES ━━━
  • boot.img    → fastboot flash boot
  • recovery.img → fastboot flash recovery
  • system.img  → fastboot flash system
  • Any .img    → ask user for partition

━━━ FOLDERS (extracted firmware) ━━━
  • Auto-scans for scatter.txt / rawprogram.xml /
    flash-all.* / partition .img files
  • Picks method based on what it finds

━━━ NOT YET SUPPORTED ━━━
  • Vivo .qfil-encrypted firmware
  • Honor/Huawei eRecovery .APP files
  • Sony .ftf (use FlashTool)
  • Some custom OEM formats (use OEM tool)

For unsupported formats, use the dedicated tabs:
  • Samsung Download tab
  • EDL 9008 tab
  • MTK BROM tab
  • Bootloader / ROM Flash tabs
"""
        self._show_popup("📖 Supported Firmware Formats", guide)
