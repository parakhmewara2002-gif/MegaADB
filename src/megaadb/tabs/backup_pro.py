"""Backup Pro tab — per-app encrypted backups with optional rclone cloud upload."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from datetime import datetime
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, BG, BG3, PANEL, ENTRY_BG, BLUE, GREEN, RED, YELLOW, TEXT, SUBTEXT,
    FONT, FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class BackupProTabMixin(TabMixinBase):
    """Adds the '📥 Backup Pro' tab to MegaADB."""

    def _tab_backup_pro(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📥 Backup Pro")
        tk.Label(frame, text="📥 Backup Pro — Per-app encrypted backups",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Per-app: APK + /data + permissions. Optional encrypt + rclone upload.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        cfg = tk.Frame(frame, bg=PANEL, padx=10, pady=8); cfg.pack(fill="x", padx=10, pady=4)
        self.bp_dest = tk.StringVar(value=os.path.join(_project_root(), "backups"))
        self.bp_encrypt = tk.BooleanVar(value=True)
        self.bp_apk = tk.BooleanVar(value=True)
        self.bp_data = tk.BooleanVar(value=True)
        self.bp_obb = tk.BooleanVar(value=True)
        self.bp_pass = tk.StringVar()
        self.bp_cloud = tk.StringVar(value="")

        r = tk.Frame(cfg, bg=PANEL); r.pack(fill="x", pady=2)
        tk.Label(r, text="Dest folder:", bg=PANEL, fg=TEXT, font=FONT, width=14).pack(side="left")
        tk.Entry(r, textvariable=self.bp_dest, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=50).pack(side="left", padx=4, fill="x", expand=True)
        self._btn(r, "📂",
                  lambda: self.bp_dest.set(filedialog.askdirectory() or self.bp_dest.get()),
                  "B.TButton").pack(side="left")

        opts = tk.Frame(cfg, bg=PANEL); opts.pack(fill="x", pady=4)
        for label, var in (("📦 Include APK", self.bp_apk),
                            ("🗄 Include /data", self.bp_data),
                            ("🎮 Include OBB", self.bp_obb),
                            ("🔒 Encrypt (AES)", self.bp_encrypt)):
            tk.Checkbutton(opts, text=label, variable=var,
                           bg=PANEL, fg=TEXT, selectcolor=PANEL,
                           activebackground=PANEL, font=FONT).pack(side="left", padx=4)
        pwr = tk.Frame(cfg, bg=PANEL); pwr.pack(fill="x", pady=2)
        tk.Label(pwr, text="Password:", bg=PANEL, fg=TEXT, font=FONT, width=14).pack(side="left")
        tk.Entry(pwr, textvariable=self.bp_pass, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=30, show="*").pack(side="left", padx=4)
        tk.Label(pwr, text="rclone remote (optional):", bg=PANEL, fg=TEXT,
                 font=FONT).pack(side="left", padx=8)
        tk.Entry(pwr, textvariable=self.bp_cloud, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=20).pack(side="left", padx=2)

        act = tk.Frame(frame, bg=BG3, pady=4); act.pack(fill="x", padx=10, pady=4)
        self._btn(act, "📦 Backup single pkg",
                  lambda: self._bp_backup_single(), "G.TButton").pack(side="left", padx=2)
        self._btn(act, "🌐 Backup ALL user apps",
                  lambda: self._bp_backup_all(), "R.TButton").pack(side="left", padx=2)
        self._btn(act, "📥 Restore", lambda: self._bp_restore(), "P.TButton").pack(side="left", padx=2)
        self._btn(act, "📅 Schedule daily",
                  lambda: self._bp_schedule(), "Y.TButton").pack(side="left", padx=2)
        self._btn(act, "📂 Open backup folder",
                  lambda: self._bp_open(), "B.TButton").pack(side="left", padx=2)

        lf, self.bp_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _bp_encrypt_file(self, src, dst, password):
        try:
            from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
            from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
            from cryptography.hazmat.primitives import hashes
            salt = os.urandom(16); iv = os.urandom(16)
            kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=100000)
            key = kdf.derive(password.encode())
            cipher = Cipher(algorithms.AES(key), modes.CTR(iv))
            enc = cipher.encryptor()
            with open(src, "rb") as fi, open(dst, "wb") as fo:
                fo.write(b"MEGAENC1" + salt + iv)
                while chunk := fi.read(65536):
                    fo.write(enc.update(chunk))
                fo.write(enc.finalize())
            return True
        except ImportError:
            self._log(self.bp_log,
                      "⚠ cryptography lib missing — saving unencrypted. Install: pip install cryptography\n",
                      YELLOW)
            shutil.copy(src, dst)
            return False
        except Exception as e:
            self._log(self.bp_log, f"❌ encrypt: {e}\n", RED)
            return False

    def _bp_backup_pkg(self, pkg, dest_dir):
        os.makedirs(dest_dir, exist_ok=True)
        if self.bp_apk.get():
            out, _, _ = self._adb(["shell", "pm", "path", pkg], timeout=15)
            for line in out.splitlines():
                if line.startswith("package:"):
                    remote = line.replace("package:", "").strip()
                    local = os.path.join(dest_dir, "base.apk")
                    self._adb(["pull", remote, local], timeout=120)
                    break
        if self.bp_data.get():
            tmp = f"/sdcard/_bp_{pkg}.tar"
            self._adb(["shell", "su", "-c", f"cd /data/data/{pkg} && tar cf {tmp} . 2>/dev/null"], timeout=300)
            local_tar = os.path.join(dest_dir, "data.tar")
            self._adb(["pull", tmp, local_tar], timeout=600)
            self._adb(["shell", "rm", tmp], timeout=5)
            if self.bp_encrypt.get() and self.bp_pass.get():
                enc = local_tar + ".aes"
                if self._bp_encrypt_file(local_tar, enc, self.bp_pass.get()):
                    os.remove(local_tar)
        if self.bp_obb.get():
            tmp = f"/sdcard/_bp_obb_{pkg}.tar"
            self._adb(["shell", "su", "-c", f"cd /sdcard/Android/obb/{pkg} && tar cf {tmp} . 2>/dev/null"],
                       timeout=300)
            local_obb = os.path.join(dest_dir, "obb.tar")
            self._adb(["pull", tmp, local_obb], timeout=600)
            self._adb(["shell", "rm", tmp], timeout=5)
        out, _, _ = self._adb(["shell", "dumpsys", "package", pkg], timeout=15)
        with open(os.path.join(dest_dir, "manifest.txt"), "w", encoding="utf-8") as f:
            f.write(out[:50000])

    def _bp_backup_single(self):
        pkg = simpledialog.askstring("Backup", "Package name:", parent=self.root)
        if not pkg:
            return
        if self.bp_encrypt.get() and not self.bp_pass.get():
            messagebox.showwarning("⚠", "Set password for encryption"); return

        def _do():
            self._start_prog()
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            dest = os.path.join(self.bp_dest.get(), f"{pkg}_{ts}")
            self._log(self.bp_log, f"📦 Backup {pkg} → {dest}\n", BLUE)
            self._bp_backup_pkg(pkg, dest)
            self._log(self.bp_log, "✅ Done\n", GREEN)
            if self.bp_cloud.get().strip() and shutil.which("rclone"):
                subprocess.Popen(["rclone", "copy", "-P", dest, self.bp_cloud.get()],
                                  creationflags=NO_WINDOW)
                self._log(self.bp_log, f"☁ Uploading to {self.bp_cloud.get()}...\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bp_backup_all(self):
        if not messagebox.askyesno("⚠", "Backup ALL user apps? Can take 30+ min."):
            return

        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell", "pm", "list", "packages", "-3"], timeout=15)
            pkgs = [ln.replace("package:", "").strip() for ln in out.splitlines() if ln.strip()]
            for i, pkg in enumerate(pkgs, 1):
                self._log(self.bp_log, f"[{i}/{len(pkgs)}] {pkg}\n", BLUE)
                ts = datetime.now().strftime("%Y%m%d")
                dest = os.path.join(self.bp_dest.get(), ts, pkg)
                try:
                    self._bp_backup_pkg(pkg, dest)
                except Exception as e:
                    self._log(self.bp_log, f"  ❌ {e}\n", RED)
            self._log(self.bp_log, "✅ All done\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _bp_restore(self):
        d = filedialog.askdirectory(title="Backup folder")
        if not d:
            return
        apk = os.path.join(d, "base.apk")
        if os.path.exists(apk):
            self._adb(["install", "-r", apk], timeout=300)
            self._log(self.bp_log, "📦 APK installed\n", GREEN)
        data_tar = os.path.join(d, "data.tar")
        if os.path.exists(data_tar):
            pkg = os.path.basename(d).split("_")[0]
            tmp = "/sdcard/_restore.tar"
            self._adb(["push", data_tar, tmp], timeout=600)
            self._adb(["shell", "su", "-c", f"cd /data/data/{pkg} && tar xf {tmp}"], timeout=300)
            self._adb(["shell", "rm", tmp], timeout=5)
            self._log(self.bp_log, "🗄 /data restored\n", GREEN)

    def _bp_schedule(self):
        messagebox.showinfo("📅 Schedule",
            "Use OS cron / Task Scheduler:\n\n"
            f"Linux/macOS:\n  0 2 * * * cd '{_project_root()}' && python3 MegaADB_V7_ULTRA_PRO.py --backup-all\n\n"
            "Windows: Task Scheduler → New task → Daily 2 AM\n"
            "(CLI mode arg parsing needs to be added separately)")

    def _bp_open(self):
        d = self.bp_dest.get()
        os.makedirs(d, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(d)
            elif sys.platform == "darwin":
                subprocess.Popen(["open", d])
            else:
                subprocess.Popen(["xdg-open", d])
        except Exception:
            pass
