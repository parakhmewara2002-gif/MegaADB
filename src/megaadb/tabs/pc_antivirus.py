"""PC AntiVirus Scanner tab — use installed PC AV (Defender/Avast/ClamAV/etc.) to scan Android files.

Includes Hybrid Analysis (CrowdStrike Falcon Sandbox) cloud integration.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import glob as _g
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import urllib.parse as _up
import urllib.request as _u
import webbrowser
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, BG3, PANEL, ENTRY_BG,
    BLUE, GREEN, ORANGE, PURPLE, RED, SUBTEXT, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class PcAntivirusTabMixin(TabMixinBase):
    """Adds the '🛡 PC AntiVirus' tab to MegaADB."""

    # AV detection database: name → (binary, scan args fn, parse fn)
    AV_REGISTRY = {
        # Windows
        "Windows Defender": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Windows Defender\MpCmdRun.exe",
                      r"C:\ProgramData\Microsoft\Windows Defender\Platform\*\MpCmdRun.exe"],
            "args":  lambda binp, fpath: [binp, "-Scan", "-ScanType", "3", "-File", fpath, "-DisableRemediation"],
        },
        "Avast": {
            "platform": "win32",
            "paths": [r"C:\Program Files\AVAST Software\Avast\ashCmd.exe",
                      r"C:\Program Files\AVAST Software\Avast\AvastBCC.exe"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "AVG": {
            "platform": "win32",
            "paths": [r"C:\Program Files\AVG\Antivirus\avgcmd.exe",
                      r"C:\Program Files\AVG\AV\avgscanx.exe"],
            "args":  lambda binp, fpath: [binp, "/SCAN=" + fpath],
        },
        "Kaspersky": {
            "platform": "win32",
            "paths": [r"C:\Program Files (x86)\Kaspersky Lab\*\avp.com",
                      r"C:\Program Files\Kaspersky Lab\*\avp.com"],
            "args":  lambda binp, fpath: [binp, "scan", fpath, "/i0"],
        },
        "BitDefender": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Bitdefender\Antivirus Free\bdscan.exe",
                      r"C:\Program Files\Bitdefender Agent\bdscan.exe"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "ESET NOD32": {
            "platform": "win32",
            "paths": [r"C:\Program Files\ESET\ESET Security\ecls.exe",
                      r"C:\Program Files\ESET\ESET NOD32 Antivirus\ecls.exe"],
            "args":  lambda binp, fpath: [binp, fpath, "--no-log-all"],
        },
        "Malwarebytes": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Malwarebytes\Anti-Malware\mbam.exe"],
            "args":  lambda binp, fpath: [binp, "/scan", fpath],
        },
        "McAfee": {
            "platform": "win32",
            "paths": [r"C:\Program Files\McAfee\Endpoint Security\Threat Prevention\mfeesp.exe",
                      r"C:\Program Files (x86)\McAfee\VirusScan Enterprise\mcconsol.exe"],
            "args":  lambda binp, fpath: [binp, "/scan", fpath],
        },
        "Norton": {
            "platform": "win32",
            "paths": [r"C:\Program Files\NortonSecurity\Engine\*\NCO.exe"],
            "args":  lambda binp, fpath: [binp, "-scan", fpath],
        },
        "Trend Micro": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Trend Micro\Security Agent\vsapi32.exe"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "Sophos": {
            "platform": "win32",
            "paths": [r"C:\Program Files\Sophos\Sophos Anti-Virus\sav32cli.exe",
                      r"C:\Program Files (x86)\Sophos\Sophos Anti-Virus\sav32cli.exe"],
            "args":  lambda binp, fpath: [binp, "-f", fpath],
        },
        # Linux
        "ClamAV": {
            "platform": "linux",
            "paths": ["clamscan", "clamdscan"],
            "args":  lambda binp, fpath: [binp, "--no-summary", "-i", fpath],
        },
        "ESET Linux": {
            "platform": "linux",
            "paths": ["esets_scan"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "Sophos Linux": {
            "platform": "linux",
            "paths": ["savscan"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        "F-Secure Linux": {
            "platform": "linux",
            "paths": ["fsav"],
            "args":  lambda binp, fpath: [binp, fpath],
        },
        # macOS
        "ClamAV (Mac)": {
            "platform": "darwin",
            "paths": ["/usr/local/bin/clamscan", "/opt/homebrew/bin/clamscan"],
            "args":  lambda binp, fpath: [binp, "--no-summary", "-i", fpath],
        },
    }

    # Hybrid Analysis (CrowdStrike Falcon Sandbox) constants
    HA_BASE = "https://www.hybrid-analysis.com/api/v2"
    HA_UA   = "Falcon Sandbox"

    def _av_resolve_path(self, paths):
        """Resolve AV binary from list of paths (with wildcards)."""
        for p in paths:
            # If no slashes, treat as 'on PATH'
            if "/" not in p and "\\" not in p:
                found = shutil.which(p)
                if found: return found
            elif "*" in p:
                matches = _g.glob(p)
                for m in matches:
                    if os.path.isfile(m):
                        return m
            elif os.path.isfile(p):
                return p
        return None

    def _av_detect_installed(self):
        """Return list of (name, binary_path) for AVs found on this PC."""
        found = []
        plat = sys.platform
        plat_key = "win32" if plat == "win32" else ("darwin" if plat == "darwin" else "linux")
        for name, info in self.AV_REGISTRY.items():
            if info["platform"] != plat_key: continue
            path = self._av_resolve_path(info["paths"])
            if path:
                found.append((name, path))
        # On Windows, also query WMI for any registered AV (catches ones we don't know)
        if plat == "win32":
            try:
                ps = "Get-CimInstance -Namespace root/SecurityCenter2 -ClassName AntiVirusProduct | Select-Object -ExpandProperty displayName"
                r = subprocess.run(["powershell","-NoProfile","-Command", ps],
                                    capture_output=True, text=True, timeout=10,
                                    creationflags=NO_WINDOW)
                for line in (r.stdout or "").splitlines():
                    name = line.strip()
                    if name and not any(name.lower() in n.lower() or n.lower() in name.lower() for n,_ in found):
                        found.append((f"{name} (WMI-detected, no CLI)", None))
            except Exception: pass
        return found

    def _av_scan_file(self, av_name, av_path, file_path, timeout=120):
        """Run AV scanner on file, return (status, output).
        status: 'clean' | 'infected' | 'error' | 'unknown'"""
        info = self.AV_REGISTRY.get(av_name)
        if not info or not av_path:
            return ("error", "AV not configured for CLI scan")
        try:
            args = info["args"](av_path, file_path)
            r = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                                creationflags=NO_WINDOW)
            out = (r.stdout or "") + (r.stderr or "")
            # Generic infection detection: look for known keywords + non-zero exit
            infected_keywords = ["Threat:", "infected", "Infected:", "FOUND", "detected", "found:",
                                  "Trojan", "Virus:", "Malware", "Adware:", "PUA:", "Riskware"]
            clean_keywords = ["clean", "No threats", "Number of threats: 0", "Object is OK"]
            is_infected = any(k.lower() in out.lower() for k in infected_keywords) and r.returncode != 0
            is_clean = any(k.lower() in out.lower() for k in clean_keywords) or r.returncode == 0
            if is_infected and not is_clean:
                return ("infected", out)
            elif is_clean and not is_infected:
                return ("clean", out)
            else:
                # Heuristic by exit code
                return ("infected" if r.returncode != 0 else "clean", out)
        except subprocess.TimeoutExpired:
            return ("error", "Scan timed out")
        except Exception as e:
            return ("error", str(e))

    def _tab_pc_antivirus(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🛡 PC AntiVirus")

        tk.Label(frame, text="🛡 PC AntiVirus → Scan Android Files",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Aapke PC pe jo AV installed hai (Defender / Avast / Kaspersky / ClamAV / etc.) use karke phone ke APKs scan karega.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Detected AVs panel
        det = tk.Frame(frame, bg=PANEL,
                       highlightbackground=GREEN, highlightthickness=1,
                       padx=10, pady=8)
        det.pack(fill="x", padx=10, pady=4)
        tk.Label(det, text="🔍 Detected AntiVirus engines on this PC:",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        self.av_detected_var = tk.StringVar(value="⏳ Detecting...")
        tk.Label(det, textvariable=self.av_detected_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9),
                 anchor="w", justify="left").pack(fill="x", pady=4)

        # Chosen AV
        chr_row = tk.Frame(det, bg=PANEL); chr_row.pack(fill="x", pady=4)
        tk.Label(chr_row, text="Use:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.av_chosen = tk.StringVar()
        self.av_combo = ttk.Combobox(chr_row, textvariable=self.av_chosen,
                                      values=[], state="readonly", width=40)
        self.av_combo.pack(side="left", padx=4)
        self._btn(chr_row, "🔄 Re-detect",
                  lambda: self._av_refresh(), "B.TButton").pack(side="left", padx=2)
        self._btn(chr_row, "🧪 Test with EICAR",
                  lambda: self._av_test_eicar(), "Y.TButton").pack(side="left", padx=2)
        self._btn(chr_row, "⚙ Custom AV CLI",
                  lambda: self._av_custom(), "P.TButton").pack(side="left", padx=2)

        # Scan actions
        sc = tk.Frame(frame, bg=BG3, pady=4); sc.pack(fill="x", padx=10, pady=4)
        tk.Label(sc, text="📱 Scan:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(sc, "📦 Single APK (pick from device)",
                  lambda: self._av_scan_single(), "G.TButton").pack(side="left", padx=2)
        self._btn(sc, "📤 Pick Local File",
                  lambda: self._av_scan_local(), "B.TButton").pack(side="left", padx=2)
        self._btn(sc, "🌐 ALL Installed APKs (user apps)",
                  lambda: self._av_scan_all(user_only=True), "R.TButton").pack(side="left", padx=2)
        self._btn(sc, "🌐 ALL (incl. system)",
                  lambda: self._av_scan_all(user_only=False), "R.TButton").pack(side="left", padx=2)
        self._btn(sc, "📂 Custom Device Path",
                  lambda: self._av_scan_path(), "P.TButton").pack(side="left", padx=2)

        # Real-time monitor
        rt = tk.Frame(frame, bg=BG3, pady=4); rt.pack(fill="x", padx=10, pady=4)
        tk.Label(rt, text="🔴 Real-time:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(rt, "▶ Monitor Downloads folder",
                  lambda: self._av_monitor_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(rt, "⏹ Stop Monitor",
                  lambda: self._av_monitor_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(rt, "🗂 Open Quarantine Folder",
                  lambda: self._av_open_quarantine(), "B.TButton").pack(side="left", padx=2)

        # Hybrid Analysis (CrowdStrike Falcon Sandbox)
        ha = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=8)
        ha.pack(fill="x", padx=10, pady=4)
        tk.Label(ha, text="🔍 Hybrid Analysis — CrowdStrike Falcon Sandbox (cloud behavior analysis)",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        tk.Label(ha, text="Free signup at hybrid-analysis.com → Profile → API Key. 100 req/min free tier.",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", pady=2)

        self.ha_api_key = tk.StringVar()
        try:
            pf = os.path.join(_project_root(), ".megaadb_prefs")
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f:
                    self.ha_api_key.set(json.load(f).get("ha_api_key",""))
        except Exception: pass

        hr = tk.Frame(ha, bg=PANEL); hr.pack(fill="x", pady=2)
        tk.Label(hr, text="API Key:", bg=PANEL, fg=TEXT, font=FONT, width=10).pack(side="left")
        tk.Entry(hr, textvariable=self.ha_api_key, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50, show="*").pack(side="left", padx=4, fill="x", expand=True)
        self._btn(hr, "💾 Save",
                  lambda: self._av_ha_save_key(), "B.TButton").pack(side="left", padx=2)
        self._btn(hr, "🔌 Test API",
                  lambda: self._av_ha_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(hr, "🌐 Get Free Key",
                  lambda: webbrowser.open("https://www.hybrid-analysis.com/signup"),
                  "Y.TButton").pack(side="left", padx=2)

        hb = tk.Frame(ha, bg=PANEL); hb.pack(fill="x", pady=4)
        self._btn(hb, "🔎 Search by Hash",
                  lambda: self._av_ha_search_hash_prompt(), "G.TButton").pack(side="left", padx=2)
        self._btn(hb, "📤 Submit File (sandbox)",
                  lambda: self._av_ha_submit_file(), "P.TButton").pack(side="left", padx=2)
        self._btn(hb, "📦 Submit Selected Rows",
                  lambda: self._av_ha_submit_selected(), "P.TButton").pack(side="left", padx=2)
        self._btn(hb, "📋 Fetch Report by ID",
                  lambda: self._av_ha_report_prompt(), "B.TButton").pack(side="left", padx=2)
        self._btn(hb, "🔬 Auto-HA on Infected",
                  lambda: self._av_ha_scan_infected(), "R.TButton").pack(side="left", padx=2)
        self._btn(hb, "📖 Guide",
                  lambda: self._av_ha_guide(), "Y.TButton").pack(side="left", padx=2)

        # Results table
        res = tk.Frame(frame, bg=PANEL, padx=8, pady=6); res.pack(fill="both", expand=True, padx=10, pady=4)
        tk.Label(res, text="📊 Scan Results",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        tf, self.av_tree = self._make_tree(res,
            ["File/Package","Size","SHA256","AV","Verdict"],
            widths=[200, 80, 140, 100, 90], height=10)
        tf.pack(fill="both", expand=True, pady=4)
        self.av_tree.bind("<Double-1>", lambda e: self._av_show_details())
        self.av_tree.tag_configure("clean",    foreground=GREEN)
        self.av_tree.tag_configure("infected", foreground=RED, background="#2a0010")
        self.av_tree.tag_configure("error",    foreground=YELLOW)
        self.av_tree.tag_configure("scanning", foreground=BLUE)

        rb = tk.Frame(res, bg=PANEL); rb.pack(fill="x", pady=4)
        self._btn(rb, "📋 Details (double-click row)",
                  lambda: self._av_show_details(), "B.TButton").pack(side="left", padx=2)
        self._btn(rb, "🗑 Uninstall Infected",
                  lambda: self._av_uninstall_selected(), "R.TButton").pack(side="left", padx=2)
        self._btn(rb, "🗂 Quarantine on PC",
                  lambda: self._av_quarantine_selected(), "Y.TButton").pack(side="left", padx=2)
        self._btn(rb, "💾 Export Report",
                  lambda: self._av_export_report(), "P.TButton").pack(side="left", padx=2)
        self._btn(rb, "🧹 Clear",
                  lambda: self.av_tree.delete(*self.av_tree.get_children()),
                  "TButton").pack(side="left", padx=2)

        # Log
        lf, self.av_log = self._log_widget(frame)
        lf.pack(fill="x", padx=10, pady=(4,8), ipady=6)

        self._av_details_map = {}  # tree iid → full scan output
        self._av_refresh()

    def _av_refresh(self):
        def _do():
            self.av_detected_var.set("⏳ Scanning PC for installed AVs...")
            avs = self._av_detect_installed()
            if not avs:
                msg = ("✗ No supported AV detected.\n"
                       "  Install Windows Defender / Avast / Kaspersky / ClamAV / etc.\n"
                       "  Or use '⚙ Custom AV CLI' to point at any scanner.")
            else:
                msg = ""
                for name, path in avs:
                    icon = "✅" if path else "ℹ"
                    p = (path or "(detected via WMI, no CLI)")
                    msg += f"  {icon} {name}\n      {p}\n"
            def _ui():
                self.av_detected_var.set(msg)
                # Include both CLI AVs and WMI-detected ones (for display)
                cli_avs = [n for n, p in avs if p]
                all_avs = [n for n, p in avs]
                self.av_combo["values"] = cli_avs if cli_avs else all_avs
                if (cli_avs or all_avs) and not self.av_chosen.get():
                    self.av_chosen.set((cli_avs or all_avs)[0])
            self.root.after(0, _ui)
        threading.Thread(target=_do, daemon=True).start()

    def _av_test_eicar(self):
        """Drop EICAR test file → scan with selected AV → verify it triggers."""
        av_name = self.av_chosen.get()
        if not av_name:
            messagebox.showwarning("⚠","Pick an AV first"); return
        info = self.AV_REGISTRY.get(av_name, {})
        av_path = self._av_resolve_path(info.get("paths", []))
        if not av_path:
            messagebox.showerror("❌","AV binary not found"); return
        # EICAR is a standard test string — all AVs detect it
        eicar = r"X5O!P%@AP[4\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*"
        tmp = os.path.join(self._av_quarantine_dir(), "eicar_test.com")
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        try:
            with open(tmp, "w") as f: f.write(eicar)
        except Exception as e:
            messagebox.showerror("❌", f"Couldn't write test file: {e}\n(AV might have blocked write)")
            return
        def _do():
            self._start_prog()
            self._log(self.av_log, f"🧪 Testing {av_name} with EICAR...\n", BLUE)
            status, out = self._av_scan_file(av_name, av_path, tmp)
            color = GREEN if status == "infected" else RED
            self._log(self.av_log, f"  Result: {status.upper()}\n  {out[:1000]}\n", color)
            if status == "infected":
                self._log(self.av_log, f"  ✅ {av_name} working correctly!\n", GREEN)
            else:
                self._log(self.av_log, f"  ⚠ {av_name} did NOT detect EICAR — scanner may not be functioning.\n", YELLOW)
            try: os.remove(tmp)
            except Exception: pass
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_custom(self):
        """Let user configure a custom AV CLI."""
        d = tk.Toplevel(self.root); d.title("⚙ Custom AV CLI"); d.geometry("600x300")
        d.configure(bg=BG)
        tk.Label(d, text="Custom AV scanner configuration", bg=BG, fg=GREEN,
                 font=FONT_B).pack(pady=8)
        tk.Label(d, text="Binary path:", bg=BG, fg=TEXT, font=FONT).pack(anchor="w", padx=10)
        bin_v = tk.StringVar()
        tk.Entry(d, textvariable=bin_v, bg=ENTRY_BG, fg=TEXT, font=FONT,
                 width=60).pack(fill="x", padx=10, pady=2)
        tk.Label(d, text="Arg template (use {file} for file path):",
                 bg=BG, fg=TEXT, font=FONT).pack(anchor="w", padx=10, pady=(8,0))
        arg_v = tk.StringVar(value="--scan {file}")
        tk.Entry(d, textvariable=arg_v, bg=ENTRY_BG, fg=TEXT, font=FONT,
                 width=60).pack(fill="x", padx=10, pady=2)
        def _save():
            name = "Custom AV"
            binp = bin_v.get().strip()
            args = arg_v.get().strip()
            if not binp or not os.path.isfile(binp):
                messagebox.showerror("❌","Invalid binary path"); return
            self.AV_REGISTRY[name] = {
                "platform": "win32" if sys.platform=="win32" else "linux",
                "paths": [binp],
                "args": lambda b, f, _a=args: [b] + [tok.replace("{file}", f) for tok in _a.split()],
            }
            self._av_refresh()
            d.destroy()
        tk.Button(d, text="💾 Save & Use", command=_save,
                  bg="#0d0d20", fg=GREEN, font=FONT_B,
                  relief="flat", padx=12, pady=4).pack(pady=12)

    def _av_quarantine_dir(self):
        d = os.path.join(_project_root(), "av_quarantine")
        os.makedirs(d, exist_ok=True)
        return d

    def _av_scratch_dir(self):
        d = os.path.join(_project_root(), "av_scratch")
        os.makedirs(d, exist_ok=True)
        return d

    def _av_sha256(self, path):
        try:
            h = hashlib.sha256()
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
            return h.hexdigest()
        except Exception:
            return "?"

    def _av_pull_apk(self, pkg):
        """Find APK path on device for package, pull to scratch, return local path."""
        out, _, _ = self._adb(["shell","pm","path",pkg], timeout=15)
        # output: package:/data/app/.../base.apk
        for line in out.splitlines():
            if line.startswith("package:"):
                remote = line.replace("package:","").strip()
                local = os.path.join(self._av_scratch_dir(), f"{pkg}.apk")
                self._adb(["pull", remote, local], timeout=120)
                return local if os.path.exists(local) else None
        return None

    def _av_pull_path(self, remote_path):
        """Pull arbitrary device file to scratch."""
        local = os.path.join(self._av_scratch_dir(), os.path.basename(remote_path))
        self._adb(["pull", remote_path, local], timeout=120)
        return local if os.path.exists(local) else None

    def _av_scan_and_add_row(self, label, local_path):
        """Scan a local file with selected AV, add row to results tree."""
        av_name = self.av_chosen.get()
        info = self.AV_REGISTRY.get(av_name, {})
        av_path = self._av_resolve_path(info.get("paths", []))
        if not av_path:
            self._log(self.av_log, f"❌ No AV selected/installed for {label}\n", RED)
            return
        size = os.path.getsize(local_path) if os.path.exists(local_path) else 0
        size_s = self._fmt_bytes(size)
        sha = self._av_sha256(local_path)[:16] + "…"
        # Insert "scanning" row
        iid = self.av_tree.insert("", "end", values=(label, size_s, sha, av_name, "⏳ scanning"),
                                   tags=("scanning",))
        status, out = self._av_scan_file(av_name, av_path, local_path)
        verdict = {
            "clean":    "✅ CLEAN",
            "infected": "🚨 INFECTED",
            "error":    "⚠ ERROR",
            "unknown":  "❓ UNKNOWN",
        }.get(status, "?")
        try:
            self.av_tree.item(iid, values=(label, size_s, sha, av_name, verdict),
                              tags=(status,))
        except Exception: pass
        self._av_details_map[iid] = {"label": label, "path": local_path,
                                      "sha": self._av_sha256(local_path),
                                      "av": av_name, "status": status,
                                      "output": out}
        if status == "infected":
            self._log(self.av_log, f"🚨 {label} → INFECTED by {av_name}!\n", RED)

    def _av_scan_single(self):
        if not self._dev():
            messagebox.showwarning("📱","No device"); return
        pkg = simpledialog.askstring("Scan APK","Package name (e.g. com.whatsapp):",
                                      parent=self.root)
        if not pkg: return
        def _do():
            self._start_prog()
            self._log(self.av_log, f"📥 Pulling APK for {pkg}...\n", BLUE)
            local = self._av_pull_apk(pkg)
            if not local:
                self._log(self.av_log, f"❌ Couldn't pull {pkg}\n", RED)
                self._stop_prog(); return
            self._log(self.av_log, f"✅ Pulled: {local} ({self._fmt_bytes(os.path.getsize(local))})\n", GREEN)
            self._av_scan_and_add_row(pkg, local)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_scan_local(self):
        f = filedialog.askopenfilename(title="Local file to scan")
        if not f: return
        def _do():
            self._start_prog()
            self._av_scan_and_add_row(os.path.basename(f), f)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_scan_all(self, user_only=True):
        if not self._dev():
            messagebox.showwarning("📱","No device"); return
        args = ["shell","pm","list","packages"]
        if user_only: args.append("-3")
        out, _, _ = self._adb(args, timeout=20)
        pkgs = [l.replace("package:","").strip() for l in (out or "").splitlines() if l.strip()]
        if not pkgs:
            messagebox.showinfo("📦","No packages found"); return
        if not messagebox.askyesno("🛡 Full Scan",
            f"Scan {len(pkgs)} APKs?\n\nFor each: pull APK (1-50MB) → scan with {self.av_chosen.get()}.\n"
            f"Estimated time: {len(pkgs)*5//60} minutes."):
            return
        def _do():
            self._start_prog()
            scanned = infected = 0
            for i, pkg in enumerate(pkgs, 1):
                self._log(self.av_log, f"[{i}/{len(pkgs)}] {pkg}...\n", BLUE)
                local = self._av_pull_apk(pkg)
                if not local:
                    self._log(self.av_log, "  ❌ pull failed\n", YELLOW)
                    continue
                self._av_scan_and_add_row(pkg, local)
                scanned += 1
                # Count infected from tree
                for iid in self.av_tree.get_children():
                    if iid in self._av_details_map and self._av_details_map[iid]["status"] == "infected":
                        pass
            # Count infected
            infected = sum(1 for d in self._av_details_map.values() if d["status"] == "infected")
            self._log(self.av_log,
                      f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                      f"📊 Done: {scanned} scanned, {infected} INFECTED\n"
                      f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n",
                      RED if infected else GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_scan_path(self):
        if not self._dev():
            messagebox.showwarning("📱","No device"); return
        path = simpledialog.askstring("Path","Device path (e.g. /sdcard/Download or single file):",
                                       parent=self.root, initialvalue="/sdcard/Download")
        if not path: return
        # If dir → list files
        def _do():
            self._start_prog()
            self._log(self.av_log, f"📂 Listing {path}...\n", BLUE)
            out, _, _ = self._adb(["shell","find",path,"-type","f","-size","-200M"], timeout=60)
            files = [l.strip() for l in (out or "").splitlines() if l.strip()]
            if not files:
                # treat as single file
                files = [path]
            self._log(self.av_log, f"📁 {len(files)} files to scan\n", BLUE)
            for f in files[:200]:  # cap
                self._log(self.av_log, f"  📥 {f}...\n", SUBTEXT)
                local = self._av_pull_path(f)
                if local:
                    self._av_scan_and_add_row(os.path.basename(f), local)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_monitor_start(self):
        if getattr(self, "_av_monitor_running", False):
            messagebox.showinfo("▶","Already running"); return
        path = simpledialog.askstring("Monitor","Device folder to monitor:",
                                       parent=self.root, initialvalue="/sdcard/Download")
        if not path: return
        self._av_monitor_running = True
        self._av_monitor_seen = set()
        self._log(self.av_log, f"🔴 Monitoring {path} (every 10s)...\n", BLUE)
        def _loop():
            while getattr(self, "_av_monitor_running", False):
                try:
                    out, _, _ = self._adb(["shell","ls", path], timeout=15)
                    cur = set(l.strip() for l in (out or "").splitlines() if l.strip())
                    new = cur - self._av_monitor_seen
                    for fn in new:
                        if not self._av_monitor_seen:
                            # First scan, just record
                            continue
                        full = path.rstrip("/") + "/" + fn
                        self._log(self.av_log, f"📥 NEW: {full}\n", YELLOW)
                        local = self._av_pull_path(full)
                        if local:
                            self._av_scan_and_add_row(fn, local)
                    self._av_monitor_seen = cur
                except Exception as e:
                    self._log(self.av_log, f"⚠ Monitor: {e}\n", YELLOW)
                time.sleep(10)
        threading.Thread(target=_loop, daemon=True).start()

    def _av_monitor_stop(self):
        self._av_monitor_running = False
        self._log(self.av_log, "⏹ Monitor stopped\n", RED)

    def _av_open_quarantine(self):
        d = self._av_quarantine_dir()
        try:
            if sys.platform == "win32": os.startfile(d)
            elif sys.platform == "darwin": subprocess.Popen(["open", d])
            else: subprocess.Popen(["xdg-open", d])
        except Exception: pass

    def _av_show_details(self):
        sel = self.av_tree.selection()
        if not sel: return
        iid = sel[0]
        d = self._av_details_map.get(iid, {})
        if not d:
            messagebox.showinfo("📋","No details"); return
        text = f"""━━━━━━━━━━━━━━━━━━━━━━━━━━━
  📦 {d['label']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━
  Path  : {d['path']}
  SHA256: {d['sha']}
  AV    : {d['av']}
  Verdict: {d['status'].upper()}
━━━━━━━━━━━━━━━━━━━━━━━━━━━

Raw AV output:
{d['output']}
"""
        self._show_popup(f"📋 Scan Details — {d['label']}", text)

    def _av_uninstall_selected(self):
        sel = self.av_tree.selection()
        if not sel: return
        if not messagebox.askyesno("🗑","Uninstall selected packages from device?"): return
        for iid in sel:
            d = self._av_details_map.get(iid, {})
            label = d.get("label","")
            # Treat label as package name
            if "." in label:
                out, err, rc = self._adb(["uninstall", label], timeout=60)
                ok = (rc == 0 and "Success" in (out or ""))
                self._log(self.av_log, f"🗑 {label}: {'✅' if ok else '❌'} {out or err}\n",
                          GREEN if ok else RED)

    def _av_quarantine_selected(self):
        sel = self.av_tree.selection()
        if not sel: return
        qdir = self._av_quarantine_dir()
        for iid in sel:
            d = self._av_details_map.get(iid, {})
            path = d.get("path","")
            if path and os.path.exists(path):
                dest = os.path.join(qdir, f"{d['sha'][:8]}_{os.path.basename(path)}.quarantine")
                try:
                    shutil.move(path, dest)
                    self._log(self.av_log, f"🗂 Quarantined: {dest}\n", YELLOW)
                except Exception as e:
                    self._log(self.av_log, f"❌ {e}\n", RED)

    def _av_export_report(self):
        dest = filedialog.asksaveasfilename(defaultextension=".txt",
                                             initialfile=f"av_report_{int(time.time())}.txt")
        if not dest: return
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        text = f"MegaADB PC AntiVirus Scan Report\n{ts}\n" + "=" * 60 + "\n\n"
        for iid in self.av_tree.get_children():
            d = self._av_details_map.get(iid, {})
            text += f"\n━━ {d.get('label','?')} ━━\n"
            text += f"  SHA256: {d.get('sha','?')}\n"
            text += f"  AV    : {d.get('av','?')}\n"
            text += f"  Status: {d.get('status','?').upper()}\n"
            if d.get('status') == 'infected':
                text += f"  ⚠ Output:\n{d.get('output','')[:1500]}\n"
            ha = d.get('ha_report')
            if ha:
                text += f"  🔍 Hybrid Analysis verdict: {ha.get('verdict','?')}\n"
                text += f"     threat_score: {ha.get('threat_score','?')}/100\n"
                text += f"     job_id: {ha.get('job_id','?')}\n"
        try:
            with open(dest, "w", encoding="utf-8") as f: f.write(text)
            messagebox.showinfo("💾","Report saved")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    # ─────────────────────────────────────────
    #  HYBRID ANALYSIS (CrowdStrike Falcon Sandbox) integration
    # ─────────────────────────────────────────
    def _av_ha_save_key(self):
        self._cr_save_prefs("ha_api_key", self.ha_api_key.get())
        self._log(self.av_log, "💾 HA API key saved\n", GREEN)

    def _av_ha_request(self, method, path, params=None, data=None,
                       files=None, timeout=60):
        """Generic HA API call. Returns (status, parsed_json_or_text)."""
        key = self.ha_api_key.get().strip()
        if not key:
            return (0, "Set API key first")
        url = self.HA_BASE + path
        if params:
            url += "?" + _up.urlencode(params)
        headers = {
            "api-key": key,
            "User-Agent": self.HA_UA,
            "Accept": "application/json",
        }
        try:
            if files:
                # multipart upload via stdlib (manual boundary)
                boundary = "----megaadb" + str(int(time.time()))
                body = b""
                for fname, (filename, fbytes) in files.items():
                    body += f"--{boundary}\r\n".encode()
                    body += f'Content-Disposition: form-data; name="{fname}"; filename="{filename}"\r\n'.encode()
                    body += b"Content-Type: application/octet-stream\r\n\r\n"
                    body += fbytes + b"\r\n"
                if data:
                    for k, v in data.items():
                        body += f"--{boundary}\r\n".encode()
                        body += f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode()
                        body += f"{v}\r\n".encode()
                body += f"--{boundary}--\r\n".encode()
                headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
                req = _u.Request(url, data=body, headers=headers, method=method)
            elif data is not None:
                if isinstance(data, dict):
                    body = _up.urlencode(data).encode()
                    headers["Content-Type"] = "application/x-www-form-urlencoded"
                else:
                    body = str(data).encode()
                req = _u.Request(url, data=body, headers=headers, method=method)
            else:
                req = _u.Request(url, headers=headers, method=method)
            with _u.urlopen(req, timeout=timeout) as r:
                raw = r.read().decode("utf-8", errors="replace")
                try:
                    return (r.status, json.loads(raw))
                except Exception:
                    return (r.status, raw)
        except Exception as e:
            return (0, str(e))

    def _av_ha_test(self):
        def _do():
            self._start_prog()
            self._log(self.av_log, "🔌 Testing Hybrid Analysis API...\n", BLUE)
            status, body = self._av_ha_request("GET", "/key/current")
            if status == 200 and isinstance(body, dict):
                self._log(self.av_log,
                          f"✅ API OK\n"
                          f"   Auth level   : {body.get('auth_level_name','?')}\n"
                          f"   User         : {body.get('user',{}).get('email','?')}\n"
                          f"   Quota left   : {body.get('quota_used','?')} / hour\n",
                          GREEN)
            else:
                self._log(self.av_log, f"❌ Failed (status {status}): {body}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_search_hash_prompt(self):
        h = simpledialog.askstring("Hash Search","SHA256 hash:", parent=self.root)
        if not h: return
        def _do():
            self._start_prog()
            self._av_ha_search_hash(h.strip().lower(), label_for_log=h[:16])
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_search_hash(self, sha256, label_for_log=""):
        """Search HA database for this hash. Return list of report dicts (may be empty)."""
        status, body = self._av_ha_request("POST", "/search/hash", data={"hash": sha256})
        if status != 200:
            self._log(self.av_log, f"  ❌ HA search failed (status {status})\n", RED)
            return []
        if not isinstance(body, list) or not body:
            self._log(self.av_log, f"  ℹ {label_for_log or sha256[:16]} — not in HA database\n", SUBTEXT)
            return []
        # Show top result
        top = body[0]
        verdict = top.get("verdict", "?")
        score = top.get("threat_score", "?")
        env = top.get("environment_description", "?")
        tags = ", ".join(top.get("classification_tags", []) or [])
        color = {"malicious":RED,"suspicious":ORANGE,
                  "no specific threat":YELLOW,"whitelisted":GREEN}.get(verdict, BLUE)
        self._log(self.av_log,
                  f"  🔍 HA: {label_for_log or sha256[:16]} → {verdict.upper()}\n"
                  f"     score: {score}/100  env: {env}\n"
                  f"     tags: {tags or '(none)'}\n",
                  color)
        return body

    def _av_ha_submit_file_inner(self, path, label=""):
        """Submit file to HA sandbox. Returns job_id or None."""
        if not os.path.exists(path):
            self._log(self.av_log, f"  ❌ File missing: {path}\n", RED)
            return None
        try:
            with open(path, "rb") as f: fbytes = f.read()
        except Exception as e:
            self._log(self.av_log, f"  ❌ Read error: {e}\n", RED)
            return None
        if len(fbytes) > 100*1024*1024:
            self._log(self.av_log, "  ⚠ File too large for HA free tier (>100MB)\n", YELLOW)
            return None
        self._log(self.av_log, f"  📤 Submitting {label or os.path.basename(path)} ({self._fmt_bytes(len(fbytes))})...\n", BLUE)
        # environment_id 200 = Android Static + Dynamic on emulator (for APKs)
        # 110 = Windows 7 32, 120 = Win10 64, 100 = Linux
        env_id = "200" if path.lower().endswith(".apk") else "120"
        status, body = self._av_ha_request("POST", "/submit/file",
            files={"file": (os.path.basename(path), fbytes)},
            data={"environment_id": env_id, "no_share_third_party": "true"},
            timeout=300)
        if status not in (200, 201) or not isinstance(body, dict):
            self._log(self.av_log, f"  ❌ Submit failed (status {status}): {body}\n", RED)
            return None
        job_id = body.get("job_id") or body.get("sha256")
        self._log(self.av_log, f"  ✅ Submitted. job_id={job_id}\n     state={body.get('state','queued')}\n", GREEN)
        return job_id

    def _av_ha_submit_file(self):
        f = filedialog.askopenfilename(title="File to submit to HA sandbox")
        if not f: return
        def _do():
            self._start_prog()
            self._av_ha_submit_file_inner(f)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_submit_selected(self):
        sel = self.av_tree.selection()
        if not sel:
            messagebox.showinfo("📦","Select rows first"); return
        def _do():
            self._start_prog()
            for iid in sel:
                d = self._av_details_map.get(iid, {})
                path = d.get("path")
                if not path: continue
                # First try hash search (cheap, instant)
                sha = self._av_sha256(path)
                results = self._av_ha_search_hash(sha, label_for_log=d.get("label",""))
                if results:
                    top = results[0]
                    d["ha_report"] = {
                        "verdict": top.get("verdict","?"),
                        "threat_score": top.get("threat_score","?"),
                        "job_id": top.get("job_id",""),
                    }
                else:
                    # Not in DB → submit for sandbox
                    job_id = self._av_ha_submit_file_inner(path, label=d.get("label",""))
                    if job_id:
                        d["ha_report"] = {"verdict":"submitted","threat_score":"-","job_id":job_id}
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_report_prompt(self):
        jid = simpledialog.askstring("Report","HA job_id (or sha256):", parent=self.root)
        if not jid: return
        def _do():
            self._start_prog()
            self._log(self.av_log, f"📋 Fetching report for {jid}...\n", BLUE)
            status, body = self._av_ha_request("GET", f"/report/{jid}/summary")
            if status != 200 or not isinstance(body, dict):
                self._log(self.av_log, f"  ❌ Failed (status {status}): {body}\n", RED)
                self._stop_prog(); return
            text = f"""━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🔍 Hybrid Analysis Report — {jid}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Verdict          : {body.get('verdict','?').upper()}
Threat Score     : {body.get('threat_score','?')}/100
Threat Level     : {body.get('threat_level','?')}
AV Detect        : {body.get('av_detect','?')}%
VT Detect        : {body.get('vt_detect','?')}/{body.get('vt_total','?')}
Environment      : {body.get('environment_description','?')}
Analysis Time    : {body.get('analysis_start_time','?')}
Type             : {body.get('type_short','?')}
Size             : {body.get('size','?')} bytes
SHA256           : {body.get('sha256','?')}
MD5              : {body.get('md5','?')}

Classification Tags:
  {', '.join(body.get('classification_tags', []) or ['(none)'])}

Suspicious / Malicious Indicators:
  Suspect Total  : {body.get('total_signatures','?')}
  Processes      : {body.get('total_processes','?')}
  Network Conns  : {body.get('total_network_connections','?')}

Submitter: {body.get('submit_name','?')}

Web report:
  https://www.hybrid-analysis.com/sample/{body.get('sha256','')}
"""
            self._show_popup(f"🔍 HA Report — {jid[:20]}", text)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_scan_infected(self):
        """Run HA hash-search on all rows in tree, esp. infected ones."""
        rows = self.av_tree.get_children()
        if not rows:
            messagebox.showinfo("📊","No scan results yet"); return
        def _do():
            self._start_prog()
            n = 0
            for iid in rows:
                d = self._av_details_map.get(iid, {})
                path = d.get("path")
                if not path: continue
                # Hash search is cheap — do for ALL rows
                sha = self._av_sha256(path)
                self._log(self.av_log, f"🔍 HA check: {d.get('label','?')}\n", BLUE)
                results = self._av_ha_search_hash(sha, label_for_log=d.get("label",""))
                if results:
                    top = results[0]
                    d["ha_report"] = {
                        "verdict": top.get("verdict","?"),
                        "threat_score": top.get("threat_score","?"),
                        "job_id": top.get("job_id",""),
                    }
                    n += 1
                # Rate limit-friendly delay
                time.sleep(0.7)
            self._log(self.av_log, f"━━ HA done: {n}/{len(rows)} found in database ━━\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _av_ha_guide(self):
        guide = """🔍 Hybrid Analysis — CrowdStrike Falcon Sandbox
═════════════════════════════════════════════════

Cloud sandbox by CrowdStrike that:
  • Detonates suspicious files in isolated VMs
  • Records behavior: network calls, file/registry changes,
    process spawns, API calls
  • Generates threat score (0-100) and verdict
  • Supports APK (Android emulator), EXE, PDF, Office docs

━━━ SIGN UP (FREE) ━━━
  1. https://www.hybrid-analysis.com/signup
  2. Verify email
  3. Profile → API Key → Create

━━━ FREE TIER LIMITS ━━━
  • 100 requests/minute
  • 5 file submissions per minute
  • Reports are PUBLIC by default
    (use no_share_third_party=true — already enabled here)
  • 100MB max file size

━━━ HOW TO USE IN THIS APP ━━━
  1. Paste API key above + Save
  2. 'Test API' → confirms working
  3. 'Search by Hash' → instant lookup (cheapest, no upload)
  4. 'Submit File' → sends file for sandbox analysis
                     (takes 3-15 min to complete)
  5. 'Auto-HA on Infected' → runs hash check on all
     scan results (great after batch APK scan)
  6. 'Fetch Report by ID' → see full sandbox report

━━━ VERDICTS ━━━
  🟢 whitelisted        → safe, known good
  🟢 no specific threat → likely safe
  🟡 suspicious         → questionable behavior
  🔴 malicious          → definitively malicious

━━━ THREAT SCORE ━━━
  0-30   → low risk
  30-70  → medium risk
  70-100 → high risk

━━━ TIPS ━━━
  • Hash search is FREE and INSTANT — always try first
  • Only submit if hash unknown
  • Submitted reports may take 5-15 minutes
  • Use 'Submit Selected Rows' for batch processing
  • Check status with 'Fetch Report by ID' after wait
"""
        self._show_popup("🔍 Hybrid Analysis Guide", guide)
