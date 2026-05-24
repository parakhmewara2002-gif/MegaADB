"""Security tab — lock screen, encryption, SELinux, permissions.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import BG3, TEXT
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class SecurityTabMixin(TabMixinBase):
    """Adds the '🔐 Security' tab to MegaADB."""

    def _tab_security(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔐 Security")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("🔄 Refresh", self._load_security_info, "B.TButton"),
            ("🔓 Disable Lock", self._disable_lock_screen, "R.TButton"),
            ("🔑 Set PIN", self._set_pin, "TButton"),
            ("🧹 Clear PIN", self._clear_pin, "Y.TButton"),
            ("🔐 Encryption Info", self._encryption_info, "TButton"),
            ("👁 Show Passwords", self._toggle_passwords, "O.TButton"),
            ("🛡 SELinux Status", self._selinux_status, "TButton"),
            ("📜 Permissions", self._list_permissions, "TButton"),
            ("🔓 Grant Permission", self._grant_permission, "G.TButton"),
            ("🔒 Revoke Permission", self._revoke_permission, "R.TButton"),
            ("📋 Perm Audit", self._permission_audit_report, "O.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=2)

        self.sec_text = scrolledtext.ScrolledText(frame, bg="#07070f", fg=TEXT, font=("Consolas",9),
                                                  relief="flat", state="disabled")
        self.sec_text.pack(fill="both", expand=True, padx=4, pady=4)

    # ─────────────────────────────────────────
    #  SECURITY helpers
    # ─────────────────────────────────────────
    def _load_security_info(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._set_text(self.sec_text,
                "\n".join([self._shell(c)[0] for c in [
                    "getprop ro.crypto.state",
                    "getprop ro.crypto.type",
                    "getprop persist.sys.usb.config",
                    "dumpsys deviceidle | head -20",
                    "settings get global development_settings_enabled",
                    "settings get global adb_enabled",
                ]])
            )
        threading.Thread(target=_do, daemon=True).start()

    def _disable_lock_screen(self):
        if messagebox.askyesno("⚠ Security","Disable lock screen? (swipe only)"):
            self._shell("settings put global lockscreen.disabled 1")
            messagebox.showinfo("✅","Lock screen disabled! Restart required.")

    def _set_pin(self):
        pin = simpledialog.askstring("Set PIN","Enter new PIN (4-6 digits):", parent=self.root, show="*")
        if pin:
            messagebox.showinfo("ℹ","PIN change requires user interaction on device screen")

    def _clear_pin(self):
        if messagebox.askyesno("Confirm","Clear lock screen PIN/pattern?"):
            self._shell("locksettings clear --old 0000 2>/dev/null")
            messagebox.showinfo("ℹ","Try: locksettings set-disabled true (root required)")

    def _encryption_info(self):
        out,_,_ = self._shell("getprop ro.crypto.state && getprop ro.crypto.type && getprop vold.decrypt")
        self._show_popup("🔐 Encryption", out)

    def _toggle_passwords(self):
        cur,_,_ = self._shell("settings get system show_password")
        new = "0" if cur.strip()=="1" else "1"
        self._shell(f"settings put system show_password {new}")
        messagebox.showinfo("✅",f"Show passwords: {'ON' if new=='1' else 'OFF'}")

    def _selinux_status(self):
        out,_,_ = self._shell("getenforce 2>/dev/null")
        out2,_,_ = self._shell("sestatus 2>/dev/null | head -5")
        self._show_popup("🛡 SELinux", out or out2 or "Not available")

    def _list_permissions(self):
        pkg = self._get_sel_pkg() if self.app_tree.selection() else simpledialog.askstring("Permissions","Package name:", parent=self.root)
        if not pkg: return
        out,_,_ = self._shell(f"dumpsys package {pkg} | grep 'permission' | head -30")
        self._show_popup(f"📜 {pkg} Permissions", out)

    def _grant_permission(self):
        pkg = self._get_sel_pkg() if self.app_tree.selection() else simpledialog.askstring("Grant Permission","Package:", parent=self.root)
        if not pkg: return
        perm = simpledialog.askstring("Grant Permission","Permission (e.g. android.permission.READ_CONTACTS):", parent=self.root)
        if perm:
            out,_,_ = self._shell(f"pm grant {pkg} {perm}")
            messagebox.showinfo("Result", out or "Done (check device)")

    def _revoke_permission(self):
        pkg = self._get_sel_pkg() if self.app_tree.selection() else simpledialog.askstring("Revoke Permission","Package:", parent=self.root)
        if not pkg: return
        perm = simpledialog.askstring("Revoke Permission","Permission:", parent=self.root)
        if perm:
            out,_,_ = self._shell(f"pm revoke {pkg} {perm}")
            messagebox.showinfo("Result", out or "Done")
