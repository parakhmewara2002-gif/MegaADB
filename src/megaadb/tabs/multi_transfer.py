"""Multi-Phone Direct Transfer tab.

Pull file/folder/APK from one connected device, push to another.
Uses local scratch folder as middleman.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import shutil
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import BG, PANEL, BG3, BLUE, GREEN, RED, FONT_B, FONT_SM, FONT_BIG, SUBTEXT
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class MultiTransferTabMixin(TabMixinBase):
    """Adds the '📲 Multi Transfer' tab to MegaADB."""

    def _tab_multi_transfer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📲 Multi Transfer")
        tk.Label(frame, text="📲 Multi-Phone Direct Transfer",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame,
                 text="2 phones connected → pull from source → push to target. "
                      "Files briefly stored in scratch folder.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        sel = tk.Frame(frame, bg=PANEL, padx=10, pady=6); sel.pack(fill="x", padx=10, pady=4)
        tk.Label(sel, text="Source device:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=4)
        self.mt_src = tk.StringVar()
        self.mt_src_cb = ttk.Combobox(sel, textvariable=self.mt_src, width=20, state="readonly")
        self.mt_src_cb.pack(side="left", padx=2)
        tk.Label(sel, text="Target:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=(12, 4))
        self.mt_dst = tk.StringVar()
        self.mt_dst_cb = ttk.Combobox(sel, textvariable=self.mt_dst, width=20, state="readonly")
        self.mt_dst_cb.pack(side="left", padx=2)
        self._btn(sel, "🔄 Refresh", lambda: self._mt_refresh(), "B.TButton").pack(side="left", padx=4)

        act = tk.Frame(frame, bg=BG3, pady=4); act.pack(fill="x", padx=10, pady=4)
        self._btn(act, "📁 Transfer a file",
                  lambda: self._mt_transfer_file(), "G.TButton").pack(side="left", padx=2)
        self._btn(act, "📂 Transfer a folder",
                  lambda: self._mt_transfer_folder(), "B.TButton").pack(side="left", padx=2)
        self._btn(act, "📦 Transfer an APK (by package)",
                  lambda: self._mt_transfer_apk(), "P.TButton").pack(side="left", padx=2)
        self._btn(act, "📸 Copy all photos",
                  lambda: self._mt_copy_photos(), "Y.TButton").pack(side="left", padx=2)
        self._btn(act, "💬 Copy WhatsApp media",
                  lambda: self._mt_copy_wa(), "O.TButton").pack(side="left", padx=2)

        lf, self.mt_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._mt_refresh()

    def _mt_refresh(self):
        devs = [s for s, st in self._detect_adb_devices() if st == "device"]
        self.mt_src_cb["values"] = devs
        self.mt_dst_cb["values"] = devs
        if devs:
            if not self.mt_src.get() or self.mt_src.get() not in devs:
                self.mt_src.set(devs[0])
            if len(devs) > 1 and (not self.mt_dst.get() or self.mt_dst.get() == self.mt_src.get()):
                self.mt_dst.set(devs[1])
        self._log(self.mt_log, f"🔄 {len(devs)} devices found\n", GREEN)

    def _mt_scratch(self):
        d = os.path.join(_project_root(), "_transfer_scratch")
        os.makedirs(d, exist_ok=True)
        return d

    def _mt_pull(self, dev, remote, local):
        return self._adb(["-s", dev, "pull", remote, local], timeout=600)

    def _mt_push(self, dev, local, remote):
        return self._adb(["-s", dev, "push", local, remote], timeout=600)

    def _mt_transfer_file(self):
        src = self.mt_src.get(); dst = self.mt_dst.get()
        if not src or not dst:
            messagebox.showwarning("⚠", "Need 2 devices"); return
        remote_src = simpledialog.askstring("Source path", f"File on {src}:",
                                             parent=self.root, initialvalue="/sdcard/Download/")
        if not remote_src:
            return
        remote_dst = simpledialog.askstring("Dest path", f"Where on {dst}:",
                                             parent=self.root, initialvalue="/sdcard/Download/")
        if not remote_dst:
            return

        def _do():
            self._start_prog()
            scratch = os.path.join(self._mt_scratch(), os.path.basename(remote_src))
            self._log(self.mt_log, f"📥 Pull from {src}...\n", BLUE)
            self._mt_pull(src, remote_src, scratch)
            self._log(self.mt_log, f"📤 Push to {dst}...\n", BLUE)
            self._mt_push(dst, scratch, remote_dst)
            try:
                os.remove(scratch)
            except Exception:
                pass
            self._log(self.mt_log, "✅ Done\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mt_transfer_folder(self):
        src = self.mt_src.get(); dst = self.mt_dst.get()
        if not src or not dst:
            return
        rs = simpledialog.askstring("Source folder", f"Folder on {src}:",
                                     parent=self.root, initialvalue="/sdcard/DCIM/")
        if not rs:
            return
        rd = simpledialog.askstring("Dest folder", f"On {dst}:",
                                     parent=self.root, initialvalue="/sdcard/DCIM/")
        if not rd:
            return

        def _do():
            self._start_prog()
            scratch = os.path.join(self._mt_scratch(), os.path.basename(rs.rstrip("/")))
            os.makedirs(scratch, exist_ok=True)
            self._log(self.mt_log, f"📥 Pulling {rs} from {src}...\n", BLUE)
            self._mt_pull(src, rs, scratch)
            self._log(self.mt_log, f"📤 Pushing to {dst}...\n", BLUE)
            self._mt_push(dst, scratch, rd)
            shutil.rmtree(scratch, ignore_errors=True)
            self._log(self.mt_log, "✅ Done\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mt_transfer_apk(self):
        src = self.mt_src.get(); dst = self.mt_dst.get()
        if not src or not dst:
            return
        pkg = simpledialog.askstring("Package", f"Package on {src}:", parent=self.root)
        if not pkg:
            return

        def _do():
            self._start_prog()
            out, _, _ = self._adb(["-s", src, "shell", "pm", "path", pkg], timeout=15)
            for line in out.splitlines():
                if line.startswith("package:"):
                    remote = line.replace("package:", "").strip()
                    scratch = os.path.join(self._mt_scratch(), f"{pkg}.apk")
                    self._mt_pull(src, remote, scratch)
                    self._log(self.mt_log, f"📦 Installing on {dst}...\n", BLUE)
                    out2, err2, rc = self._adb(["-s", dst, "install", "-r", scratch], timeout=300)
                    self._log(self.mt_log, (out2 + err2) + "\n", GREEN if rc == 0 else RED)
                    try:
                        os.remove(scratch)
                    except Exception:
                        pass
                    break
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mt_copy_photos(self):
        src = self.mt_src.get(); dst = self.mt_dst.get()
        if not src or not dst:
            return
        if not messagebox.askyesno("📸", "Copy ALL photos from /sdcard/DCIM/ to other device? Can be many GB."):
            return

        def _do():
            scratch = os.path.join(self._mt_scratch(), "DCIM")
            self._start_prog()
            self._mt_pull(src, "/sdcard/DCIM/", scratch)
            self._mt_push(dst, scratch, "/sdcard/")
            shutil.rmtree(scratch, ignore_errors=True)
            self._stop_prog()
            self._log(self.mt_log, "✅ Photos copied\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _mt_copy_wa(self):
        src = self.mt_src.get(); dst = self.mt_dst.get()
        if not src or not dst:
            return

        def _do():
            scratch = os.path.join(self._mt_scratch(), "WhatsApp")
            self._start_prog()
            self._mt_pull(src, "/sdcard/WhatsApp/", scratch)
            self._mt_push(dst, scratch, "/sdcard/")
            shutil.rmtree(scratch, ignore_errors=True)
            self._stop_prog()
            self._log(self.mt_log, "✅ WhatsApp media copied\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()
