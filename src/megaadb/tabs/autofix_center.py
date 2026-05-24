"""Auto-Fix Center tab — error stats dashboard + manual fix actions.

The core auto-fix infrastructure (wrap/try_fix/log_error/notify/AI analyze
/startup_check/watchdog) lives on the main MegaADB class because it is
invoked from `__init__` before the tab is constructed. This mixin only
owns the tab UI and its button handlers.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import subprocess
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    ADB_PATH, NO_WINDOW,
    BG, BG2, BG3, PANEL, BLUE, GREEN, RED, YELLOW, SUBTEXT, SUCCESS,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AutofixCenterTabMixin(TabMixinBase):
    """Adds the '🔧 Auto-Fix' tab to MegaADB."""

    def _tab_autofix_center(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔧 Auto-Fix")

        tk.Label(frame, text="🔧 Auto-Fix Center",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,2))
        tk.Label(frame,
            text="Errors automatically detected, fixed, and logged in real-time",
            bg=BG, fg=SUBTEXT, font=FONT).pack(pady=(0,6))

        # Stats bar
        stats_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=8)
        stats_frame.pack(fill="x", padx=8, pady=4)
        self.autofix_stats_var = tk.StringVar(value="✅ Fixed: 0  ❌ Failed: 0  📋 Total: 0")
        tk.Label(stats_frame, textvariable=self.autofix_stats_var,
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(side="left")

        # Notification ticker
        self.autofix_notify_var = tk.StringVar(value="✅ Auto-Fix: Watching...")
        tk.Label(stats_frame, textvariable=self.autofix_notify_var,
                 bg=PANEL, fg=YELLOW, font=FONT).pack(side="right", padx=10)

        # Toggle
        self.autofix_toggle_var = tk.BooleanVar(value=True)
        tk.Checkbutton(stats_frame, text="🔧 Auto-Fix Enabled",
                       variable=self.autofix_toggle_var,
                       bg=PANEL, fg=SUCCESS, font=FONT_B, selectcolor=PANEL,
                       command=lambda: setattr(self, "autofix_enabled",
                                               self.autofix_toggle_var.get())
                       ).pack(side="right", padx=15)

        # Control buttons
        ctrl = tk.Frame(frame, bg=BG3, pady=6); ctrl.pack(fill="x", padx=8)
        actions = [
            ("🔍 Run Startup Check",  self._autofix_startup_check,  "B.TButton"),
            ("🔄 Restart ADB",        self._autofix_restart_adb,    "G.TButton"),
            ("🧹 Clear Error Log",    self._autofix_clear_log,      "R.TButton"),
            ("💾 Export Log",         self._autofix_export_log,     "TButton"),
            ("🧠 AI Analyze Last",    self._autofix_ai_last,        "P.TButton"),
            ("📊 Error Summary",      self._autofix_summary,        "Y.TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(ctrl, txt, cmd, sty).pack(side="left", padx=3)

        # Error categories display
        cat_frame = tk.Frame(frame, bg=BG2, padx=12, pady=8)
        cat_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(cat_frame, text="📊 Auto-Fix Categories:",
                 bg=BG2, fg=GREEN, font=FONT_B).pack(anchor="w")
        cats = tk.Frame(cat_frame, bg=BG2); cats.pack(fill="x", pady=4)
        self.autofix_cat_vars = {}
        categories = [
            ("🔌 ADB Errors",      "adb",     SUCCESS),
            ("📦 Import Errors",   "import",  BLUE),
            ("📄 File Errors",     "file",    YELLOW),
            ("🌐 Network Errors",  "network", GREEN),
            ("🖥 Widget Errors",   "widget",  SUBTEXT),
            ("❓ Unknown Errors",  "unknown", RED),
        ]
        for label, key, color in categories:
            f = tk.Frame(cats, bg=BG2, padx=8, pady=4); f.pack(side="left", padx=4)
            var = tk.StringVar(value="0")
            self.autofix_cat_vars[key] = var
            tk.Label(f, text=label, bg=BG2, fg=color, font=FONT).pack()
            tk.Label(f, textvariable=var, bg=BG2, fg=color, font=FONT_BIG).pack()

        # Log widget
        lf, self.autofix_log_widget = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=6)

        # Initial message
        self._log(self.autofix_log_widget,
            "🔧 Auto-Fix Center initialized\n"
            "   ✅ Global exception catching: ACTIVE\n"
            "   ✅ ADB watchdog: ACTIVE\n"
            "   ✅ Startup self-repair: DONE\n"
            "   ✅ AI error analysis: " +
            ("READY" if self.ai_api_key else "Set API key to enable") + "\n\n", GREEN)

    # ─────────────────────────────────────────
    #  Tab button handlers
    # ─────────────────────────────────────────
    def _autofix_restart_adb(self):
        def _do():
            self._start_prog()
            self._log(self.autofix_log_widget, "🔄 Restarting ADB server...\n", YELLOW)
            subprocess.run([ADB_PATH, "kill-server"], capture_output=True, timeout=10,
                creationflags=NO_WINDOW)
            time.sleep(1)
            r = subprocess.run([ADB_PATH, "start-server"], capture_output=True,
                               text=True, timeout=15,
                                   creationflags=NO_WINDOW)
            self._log(self.autofix_log_widget, f"✅ ADB restarted: {r.stdout.strip()}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _autofix_clear_log(self):
        if not messagebox.askyesno("🗑", "Clear error log?"): return
        self.autofix_log.clear()
        self.autofix_stats = {"fixed": 0, "failed": 0, "total": 0}
        try:
            with open(self.error_log_file, "w", encoding="utf-8"): pass
        except Exception:
            pass
        self.autofix_log_widget.configure(state="normal")
        self.autofix_log_widget.delete("1.0", "end")
        self.autofix_log_widget.configure(state="disabled")
        self._autofix_update_stats_display()
        self._log(self.autofix_log_widget, "🗑 Log cleared.\n", YELLOW)

    def _autofix_export_log(self):
        dest = os.path.join(os.path.expanduser("~"), "Desktop",
                            f"megaadb_errors_{int(time.time())}.txt")
        try:
            content = self.autofix_log_widget.get("1.0", "end")
            with open(dest, "w", encoding="utf-8") as f:
                f.write(f"MegaADB V6 Error Log\n{time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(content)
            messagebox.showinfo("💾", f"Exported:\n{dest}")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _autofix_ai_last(self):
        if not self.autofix_log:
            messagebox.showinfo("ℹ️", "No errors logged yet.")
            return
        last = self.autofix_log[-1]
        self._autofix_ai_analyze(last["error"], last["context"])

    def _autofix_summary(self):
        if not self.autofix_log:
            messagebox.showinfo("📊", "No errors logged yet."); return
        from collections import Counter
        errors = Counter(e["context"] for e in self.autofix_log)
        summary = "\n".join(f"  {count}x {ctx}" for ctx, count in errors.most_common(10))
        self._show_popup("📊 Error Summary",
            f"Total errors: {len(self.autofix_log)}\n"
            f"Fixed: {self.autofix_stats['fixed']}\n"
            f"Failed: {self.autofix_stats['failed']}\n\n"
            f"Top errors:\n{summary}")
