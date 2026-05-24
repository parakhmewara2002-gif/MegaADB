"""APK Builder + Cloner tab — sign/zipalign/clone/extract icon."""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import zipfile
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, BG, BG3, PANEL, BLUE, GREEN, RED, YELLOW, TEXT, SUBTEXT,
    FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class ApkBuilderTabMixin(TabMixinBase):
    """Adds the '🔨 APK Builder' tab to MegaADB."""

    def _tab_apk_builder(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔨 APK Builder")
        tk.Label(frame, text="🔨 APK Builder + Cloner",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Requires: apksigner, zipalign, aapt (in Android SDK build-tools)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        inp = tk.Frame(frame, bg=PANEL, padx=10, pady=6); inp.pack(fill="x", padx=10, pady=4)
        tk.Label(inp, text="Input APK:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.ab_apk_var = tk.StringVar(value="(none)")
        tk.Label(inp, textvariable=self.ab_apk_var, bg=PANEL, fg=YELLOW,
                 font=("Consolas", 8), width=60, anchor="w").pack(side="left", padx=4, fill="x", expand=True)
        self._btn(inp, "📂 Pick", lambda: self._ab_pick(), "G.TButton").pack(side="left", padx=2)

        info = tk.Frame(frame, bg=PANEL, padx=10, pady=6); info.pack(fill="x", padx=10, pady=4)
        self.ab_info_var = tk.StringVar(value="(pick APK)")
        tk.Label(info, textvariable=self.ab_info_var, bg=PANEL, fg=TEXT,
                 font=("Consolas", 9), anchor="w", justify="left").pack(fill="x")

        act = tk.Frame(frame, bg=BG3, pady=4); act.pack(fill="x", padx=10, pady=4)
        tk.Label(act, text="🔨 Operations:", bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(act, "ℹ Info (aapt)", lambda: self._ab_info(), "G.TButton").pack(side="left", padx=2)
        self._btn(act, "✍ Sign", lambda: self._ab_sign(), "B.TButton").pack(side="left", padx=2)
        self._btn(act, "📐 Zipalign", lambda: self._ab_zipalign(), "P.TButton").pack(side="left", padx=2)
        self._btn(act, "🔁 Clone (new pkg name)",
                  lambda: self._ab_clone(), "Y.TButton").pack(side="left", padx=2)
        self._btn(act, "🖼 Extract icon",
                  lambda: self._ab_extract_icon(), "O.TButton").pack(side="left", padx=2)
        self._btn(act, "📦 Install on device",
                  lambda: self._ab_install(), "R.TButton").pack(side="left", padx=2)

        lf, self.ab_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _ab_pick(self):
        f = filedialog.askopenfilename(filetypes=[("APK", "*.apk")])
        if not f:
            return
        self.ab_apk_var.set(f)
        self._ab_info()

    def _ab_info(self):
        apk = self.ab_apk_var.get()
        if not os.path.exists(apk):
            return
        aapt = shutil.which("aapt") or shutil.which("aapt2")

        def _do():
            self._start_prog()
            if aapt:
                r = subprocess.run([aapt, "dump", "badging", apk], capture_output=True, text=True,
                                    timeout=30, creationflags=NO_WINDOW)
                self.ab_info_var.set((r.stdout or r.stderr or "")[:1500])
                self._log(self.ab_log, "ℹ aapt badging done\n", GREEN)
            else:
                try:
                    with zipfile.ZipFile(apk) as z:
                        names = z.namelist()
                        self.ab_info_var.set(
                            f"Size: {self._fmt_bytes(os.path.getsize(apk))}\n"
                            f"Files: {len(names)}\n"
                            f"First: " + ", ".join(names[:10]))
                except Exception as e:
                    self._log(self.ab_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ab_sign(self):
        apk = self.ab_apk_var.get()
        if not os.path.exists(apk):
            messagebox.showwarning("⚠", "Pick APK first"); return
        signer = shutil.which("apksigner")
        if not signer:
            messagebox.showerror("❌", "apksigner not in PATH (Android SDK build-tools)"); return
        ks = os.path.join(_project_root(), "test.keystore")
        if not os.path.exists(ks):
            self._log(self.ab_log, "🔑 Generating test keystore...\n", BLUE)
            kt = shutil.which("keytool")
            if not kt:
                messagebox.showerror("❌", "keytool missing"); return
            subprocess.run([kt, "-genkey", "-v", "-keystore", ks, "-alias", "megaadb",
                            "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
                            "-storepass", "megaadb", "-keypass", "megaadb",
                            "-dname", "CN=MegaADB Test,O=Test,C=IN"],
                            capture_output=True, timeout=60, creationflags=NO_WINDOW)
        out_apk = apk.replace(".apk", "-signed.apk")
        shutil.copy(apk, out_apk)
        r = subprocess.run([signer, "sign", "--ks", ks, "--ks-pass", "pass:megaadb",
                            "--key-pass", "pass:megaadb", out_apk],
                            capture_output=True, text=True, timeout=120, creationflags=NO_WINDOW)
        self._log(self.ab_log, f"✍ Sign rc={r.returncode}\n{r.stdout}{r.stderr}\n",
                  GREEN if r.returncode == 0 else RED)
        if r.returncode == 0:
            self.ab_apk_var.set(out_apk)

    def _ab_zipalign(self):
        apk = self.ab_apk_var.get()
        za = shutil.which("zipalign")
        if not za:
            messagebox.showerror("❌", "zipalign not in PATH"); return
        out_apk = apk.replace(".apk", "-aligned.apk")
        r = subprocess.run([za, "-f", "-v", "4", apk, out_apk],
                            capture_output=True, text=True, timeout=60, creationflags=NO_WINDOW)
        self._log(self.ab_log, f"📐 zipalign rc={r.returncode}\n", GREEN if r.returncode == 0 else RED)
        if r.returncode == 0:
            self.ab_apk_var.set(out_apk)

    def _ab_clone(self):
        apk = self.ab_apk_var.get()
        new_pkg = simpledialog.askstring("Clone", "New package name (e.g. com.foo.cloned):", parent=self.root)
        if not new_pkg:
            return
        apktool = shutil.which("apktool")
        if not apktool:
            messagebox.showerror("❌",
                                  "apktool not installed.\n  Linux: sudo apt install apktool\n  Or: https://apktool.org")
            return

        def _do():
            self._start_prog()
            tmpd = os.path.join(_project_root(), "_apk_clone_tmp")
            shutil.rmtree(tmpd, ignore_errors=True)
            self._log(self.ab_log, "📦 Decoding APK...\n", BLUE)
            subprocess.run([apktool, "d", "-f", apk, "-o", tmpd], capture_output=True,
                            timeout=300, creationflags=NO_WINDOW)
            mani = os.path.join(tmpd, "AndroidManifest.xml")
            try:
                with open(mani, encoding="utf-8") as f:
                    content = f.read()
                old = re.search(r'package="([^"]+)"', content)
                if old:
                    content = content.replace(f'package="{old.group(1)}"', f'package="{new_pkg}"')
                    with open(mani, "w", encoding="utf-8") as f:
                        f.write(content)
                    self._log(self.ab_log, f"✏ {old.group(1)} → {new_pkg}\n", GREEN)
            except Exception as e:
                self._log(self.ab_log, f"❌ manifest patch: {e}\n", RED)
            out_apk = apk.replace(".apk", f"-{new_pkg}.apk")
            r = subprocess.run([apktool, "b", "-f", tmpd, "-o", out_apk],
                                capture_output=True, timeout=300, creationflags=NO_WINDOW)
            self._log(self.ab_log, f"📦 Rebuild rc={r.returncode}\n",
                      GREEN if r.returncode == 0 else RED)
            if r.returncode == 0:
                self.ab_apk_var.set(out_apk)
                self._log(self.ab_log, f"✅ Clone: {out_apk}\n  (sign + zipalign before install)\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ab_extract_icon(self):
        apk = self.ab_apk_var.get()
        if not os.path.exists(apk):
            return
        dest = filedialog.askdirectory(title="Save icon to folder")
        if not dest:
            return
        try:
            with zipfile.ZipFile(apk) as z:
                icons = [n for n in z.namelist()
                          if ("mipmap" in n or "drawable" in n) and n.endswith(".png")]
                icons.sort(key=lambda n: ("xxxhdpi" in n, "xxhdpi" in n, "xhdpi" in n, "hdpi" in n),
                            reverse=True)
                if icons:
                    z.extract(icons[0], dest)
                    self._log(self.ab_log, f"🖼 Extracted: {icons[0]}\n", GREEN)
                else:
                    self._log(self.ab_log, "❌ No icons found\n", RED)
        except Exception as e:
            self._log(self.ab_log, f"❌ {e}\n", RED)

    def _ab_install(self):
        apk = self.ab_apk_var.get()
        if not os.path.exists(apk) or not self._dev():
            messagebox.showwarning("⚠", "Pick APK + connect device"); return
        out, err, rc = self._adb(["install", "-r", apk], timeout=300)
        self._log(self.ab_log, (out + err) + "\n", GREEN if rc == 0 else RED)
