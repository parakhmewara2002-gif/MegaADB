"""Theme + animated header + alerts + background device monitor.

Provides:
  • THEMES class attr (dark / light / amoled / uggamer)
  • _apply_theme — switch theme + persist to .megaadb_prefs
  • _start_device_monitor — background loop watching for device
    disconnect + battery low alerts
  • _show_alert — top-most modal alert popup with auto-dismiss
  • _show_alert_history — Treeview of recent alerts
  • _start_animated_header — cyberpunk neon pulse on header label
  • _find_header_label — locate the header label widget in the UI tree

Pulled out of main MegaADB in Phase 2C.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, ADB_PATH,
    BLUE, TEAL,
)
# Imported lazily inside _apply_theme/_show_alert since these reference
# module-level globals in main file that get mutated.

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class ThemeMixin:
    """Mixin providing themes + animated header + alerts + device monitor."""

    THEMES = {
        "dark":    {"bg":"#0d0d1a","bg2":"#13131f","bg3":"#1a1a2e","panel":"#16213e",
                    "text":"#e0e0f0","subtext":"#666688","green":"#00ff88","red":"#ff4444","yellow":"#ffaa00"},
        "light":   {"bg":"#f0f2f5","bg2":"#e8eaf0","bg3":"#dde0e8","panel":"#ffffff",
                    "text":"#1a1a2e","subtext":"#666688","green":"#00aa55","red":"#cc2222","yellow":"#cc8800"},
        "amoled":  {"bg":"#000000","bg2":"#050505","bg3":"#0a0a0a","panel":"#111111",
                    "text":"#ffffff","subtext":"#555555","green":"#00ff00","red":"#ff0000","yellow":"#ffff00"},
        "uggamer": {"bg":"#0a0015","bg2":"#120020","bg3":"#1a0030","panel":"#200040",
                    "text":"#f0d0ff","subtext":"#8855aa","green":"#aa00ff","red":"#ff2266","yellow":"#ffaa00"},
    }

    def _apply_theme(self, theme_name):
        from tkinter import messagebox
        # Mutate the running app's color globals (defined in main module).
        # We import the main script module dynamically and patch its module dict.
        main_mod = sys.modules.get("__main__")
        t = self.THEMES.get(theme_name, self.THEMES["dark"])
        mapping = {
            "BG": t["bg"], "BG2": t["bg2"], "BG3": t["bg3"], "PANEL": t["panel"],
            "TEXT": t["text"], "SUBTEXT": t["subtext"], "GREEN": t["green"],
            "RED": t["red"], "YELLOW": t["yellow"], "WARNING": t["yellow"], "SUCCESS": t["green"],
        }
        for name, value in mapping.items():
            if main_mod is not None and hasattr(main_mod, name):
                setattr(main_mod, name, value)
        self.theme_name = theme_name
        try:
            import json as _j
            pf = os.path.join(_project_root(), ".megaadb_prefs")
            prefs = {}
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f: prefs = _j.load(f)
            prefs["theme"] = theme_name; prefs["language"] = self.language
            with open(pf, "w", encoding="utf-8") as f: _j.dump(prefs, f)
        except Exception: pass
        messagebox.showinfo("Theme", f"Theme '{theme_name}' applied!\nRestart for full effect.")

    def _start_device_monitor(self):
        self.monitor_running=True
        def _monitor():
            last=set()
            while self.monitor_running:
                try:
                    r=subprocess.run([ADB_PATH,"devices"],capture_output=True,text=True,timeout=10,
                        creationflags=NO_WINDOW)
                    current={l.split("\t")[0] for l in r.stdout.strip().splitlines()[1:]
                             if "\t" in l and "offline" not in l}
                    disc=last-current
                    for dev in disc:
                        self.root.after(0,lambda d=dev:self._show_alert(
                            "🔌 Disconnected",f"Device {d} disconnected!"))
                    last=current
                    if current and hasattr(self,"alert_batt_var") and self.alert_batt_var.get():
                        out,_,_=self._adb(["shell","dumpsys battery | grep -E 'level|status'"],timeout=8)
                        lvl=status=None
                        for line in out.splitlines():
                            if "level" in line:
                                try: lvl=int(line.split(":")[1].strip())
                                except Exception: pass
                            if "status" in line:
                                try: status=line.split(":")[1].strip()
                                except Exception: pass
                        if lvl and lvl<=self.alert_battery_pct and status=="3":
                            self.root.after(0,lambda l=lvl:self._show_alert(
                                "🔋 Battery Low!",f"Battery {l}% — charge karo!"))
                except Exception: pass
                time.sleep(15)
        self.monitor_thread=threading.Thread(target=_monitor,daemon=True)
        self.monitor_thread.start()

    def _show_alert(self, title, message):
        from megaadb.config import BG, RED, TEXT, FONT, FONT_BIG
        # Feature 4: append to alert history
        entry = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), "title": title, "msg": message}
        self.alert_history.append(entry)
        if len(self.alert_history) > 100:
            self.alert_history = self.alert_history[-100:]
        d=tk.Toplevel(self.root); d.title(title); d.geometry("360x150")
        d.configure(bg=BG); d.attributes("-topmost",True)
        tk.Label(d,text=title,bg=BG,fg=RED,font=FONT_BIG).pack(pady=(12,4))
        tk.Label(d,text=message,bg=BG,fg=TEXT,font=FONT).pack(pady=4)
        self._btn(d,"OK",d.destroy,"G.TButton").pack(pady=8)
        d.after(10000,d.destroy)

    def _show_alert_history(self):
        """Show Toplevel with alert history in a Treeview."""
        from megaadb.config import BG, GREEN, FONT_BIG
        win = tk.Toplevel(self.root)
        win.title("🔔 Alert History")
        win.geometry("700x400")
        win.configure(bg=BG)
        tk.Label(win, text="🔔 Alert History", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,4))
        cols = ("Time", "Title", "Message")
        tv = ttk.Treeview(win, columns=cols, show="headings", style="Treeview")
        for col in cols:
            tv.heading(col, text=col)
        tv.column("Time", width=160)
        tv.column("Title", width=160)
        tv.column("Message", width=340)
        tv.pack(fill="both", expand=True, padx=10, pady=6)
        sb = ttk.Scrollbar(win, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        for entry in reversed(self.alert_history):
            tv.insert("", "end", values=(entry.get("time",""), entry.get("title",""), entry.get("msg","")))
        self._btn(win, "Close", win.destroy, "R.TButton").pack(pady=6)

    def _tick_clock(self):
        """Live clock in the header (re-schedules itself every 1 s)."""
        try:
            self._time_var.set(time.strftime("%H:%M:%S  %d/%m/%Y"))
            self.root.after(1000, self._tick_clock)
        except Exception:
            pass

    def _draw_tab_indicator(self):
        """Glowing underline under the active notebook tab.

        Only meaningful when self.nb is a real ttk.Notebook with horizontal
        tabs (bbox() returns coordinates). When the sidebar layout is in
        use, selection is rendered natively by the Treeview, so this is
        a cheap no-op that does NOT reschedule itself (saves ~300 ms of
        wasted work each tick across the app's lifetime).
        """
        if not hasattr(self.nb, "bbox"):
            return  # SidebarNotebook — no indicator needed, no re-poll
        try:
            c = self._tab_indicator
            c.delete("all")
            idx = self.nb.index("current")
            tab_id = self.nb.tabs()[idx]
            x1, y1, x2, y2 = self.nb.bbox(tab_id)
            w = c.winfo_width() or 1280
            mid = (x1 + x2) // 2
            half = (x2 - x1) // 2
            # Soft glow — 3 overlapping lines fading out
            for col, span in [("#001428", w), (BLUE, half * 2), (TEAL, half)]:
                c.create_line(mid - span // 2, 1, mid + span // 2, 1, fill=col, width=3)
            c.create_line(x1 + 4, 1, x2 - 4, 1, fill=TEAL, width=2)
        except Exception:
            pass
        try:
            self.root.after(300, self._draw_tab_indicator)
        except Exception:
            pass

    def _start_animated_header(self):
        """Ultra Pro: Multi-color cyberpunk neon pulse cycle."""
        self._pulse_step = 0
        # Full neon spectrum cycle: green → cyan → blue → purple → pink → back
        self._pulse_colors = [
            "#00ff88","#00ffaa","#00ffcc","#00d4ff",
            "#0099ff","#4466ff","#8844ff","#bf00ff",
            "#ff00cc","#ff0088","#ff2255","#ff4444",
            "#ff6600","#ffaa00","#ffe600","#ccff00",
            "#66ff00","#00ff44","#00ff88",
        ]
        def _pulse():
            try:
                if hasattr(self, "_header_label") and self._header_label.winfo_exists():
                    color = self._pulse_colors[self._pulse_step % len(self._pulse_colors)]
                    self._header_label.configure(fg=color)
                    self._pulse_step += 1
                    self.root.after(280, _pulse)
            except Exception:
                pass
        self.root.after(800, _pulse)

    def _find_header_label(self, widget):
        try:
            if isinstance(widget, tk.Label):
                txt = str(widget.cget("text"))
                if "MEGA" in txt or "ADB Explorer" in txt:
                    self._header_label = widget
                    return
            for child in widget.winfo_children():
                self._find_header_label(child)
        except Exception:
            pass
