"""Crash Analyzer tab — scan logcat for crashes + AI explain + bug report.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL, GREEN, RED, SUBTEXT, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class CrashAnalyzerTabMixin(TabMixinBase):
    """Adds the '🐛 Crash Analyzer' tab to MegaADB."""

    def _tab_crash_analyzer(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🐛 Crash Analyzer")

        tk.Label(frame, text="🐛 Crash Log Analyzer",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,4))
        tk.Label(frame,
            text="App crashes detect karo, AI se explain karwao, bug report banao",
            bg=BG, fg=SUBTEXT, font=FONT).pack(pady=(0,6))

        filter_frame = tk.Frame(frame, bg=PANEL, padx=12, pady=6)
        filter_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(filter_frame, text="Filter package:",
                 bg=PANEL, fg=TEXT, font=FONT_B).pack(side="left", padx=4)
        self.crash_pkg_var = tk.StringVar()
        tk.Entry(filter_frame, textvariable=self.crash_pkg_var,
                 bg=BG2, fg=TEXT, font=FONT, width=28,
                 relief="flat", insertbackground=GREEN).pack(side="left", padx=4)
        tk.Label(filter_frame, text="Lines:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=4)
        self.crash_lines_var = tk.IntVar(value=200)
        ttk.Combobox(filter_frame, textvariable=self.crash_lines_var,
                     values=[50, 100, 200, 500, 1000],
                     width=6, state="readonly").pack(side="left")

        btn_row = tk.Frame(frame, bg=BG3, pady=6); btn_row.pack(fill="x", padx=8)
        actions = [
            ("🔍 Scan Crashes",         self._crash_scan,       "R.TButton"),
            ("📜 Full Logcat",           self._crash_full_log,   "B.TButton"),
            ("🧠 AI Analyze Last",       self._crash_ai_last,    "P.TButton"),
            ("🧠 AI Analyze All",        self._crash_ai_all,     "G.TButton"),
            ("📊 Bug Report",            self._crash_bug_report, "Y.TButton"),
            ("🗑 Clear Device Log",      self._crash_clear_log,  "TButton"),
        ]
        for txt, cmd, sty in actions:
            self._btn(btn_row, txt, cmd, sty).pack(side="left", padx=3)

        list_frame = tk.Frame(frame, bg=BG)
        list_frame.pack(fill="x", padx=8, pady=4)
        tk.Label(list_frame, text="🚨 Detected Crashes:",
                 bg=BG, fg=RED, font=FONT_B).pack(anchor="w")
        tf, self.crash_tree = self._make_tree(list_frame,
            ["Time", "Package", "Error Type", "Thread"],
            [100, 200, 180, 120], height=5)
        tf.pack(fill="x")
        self.crash_tree.bind("<Double-1>", self._crash_show_detail)

        lf, self.crash_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=8, pady=4)
        self.crash_data = []

    def _crash_scan(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_LOGS"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._start_prog()
            self._log(self.crash_log, "🔍 Scanning for crashes...\n", GREEN)
            n = self.crash_lines_var.get()
            pkg_filter = self.crash_pkg_var.get().strip()
            cmd = f"logcat -d -t {n} AndroidRuntime:E *:S 2>/dev/null"
            out, _, _ = self._adb(["shell", cmd], timeout=20)

            crash_data = []

            crashes = re.findall(
                r'(\d{2}-\d{2} \d{2}:\d{2}:\d{2}).*?FATAL EXCEPTION.*?\n.*?Process:\s+(\S+).*?\n.*?([\w.]+Exception|[\w.]+Error)',
                out, re.DOTALL | re.MULTILINE)

            if not crashes:
                lines = out.splitlines()
                current = {}
                for line in lines:
                    if "FATAL EXCEPTION" in line:
                        current = {"time": line[:18], "pkg": "", "error": ""}
                    elif current and "Process:" in line:
                        current["pkg"] = line.split("Process:")[-1].strip().split(",")[0]
                    elif current and ("Exception" in line or "Error" in line):
                        current["error"] = line.strip()[:60]
                        if current.get("pkg"):
                            crash_data.append(current.copy())
                            current = {}
            else:
                for time_str, pkg, error in crashes:
                    crash_data.append({"time": time_str, "pkg": pkg, "error": error})

            if pkg_filter:
                crash_data = [c for c in crash_data if pkg_filter in c.get("pkg","")]

            def _update():
                self.crash_data = crash_data
                self.crash_tree.delete(*self.crash_tree.get_children())
                for c in crash_data:
                    self.crash_tree.insert("", "end", values=(
                        c.get("time","")[:18], c.get("pkg","?"),
                        c.get("error","?")[:40], c.get("thread","main")))
            self.root.after(0, _update)

            count = len(self.crash_data)
            if count == 0:
                self._log(self.crash_log, "✅ No crashes found!\n", SUCCESS)
            else:
                self._log(self.crash_log,
                    f"\n🚨 {count} crash(es) found!\n"
                    f"Double-click a crash for details.\n"
                    f"Use 'AI Analyze' for explanation.\n", RED)

            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _crash_show_detail(self, event=None):
        sel = self.crash_tree.selection()
        if not sel: return
        idx = self.crash_tree.index(sel[0])
        if idx < len(self.crash_data):
            crash = self.crash_data[idx]
            detail = f"Package : {crash.get('pkg','?')}\nTime    : {crash.get('time','?')}\nError   : {crash.get('error','?')}\n\nFull stack trace (fetch from logcat)..."
            self._show_popup("🐛 Crash Detail", detail)

    def _crash_full_log(self):
        def _do():
            self._start_prog()
            n = self.crash_lines_var.get()
            pkg = self.crash_pkg_var.get().strip()
            if pkg:
                cmd = f"logcat -d -t {n} | grep -E '{pkg}|AndroidRuntime' 2>/dev/null"
            else:
                cmd = f"logcat -d -t {n} 2>/dev/null"
            out, _, _ = self._adb(["shell", cmd], timeout=20)
            self._log(self.crash_log, f"\n📜 Logcat ({n} lines):\n{out}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _crash_ai_last(self):
        if not self.ai_api_key:
            messagebox.showwarning("🔑","AI API key set karo!"); return
        if not self.crash_data:
            messagebox.showinfo("ℹ️","Pehle 'Scan Crashes' run karo"); return
        last = self.crash_data[-1]
        self._crash_ai_explain(last)

    def _crash_ai_all(self):
        if not self.ai_api_key:
            messagebox.showwarning("🔑","AI API key set karo!"); return
        if not self.crash_data:
            messagebox.showinfo("ℹ️","Pehle 'Scan Crashes' run karo"); return
        summary = "\n".join(
            f"- {c.get('pkg','?')}: {c.get('error','?')}"
            for c in self.crash_data[:10])
        prompt = (f"Analyze these Android app crashes:\n{summary}\n\n"
                 f"For each: 1) Cause 2) Simple fix 3) Prevention\nBe concise.")
        def _done(text):
            self._log(self.crash_log, f"\n🧠 AI Analysis:\n{text}\n\n", GREEN)
        self._ai_call([{"role":"user","content":prompt}],
            system_prompt="You are an Android developer expert. Explain crashes clearly.",
            on_done=_done, on_error=lambda e:self._log(self.crash_log,f"❌ {e}\n",RED))

    def _crash_ai_explain(self, crash):
        pkg = crash.get("pkg","?"); error = crash.get("error","?")
        prompt = (f"Android crash:\nApp: {pkg}\nError: {error}\n\n"
                 f"Explain: 1) What went wrong 2) Common cause 3) How to fix\nSimple language.")
        def _done(text):
            self._log(self.crash_log, f"\n🧠 AI: {pkg}\n{text}\n\n", GREEN)
        self._ai_call([{"role":"user","content":prompt}],
            system_prompt="You are an Android debugging expert. Be concise and helpful.",
            on_done=_done, on_error=lambda e:None)

    def _crash_bug_report(self):
        if not self._require_device(): return
        dest = os.path.join(os.path.expanduser("~"),"Desktop",
                            f"bug_report_{int(time.time())}.txt")
        def _do():
            self._start_prog()
            self._log(self.crash_log, "📊 Generating bug report...\n", GREEN)
            sections = [
                ("Device Info", "shell getprop | grep -E 'ro.product|ro.build.version'"),
                ("Memory",      "shell cat /proc/meminfo | head -10"),
                ("Storage",     "shell df -h"),
                ("Logcat",      "shell logcat -d -t 100 AndroidRuntime:E *:S 2>/dev/null"),
                ("Battery",     "shell dumpsys battery"),
                ("Network",     "shell netstat 2>/dev/null | head -20"),
            ]
            report = [f"MegaADB Bug Report\n{time.strftime('%Y-%m-%d %H:%M:%S')}\n{'='*50}\n"]
            for section, cmd in sections:
                out, _, _ = self._adb(cmd.split(" ", 1), timeout=15)
                report.append(f"\n[{section}]\n{out}\n")
            with open(dest, "w", encoding="utf-8") as f:
                f.write("\n".join(report))
            self._log(self.crash_log, f"✅ Bug report saved:\n{dest}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _crash_clear_log(self):
        if not messagebox.askyesno("🗑","Clear device logcat?"): return
        def _do():
            self._adb(["logcat", "-c"], timeout=10)
            self._log(self.crash_log, "🗑 Device logcat cleared.\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()
