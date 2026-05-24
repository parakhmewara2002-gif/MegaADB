"""Auto Setup tab — one-click installer for all Python deps + platform-tools + binaries.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import urllib.request
import zipfile
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_DIR,
    BG, BG3, PANEL, BLUE, GREEN, RED, SUBTEXT, YELLOW,
    FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class AutoSetupTabMixin(TabMixinBase):
    """Adds the '🚀 Auto Setup' tab to MegaADB."""

    # Full requirements registry. Each entry: (key, name, category, kind, install, check, used_by)
    # kind: 'pip' | 'platform-tools' | 'cmd' | 'manual'
    DEPS = [
        # ── Python packages (pip auto-install possible) ──
        ("requests",      "requests",          "Python", "pip", "requests",         "requests",      "AI / web"),
        ("PIL",           "Pillow",            "Python", "pip", "Pillow",           "PIL",           "Image preview, QR, thumbs"),
        ("psutil",        "psutil",            "Python", "pip", "psutil",           "psutil",        "Performance profiler"),
        ("qrcode",        "qrcode[pil]",       "Python", "pip", "qrcode[pil]",      "qrcode",        "WiFi pair QR, file share QR"),
        ("cryptography",  "cryptography",      "Python", "pip", "cryptography",     "cryptography",  "Backup Pro encryption"),
        ("reportlab",     "reportlab",         "Python", "pip", "reportlab",        "reportlab",     "Tutorial PDF export"),
        ("pyttsx3",       "pyttsx3",           "Python", "pip", "pyttsx3",          "pyttsx3",       "AI Pro TTS (Windows)"),
        ("pyaudio",       "pyaudio",           "Python", "pip", "pyaudio",          "pyaudio",       "AI Pro voice recording"),
        ("whisper",       "openai-whisper",    "Python", "pip", "openai-whisper",   "whisper",       "AI Pro voice transcription"),
        ("edlclient",     "edlclient (edl.py)","Python", "pip", "edlclient",        None,            "Qualcomm EDL flasher"),
        ("payload_dumper","payload-dumper",    "Python", "pip", "payload-dumper",   None,            "A/B OTA extraction"),
        # ── ADB platform-tools (auto-downloadable) ──
        ("adb",           "adb (Google platform-tools)",    "Platform", "platform-tools", None, "adb",      "ALL — core"),
        ("fastboot",      "fastboot",                       "Platform", "platform-tools", None, "fastboot", "Bootloader / ROM flash"),
        # ── System binaries (OS package manager) ──
        ("scrcpy",        "scrcpy",            "Binary", "cmd", None, "scrcpy",      "Scrcpy Pro, Cam+Mic→PC mic"),
        ("heimdall",      "heimdall",          "Binary", "cmd", None, "heimdall",    "Samsung Download Mode flash"),
        ("mtk",           "mtkclient",         "Binary", "manual", None, "mtk",      "MTK BROM flasher"),
        ("rclone",        "rclone",            "Binary", "cmd", None, "rclone",      "Cloud sync (Drive/Dropbox/OneDrive)"),
        ("ffmpeg",        "ffmpeg",            "Binary", "cmd", None, "ffmpeg",      "Audio/video conversion"),
        ("aapt",          "aapt (Android SDK)","Binary", "cmd", None, "aapt",        "APK metadata"),
        ("apksigner",     "apksigner",         "Binary", "cmd", None, "apksigner",   "APK Builder sign"),
        ("zipalign",      "zipalign",          "Binary", "cmd", None, "zipalign",    "APK Builder zipalign"),
        ("apktool",       "apktool",           "Binary", "cmd", None, "apktool",     "APK Builder clone (decode/build)"),
        ("baksmali",      "baksmali",          "Binary", "cmd", None, "baksmali",    "APK RE → Smali"),
        ("droidcam-cli",  "droidcam-cli",      "Binary", "manual", None, "droidcam-cli", "Phone camera as webcam"),
        ("clamscan",      "ClamAV",            "Binary", "cmd", None, "clamscan",    "PC AntiVirus scan"),
        ("avahi-browse",  "avahi-utils",       "Binary", "cmd", None, "avahi-browse","IoT mDNS discovery"),
        ("pactl",         "PulseAudio utils",  "Binary", "cmd", None, "pactl",       "Virtual mic setup"),
        ("espeak",        "espeak",            "Binary", "cmd", None, "espeak",      "Linux TTS"),
        ("keytool",       "keytool (Java JDK)","Binary", "cmd", None, "keytool",     "APK signing keystore"),
    ]

    def _tab_auto_setup(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🚀 Auto Setup")

        tk.Label(frame, text="🚀 Auto Setup — Saari requirements ek click mein",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Python packages auto-install, platform-tools auto-download, binaries ke install commands generated",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        # Top action bar
        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self._btn(ctrl, "🔍 Scan all",
                  lambda: self._as_scan(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "⚡ AUTO-INSTALL ALL (safe)",
                  lambda: self._as_install_all(), "G.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🐍 Install all Python deps only",
                  lambda: self._as_install_python(), "P.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📲 Download platform-tools",
                  lambda: self._as_install_platform(), "Y.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📋 Copy install script",
                  lambda: self._as_copy_install_script(), "B.TButton").pack(side="left", padx=2)

        # Summary
        sm = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=6)
        sm.pack(fill="x", padx=10, pady=4)
        self.as_summary = tk.StringVar(value="(click '🔍 Scan all')")
        tk.Label(sm, textvariable=self.as_summary,
                 bg=PANEL, fg=GREEN, font=("Consolas", 10, "bold"),
                 anchor="w", justify="left").pack(fill="x")

        # Status table
        tf, self.as_tree = self._make_tree(frame,
            ("Dep", "Category", "Status", "Used by", "Install"),
            (180, 80, 80, 240, 240), height=16)
        tf.pack(fill="both", expand=True, padx=10, pady=4)
        self.as_tree.tag_configure("ok",    foreground=GREEN)
        self.as_tree.tag_configure("miss",  foreground=RED, background="#2a0010")
        self.as_tree.tag_configure("opt",   foreground=YELLOW)
        self.as_tree.bind("<Double-1>", lambda e: self._as_install_selected())

        # Log
        lf, self.as_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        # Initial scan
        self._as_scan()

    def _as_check_dep(self, dep):
        key, name, cat, kind, install, check, used_by = dep
        if check is None:
            # Can't auto-check
            return ("?", None)
        # Python module check
        if kind == "pip":
            try:
                __import__(check)
                return ("✅", None)
            except ImportError:
                return ("❌", install)
        # Binary check
        path = shutil.which(check)
        if path:
            return ("✅", path)
        # Special: adb/fastboot — check local adb_tools/
        if check in ("adb","fastboot"):
            local = os.path.join(ADB_DIR, check + (".exe" if sys.platform=="win32" else ""))
            if os.path.exists(local):
                return ("✅", local)
        return ("❌", None)

    def _as_scan(self):
        try: self.as_tree.delete(*self.as_tree.get_children())
        except Exception: return
        ok_count = miss_count = 0
        for dep in self.DEPS:
            key, name, cat, kind, install, check, used_by = dep
            status, info = self._as_check_dep(dep)
            tag = "ok" if status == "✅" else "miss"
            if status == "✅": ok_count += 1
            elif status == "❌": miss_count += 1
            install_text = self._as_install_hint(dep) if status != "✅" else (info or "—")
            self.as_tree.insert("","end", values=(name, cat, status, used_by, install_text), tags=(tag,))
        self.as_summary.set(
            f"📊 {ok_count} ✅ installed   {miss_count} ❌ missing   {len(self.DEPS)} total")

    def _as_install_hint(self, dep):
        key, name, cat, kind, install, check, used_by = dep
        if kind == "pip":
            return f"pip install {install}"
        if kind == "platform-tools":
            return "(auto-download via button above)"
        if kind == "cmd":
            if sys.platform.startswith("linux"):
                # Map common names to apt packages
                apt_pkg = {
                    "scrcpy":"scrcpy", "heimdall":"heimdall-flash",
                    "rclone":"rclone", "ffmpeg":"ffmpeg",
                    "aapt":"google-android-build-tools-installer",
                    "apksigner":"apksigner", "zipalign":"zipalign",
                    "apktool":"apktool", "baksmali":"dexdump",
                    "clamscan":"clamav", "avahi-browse":"avahi-utils",
                    "pactl":"pulseaudio-utils", "espeak":"espeak",
                    "keytool":"default-jdk",
                }.get(check, check)
                return f"sudo apt install {apt_pkg}"
            elif sys.platform == "darwin":
                brew_pkg = {"scrcpy":"scrcpy","heimdall":"--HEAD heimdall",
                             "rclone":"rclone","ffmpeg":"ffmpeg",
                             "clamscan":"clamav","keytool":"openjdk",
                             "espeak":"espeak"}.get(check, check)
                return f"brew install {brew_pkg}"
            elif sys.platform == "win32":
                choco_pkg = {"scrcpy":"scrcpy","rclone":"rclone",
                              "ffmpeg":"ffmpeg","clamscan":"clamav"}.get(check, check)
                return f"choco install {choco_pkg}"
        if kind == "manual":
            if check == "mtk":
                return "git clone github.com/bkerler/mtkclient && pip install ."
            if check == "droidcam-cli":
                return "Download: dev47apps.com/droidcam/linux/"
        return "(manual)"

    def _as_pip_install(self, pkg):
        py_cmd = [sys.executable, "-m", "pip", "install", pkg, "-q", "--timeout", "60"]
        self._log(self.as_log, f"🐍 pip install {pkg}...\n", BLUE)
        try:
            r = subprocess.run(py_cmd, capture_output=True, text=True, timeout=300, creationflags=NO_WINDOW)
            if r.returncode == 0:
                self._log(self.as_log, f"  ✅ {pkg} installed\n", GREEN)
                return True
            else:
                self._log(self.as_log, f"  ❌ {pkg}: {r.stderr[:300]}\n", RED)
                return False
        except Exception as e:
            self._log(self.as_log, f"  ❌ {pkg}: {e}\n", RED)
            return False

    def _as_install_python(self):
        def _do():
            self._start_prog()
            self._log(self.as_log, "🐍 Installing Python packages...\n", BLUE)
            installed = 0
            for dep in self.DEPS:
                key, name, cat, kind, install, check, _ = dep
                if kind != "pip": continue
                status, _ = self._as_check_dep(dep)
                if status == "✅": continue
                if self._as_pip_install(install): installed += 1
            self._log(self.as_log, f"━━ Done: {installed} packages installed ━━\n", GREEN)
            self._stop_prog()
            self._as_scan()
        threading.Thread(target=_do, daemon=True).start()

    def _as_install_platform(self):
        urls = {
            "win32":  "https://dl.google.com/android/repository/platform-tools-latest-windows.zip",
            "darwin": "https://dl.google.com/android/repository/platform-tools-latest-darwin.zip",
            "linux":  "https://dl.google.com/android/repository/platform-tools-latest-linux.zip",
        }
        plat = "win32" if sys.platform == "win32" else ("darwin" if sys.platform == "darwin" else "linux")
        url = urls[plat]
        if not messagebox.askyesno("📲 Download",
            f"Download Google platform-tools (~10-15 MB)?\n\nURL: {url}\nDest: {ADB_DIR}"):
            return
        def _do():
            self._start_prog()
            self._log(self.as_log, f"⬇ Downloading {url}...\n", BLUE)
            try:
                os.makedirs(ADB_DIR, exist_ok=True)
                tmpzip = os.path.join(ADB_DIR, "_platform_tools.zip")
                urllib.request.urlretrieve(url, tmpzip)
                self._log(self.as_log, f"  ✅ Downloaded ({self._fmt_bytes(os.path.getsize(tmpzip))})\n", GREEN)
                # Extract
                self._log(self.as_log, "📦 Extracting...\n", BLUE)
                with zipfile.ZipFile(tmpzip) as z:
                    z.extractall(ADB_DIR)
                # Files are in platform-tools/ subfolder; move up
                pt_dir = os.path.join(ADB_DIR, "platform-tools")
                if os.path.isdir(pt_dir):
                    for f in os.listdir(pt_dir):
                        shutil.move(os.path.join(pt_dir, f), os.path.join(ADB_DIR, f))
                    os.rmdir(pt_dir)
                # Make executable on unix
                if sys.platform != "win32":
                    for binname in ("adb","fastboot","mke2fs"):
                        p = os.path.join(ADB_DIR, binname)
                        if os.path.exists(p):
                            os.chmod(p, 0o755)
                os.remove(tmpzip)
                self._log(self.as_log, f"  ✅ Extracted to {ADB_DIR}\n", GREEN)
                self._log(self.as_log, "  Restart app to use new adb/fastboot\n", YELLOW)
            except Exception as e:
                self._log(self.as_log, f"  ❌ {e}\n", RED)
            self._stop_prog()
            self._as_scan()
        threading.Thread(target=_do, daemon=True).start()

    def _as_install_all(self):
        if not messagebox.askyesno("⚡ AUTO-INSTALL",
            "This will:\n"
            "  • pip install all missing Python packages\n"
            "  • Download Google platform-tools (adb/fastboot) if missing\n"
            "  • Show install commands for system binaries (no sudo run)\n\n"
            "Continue?"):
            return
        def _do():
            self._start_prog()
            self._log(self.as_log, "⚡ AUTO-INSTALL starting...\n\n", GREEN)
            # 1. Python packages
            self._log(self.as_log, "━━ Python packages ━━\n", BLUE)
            for dep in self.DEPS:
                key, name, cat, kind, install, check, _ = dep
                if kind != "pip": continue
                status, _ = self._as_check_dep(dep)
                if status != "✅":
                    self._as_pip_install(install)
            # 2. Platform-tools
            self._log(self.as_log, "\n━━ Platform-tools ━━\n", BLUE)
            if not shutil.which("adb") and not os.path.exists(os.path.join(ADB_DIR, "adb")) \
               and not os.path.exists(os.path.join(ADB_DIR, "adb.exe")):
                self._log(self.as_log, "  Triggering platform-tools download...\n")
                self._as_install_platform_inner()
            else:
                self._log(self.as_log, "  ✅ adb already present\n", GREEN)
            # 3. System binaries — generate install script
            self._log(self.as_log, "\n━━ System binaries (run manually) ━━\n", BLUE)
            cmds = self._as_generate_install_script()
            self._log(self.as_log, cmds + "\n", YELLOW)
            self._log(self.as_log, "\n━━━ AUTO-INSTALL COMPLETE ━━━\n", GREEN)
            self._stop_prog()
            self._as_scan()
        threading.Thread(target=_do, daemon=True).start()

    def _as_install_platform_inner(self):
        urls = {
            "win32":  "https://dl.google.com/android/repository/platform-tools-latest-windows.zip",
            "darwin": "https://dl.google.com/android/repository/platform-tools-latest-darwin.zip",
            "linux":  "https://dl.google.com/android/repository/platform-tools-latest-linux.zip",
        }
        plat = "win32" if sys.platform == "win32" else ("darwin" if sys.platform == "darwin" else "linux")
        url = urls[plat]
        try:
            os.makedirs(ADB_DIR, exist_ok=True)
            tmpzip = os.path.join(ADB_DIR, "_platform_tools.zip")
            self._log(self.as_log, f"  ⬇ {url}\n")
            urllib.request.urlretrieve(url, tmpzip)
            with zipfile.ZipFile(tmpzip) as z: z.extractall(ADB_DIR)
            pt_dir = os.path.join(ADB_DIR, "platform-tools")
            if os.path.isdir(pt_dir):
                for f in os.listdir(pt_dir):
                    shutil.move(os.path.join(pt_dir, f), os.path.join(ADB_DIR, f))
                os.rmdir(pt_dir)
            if sys.platform != "win32":
                for binname in ("adb","fastboot","mke2fs"):
                    p = os.path.join(ADB_DIR, binname)
                    if os.path.exists(p): os.chmod(p, 0o755)
            os.remove(tmpzip)
            self._log(self.as_log, f"  ✅ Platform-tools installed → {ADB_DIR}\n", GREEN)
        except Exception as e:
            self._log(self.as_log, f"  ❌ {e}\n", RED)

    def _as_generate_install_script(self):
        cmds = []
        for dep in self.DEPS:
            status, _ = self._as_check_dep(dep)
            if status == "✅": continue
            hint = self._as_install_hint(dep)
            if hint.startswith(("sudo apt","brew install","choco install","Download:","git clone","pip install","(auto-")):
                cmds.append(f"# {dep[1]}\n{hint}")
        if not cmds:
            return "✅ Nothing to install"
        if sys.platform.startswith("linux"):
            header = "#!/bin/bash\n# MegaADB system deps install script\nset -e\n\nsudo apt update\n"
        elif sys.platform == "darwin":
            header = "#!/bin/bash\n# MegaADB system deps install script\n"
        else:
            header = "REM MegaADB system deps install\nREM Requires choco (https://chocolatey.org/install)\n"
        return header + "\n".join(cmds)

    def _as_copy_install_script(self):
        script = self._as_generate_install_script()
        self.root.clipboard_clear()
        self.root.clipboard_append(script)
        # Also save to file
        path = os.path.join(_project_root(),
                             "install_deps." + ("sh" if sys.platform != "win32" else "bat"))
        with open(path, "w") as f: f.write(script)
        messagebox.showinfo("📋 Copied",
            f"Install script copied to clipboard AND saved to:\n\n{path}\n\n"
            "Linux/macOS: chmod +x install_deps.sh && ./install_deps.sh\n"
            "Windows: install_deps.bat (as admin)")

    def _as_install_selected(self):
        sel = self.as_tree.selection()
        if not sel: return
        for iid in sel:
            vals = self.as_tree.item(iid)["values"]
            # Match dep by name
            for dep in self.DEPS:
                if dep[1] == vals[0]:
                    if dep[3] == "pip":
                        threading.Thread(target=lambda d=dep: (self._as_pip_install(d[4]), self._as_scan()),
                                          daemon=True).start()
                    else:
                        self._log(self.as_log, f"ℹ For {dep[1]}: run → {self._as_install_hint(dep)}\n", BLUE)
                    break
