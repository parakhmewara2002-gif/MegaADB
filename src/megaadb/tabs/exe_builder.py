"""EXE Builder tab — PyInstaller wrapper + optional code-signing.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, BG2, BG3, PANEL, BLUE, GREEN, PURPLE, SUBTEXT, TEAL, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401

FONT_XL = ("Consolas", 16, "bold")


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class ExeBuilderTabMixin(TabMixinBase):
    """Adds the '🔨 Build EXE' tab to MegaADB."""

    def _tab_exe_builder(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔨 Build EXE")

        hdr = tk.Frame(frame, bg="#0a0018", pady=12)
        hdr.pack(fill="x", padx=6, pady=(6,0))
        tk.Label(hdr, text="🔨  ONE-CLICK SIGNED EXE BUILDER",
                 bg="#0a0018", fg=PURPLE, font=FONT_XL).pack(side="left", padx=16)
        tk.Label(hdr, text="Build · Sign · Deploy",
                 bg="#0a0018", fg=SUBTEXT, font=FONT_B).pack(side="left", padx=6)

        cards_row = tk.Frame(frame, bg=BG)
        cards_row.pack(fill="x", padx=6, pady=8)

        def _status_card(parent, title, icon, var_ref):
            c = tk.Frame(parent, bg=PANEL, padx=14, pady=10,
                         highlightbackground="#1a1a35", highlightthickness=1)
            c.pack(side="left", expand=True, fill="both", padx=4)
            tk.Label(c, text=icon, bg=PANEL, fg=BLUE,
                     font=("Consolas", 22)).pack()
            tk.Label(c, text=title, bg=PANEL, fg=SUBTEXT,
                     font=("Consolas", 7, "bold")).pack()
            lbl = tk.Label(c, textvariable=var_ref,
                           bg=PANEL, fg=GREEN, font=FONT_B)
            lbl.pack(pady=(2, 0))
            return c

        self.exe_py_var    = tk.StringVar(value="Checking…")
        self.exe_pi_var    = tk.StringVar(value="Checking…")
        self.exe_sign_var  = tk.StringVar(value="Checking…")
        _status_card(cards_row, "PYTHON",      "🐍", self.exe_py_var)
        _status_card(cards_row, "PYINSTALLER", "📦", self.exe_pi_var)
        _status_card(cards_row, "CODE-SIGN",   "🔏", self.exe_sign_var)

        opts = tk.Frame(frame, bg=BG2, padx=12, pady=8)
        opts.pack(fill="x", padx=6, pady=4)
        tk.Label(opts, text="▌  BUILD OPTIONS",
                 bg=BG2, fg=BLUE, font=FONT_B).pack(anchor="w", pady=(0,6))

        row1 = tk.Frame(opts, bg=BG2); row1.pack(fill="x", pady=2)
        tk.Label(row1, text="Output name:", bg=BG2, fg=TEXT,
                 font=FONT, width=18, anchor="w").pack(side="left")
        self.exe_name_var = tk.StringVar(value="MegaADB_V7_UGGAMER")
        tk.Entry(row1, textvariable=self.exe_name_var,
                 bg="#080818", fg=TEAL, font=FONT_B, width=28,
                 relief="flat", insertbackground=BLUE).pack(side="left", padx=6, ipady=3)

        row2 = tk.Frame(opts, bg=BG2); row2.pack(fill="x", pady=2)
        tk.Label(row2, text="Icon (.ico) path:", bg=BG2, fg=TEXT,
                 font=FONT, width=18, anchor="w").pack(side="left")
        self.exe_ico_var = tk.StringVar(value="megaadb.ico  (optional)")
        tk.Entry(row2, textvariable=self.exe_ico_var,
                 bg="#080818", fg=SUBTEXT, font=FONT, width=28,
                 relief="flat").pack(side="left", padx=6, ipady=3)
        self._btn(row2, "Browse…", self._exe_browse_ico, "B.TButton").pack(side="left", padx=4)

        row3 = tk.Frame(opts, bg=BG2); row3.pack(fill="x", pady=4)
        self.exe_upx_var    = tk.BooleanVar(value=False)
        self.exe_debug_var  = tk.BooleanVar(value=False)
        self.exe_sign_en    = tk.BooleanVar(value=True)
        self.exe_openssl_var = tk.BooleanVar(value=True)
        for text, var in [
            ("📦 UPX compress (smaller)",   self.exe_upx_var),
            ("🐛 Debug mode",               self.exe_debug_var),
            ("🔏 Code-sign after build",    self.exe_sign_en),
            ("🔑 OpenSSL self-cert",        self.exe_openssl_var),
        ]:
            tk.Checkbutton(row3, text=text, variable=var,
                           bg=BG2, fg=TEXT, font=FONT,
                           selectcolor=BG2,
                           activebackground=BG2).pack(side="left", padx=10)

        sign_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=8)
        sign_frame.pack(fill="x", padx=6, pady=4)
        tk.Label(sign_frame, text="▌  CODE SIGNING OPTIONS",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w", pady=(0,6))

        sr1 = tk.Frame(sign_frame, bg=PANEL); sr1.pack(fill="x", pady=2)
        tk.Label(sr1, text="Cert name (CN):", bg=PANEL, fg=TEXT,
                 font=FONT, width=18, anchor="w").pack(side="left")
        self.exe_cert_cn = tk.StringVar(value="MegaADB UGGAMER")
        tk.Entry(sr1, textvariable=self.exe_cert_cn,
                 bg="#080818", fg=TEAL, font=FONT, width=24,
                 relief="flat", insertbackground=BLUE).pack(side="left", padx=6, ipady=3)

        sr2 = tk.Frame(sign_frame, bg=PANEL); sr2.pack(fill="x", pady=2)
        tk.Label(sr2, text="Cert password:", bg=PANEL, fg=TEXT,
                 font=FONT, width=18, anchor="w").pack(side="left")
        self.exe_cert_pass = tk.StringVar(value="uggamer2025")
        tk.Entry(sr2, textvariable=self.exe_cert_pass, show="•",
                 bg="#080818", fg=TEAL, font=FONT, width=24,
                 relief="flat", insertbackground=BLUE).pack(side="left", padx=6, ipady=3)

        sr3 = tk.Frame(sign_frame, bg=PANEL); sr3.pack(fill="x", pady=2)
        tk.Label(sr3, text="Timestamp URL:", bg=PANEL, fg=TEXT,
                 font=FONT, width=18, anchor="w").pack(side="left")
        self.exe_ts_var = tk.StringVar(value="http://timestamp.digicert.com")
        tk.Entry(sr3, textvariable=self.exe_ts_var,
                 bg="#080818", fg=SUBTEXT, font=FONT, width=40,
                 relief="flat").pack(side="left", padx=6, ipady=3)

        act_row = tk.Frame(frame, bg=BG3, pady=8)
        act_row.pack(fill="x", padx=6)
        for lbl, cmd, sty in [
            ("🔍 Check Deps",       self._exe_check_deps,    "B.TButton"),
            ("📦 Build EXE",        self._exe_build,         "G.TButton"),
            ("🔏 Sign Only",        self._exe_sign_only,     "P.TButton"),
            ("⚡ Build + Sign",     self._exe_build_and_sign,"PK.TButton"),
            ("📂 Open Output Dir",  self._exe_open_dist,     "T.TButton"),
            ("🚀 Launch EXE",       self._exe_launch,        "Y.TButton"),
            ("❌ Clean Build",      self._exe_clean,         "R.TButton"),
        ]:
            self._btn(act_row, lbl, cmd, sty).pack(side="left", padx=3)

        prog_row = tk.Frame(frame, bg=BG); prog_row.pack(fill="x", padx=6, pady=4)
        self.exe_prog_var = tk.StringVar(value="● Ready")
        tk.Label(prog_row, textvariable=self.exe_prog_var,
                 bg=BG, fg=GREEN, font=FONT_B).pack(side="left")
        self.exe_progress = ttk.Progressbar(prog_row, length=340,
                                            maximum=100, value=0,
                                            style="Neon.TProgressbar")
        self.exe_progress.pack(side="left", padx=12)

        tk.Label(frame, text="▌  BUILD LOG",
                 bg=BG, fg=BLUE, font=FONT_B).pack(anchor="w", padx=10, pady=(4,1))
        lf, self.exe_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=6, pady=(0,6))

        self.root.after(1500, self._exe_check_deps_silent)

    # ─── EXE Builder helpers ──────────────────────────────
    def _exe_log_write(self, msg, color=None):
        self._log(self.exe_log, msg)

    def _exe_set_prog(self, msg, pct=0):
        self.root.after(0, lambda: (
            self.exe_prog_var.set(msg),
            self.exe_progress.configure(value=pct)
        ))

    def _exe_browse_ico(self):
        p = filedialog.askopenfilename(
            title="Select icon file",
            filetypes=[("Icon", "*.ico"), ("All", "*.*")])
        if p:
            self.exe_ico_var.set(p)

    def _exe_open_dist(self):
        dist = os.path.join(_project_root(), "dist")
        os.makedirs(dist, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(dist)
        else:
            subprocess.run(["xdg-open", dist], check=False)

    def _exe_launch(self):
        name = self.exe_name_var.get().strip() or "MegaADB_V7_UGGAMER"
        exe  = os.path.join(_project_root(), "dist", f"{name}.exe")
        if os.path.exists(exe):
            subprocess.Popen([exe], creationflags=NO_WINDOW)
            self._exe_log_write(f"🚀 Launched: {exe}\n")
        else:
            messagebox.showwarning("⚠️", f"EXE not found:\n{exe}\nBuild it first!")

    def _exe_clean(self):
        if not messagebox.askyesno("🗑 Clean", "Remove build_temp and dist folders?"): return
        base = _project_root()
        for folder in ["build_temp", "dist"]:
            p = os.path.join(base, folder)
            if os.path.exists(p):
                shutil.rmtree(p, ignore_errors=True)
                self._exe_log_write(f"🗑 Removed: {p}\n")
        self._exe_log_write("✅ Clean complete.\n")

    def _exe_check_deps_silent(self):
        threading.Thread(target=self._exe_deps_thread, args=(True,), daemon=True).start()

    def _exe_check_deps(self):
        threading.Thread(target=self._exe_deps_thread, args=(False,), daemon=True).start()

    def _exe_deps_thread(self, silent=False):
        if not silent:
            self._exe_log_write("\n🔍 Checking build dependencies...\n")

        pv = sys.version.split()[0]
        ok_py = tuple(int(x) for x in pv.split(".")[:2]) >= (3, 9)
        self.root.after(0, lambda: self.exe_py_var.set(
            f"✅ Python {pv}" if ok_py else f"❌ Python {pv} (need 3.9+)"))

        try:
            r = subprocess.run([sys.executable, "-m", "PyInstaller", "--version"],
                               capture_output=True, text=True, timeout=15,
                                   creationflags=NO_WINDOW)
            pi_ver = r.stdout.strip() or r.stderr.strip()
            self.root.after(0, lambda: self.exe_pi_var.set(f"✅ v{pi_ver}"))
            if not silent:
                self._exe_log_write(f"  ✅ PyInstaller {pi_ver}\n")
        except Exception:
            self.root.after(0, lambda: self.exe_pi_var.set("❌ Not installed"))
            if not silent:
                self._exe_log_write("  ❌ PyInstaller missing — will auto-install\n")

        sign_status = "❌ None found"
        for tool in ["signtool", "openssl", "osslsigncode"]:
            r = subprocess.run(
                ["where" if sys.platform == "win32" else "which", tool],
                capture_output=True, text=True, timeout=8,
                    creationflags=NO_WINDOW)
            if r.returncode == 0:
                path = r.stdout.strip().splitlines()[0]
                sign_status = f"✅ {tool}"
                if not silent:
                    self._exe_log_write(f"  ✅ {tool}: {path}\n")
                break
        self.root.after(0, lambda s=sign_status: self.exe_sign_var.set(s))

        if not silent:
            self._exe_log_write("\n✅ Dependency check complete.\n")

    def _exe_install_pyinstaller(self):
        self._exe_log_write("  📦 Installing PyInstaller...\n")
        r = subprocess.run(
            [sys.executable, "-m", "pip", "install", "pyinstaller",
             "--upgrade", "--quiet", "--break-system-packages"],
            capture_output=True, text=True, timeout=120,
                creationflags=NO_WINDOW)
        if r.returncode == 0:
            self._exe_log_write("  ✅ PyInstaller installed!\n")
            return True
        else:
            self._exe_log_write(f"  ❌ Install failed: {r.stderr[:200]}\n")
            return False

    def _exe_build(self):
        threading.Thread(target=self._exe_build_thread,
                         args=(False,), daemon=True).start()

    def _exe_build_and_sign(self):
        threading.Thread(target=self._exe_build_thread,
                         args=(True,), daemon=True).start()

    def _exe_build_thread(self, sign_after=False):
        self._exe_set_prog("⏳ Preparing build...", 5)
        base    = _project_root()
        script  = os.path.join(base, "MegaADB_V6_UGGAMER.py")
        if not os.path.exists(script):
            script = getattr(sys.modules.get("__main__"), "__file__", "")

        name    = self.exe_name_var.get().strip() or "MegaADB_V7_UGGAMER"
        ico_raw = self.exe_ico_var.get().strip()
        ico     = ico_raw if os.path.exists(ico_raw) else ""
        dist    = os.path.join(base, "dist")
        work    = os.path.join(base, "build_temp")
        os.makedirs(dist, exist_ok=True)
        os.makedirs(work, exist_ok=True)

        self._exe_log_write(f"\n⚡ BUILD STARTED: {name}\n")
        self._exe_log_write(f"  Script : {script}\n")
        self._exe_log_write(f"  Output : {os.path.join(dist, name)}.exe\n")
        if ico:
            self._exe_log_write(f"  Icon   : {ico}\n")
        self._exe_log_write("─" * 60 + "\n")

        r = subprocess.run([sys.executable, "-m", "PyInstaller", "--version"],
                           capture_output=True, text=True, timeout=10,
                               creationflags=NO_WINDOW)
        if r.returncode != 0:
            if not self._exe_install_pyinstaller():
                self._exe_set_prog("❌ PyInstaller missing", 0)
                return

        self._exe_set_prog("🔨 Building EXE (this takes 3-5 min)...", 15)

        cmd = [
            sys.executable, "-m", "PyInstaller",
            "--onefile", "--windowed",
            "--name", name,
            "--hidden-import", "tkinter",
            "--hidden-import", "tkinter.ttk",
            "--hidden-import", "tkinter.messagebox",
            "--hidden-import", "tkinter.filedialog",
            "--hidden-import", "tkinter.simpledialog",
            "--hidden-import", "tkinter.scrolledtext",
            "--hidden-import", "tkinter.font",
            "--hidden-import", "urllib.request",
            "--hidden-import", "urllib.error",
            "--hidden-import", "urllib.parse",
            "--hidden-import", "json",
            "--hidden-import", "webbrowser",
            "--hidden-import", "zipfile",
            "--hidden-import", "threading",
            "--hidden-import", "http.server",
            "--hidden-import", "csv",
            "--hidden-import", "socket",
            "--hidden-import", "importlib",
            "--hidden-import", "importlib.util",
            "--hidden-import", "pathlib",
            "--hidden-import", "datetime",
            "--hidden-import", "re",
            "--collect-all", "tkinter",
            "--distpath", dist,
            "--workpath", work,
            "--specpath", work,
            "--clean", "--noconfirm",
        ]
        if ico:
            cmd += ["--icon", ico]
        if self.exe_debug_var.get():
            cmd.append("--debug=all")
        cmd.append(script)

        try:
            proc = subprocess.Popen(cmd,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True,
                creationflags=NO_WINDOW)
            pct = 15
            for line in proc.stdout:
                self._exe_log_write(line)
                if pct < 85: pct += 0.8
                self._exe_set_prog(f"🔨 Building... {int(pct)}%", int(pct))
            proc.wait()
            rc = proc.returncode
        except Exception as ex:
            self._exe_log_write(f"❌ Build error: {ex}\n")
            self._exe_set_prog("❌ Build error", 0)
            return

        exe_path = os.path.join(dist, f"{name}.exe")
        if rc == 0 and os.path.exists(exe_path):
            size_mb = os.path.getsize(exe_path) / 1_048_576
            self._exe_log_write(f"\n✅ BUILD SUCCESS!\n")
            self._exe_log_write(f"  File : {exe_path}\n")
            self._exe_log_write(f"  Size : {size_mb:.1f} MB\n")
            self._exe_set_prog(f"✅ Built: {name}.exe  ({size_mb:.1f} MB)", 90)
            if sign_after and self.exe_sign_en.get():
                self._exe_sign_thread(exe_path)
            else:
                self._exe_set_prog(f"✅ Done! {name}.exe", 100)
                self.root.after(0, lambda p=exe_path:
                    messagebox.showinfo("✅ Build Complete",
                        f"EXE built successfully!\n\n{p}\n\n"
                        f"Size: {size_mb:.1f} MB\n\n"
                        "Note: Antivirus may flag PyInstaller EXEs as false positive.\n"
                        "Right-click > Properties > Unblock if SmartScreen blocks."))
        else:
            self._exe_log_write(f"\n❌ BUILD FAILED (exit code {rc})\n")
            self._exe_set_prog(f"❌ Build failed (code {rc})", 0)

    def _exe_sign_only(self):
        name = self.exe_name_var.get().strip() or "MegaADB_V7_UGGAMER"
        exe  = os.path.join(_project_root(), "dist", f"{name}.exe")
        if not os.path.exists(exe):
            messagebox.showwarning("⚠️", f"EXE not found: {exe}\nBuild it first!")
            return
        threading.Thread(target=self._exe_sign_thread,
                         args=(exe,), daemon=True).start()

    def _exe_sign_thread(self, exe_path):
        self._exe_set_prog("🔏 Signing EXE...", 92)
        self._exe_log_write("\n🔏 CODE SIGNING...\n")

        base     = _project_root()
        cert_dir = os.path.join(base, "cert")
        os.makedirs(cert_dir, exist_ok=True)

        cn       = self.exe_cert_cn.get().strip()   or "MegaADB UGGAMER"
        password = self.exe_cert_pass.get().strip() or "uggamer2025"
        pfx_path = os.path.join(cert_dir, "megaadb.pfx")
        ts_url   = self.exe_ts_var.get().strip()

        signed = False

        if self.exe_openssl_var.get():
            r_ossl = subprocess.run(
                ["where" if sys.platform=="win32" else "which", "openssl"],
                capture_output=True, text=True, timeout=8,
                    creationflags=NO_WINDOW)
            has_openssl = r_ossl.returncode == 0

            if has_openssl:
                self._exe_log_write("  🔑 Generating self-signed certificate (OpenSSL)...\n")
                key_pem  = os.path.join(cert_dir, "key.pem")
                cert_pem = os.path.join(cert_dir, "cert.pem")

                r1 = subprocess.run([
                    "openssl", "req", "-x509", "-newkey", "rsa:2048",
                    "-keyout", key_pem, "-out", cert_pem,
                    "-days", "3650", "-nodes",
                    "-subj", f"/CN={cn}/O=UGGAMER/C=US"
                ], capture_output=True, text=True, timeout=60,
                    creationflags=NO_WINDOW)

                r2 = subprocess.run([
                    "openssl", "pkcs12", "-export",
                    "-out", pfx_path,
                    "-inkey", key_pem,
                    "-in", cert_pem,
                    "-passout", f"pass:{password}"
                ], capture_output=True, text=True, timeout=30,
                    creationflags=NO_WINDOW)

                if r2.returncode == 0:
                    self._exe_log_write(f"  ✅ Certificate created: {pfx_path}\n")
                else:
                    self._exe_log_write(f"  ⚠️  PFX export issue: {r2.stderr[:100]}\n")

        r_st = subprocess.run(
            ["where", "signtool"] if sys.platform == "win32" else ["which", "signtool"],
            capture_output=True, text=True, timeout=8,
                creationflags=NO_WINDOW)
        if r_st.returncode == 0 and os.path.exists(pfx_path):
            self._exe_log_write("  🔏 Signing with signtool...\n")
            st_cmd = [
                "signtool", "sign",
                "/f", pfx_path,
                "/p", password,
                "/fd", "SHA256",
                "/d", "MegaADB Explorer by UGGAMER",
            ]
            if ts_url:
                st_cmd += ["/tr", ts_url, "/td", "SHA256"]
            st_cmd.append(exe_path)
            r = subprocess.run(st_cmd, capture_output=True, text=True, timeout=60,
                creationflags=NO_WINDOW)
            if r.returncode == 0:
                self._exe_log_write("  ✅ Signed with signtool!\n")
                signed = True
            else:
                self._exe_log_write(f"  ⚠️  signtool: {r.stdout.strip() or r.stderr.strip()[:150]}\n")

        if not signed:
            r_oss = subprocess.run(
                ["where" if sys.platform=="win32" else "which", "osslsigncode"],
                capture_output=True, text=True, timeout=8,
                    creationflags=NO_WINDOW)
            if r_oss.returncode == 0 and os.path.exists(pfx_path):
                signed_path = exe_path.replace(".exe", "_signed.exe")
                self._exe_log_write("  🔏 Signing with osslsigncode...\n")
                r = subprocess.run([
                    "osslsigncode", "sign",
                    "-pkcs12", pfx_path,
                    "-pass", password,
                    "-n", "MegaADB Explorer",
                    "-in", exe_path,
                    "-out", signed_path
                ], capture_output=True, text=True, timeout=60,
                    creationflags=NO_WINDOW)
                if r.returncode == 0:
                    self._exe_log_write(f"  ✅ Signed: {signed_path}\n")
                    signed = True
                    exe_path = signed_path
                else:
                    self._exe_log_write(f"  ⚠️  osslsigncode failed: {r.stderr[:100]}\n")

        if signed:
            self._exe_set_prog("✅ Build + Sign complete!", 100)
            self._exe_log_write("\n✅ SIGNING COMPLETE!\n")
            self._exe_log_write(f"  EXE: {exe_path}\n")
            self.root.after(0, lambda p=exe_path:
                messagebox.showinfo("✅ Signed!",
                    f"EXE signed successfully!\n\n{p}\n\n"
                    "NOTE: Self-signed cert = 'Unknown Publisher'\n"
                    "NOT flagged as malware — just unrecognised cert.\n\n"
                    "To suppress SmartScreen:\n"
                    "  Right-click EXE > Properties > Unblock > OK"))
        else:
            self._exe_set_prog("⚠️  Built (unsigned — no signing tools)", 100)
            self._exe_log_write("\n⚠️  No signing tools found.\n")
            self._exe_log_write("  Install options:\n")
            self._exe_log_write("   A) Windows SDK: developer.microsoft.com/windows/downloads/sdk-archive\n")
            self._exe_log_write("   B) OpenSSL: slproweb.com/products/Win32OpenSSL.html\n")
            self._exe_log_write("   C) Use EXE unsigned (right-click > Properties > Unblock)\n")
            self.root.after(0, lambda:
                messagebox.showinfo("✅ Built (Unsigned)",
                    f"EXE built successfully but not signed.\n\n{exe_path}\n\n"
                    "To use: Right-click > Properties > Unblock > OK"))
