"""Permission Manager tab — per-app permission load/grant/revoke.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import re
import threading
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, BLUE, GREEN, PURPLE, RED, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class PermissionManagerTabMixin(TabMixinBase):
    """Adds the '🔒 Permissions' tab to MegaADB."""

    def _tab_permission_manager(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔒 Permissions")
        tk.Label(frame, text="🔒 App Permission Manager", bg=BG, fg=PURPLE, font=FONT_BIG).pack(pady=(8,4))

        top = tk.Frame(frame, bg=BG3, padx=10, pady=6)
        top.pack(fill="x", padx=8, pady=4)

        tk.Label(top, text="Package:", bg=BG3, fg=TEXT, font=FONT_B).pack(side="left")
        self.perm_pkg_var = tk.StringVar()
        self.perm_pkg_entry = tk.Entry(top, textvariable=self.perm_pkg_var, width=32,
                                       bg=BG2, fg=TEXT, font=FONT, relief="flat",
                                       insertbackground=GREEN)
        self.perm_pkg_entry.pack(side="left", padx=6)

        for txt, cmd, sty in [
            ("🔍 Load Perms", self._perm_load, "G.TButton"),
            ("✅ Grant", self._perm_grant, "G.TButton"),
            ("❌ Revoke", self._perm_revoke, "R.TButton"),
            ("📋 Pick App", self._perm_pick_app, "B.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=3)

        f2 = tk.Frame(frame, bg=BG)
        f2.pack(fill="both", expand=True, padx=8, pady=4)

        cols = ("Permission", "Status", "Type")
        tf, self.perm_tree = self._make_tree(f2, cols, [320, 100, 100], height=18)
        tf.pack(fill="both", expand=True)

        lf, self.perm_log = self._log_widget(frame)
        lf.pack(fill="x", padx=8, pady=4)

    def _perm_pick_app(self):
        def _do():
            out, _, _ = self._adb(["shell", "pm list packages -3"], timeout=15)
            pkgs = sorted(l.replace("package:", "").strip() for l in out.splitlines() if l.strip())
            if not pkgs:
                self._log(self.perm_log, "❌ No user apps found\n", RED)
                return
            def _pick():
                top = tk.Toplevel(self.root)
                top.title("Pick App")
                top.geometry("420x500")
                top.configure(bg=BG)
                top.attributes("-topmost", True)
                tk.Label(top, text="Select app:", bg=BG, fg=GREEN, font=FONT_B).pack(pady=6)
                lb = tk.Listbox(top, bg=BG2, fg=TEXT, font=FONT, selectbackground=PURPLE,
                                relief="flat", height=22)
                lb.pack(fill="both", expand=True, padx=10, pady=4)
                for p in pkgs:
                    lb.insert("end", p)
                def _sel():
                    sel = lb.curselection()
                    if sel:
                        self.perm_pkg_var.set(pkgs[sel[0]])
                        top.destroy()
                        self._perm_load()
                self._btn(top, "✅ Select", _sel, "G.TButton").pack(pady=6)
            self.root.after(0, _pick)
        threading.Thread(target=_do, daemon=True).start()

    def _perm_load(self):
        pkg = self.perm_pkg_var.get().strip()
        if not pkg:
            messagebox.showwarning("⚠️", "Package name enter karo!", parent=self.root)
            return
        def _do():
            self._start_prog()
            self._log(self.perm_log, f"🔍 Loading permissions for {pkg}...\n", BLUE)
            out, _, rc = self._adb(["shell", f"dumpsys package {pkg} | grep -A1 'granted='"], timeout=20)
            if rc != 0 or not out.strip():
                out, _, _ = self._adb(["shell", f"pm dump {pkg} | grep permission"], timeout=20)
            rows = []
            for line in out.splitlines():
                m = re.search(r'(android\.permission\.\w+|com\.\w+\.permission\.\w+)', line)
                if m:
                    perm = m.group(1)
                    granted = "✅ Granted" if "granted=true" in line else "❌ Denied"
                    ptype = "Dangerous" if any(k in perm for k in ["READ","WRITE","ACCESS","CAMERA","RECORD","CALL","SEND"]) else "Normal"
                    rows.append((perm, granted, ptype))
            def _update():
                self.perm_tree.delete(*self.perm_tree.get_children())
                for row in rows:
                    self.perm_tree.insert("", "end", values=row)
            self.root.after(0, _update)
            self._log(self.perm_log, f"✅ {len(rows)} permissions found\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _perm_grant(self):
        sel = self.perm_tree.selection()
        pkg = self.perm_pkg_var.get().strip()
        if not sel or not pkg:
            return
        perm = self.perm_tree.item(sel[0])["values"][0]
        def _do():
            out, _, rc = self._adb(["shell", f"pm grant {pkg} {perm}"], timeout=10)
            msg = f"✅ Granted: {perm}\n" if rc == 0 else f"❌ Failed: {out.strip()}\n"
            self._log(self.perm_log, msg, SUCCESS if rc == 0 else RED)
            self.root.after(0, self._perm_load)
        threading.Thread(target=_do, daemon=True).start()

    def _perm_revoke(self):
        sel = self.perm_tree.selection()
        pkg = self.perm_pkg_var.get().strip()
        if not sel or not pkg:
            return
        perm = self.perm_tree.item(sel[0])["values"][0]
        def _do():
            out, _, rc = self._adb(["shell", f"pm revoke {pkg} {perm}"], timeout=10)
            msg = f"🔒 Revoked: {perm}\n" if rc == 0 else f"❌ Failed: {out.strip()}\n"
            self._log(self.perm_log, msg, YELLOW if rc == 0 else RED)
            self.root.after(0, self._perm_load)
        threading.Thread(target=_do, daemon=True).start()
