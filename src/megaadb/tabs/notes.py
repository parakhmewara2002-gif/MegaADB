"""Notes tab — per-device free-form notes saved to .megaadb_notes.json.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import json
import os
import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, GREEN, PINK, PURPLE, SUBTEXT, TEXT,
    FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class NotesTabMixin(TabMixinBase):
    """Adds the '📝 Notes' tab to MegaADB."""

    def _tab_notes(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📝 Notes")
        tk.Label(frame, text="📝 Device Notes", bg=BG, fg=PINK, font=FONT_BIG).pack(pady=(8,4))

        top = tk.Frame(frame, bg=BG3, padx=10, pady=6)
        top.pack(fill="x", padx=8, pady=4)
        for txt, cmd, sty in [
            ("💾 Save Note", self._notes_save, "G.TButton"),
            ("📂 Load Note", self._notes_load, "B.TButton"),
            ("🗑 Clear", self._notes_clear, "TButton"),
            ("📋 Copy All", self._notes_copy, "TButton"),
            ("📤 Export TXT", self._notes_export, "P.TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=3)

        info_f = tk.Frame(frame, bg=BG2, padx=10, pady=4)
        info_f.pack(fill="x", padx=8, pady=2)
        self.notes_device_var = tk.StringVar(value="No device selected")
        tk.Label(info_f, textvariable=self.notes_device_var,
                 bg=BG2, fg=SUBTEXT, font=FONT_SM).pack(side="left")
        self.notes_saved_var = tk.StringVar(value="")
        tk.Label(info_f, textvariable=self.notes_saved_var,
                 bg=BG2, fg=GREEN, font=FONT_SM).pack(side="right")

        self.notes_text = tk.Text(frame, bg="#080816", fg=TEXT, font=("Consolas", 10),
                                  relief="flat", wrap="word", padx=14, pady=10,
                                  insertbackground=GREEN, selectbackground=PURPLE)
        self.notes_text.pack(fill="both", expand=True, padx=8, pady=6)
        self.notes_text.insert("1.0",
            "# Device Notes\n"
            "# Yahan apne device ke bare mein notes likh sakte hain\n"
            "# (serial number, passwords, settings, backup dates, etc.)\n\n")

    def _notes_save(self):
        dev = self._dev()
        key = dev if dev else "__no_device__"
        content = self.notes_text.get("1.0", "end-1c")
        self.notes_db[key] = content
        notes_file = os.path.join(_project_root(), ".megaadb_notes.json")
        try:
            with open(notes_file, "w", encoding="utf-8") as f:
                json.dump(self.notes_db, f, ensure_ascii=False, indent=2)
            self.notes_saved_var.set(f"✅ Saved ({time.strftime('%H:%M:%S')})")
            self.notes_device_var.set(f"Device: {key}")
        except Exception as ex:
            messagebox.showerror("❌", f"Save failed: {ex}", parent=self.root)

    def _notes_load(self):
        dev = self._dev()
        key = dev if dev else "__no_device__"
        notes_file = os.path.join(_project_root(), ".megaadb_notes.json")
        try:
            if os.path.exists(notes_file):
                with open(notes_file, encoding="utf-8") as f:
                    self.notes_db = json.load(f)
        except Exception:
            pass
        content = self.notes_db.get(key, "")
        if content:
            self.notes_text.delete("1.0", "end")
            self.notes_text.insert("1.0", content)
            self.notes_device_var.set(f"Device: {key}")
            self.notes_saved_var.set("✅ Loaded")
        else:
            messagebox.showinfo("ℹ️", f"No notes found for:\n{key}", parent=self.root)

    def _notes_clear(self):
        if messagebox.askyesno("🗑", "Clear all notes?", parent=self.root):
            self.notes_text.delete("1.0", "end")
            self.notes_saved_var.set("")

    def _notes_copy(self):
        content = self.notes_text.get("1.0", "end-1c")
        self.root.clipboard_clear()
        self.root.clipboard_append(content)
        self.notes_saved_var.set("📋 Copied!")

    def _notes_export(self):
        dev = self._dev() or "no_device"
        fname = f"notes_{dev}_{time.strftime('%Y%m%d_%H%M%S')}.txt"
        dest = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=fname,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            parent=self.root)
        if dest:
            try:
                with open(dest, "w", encoding="utf-8") as f:
                    f.write(self.notes_text.get("1.0", "end-1c"))
                self.notes_saved_var.set(f"✅ Exported!")
                messagebox.showinfo("✅", f"Exported to:\n{dest}", parent=self.root)
            except Exception as ex:
                messagebox.showerror("❌", f"Export failed: {ex}", parent=self.root)
