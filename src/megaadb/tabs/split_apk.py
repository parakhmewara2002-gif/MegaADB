"""Split APK / XAPK / APKM / APKS bundle installer tab.

Auto-detects format, extracts splits, runs `adb install-multiple`, pushes
OBB files to the right location.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import threading
import tkinter as tk
import zipfile
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG3, PANEL, BG, BLUE, GREEN, RED, YELLOW, TEXT, SUBTEXT,
    FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    base = os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()
    return base


class SplitApkTabMixin(TabMixinBase):
    """Adds the '📦 Split APK' tab to MegaADB."""

    def _tab_split_apk(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📦 Split APK")

        tk.Label(frame, text="📦 Split APK / XAPK / APKM / APKS Installer",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Premium app bundles install karo (split APKs + OBB + assets)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        inp = tk.Frame(frame, bg=PANEL, padx=10, pady=8); inp.pack(fill="x", padx=10, pady=4)
        tk.Label(inp, text="Bundle file:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.sa_bundle = tk.StringVar(value="(none)")
        tk.Label(inp, textvariable=self.sa_bundle, bg=PANEL, fg=YELLOW,
                 font=("Consolas", 8), anchor="w").pack(side="left", padx=4, fill="x", expand=True)
        self._btn(inp, "📂 Pick", lambda: self._sa_pick(), "G.TButton").pack(side="left", padx=2)

        info = tk.Frame(frame, bg=PANEL, padx=10, pady=6); info.pack(fill="x", padx=10, pady=4)
        self.sa_info = tk.StringVar(value="(pick bundle)")
        tk.Label(info, textvariable=self.sa_info, bg=PANEL, fg=TEXT,
                 font=("Consolas", 9), anchor="w", justify="left",
                 wraplength=900).pack(fill="x")

        act = tk.Frame(frame, bg=BG3, pady=4); act.pack(fill="x", padx=10, pady=4)
        self._btn(act, "🔍 Inspect bundle", lambda: self._sa_inspect(), "B.TButton").pack(side="left", padx=2)
        self._btn(act, "📤 Extract only", lambda: self._sa_extract_only(), "P.TButton").pack(side="left", padx=2)
        self._btn(act, "🔥 INSTALL bundle", lambda: self._sa_install(), "R.TButton").pack(side="left", padx=2)
        self._btn(act, "📂 Install splits from folder",
                  lambda: self._sa_install_folder(), "Y.TButton").pack(side="left", padx=2)
        self._btn(act, "📖 Format guide", lambda: self._sa_guide(), "G.TButton").pack(side="left", padx=2)

        lf, self.sa_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _sa_pick(self):
        f = filedialog.askopenfilename(
            filetypes=[("Bundles", "*.apks *.xapk *.apkm *.apk"), ("All", "*.*")])
        if not f:
            return
        self.sa_bundle.set(f)
        self._sa_inspect()

    def _sa_inspect(self):
        f = self.sa_bundle.get()
        if not os.path.exists(f):
            return

        def _do():
            try:
                size = self._fmt_bytes(os.path.getsize(f))
                ext = os.path.splitext(f)[1].lower()
                with zipfile.ZipFile(f) as z:
                    names = z.namelist()
                    apks = [n for n in names if n.endswith(".apk")]
                    obbs = [n for n in names if "obb" in n.lower() and n.endswith(".obb")]
                    manifest_files = [n for n in names if n in ("manifest.json", "info.json")]
                pkg_name = ver = "?"
                with zipfile.ZipFile(f) as z:
                    for mf in manifest_files:
                        try:
                            data = z.read(mf).decode("utf-8", errors="replace")
                            m = json.loads(data)
                            pkg_name = m.get("package_name") or m.get("pkg") or m.get("packageName") or pkg_name
                            ver = str(m.get("version") or m.get("versionName") or ver)
                        except Exception:
                            pass
                txt = (f"📦 Format: {ext.upper()}\n"
                       f"📏 Size: {size}\n"
                       f"📂 Contains: {len(apks)} APK(s), {len(obbs)} OBB(s)\n"
                       f"🏷 Package: {pkg_name}\n"
                       f"🔢 Version: {ver}\n"
                       f"📜 APKs: {', '.join(apks[:10])}{'...' if len(apks) > 10 else ''}\n"
                       f"💾 OBBs: {', '.join(obbs[:5])}{'...' if len(obbs) > 5 else ''}\n")
                self.sa_info.set(txt)
                self._sa_meta = {"pkg": pkg_name, "apks": apks, "obbs": obbs, "ver": ver}
                self._log(self.sa_log, "🔍 " + txt + "\n", BLUE)
            except Exception as e:
                self._log(self.sa_log, f"❌ {e}\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _sa_extract_only(self):
        f = self.sa_bundle.get()
        if not os.path.exists(f):
            return
        dest = filedialog.askdirectory(title="Extract to")
        if not dest:
            return

        def _do():
            self._start_prog()
            try:
                with zipfile.ZipFile(f) as z:
                    z.extractall(dest)
                self._log(self.sa_log, f"📤 Extracted to {dest}\n", GREEN)
            except Exception as e:
                self._log(self.sa_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sa_install(self):
        f = self.sa_bundle.get()
        if not os.path.exists(f):
            messagebox.showwarning("⚠", "Pick bundle"); return
        if not self._dev():
            messagebox.showwarning("📱", "No device"); return

        def _do():
            self._start_prog()
            self._log(self.sa_log, "📥 Extracting bundle...\n", BLUE)
            tmpd = os.path.join(_project_root(), "_split_apk_tmp")
            shutil.rmtree(tmpd, ignore_errors=True); os.makedirs(tmpd)
            try:
                with zipfile.ZipFile(f) as z:
                    z.extractall(tmpd)
            except Exception as e:
                self._log(self.sa_log, f"❌ Extract: {e}\n", RED)
                self._stop_prog(); return
            apks = []
            for root, _, files in os.walk(tmpd):
                for name in files:
                    if name.endswith(".apk"):
                        apks.append(os.path.join(root, name))
            if not apks:
                self._log(self.sa_log, "❌ No APKs found\n", RED)
                self._stop_prog(); return
            self._log(self.sa_log, f"📦 Installing {len(apks)} APK(s) via install-multiple...\n", BLUE)
            out, err, rc = self._adb(["install-multiple", "-r", "-g"] + apks, timeout=600)
            self._log(self.sa_log, (out + err) + "\n", GREEN if rc == 0 else RED)
            obbs = []
            for root, _, files in os.walk(tmpd):
                for name in files:
                    if name.endswith(".obb"):
                        obbs.append(os.path.join(root, name))
            if obbs and rc == 0:
                pkg = getattr(self, "_sa_meta", {}).get("pkg") or "?"
                if pkg != "?":
                    obb_dir = f"/sdcard/Android/obb/{pkg}/"
                    self._adb(["shell", "mkdir", "-p", obb_dir], timeout=10)
                    for obb in obbs:
                        self._log(self.sa_log, f"📂 Push OBB: {os.path.basename(obb)}\n", BLUE)
                        self._adb(["push", obb, obb_dir], timeout=600)
                    self._log(self.sa_log, f"✅ Pushed {len(obbs)} OBB to {obb_dir}\n", GREEN)
                else:
                    self._log(self.sa_log, "⚠ Can't auto-push OBB (package name unknown)\n", YELLOW)
            shutil.rmtree(tmpd, ignore_errors=True)
            self._log(self.sa_log, "✅ Install complete\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sa_install_folder(self):
        d = filedialog.askdirectory(title="Folder with .apk splits")
        if not d:
            return
        apks = [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".apk")]
        if not apks:
            messagebox.showwarning("⚠", "No .apk in folder"); return

        def _do():
            self._start_prog()
            self._log(self.sa_log, f"📦 install-multiple {len(apks)} files...\n", BLUE)
            out, err, rc = self._adb(["install-multiple", "-r", "-g"] + apks, timeout=600)
            self._log(self.sa_log, (out + err) + "\n", GREEN if rc == 0 else RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sa_guide(self):
        guide = """📖 Split APK Formats Guide
═══════════════════════════════════

🔸 Android App Bundle (.aab) — Google Play distributable
  Cannot install directly; needs splitting via bundletool
  bundletool build-apks --bundle=app.aab --output=app.apks

🔸 APKS (.apks) — bundletool output ZIP
  Contains base + config splits + metadata
  Install: bundletool install-apks OR install-multiple

🔸 XAPK (.xapk) — APKPure / similar format
  ZIP with: base.apk + config.* APKs + .obb assets + manifest.json
  Auto-installer apps handle this

🔸 APKM (.apkm) — APKMirror format
  Similar to XAPK; ZIP with multiple .apk + info.json

🔸 Splits required for ABI/density/locale:
  base.apk           — main code
  split_config.armeabi_v7a.apk — ARM 32-bit
  split_config.arm64_v8a.apk   — ARM 64-bit
  split_config.x86_64.apk      — x86
  split_config.xxhdpi.apk      — high density
  split_config.en.apk          — English strings

🔸 OBB files (expansion):
  Pushed to /sdcard/Android/obb/<package>/
  Format: main.<version>.<package>.obb or patch.<version>.<package>.obb

🔸 Why split?
  Reduces install size — only device-specific code/assets installed
  Required by Google Play since 2021

🔸 ADB install-multiple syntax:
  adb install-multiple -r -g base.apk split1.apk split2.apk ...
  -r = replace existing
  -g = grant all permissions
"""
        self._show_popup("📖 Split APK Guide", guide)
