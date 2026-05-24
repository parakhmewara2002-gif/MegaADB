"""Terminal tab — ADB shell terminal with quick command buttons + history.

Owns: _run_term, _append_term, _clear_term, _save_term_log, _hist_up,
_hist_down, _load_term_favorites, _save_term_favorites, _term_add_favorite,
_term_show_favorites, _adb_ping_latency.

The shared `_show_manufacturer_commands` stays in main (also called by
power_user tab).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
Phase 2C: terminal helpers consolidated from main into this mixin.
"""

from __future__ import annotations

import json
import os
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL, ACCENT,
    BLUE, GREEN, RED, SUBTEXT, SUCCESS, TEAL, TEXT, YELLOW,
    FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class TerminalTabMixin(TabMixinBase):
    """Adds the '💻 Terminal' tab to MegaADB."""

    def _tab_terminal(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💻 Terminal")
        tk.Label(frame, text="ADB Shell Terminal", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=8)

        # Quick buttons
        qf = tk.Frame(frame, bg=BG3)
        qf.pack(fill="x", padx=6, pady=4)
        tk.Label(qf, text="Quick:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=6)
        quicks = [
            ("Device Info", "getprop | head -30"),
            ("Storage", "df -h"),
            ("Running Procs", "ps -A | head -30"),
            ("Network", "netstat"),
            ("Env Vars", "env"),
            ("CPU Info", "cat /proc/cpuinfo | head -20"),
            ("Memory", "cat /proc/meminfo"),
            ("Kernel", "uname -a"),
            ("Uptime", "uptime"),
            ("Top", "top -n 1 | head -20"),
            ("Logcat 20", "logcat -d | tail -20"),
            ("Screen Size", "wm size"),
            ("Screen DPI", "wm density"),
            ("IP", "ip addr"),
            ("Route", "ip route"),
            ("WiFi", "dumpsys wifi | head -20"),
            ("Battery", "dumpsys battery"),
            ("All Props", "getprop"),
            ("Installed", "pm list packages"),
            ("Permissions", "pm list permissions"),
        ]
        for name, cmd in quicks:
            tk.Button(qf, text=name, bg=ACCENT, fg=TEXT, font=("Consolas",7), relief="flat",
                     command=lambda c=cmd: self._run_term(f"shell {c}"),
                     activebackground=BLUE, padx=4, pady=2).pack(side="left", padx=2, pady=3)
        # Phase 4: Manufacturer commands
        tk.Button(qf, text="📱 Brand Cmds", bg=TEAL, fg="#000000", font=("Consolas",7,"bold"),
                 relief="flat", command=self._show_manufacturer_commands,
                 activebackground=GREEN, padx=5, pady=2).pack(side="left", padx=4, pady=3)

        self.term_out = tk.Text(frame, bg="#07070f", fg=SUCCESS, font=("Consolas",9),
                               relief="flat", state="disabled", wrap="none")
        sy = ttk.Scrollbar(frame, orient="vertical", command=self.term_out.yview)
        sx = ttk.Scrollbar(frame, orient="horizontal", command=self.term_out.xview)
        self.term_out.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.term_out.pack(fill="both", expand=True, padx=6, pady=4)
        sy.pack(side="right", fill="y")
        sx.pack(side="bottom", fill="x")

        inp = tk.Frame(frame, bg="#070712", pady=6)
        inp.pack(fill="x", padx=6, side="bottom")
        tk.Label(inp, text="adb>", bg="#070712", fg=GREEN, font=("Consolas",11,"bold")).pack(side="left", padx=8)
        self.term_input = tk.Entry(inp, bg=PANEL, fg=TEXT, font=("Consolas",10),
                                  insertbackground=GREEN, relief="flat")
        self.term_input.pack(side="left", fill="x", expand=True, padx=6, ipady=5)
        self.term_input.bind("<Return>", lambda e: self._run_term())
        self.term_input.bind("<Up>", self._hist_up)
        self.term_input.bind("<Down>", self._hist_down)
        self._btn(inp, "▶ Run", self._run_term, "G.TButton").pack(side="left", padx=4)
        self._btn(inp, "🗑 Clear", self._clear_term, "R.TButton").pack(side="left", padx=2)
        self._btn(inp, "💾 Save", self._save_term_log).pack(side="left", padx=2)
        self._btn(inp, "⭐ Favorite", self._term_add_favorite, "Y.TButton").pack(side="left", padx=2)
        self._btn(inp, "📋 Favorites", self._term_show_favorites, "B.TButton").pack(side="left", padx=2)
        self._btn(inp, "⏱ Ping ADB", self._adb_ping_latency, "TButton").pack(side="left", padx=2)

    # ── Terminal helpers ──

    def _run_term(self, cmd=None):
        if cmd is None:
            cmd = self.term_input.get().strip()
        if not cmd: return
        self.cmd_history.append(cmd)
        self.cmd_hist_idx = len(self.cmd_history)
        self.term_input.delete(0,"end")
        self._append_term(f"\nadb> {cmd}\n", BLUE)
        dev = self._dev()

        def _do():
            if "logcat" in cmd:
                self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_LOGS"], timeout=8)
                self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            if cmd.startswith("adb "):
                args = cmd.split()[1:]
                if dev: args = ["-s",dev]+args
                out,err,_ = self._adb(args, timeout=30, device="")
            elif cmd.startswith("shell "):
                out,err,_ = self._adb(["shell",cmd[6:]], timeout=30)
            else:
                out,err,_ = self._shell(cmd, timeout=30)
            result = out or err or "(no output)"
            self.root.after(0, lambda: self._append_term(result+"\n"))

        threading.Thread(target=_do, daemon=True).start()

    def _append_term(self, text, color=None):
        self.term_out.configure(state="normal")
        if color:
            tag = f"col_{color.replace('#','')}"
            self.term_out.tag_configure(tag, foreground=color)
            self.term_out.insert("end", text, tag)
        else:
            self.term_out.insert("end", text)
        self.term_out.see("end")
        self.term_out.configure(state="disabled")

    def _clear_term(self):
        self.term_out.configure(state="normal")
        self.term_out.delete("1.0","end")
        self.term_out.configure(state="disabled")

    def _save_term_log(self):
        dest = filedialog.asksaveasfilename(defaultextension=".txt")
        if dest:
            with open(dest, "w", encoding="utf-8") as f: f.write(self.term_out.get("1.0","end"))
            messagebox.showinfo("✅",f"Log saved: {dest}")

    def _hist_up(self, e):
        if self.cmd_history and self.cmd_hist_idx > 0:
            self.cmd_hist_idx -= 1
            self.term_input.delete(0,"end")
            self.term_input.insert(0, self.cmd_history[self.cmd_hist_idx])

    def _hist_down(self, e):
        if self.cmd_hist_idx < len(self.cmd_history)-1:
            self.cmd_hist_idx += 1
            self.term_input.delete(0,"end")
            self.term_input.insert(0, self.cmd_history[self.cmd_hist_idx])
        else:
            self.term_input.delete(0,"end")

    # ── Terminal Favorites ──

    def _load_term_favorites(self):
        fpath = os.path.join(_project_root(), ".megaadb_favorites.json")
        try:
            if os.path.exists(fpath):
                with open(fpath, encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_term_favorites(self):
        fpath = os.path.join(_project_root(), ".megaadb_favorites.json")
        try:
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump(self.term_favorites, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _term_add_favorite(self):
        cmd = self.term_input.get().strip()
        if not cmd:
            messagebox.showwarning("⭐", "Type a command first.", parent=self.root)
            return
        if cmd in self.term_favorites:
            messagebox.showinfo("⭐", "Already in favorites.", parent=self.root)
            return
        self.term_favorites.insert(0, cmd)
        self.term_favorites = self.term_favorites[:50]  # cap at 50
        self._save_term_favorites()
        messagebox.showinfo("⭐", f"Saved to favorites:\n{cmd}", parent=self.root)

    def _term_show_favorites(self):
        if not self.term_favorites:
            messagebox.showinfo("📋 Favorites", "No favorites saved yet.\nType a command and click ⭐ Favorite.", parent=self.root)
            return
        d = tk.Toplevel(self.root)
        d.title("⭐ Favorite Commands")
        d.geometry("560x420")
        d.configure(bg=BG)
        tk.Label(d, text="⭐ Favorite ADB Commands", bg=BG, fg=YELLOW, font=FONT_BIG).pack(pady=(10,4))
        tk.Label(d, text="Double-click to run · Delete to remove", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
        lf = tk.Frame(d, bg=BG2)
        lf.pack(fill="both", expand=True, padx=12, pady=8)
        sb = ttk.Scrollbar(lf)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(lf, bg=BG2, fg=TEXT, font=("Consolas",9), relief="flat",
                        selectbackground=BLUE, yscrollcommand=sb.set)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)
        for cmd in self.term_favorites:
            lb.insert("end", cmd)

        def _run_sel(e=None):
            sel = lb.curselection()
            if sel:
                cmd = lb.get(sel[0])
                self.term_input.delete(0, "end")
                self.term_input.insert(0, cmd)
                self._run_term()
                d.destroy()

        def _del_sel():
            sel = lb.curselection()
            if sel:
                cmd = lb.get(sel[0])
                self.term_favorites.remove(cmd)
                self._save_term_favorites()
                lb.delete(sel[0])

        lb.bind("<Double-1>", _run_sel)
        bf = tk.Frame(d, bg=BG)
        bf.pack(fill="x", padx=12, pady=(0,10))
        self._btn(bf, "▶ Run", _run_sel, "G.TButton").pack(side="left", padx=4)
        self._btn(bf, "🗑 Remove", _del_sel, "R.TButton").pack(side="left", padx=4)
        self._btn(bf, "✖ Close", d.destroy).pack(side="right", padx=4)

    # ── ADB Connection Latency Ping ──

    def _adb_ping_latency(self):
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.", parent=self.root)
            return
        def _do():
            self._start_prog()
            times = []
            self._log(self.term_out, "\n⏱ ADB Latency Test (5 pings)...\n", YELLOW)
            for i in range(5):
                t0 = time.perf_counter()
                out, _, rc = self._adb(["shell", "echo ping"], timeout=5)
                dt = (time.perf_counter() - t0) * 1000
                if rc == 0:
                    times.append(dt)
                    color = GREEN if dt < 30 else (YELLOW if dt < 100 else RED)
                    self._log(self.term_out, f"  Ping {i+1}: {dt:.1f} ms\n", color)
                else:
                    self._log(self.term_out, f"  Ping {i+1}: FAILED\n", RED)
                time.sleep(0.2)
            if times:
                avg = sum(times) / len(times)
                quality = "🟢 Excellent" if avg < 20 else ("🟡 Good" if avg < 60 else ("🟠 Fair" if avg < 150 else "🔴 Poor"))
                self._log(self.term_out, f"  Avg: {avg:.1f} ms — {quality}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
