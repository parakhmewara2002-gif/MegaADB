"""Notification History Viewer tab.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from typing import TYPE_CHECKING

from megaadb.config import BG, BG3, BLUE, GREEN, RED, YELLOW, SUBTEXT, FONT_SM, FONT_BIG
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class NotifHistoryTabMixin(TabMixinBase):
    """Adds the '🔔 Notif History' tab to MegaADB."""

    def _tab_notif_history(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔔 Notif History")
        tk.Label(frame, text="🔔 Notification History Viewer",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Pull notification log (with dismissed) — filter, search, export",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self._btn(ctrl, "📥 Pull notifications", lambda: self._nh_pull(), "G.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📋 Active only", lambda: self._nh_active(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🗑 Recently dismissed", lambda: self._nh_dismissed(), "Y.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🔍 Search package", lambda: self._nh_search_pkg(), "P.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "💾 Export", lambda: self._nh_export(), "R.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "🔑 Fix Permissions", lambda: self._nh_fix_perms(), "Y.TButton").pack(side="left", padx=2)

        lf, self.nh_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))

    def _nh_pull(self):
        def _do():
            self._start_prog()
            out, err, _ = self._adb(["shell", "dumpsys", "notification", "--noredact"], timeout=30)
            if not out or len(out.strip()) < 20:
                self._log(self.nh_log,
                    "⚠ Notification log empty or restricted.\n"
                    "Reasons:\n"
                    "  1. No notifications currently / recently\n"
                    "  2. Android 10+ restricts dumpsys notification access\n"
                    "  3. Press '🔑 Fix Permissions' to grant access\n\n"
                    + (f"ADB error: {err}\n" if err else ""), YELLOW)
            else:
                self._log(self.nh_log, out[:10000] + "\n", BLUE)
            self._nh_last = out or ""
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _nh_active(self):
        def _do():
            out, _, _ = self._adb(["shell", "cmd", "notification", "list"], timeout=15)
            self._log(self.nh_log, "📋 Active:\n" + (out or "") + "\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _nh_dismissed(self):
        def _do():
            out, _, _ = self._shell("dumpsys notification --noredact 2>/dev/null | grep -A 3 HISTORY", timeout=15)
            if not out or len(out.strip()) < 10:
                out, _, _ = self._shell("dumpsys notification --noredact 2>/dev/null | tail -100", timeout=15)
            self._log(self.nh_log, "🗑 History (recent):\n" + (out or "(empty — no dismissed notifications or permission needed)")[:5000] + "\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()

    def _nh_search_pkg(self):
        pkg = simpledialog.askstring("Search", "Package:", parent=self.root)
        if not pkg:
            return
        if not hasattr(self, "_nh_last"):
            messagebox.showinfo("📥", "Pull first"); return
        lines = [ln for ln in self._nh_last.splitlines() if pkg in ln]
        self._show_popup(f"🔍 {pkg}", "\n".join(lines) or "(no matches)")

    def _nh_export(self):
        if not hasattr(self, "_nh_last"):
            messagebox.showinfo("📥", "Pull first"); return
        dest = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="notifications.txt")
        if dest:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(self._nh_last)
            messagebox.showinfo("💾", "Saved")

    def _nh_fix_perms(self):
        def _do():
            self._log(self.nh_log, "🔑 Granting notification access...\n", YELLOW)
            perms = [
                "android.permission.DUMP",
                "android.permission.READ_LOGS",
            ]
            results = []
            for p in perms:
                out,_,_ = self._shell(f"pm grant com.android.shell {p} 2>&1")
                results.append(f"  {p}: {out or 'OK'}")
            # Also try enabling notification listener service
            self._shell("settings put secure enabled_notification_listeners com.android.shell/.NotificationListenerService 2>/dev/null")
            msg = "\n".join(results)
            self._log(self.nh_log, f"Done:\n{msg}\n\nNow press '📥 Pull notifications' again.\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()
