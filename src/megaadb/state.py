"""State persistence mixin (chat history / nicknames / batt history / session).

Provides:
  • _save_chat_history / _load_chat_history (.megaadb_chat_history.json)
  • _save_device_nicknames / _load_device_nicknames / _set_device_nickname
    (.megaadb_nicknames.json)
  • _check_android_compat
  • _load_batt_history / _save_batt_history / _record_batt_reading
    / _show_batt_history (.megaadb_batt_history.json)
  • _log_session / _export_session (in-memory ring buffer of user actions)
  • _restore_last_tab / _save_last_tab (.megaadb_prefs last_tab)

Pulled out of main MegaADB in Phase 2C.
"""

from __future__ import annotations

import json
import os
import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import APP_VERSION
from megaadb.config import BG, GREEN, RED, SUBTEXT, YELLOW, FONT_BIG, FONT_SM

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class StateMixin:
    """Mixin providing state persistence + session log + last-tab restore."""

    def _save_chat_history(self):
        """Save last 50 AI chat messages to .megaadb_chat_history.json"""
        try:
            path = os.path.join(_project_root(), ".megaadb_chat_history.json")
            to_save = self.ai_chat_history[-50:]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(to_save, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_chat_history(self):
        """Load persisted AI chat history from .megaadb_chat_history.json"""
        try:
            path = os.path.join(_project_root(), ".megaadb_chat_history.json")
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    self.ai_chat_history = data
        except Exception:
            pass

    def _save_device_nicknames(self):
        """Save device nicknames to .megaadb_nicknames.json"""
        try:
            path = os.path.join(_project_root(), ".megaadb_nicknames.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.device_nicknames, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_device_nicknames(self):
        """Load device nicknames from .megaadb_nicknames.json"""
        try:
            path = os.path.join(_project_root(), ".megaadb_nicknames.json")
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, dict):
                    self.device_nicknames = data
        except Exception:
            pass

    def _set_device_nickname(self):
        """Prompt user to set a nickname for the currently selected device."""
        dev = self._dev()
        if not dev:
            messagebox.showwarning("No Device", "Connect a device first.")
            return
        # Find model for current device
        model = dev
        for serial, m in self.devices:
            if serial == dev:
                model = m
                break
        current_nick = self.device_nicknames.get(dev, "")
        nick = simpledialog.askstring(
            "Device Nickname",
            f"Set nickname for {model} [{dev}]:\n(leave blank to clear)",
            initialvalue=current_nick,
            parent=self.root
        )
        if nick is None:
            return  # cancelled
        nick = nick.strip()
        if nick:
            self.device_nicknames[dev] = nick
        else:
            self.device_nicknames.pop(dev, None)
        self._save_device_nicknames()
        self._update_dev_combo()

    def _check_android_compat(self, min_sdk=23):
        """Return True if device SDK >= min_sdk, True if no device or unknown."""
        if not self._dev():
            return True
        if self.device_sdk == 0:
            return True
        return self.device_sdk >= min_sdk

    def _load_batt_history(self):
        fpath = os.path.join(_project_root(), ".megaadb_batt_history.json")
        try:
            if os.path.exists(fpath):
                with open(fpath, encoding="utf-8") as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_batt_history(self):
        fpath = os.path.join(_project_root(), ".megaadb_batt_history.json")
        try:
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump(self.batt_history[-500:], f)  # keep last 500 readings
        except Exception:
            pass

    def _record_batt_reading(self, level, temp, voltage):
        """Called whenever battery info is loaded — appends to history."""
        try:
            entry = {
                "t": time.strftime("%Y-%m-%d %H:%M"),
                "dev": self._dev() or "unknown",
                "lvl": int(level),
                "tmp": float(temp),
                "vol": int(voltage),
            }
            self.batt_history.append(entry)
            self._save_batt_history()
        except Exception:
            pass

    def _show_batt_history(self):
        """Show battery history graph in a popup."""
        dev = self._dev()
        records = [r for r in self.batt_history if r.get("dev") == dev] if dev else self.batt_history
        if not records:
            messagebox.showinfo("📈", "No battery history recorded yet.\nCheck Battery tab to start collecting data.", parent=self.root)
            return
        d = tk.Toplevel(self.root)
        d.title("📈 Battery History")
        d.geometry("700x420")
        d.configure(bg=BG)
        tk.Label(d, text="📈 Battery Level History", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(8,2))
        tk.Label(d, text=f"Device: {dev or 'All'} · {len(records)} readings", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
        c = tk.Canvas(d, bg="#07070f", height=300, relief="flat", highlightthickness=0)
        c.pack(fill="both", expand=True, padx=12, pady=8)

        def _draw(canvas):
            canvas.delete("all")
            W = canvas.winfo_width() or 660
            H = canvas.winfo_height() or 280
            pad = 40
            levels = [r["lvl"] for r in records[-100:]]
            if len(levels) < 2:
                canvas.create_text(W//2, H//2, text="Need more data points", fill=SUBTEXT)
                return
            # Grid
            for pct in [0, 25, 50, 75, 100]:
                y = pad + (H - 2*pad) * (1 - pct/100)
                canvas.create_line(pad, y, W-pad, y, fill="#1a1a2e", dash=(4,4))
                canvas.create_text(pad-4, y, text=f"{pct}%", fill=SUBTEXT, font=("Consolas",7), anchor="e")
            # Line
            step = (W - 2*pad) / (len(levels)-1)
            pts = []
            for i, lvl in enumerate(levels):
                x = pad + i*step
                y = pad + (H - 2*pad) * (1 - lvl/100)
                pts.extend([x, y])
            if len(pts) >= 4:
                canvas.create_line(*pts, fill=GREEN, width=2, smooth=True)
            # Dots
            for i, lvl in enumerate(levels):
                x = pad + i*step
                y = pad + (H - 2*pad) * (1 - lvl/100)
                col = GREEN if lvl > 50 else (YELLOW if lvl > 20 else RED)
                canvas.create_oval(x-3, y-3, x+3, y+3, fill=col, outline="")
            # Labels
            canvas.create_text(pad, H-5, text=records[-len(levels)]["t"][:10], fill=SUBTEXT, font=("Consolas",7), anchor="w")
            canvas.create_text(W-pad, H-5, text=records[-1]["t"][:10], fill=SUBTEXT, font=("Consolas",7), anchor="e")

        d.after(100, lambda: _draw(c))
        c.bind("<Configure>", lambda e: _draw(c))

    def _log_session(self, action, detail=""):
        entry = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "action": action,
            "detail": detail,
        }
        if not hasattr(self, "_session_log"):
            self._session_log = []
        self._session_log.append(entry)

    def _export_session(self):
        """Export the current session log to a text file."""
        if not self._session_log:
            messagebox.showinfo("ℹ️", "No session activity recorded yet.", parent=self.root)
            return
        dest = filedialog.asksaveasfilename(
            title="Export Session Log",
            defaultextension=".txt",
            initialfile=f"megaadb_session_{time.strftime('%Y%m%d_%H%M%S')}.txt",
            filetypes=[("Text files","*.txt"), ("All","*.*")],
            parent=self.root
        )
        if not dest: return
        try:
            with open(dest, "w", encoding="utf-8") as f:
                f.write(f"MegaADB {APP_VERSION} — Session Export\n")
                f.write(f"Generated: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")
                for entry in self._session_log:
                    f.write(f"[{entry['time']}]  {entry['action']}")
                    if entry['detail']:
                        f.write(f"\n  → {entry['detail']}")
                    f.write("\n")
                f.write(f"\nTotal events: {len(self._session_log)}\n")
            messagebox.showinfo("✅", f"Session exported:\n{dest}", parent=self.root)
        except Exception as ex:
            messagebox.showerror("❌", f"Export failed: {ex}", parent=self.root)

    def _restore_last_tab(self):
        """Restore the last active tab from prefs."""
        try:
            pf = os.path.join(_project_root(), ".megaadb_prefs")
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f:
                    prefs = json.load(f)
                idx = prefs.get("last_tab", 0)
                tabs = self.nb.tabs()
                if 0 <= idx < len(tabs):
                    self.nb.select(idx)
        except Exception:
            pass

    def _save_last_tab(self):
        """Persist the current active tab index to prefs."""
        try:
            pf = os.path.join(_project_root(), ".megaadb_prefs")
            prefs = {}
            if os.path.exists(pf):
                with open(pf, encoding="utf-8") as f:
                    prefs = json.load(f)
            prefs["last_tab"] = self.nb.index(self.nb.select())
            with open(pf, "w", encoding="utf-8") as f:
                json.dump(prefs, f)
        except Exception:
            pass
