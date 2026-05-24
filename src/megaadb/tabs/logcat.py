"""Logcat tab — live logcat viewer with level filter + smart filter presets.

Owns all _logcat_*, _start_logcat, _stop_logcat, _toggle_logcat_scroll,
_clear_logcat, _save_logcat, _filter_logcat, _apply_logcat_filter,
_clear_device_log helpers.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
Phase 2C: logcat helpers consolidated from main into this mixin.
"""

from __future__ import annotations

import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    ADB_PATH,
    BG, BG3,
    BLUE, RED, SUBTEXT, SUCCESS, TEXT, WARNING, YELLOW,
    FONT, FONT_B,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class LogcatTabMixin(TabMixinBase):
    """Adds the '📋 Logcat' tab to MegaADB."""

    def _tab_logcat(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📋 Logcat")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        self._btn(top, "▶ Start Logcat", self._start_logcat, "G.TButton").pack(side="left", padx=2)
        self._btn(top, "⏹ Stop Logcat", self._stop_logcat, "R.TButton").pack(side="left", padx=2)
        self._btn(top, "🗑 Clear Log", self._clear_logcat, "Y.TButton").pack(side="left", padx=2)
        self._btn(top, "💾 Save Log", self._save_logcat, "B.TButton").pack(side="left", padx=2)
        self._btn(top, "🔍 Filter App", self._filter_logcat, "TButton").pack(side="left", padx=2)
        self._btn(top, "❌ Clear Device Log", self._clear_device_log, "R.TButton").pack(side="left", padx=2)
        # Phase 4: auto-scroll toggle
        self._logcat_scroll_btn_var = tk.StringVar(value="⏸ Pause Scroll")
        self._btn(top, "", self._toggle_logcat_scroll, "B.TButton",
                  textvariable=self._logcat_scroll_btn_var).pack(side="left", padx=2)
        tk.Label(top, text="Level:", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,3))
        self.log_level = ttk.Combobox(top, values=["V","D","I","W","E","F","S"], width=4, state="readonly")
        self.log_level.set("I")
        self.log_level.pack(side="left")
        tk.Label(top, text="Filter:", bg=BG3, fg=SUBTEXT, font=FONT).pack(side="left", padx=(10,3))
        self.log_filter_var = tk.StringVar()
        fe, _ = self._entry(top, self.log_filter_var, width=20)
        fe.pack(side="left", ipady=3)

        # Phase 3: Smart Filter Presets
        preset_row = tk.Frame(frame, bg=BG, pady=2)
        preset_row.pack(fill="x", padx=4)
        tk.Label(preset_row, text="⚡ Presets:", bg=BG, fg=YELLOW, font=FONT_B).pack(side="left", padx=6)
        presets = [
            ("💥 Crashes", "FATAL|AndroidRuntime|E/"),
            ("🐌 ANR", "ANR|Not responding|Input event"),
            ("🌐 Network", "ConnectivityService|NetworkAgent|WifiManager"),
            ("🔋 Battery", "BatteryService|BatteryStats|PowerManager"),
            ("🔐 Security", "SELinux|keystore|avc:|permission"),
            ("📱 Activity", "ActivityManager|WindowManager"),
        ]
        for label, pattern in presets:
            tk.Button(preset_row, text=label, bg=BG3, fg=TEXT, font=("Consolas",7),
                     relief="flat", padx=4, pady=1, activebackground=BLUE,
                     command=lambda p=pattern: [self.log_filter_var.set(p), self._apply_logcat_filter()]
                     ).pack(side="left", padx=2)

        self.logcat_text = tk.Text(frame, bg="#07070f", fg=SUCCESS, font=("Consolas",8),
                                   relief="flat", state="disabled", wrap="none")
        sy = ttk.Scrollbar(frame, orient="vertical", command=self.logcat_text.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=self.logcat_text.xview)
        self.logcat_text.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)

        self.logcat_text.pack(side="top", fill="both", expand=True, padx=4, pady=4)
        sx.pack(side="bottom", fill="x", padx=4)
        sy.pack(side="right", fill="y")

        # Color tags
        self.logcat_text.tag_configure("E", foreground=RED)
        self.logcat_text.tag_configure("W", foreground=WARNING)
        self.logcat_text.tag_configure("I", foreground=SUCCESS)
        self.logcat_text.tag_configure("D", foreground=TEXT)
        self.logcat_text.tag_configure("V", foreground=SUBTEXT)

    # ── Logcat helpers ──

    def _start_logcat(self):
        if self.logcat_running: return
        self.logcat_running = True
        threading.Thread(target=self._logcat_thread, daemon=True).start()

    def _logcat_thread(self):
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_LOGS"], timeout=8)
        self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
        dev = self._dev()
        level = self.log_level.get()
        cmd = [ADB_PATH]
        if dev: cmd += ["-s", dev]
        cmd += ["logcat", f"*:{level}"]
        try:
            self.logcat_proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                               text=True, bufsize=1,
                                               creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=="win32" else 0)
            filt = self.log_filter_var.get().lower()
            for line in self.logcat_proc.stdout:
                if not self.logcat_running: break
                if filt and filt not in line.lower(): continue
                tag = "E" if " E " in line else "W" if " W " in line else "I" if " I " in line else "D" if " D " in line else "V"
                self.root.after(0, lambda l=line, t=tag: self._append_logcat(l, t))
        except Exception: pass
        self.logcat_running = False

    def _append_logcat(self, line, tag):
        self.logcat_text.configure(state="normal")
        self.logcat_text.insert("end", line, tag)
        # Phase 4: trim to 10k lines to prevent memory bloat
        line_count = int(self.logcat_text.index("end-1c").split(".")[0])
        if line_count > 10000:
            self.logcat_text.delete("1.0", "2000.0")  # drop oldest 2k lines
        # Phase 4: respect auto-scroll toggle
        if self.logcat_autoscroll:
            self.logcat_text.see("end")
        self.logcat_text.configure(state="disabled")

    def _toggle_logcat_scroll(self):
        self.logcat_autoscroll = not self.logcat_autoscroll
        self._logcat_scroll_btn_var.set(
            "⏸ Pause Scroll" if self.logcat_autoscroll else "▶ Resume Scroll"
        )

    def _stop_logcat(self):
        self.logcat_running = False
        if self.logcat_proc:
            try: self.logcat_proc.terminate()
            except Exception: pass

    def _clear_logcat(self):
        self.logcat_text.configure(state="normal")
        self.logcat_text.delete("1.0","end")
        self.logcat_text.configure(state="disabled")

    def _save_logcat(self):
        dest = filedialog.asksaveasfilename(defaultextension=".log", filetypes=[("Log","*.log")])
        if dest:
            with open(dest, "w", encoding="utf-8") as f: f.write(self.logcat_text.get("1.0","end"))
            messagebox.showinfo("✅",f"Log saved: {dest}")

    def _filter_logcat(self):
        pkg = self._get_sel_pkg() if self.app_tree.selection() else simpledialog.askstring("Filter","Package/tag to filter:", parent=self.root)
        if pkg: self.log_filter_var.set(pkg)

    def _apply_logcat_filter(self):
        """Phase 3: Re-color logcat text based on current filter pattern."""
        pattern = self.log_filter_var.get().strip()
        if not pattern:
            return
        try:
            rx = re.compile(pattern, re.IGNORECASE)
        except re.error:
            return
        def _do():
            self.logcat_text.configure(state="normal")
            self.logcat_text.tag_remove("preset_hl", "1.0", "end")
            self.logcat_text.tag_configure("preset_hl", background="#2a1a00", foreground=YELLOW)
            content = self.logcat_text.get("1.0", "end")
            for m in rx.finditer(content):
                start_idx = f"1.0 + {m.start()} chars"
                end_idx   = f"1.0 + {m.end()} chars"
                self.logcat_text.tag_add("preset_hl", start_idx, end_idx)
            self.logcat_text.configure(state="disabled")
        self.root.after(0, _do)

    def _clear_device_log(self):
        self._adb(["logcat","-c"])
        messagebox.showinfo("✅","Device logcat cleared!")
