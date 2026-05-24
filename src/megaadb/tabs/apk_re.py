"""APK Reverse Engineering tab — defensive inspection of APKs."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import threading
import tkinter as tk
import zipfile
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, BG, BG3, PANEL, BLUE, GREEN, RED, YELLOW,
    FONT_B, FONT_SM, FONT_BIG, SUBTEXT,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class ApkReTabMixin(TabMixinBase):
    """Adds the '🔬 APK RE' tab to MegaADB."""

    def _tab_apk_re(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔬 APK RE")
        tk.Label(frame, text="🔬 APK Reverse Engineering (defensive)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Inspect APKs — view DEX/Smali, manifest, strings, native libs",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        inp = tk.Frame(frame, bg=PANEL, padx=10, pady=6); inp.pack(fill="x", padx=10, pady=4)
        tk.Label(inp, text="APK:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.re_apk = tk.StringVar(value="(none)")
        tk.Label(inp, textvariable=self.re_apk, bg=PANEL, fg=YELLOW,
                 font=("Consolas", 8), anchor="w").pack(side="left", padx=4, fill="x", expand=True)
        self._btn(inp, "📂 Pick", lambda: self._re_pick(), "G.TButton").pack(side="left", padx=2)
        self._btn(inp, "📱 Pull from device", lambda: self._re_pull(), "B.TButton").pack(side="left", padx=2)

        act = tk.Frame(frame, bg=BG3, pady=4); act.pack(fill="x", padx=10, pady=4)
        tk.Label(act, text="🔬 Inspect:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(act, "📜 Manifest (pretty)", lambda: self._re_manifest(), "G.TButton").pack(side="left", padx=2)
        self._btn(act, "🔡 Strings", lambda: self._re_strings(), "B.TButton").pack(side="left", padx=2)
        self._btn(act, "📦 List files", lambda: self._re_files(), "Y.TButton").pack(side="left", padx=2)
        self._btn(act, "🛠 DEX → Smali", lambda: self._re_dex2smali(), "P.TButton").pack(side="left", padx=2)
        self._btn(act, "📚 Native libs", lambda: self._re_nativelibs(), "O.TButton").pack(side="left", padx=2)
        self._btn(act, "🔑 Cert info", lambda: self._re_cert(), "R.TButton").pack(side="left", padx=2)

        lf, self.re_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _re_pick(self):
        f = filedialog.askopenfilename(filetypes=[("APK", "*.apk")])
        if f:
            self.re_apk.set(f)

    def _re_pull(self):
        pkg = simpledialog.askstring("Pull", "Package on device:", parent=self.root)
        if not pkg:
            return
        out, _, _ = self._adb(["shell", "pm", "path", pkg], timeout=15)
        for line in out.splitlines():
            if line.startswith("package:"):
                remote = line.replace("package:", "").strip()
                local = filedialog.asksaveasfilename(defaultextension=".apk", initialfile=f"{pkg}.apk")
                if local:
                    self._adb(["pull", remote, local], timeout=120)
                    self.re_apk.set(local)
                    self._log(self.re_log, f"📥 {local}\n", GREEN)
                return

    def _re_manifest(self):
        apk = self.re_apk.get()
        if not os.path.exists(apk):
            return
        aapt = shutil.which("aapt") or shutil.which("aapt2")
        if aapt:
            r = subprocess.run([aapt, "dump", "xmltree", apk, "AndroidManifest.xml"],
                                capture_output=True, text=True, timeout=60, creationflags=NO_WINDOW)
            self._show_popup("📜 Manifest", r.stdout or r.stderr)
        else:
            self._log(self.re_log, "❌ aapt not found\n", RED)

    def _re_strings(self):
        apk = self.re_apk.get()
        if not os.path.exists(apk):
            return
        try:
            with zipfile.ZipFile(apk) as z:
                dex_names = [n for n in z.namelist() if n.endswith(".dex")]
                strings = set()
                for dn in dex_names[:3]:
                    data = z.read(dn)
                    for m in re.finditer(rb"[\x20-\x7e]{6,128}", data):
                        s = m.group().decode("ascii", "ignore")
                        if s.isprintable() and not s.isspace():
                            strings.add(s)
                strings = sorted(strings)[:500]
                self._show_popup(f"🔡 {len(strings)} strings (top 500)", "\n".join(strings))
        except Exception as e:
            self._log(self.re_log, f"❌ {e}\n", RED)

    def _re_files(self):
        apk = self.re_apk.get()
        if not os.path.exists(apk):
            return
        try:
            with zipfile.ZipFile(apk) as z:
                names = z.namelist()
                self._show_popup(f"📦 {len(names)} files",
                                  "\n".join(f"{n}  ({z.getinfo(n).file_size} B)" for n in names))
        except Exception as e:
            self._log(self.re_log, f"❌ {e}\n", RED)

    def _re_dex2smali(self):
        apk = self.re_apk.get()
        if not os.path.exists(apk):
            return
        baksmali = shutil.which("baksmali") or shutil.which("baksmali.jar")
        if not baksmali:
            messagebox.showerror("❌",
                                  "baksmali not installed.\n  Linux: sudo apt install dex-tools\n"
                                  "  Or: https://github.com/JesusFreke/smali")
            return
        dest = filedialog.askdirectory(title="Output folder for Smali")
        if not dest:
            return

        def _do():
            self._start_prog()
            cmd = ([baksmali, "d", apk, "-o", dest] if not baksmali.endswith(".jar")
                   else ["java", "-jar", baksmali, "d", apk, "-o", dest])
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=600, creationflags=NO_WINDOW)
            self._log(self.re_log, f"🛠 Smali rc={r.returncode}\n{r.stdout[:500]}{r.stderr[:500]}\n",
                      GREEN if r.returncode == 0 else RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _re_nativelibs(self):
        apk = self.re_apk.get()
        if not os.path.exists(apk):
            return
        try:
            with zipfile.ZipFile(apk) as z:
                libs = [(n, z.getinfo(n).file_size) for n in z.namelist() if n.startswith("lib/")]
                text = "\n".join(f"{n}  ({self._fmt_bytes(s)})" for n, s in libs) or "(no native libs)"
                self._show_popup("📚 Native libs", text)
        except Exception as e:
            self._log(self.re_log, f"❌ {e}\n", RED)

    def _re_cert(self):
        apk = self.re_apk.get()
        if not os.path.exists(apk):
            return
        signer = shutil.which("apksigner")
        if not signer:
            self._log(self.re_log, "❌ apksigner missing\n", RED); return
        r = subprocess.run([signer, "verify", "--print-certs", apk],
                            capture_output=True, text=True, timeout=60, creationflags=NO_WINDOW)
        self._show_popup("🔑 Cert info", r.stdout or r.stderr)
