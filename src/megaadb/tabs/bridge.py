"""PC ↔ Phone Bridge tab — notifications mirror, SMS, clipboard, file sync."""

from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, PANEL, ENTRY_BG, BLUE, GREEN, RED, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class BridgeTabMixin(TabMixinBase):
    """Adds the '🌉 PC-Phone Bridge' tab to MegaADB."""

    def _tab_bridge(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🌉 PC-Phone Bridge")
        tk.Label(frame, text="🌉 PC ↔ Phone Bridge — Notifications / SMS / Clipboard / Files",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        nm = tk.Frame(frame, bg=PANEL, padx=10, pady=6); nm.pack(fill="x", padx=10, pady=4)
        tk.Label(nm, text="🔔 Notification Mirror:", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self._btn(nm, "▶ Start mirror (PC popup on every notif)",
                  lambda: self._bg_notif_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(nm, "⏹ Stop", lambda: self._bg_notif_stop(), "R.TButton").pack(side="left", padx=2)

        sm = tk.Frame(frame, bg=PANEL, padx=10, pady=6); sm.pack(fill="x", padx=10, pady=4)
        tk.Label(sm, text="💬 SMS from PC:", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        sr = tk.Frame(sm, bg=PANEL); sr.pack(fill="x", pady=2)
        self.bg_sms_to = tk.StringVar()
        self.bg_sms_msg = tk.StringVar()
        tk.Label(sr, text="To:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left")
        tk.Entry(sr, textvariable=self.bg_sms_to, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=20).pack(side="left", padx=2)
        tk.Label(sr, text="Msg:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=(8, 2))
        tk.Entry(sr, textvariable=self.bg_sms_msg, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=2, fill="x", expand=True)
        self._btn(sr, "📤 Send", lambda: self._bg_sms_send(), "G.TButton").pack(side="left", padx=2)
        self._btn(sm, "📥 Read inbox", lambda: self._bg_sms_inbox(), "B.TButton").pack(side="left", padx=2)

        cb = tk.Frame(frame, bg=PANEL, padx=10, pady=6); cb.pack(fill="x", padx=10, pady=4)
        tk.Label(cb, text="📋 Clipboard:", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self._btn(cb, "⬇ PC ← Phone", lambda: self._bg_cb_pull(), "G.TButton").pack(side="left", padx=2)
        self._btn(cb, "⬆ PC → Phone", lambda: self._bg_cb_push(), "B.TButton").pack(side="left", padx=2)
        self._btn(cb, "🔄 Auto-sync every 5s",
                  lambda: self._bg_cb_auto(), "P.TButton").pack(side="left", padx=2)
        self._btn(cb, "⏹ Stop auto",
                  lambda: setattr(self, "_bg_cb_running", False), "R.TButton").pack(side="left", padx=2)

        fs = tk.Frame(frame, bg=PANEL, padx=10, pady=6); fs.pack(fill="x", padx=10, pady=4)
        tk.Label(fs, text="📁 File sync (folder ↔ folder):", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.bg_pc_dir = tk.StringVar()
        self.bg_phone_dir = tk.StringVar(value="/sdcard/Sync")
        fr = tk.Frame(fs, bg=PANEL); fr.pack(fill="x", pady=2)
        tk.Label(fr, text="PC:", bg=PANEL, fg=TEXT, font=FONT, width=8).pack(side="left")
        tk.Entry(fr, textvariable=self.bg_pc_dir, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=2, fill="x", expand=True)
        self._btn(fr, "📂",
                  lambda: self.bg_pc_dir.set(filedialog.askdirectory() or self.bg_pc_dir.get()),
                  "B.TButton").pack(side="left")
        fr2 = tk.Frame(fs, bg=PANEL); fr2.pack(fill="x", pady=2)
        tk.Label(fr2, text="Phone:", bg=PANEL, fg=TEXT, font=FONT, width=8).pack(side="left")
        tk.Entry(fr2, textvariable=self.bg_phone_dir, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=40).pack(side="left", padx=2)
        fb = tk.Frame(fs, bg=PANEL); fb.pack(fill="x", pady=4)
        self._btn(fb, "⬇ Pull", lambda: self._bg_file_pull(), "G.TButton").pack(side="left", padx=2)
        self._btn(fb, "⬆ Push", lambda: self._bg_file_push(), "B.TButton").pack(side="left", padx=2)

        lf, self.bg_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._bg_notif_running = False
        self._bg_cb_running = False

    def _bg_notif_start(self):
        if self._bg_notif_running:
            return
        self._bg_notif_running = True
        self._log(self.bg_log, "🔔 Mirror started — every new notification → PC popup\n", GREEN)
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)

        def _loop():
            last_sig = ""
            while self._bg_notif_running:
                out, _, _ = self._shell("dumpsys notification --noredact | head -60", timeout=10)
                if out and out != last_sig:
                    for line in (out or "").splitlines():
                        if "NotificationRecord" in line:
                            self.root.after(0, lambda ln=line: messagebox.showinfo("🔔 Phone notification", ln[:200]))
                            break
                    last_sig = out
                time.sleep(8)
        threading.Thread(target=_loop, daemon=True).start()

    def _bg_notif_stop(self):
        self._bg_notif_running = False
        self._log(self.bg_log, "🔔 Mirror stopped\n", RED)

    def _bg_sms_send(self):
        to = self.bg_sms_to.get().strip()
        msg = self.bg_sms_msg.get()
        if not to or not msg:
            return
        self._adb(["shell", "am", "start", "-a", "android.intent.action.SENDTO",
                   "-d", f"smsto:{to}", "--es", "sms_body", msg, "--ez", "exit_on_sent", "true"], timeout=10)
        self._log(self.bg_log, f"📤 SMS intent sent to {to}\n", GREEN)

    def _bg_sms_inbox(self):
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_SMS"], timeout=8)
        out, _, _ = self._adb(["shell", "content", "query", "--uri", "content://sms/inbox",
                                "--projection", "address:date:body"], timeout=30)
        self._show_popup("💬 SMS Inbox", out or "(empty/no perm)")

    def _bg_cb_pull(self):
        out, _, _ = self._adb(["shell", "cmd", "clipboard", "get-clipboard"], timeout=10)
        text = out.strip()
        if text:
            self.root.clipboard_clear(); self.root.clipboard_append(text)
            self._log(self.bg_log, f"📋 Phone→PC: {text[:60]}\n", GREEN)

    def _bg_cb_push(self):
        try:
            text = self.root.clipboard_get()
        except Exception:
            return
        self._adb(["shell", "cmd", "clipboard", "set-clipboard", text], timeout=10)
        self._log(self.bg_log, f"📋 PC→Phone: {text[:60]}\n", BLUE)

    def _bg_cb_auto(self):
        if self._bg_cb_running:
            return
        self._bg_cb_running = True
        last_pc = last_phone = ""

        def _loop():
            nonlocal last_pc, last_phone
            while self._bg_cb_running:
                try:
                    pc = self.root.clipboard_get()
                    if pc != last_pc:
                        self._adb(["shell", "cmd", "clipboard", "set-clipboard", pc], timeout=8)
                        last_pc = pc
                except Exception:
                    pass
                try:
                    out, _, _ = self._adb(["shell", "cmd", "clipboard", "get-clipboard"], timeout=8)
                    if out and out.strip() != last_phone:
                        self.root.clipboard_clear(); self.root.clipboard_append(out.strip())
                        last_phone = out.strip()
                except Exception:
                    pass
                time.sleep(5)
        threading.Thread(target=_loop, daemon=True).start()
        self._log(self.bg_log, "📋 Auto-sync started\n", GREEN)

    def _bg_file_pull(self):
        self._adb(["pull", self.bg_phone_dir.get(), self.bg_pc_dir.get()], timeout=600)
        self._log(self.bg_log, "⬇ Pull done\n", GREEN)

    def _bg_file_push(self):
        self._adb(["push", self.bg_pc_dir.get(), self.bg_phone_dir.get()], timeout=600)
        self._log(self.bg_log, "⬆ Push done\n", GREEN)
