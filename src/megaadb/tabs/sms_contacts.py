"""SMS & Contacts tab — backup/restore contacts, SMS export, call log.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import BG3, TEXT
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class SmsContactsTabMixin(TabMixinBase):
    """Adds the '📱 SMS/Contacts' tab to MegaADB."""

    def _tab_sms_contacts(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📱 SMS/Contacts")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("💾 Backup Contacts", self._backup_contacts, "G.TButton"),
            ("📲 Restore Contacts", self._restore_contacts, "B.TButton"),
            ("💾 Backup SMS", self._backup_sms, "G.TButton"),
            ("📋 Show Contacts DB", self._show_contacts, "TButton"),
            ("📋 Show Call Log", self._show_call_log, "TButton"),
            ("📸 Phone List", self._list_phone_numbers, "P.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=2)

        # Permission helper row
        perm_row = tk.Frame(frame, bg="#0a0a1a", pady=4)
        perm_row.pack(fill="x", padx=4)
        from megaadb.config import SUBTEXT, YELLOW
        tk.Label(perm_row, text="⚠ Contacts/SMS empty?", bg="#0a0a1a", fg=YELLOW, font=("Consolas",8)).pack(side="left", padx=6)
        self._btn(perm_row, "🔑 Grant READ_CONTACTS",
                  lambda: self._sc_grant_perm("android.permission.READ_CONTACTS"), "Y.TButton").pack(side="left", padx=2)
        self._btn(perm_row, "🔑 Grant READ_SMS",
                  lambda: self._sc_grant_perm("android.permission.READ_SMS"), "Y.TButton").pack(side="left", padx=2)
        self._btn(perm_row, "🔑 Grant READ_CALL_LOG",
                  lambda: self._sc_grant_perm("android.permission.READ_CALL_LOG"), "Y.TButton").pack(side="left", padx=2)
        self._btn(perm_row, "📱 Open Phone Settings",
                  lambda: self._shell("am start -a android.settings.APPLICATION_SETTINGS"), "B.TButton").pack(side="left", padx=2)
        tk.Label(perm_row, text="(Grant to com.android.shell)", bg="#0a0a1a", fg=SUBTEXT, font=("Consolas",7)).pack(side="left", padx=4)

        self.sms_text = scrolledtext.ScrolledText(frame, bg="#07070f", fg=TEXT, font=("Consolas",9),
                                                  relief="flat", state="disabled")
        self.sms_text.pack(fill="both", expand=True, padx=4, pady=4)

    # ─────────────────────────────────────────
    #  SMS & CONTACTS helpers
    # ─────────────────────────────────────────
    def _backup_contacts(self):
        dest = filedialog.askdirectory(title="Save contacts to:")
        if not dest: return
        def _do():
            self._start_prog()
            out,_,_ = self._shell("content query --uri content://contacts/phones/ --projection display_name:number 2>/dev/null")
            if out:
                vcf_path = os.path.join(dest, f"contacts_{int(time.time())}.txt")
                with open(vcf_path,"w",encoding="utf-8") as f: f.write(out)
                self._stop_prog()
                self.root.after(0, lambda: messagebox.showinfo("✅",f"Contacts saved to {vcf_path}"))
            else:
                self._shell("content export --uri content://com.android.contacts/contacts 2>/dev/null")
                self._stop_prog()
                self.root.after(0, lambda: messagebox.showinfo("ℹ","Try manually exporting contacts from Contacts app"))
        threading.Thread(target=_do, daemon=True).start()

    def _restore_contacts(self):
        vcf = filedialog.askopenfilename(filetypes=[("VCF","*.vcf"),("All","*.*")])
        if not vcf:return
        dest = f"/sdcard/contacts_{int(time.time())}.vcf"
        self._adb(["push", vcf, dest])
        messagebox.showinfo("ℹ",f"VCF pushed to {dest}\nImport from Contacts app → Import")

    def _backup_sms(self):
        out,_,_ = self._shell("content query --uri content://sms/inbox --projection address:body:date 2>/dev/null | head -100")
        if out:
            self._show_popup("📱 SMS Inbox (first 100)", out)
        else:
            messagebox.showinfo("ℹ","SMS access needs root or special permission on Android 9+")

    def _show_contacts(self):
        """Show contacts - tries multiple URIs for compatibility."""
        def _do():
            uris = [
                "content://contacts/phones/ --projection display_name:number",
                "content://com.android.contacts/data --projection data1,mimetype",
                "content://com.android.contacts/raw_contacts --projection display_name",
            ]
            result = ""
            for uri in uris:
                out, _, rc = self._adb(["shell",
                    f"content query --uri {uri} 2>/dev/null | head -30"], timeout=15)
                if out.strip() and "Row:" in out:
                    result = out
                    break
            if not result:
                result = (
                    "⚠️  Contacts access restricted on Android 10+\n\n"
                    "Solutions:\n"
                    "1. Grant READ_CONTACTS permission:\n"
                    "   adb shell pm grant <app> android.permission.READ_CONTACTS\n"
                    "2. Use Contacts app Export to VCF\n"
                    "3. Root access needed for full contacts\n"
                    "4. Use SMS Backup Pro tab for contact export"
                )
            self.root.after(0, lambda: self._set_text(self.sms_text, result))
        threading.Thread(target=_do, daemon=True).start()

    def _show_call_log(self):
        out,_,_ = self._shell("content query --uri content://call_log/calls --projection number:duration:type:date 2>/dev/null | head -50")
        self._set_text(self.sms_text, out or "No access to call log")

    def _list_phone_numbers(self):
        out,_,_ = self._shell("content query --uri content://contacts/phones/ --projection display_name:number 2>/dev/null")
        self._set_text(self.sms_text, out or "No contacts access — press '🔑 Grant READ_CONTACTS' button above")

    def _sc_grant_perm(self, perm):
        def _do():
            # Try granting to shell (allows adb content queries to work)
            out,err,_ = self._shell(f"pm grant com.android.shell {perm} 2>&1")
            if not err and not out:
                msg = f"✅ {perm}\ngranted to com.android.shell\n\nNow retry the button above."
            else:
                msg = f"⚠ Result: {out or err or 'no output'}\n\nOn Android 11+, may need root or manual grant.\nGo to Phone Settings → Apps → ADB App → Permissions"
            self.root.after(0, lambda: messagebox.showinfo("Permission", msg))
        import threading
        threading.Thread(target=_do, daemon=True).start()
