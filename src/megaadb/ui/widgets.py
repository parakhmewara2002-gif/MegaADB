"""Shared UI widget builders used by every MegaADB tab mixin.

Provides:
  • `_btn`    — themed ttk button with hand cursor
  • `_entry`  — themed tk Entry returning (widget, StringVar)
  • `_section` — section header frame with accent bar
  • `_log_widget` — bordered scrollable Text with zebra stripes
  • `_log`    — thread-safe append to a `_log_widget` Text
  • `_make_tree` — themed Treeview with vertical scrollbar
  • `_show_popup` — Toplevel with scrolled Text + Copy button
  • `_setstatus` — write to status bars (header + footer)
  • `_start_prog` / `_stop_prog` — toggle indeterminate progress bar
  • `_set_text` — replace contents of a disabled Text widget
  • `_sq`     — escape a path for single-quoted shell strings (static)

Pulled out of main MegaADB in Phase 2C — these are called from every tab
mixin and the main __init__, so they live in their own mixin under
`src/megaadb/ui/`.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, PANEL,
    BLUE, GREEN, TEAL, TEXT,
    FONT, FONT_B,
)

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class UiWidgetsMixin:
    """Mixin providing the shared widget-builder helpers.

    Added to MegaADB's bases so every tab mixin can call `self._btn`,
    `self._log_widget`, `self._make_tree`, etc. via MRO.
    """

    @staticmethod
    def _sq(path):
        """Escape a path for use inside single-quoted shell strings."""
        return path.replace("'", "'\\''")

    def _btn(self, parent, text, cmd, style="TButton", **kw):
        b = ttk.Button(parent, text=text, command=cmd, style=style, **kw)
        # Hover glow effect via cursor
        b.configure(cursor="hand2")
        return b

    def _section(self, parent, title):
        f = tk.Frame(parent, bg=BG)
        hdr = tk.Frame(f, bg=BG)
        hdr.pack(fill="x", padx=4, pady=(6,1))
        tk.Label(hdr, text="▌", bg=BG, fg=BLUE,
                 font=("Consolas", 10, "bold")).pack(side="left")
        tk.Label(hdr, text=title, bg=BG, fg=TEXT,
                 font=FONT_B).pack(side="left", padx=4)
        tk.Frame(f, bg="#1a1a35", height=1).pack(fill="x", padx=4)
        return f

    def _log_widget(self, parent):
        f = tk.Frame(parent, bg="#020208",
                     highlightbackground="#1e2050",
                     highlightthickness=1)
        t = tk.Text(f, bg="#020208", fg="#a0f0c0",
                    font=("Consolas", 8), relief="flat",
                    state="disabled", wrap="word",
                    insertbackground=BLUE,
                    selectbackground="#001535",
                    selectforeground=TEAL,
                    padx=8, pady=6, spacing1=1, spacing3=1)
        sc = ttk.Scrollbar(f, command=t.yview)
        t.configure(yscrollcommand=sc.set)
        # Zebra row tags
        t.tag_configure("zebra_a", background="#020208")
        t.tag_configure("zebra_b", background="#05050f")
        t.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")
        # Track line count for zebra
        t._zebra_count = 0
        return f, t

    def _log(self, widget, msg, color=None):
        def _do():
            widget.configure(state="normal")
            # Zebra striping per line
            for line in msg.split("\n"):
                if not line and msg.endswith("\n") and line == msg.split("\n")[-1]:
                    widget.insert("end", "\n")
                    continue
                widget._zebra_count = getattr(widget, "_zebra_count", 0) + 1
                zebra = "zebra_a" if widget._zebra_count % 2 == 0 else "zebra_b"
                tags = [zebra]
                if color:
                    ctag = f"color_{color.replace('#','')}"
                    widget.tag_configure(ctag, foreground=color)
                    tags.append(ctag)
                widget.insert("end", line + ("\n" if line != msg.split("\n")[-1] else ""), tuple(tags))
            widget.see("end")
            widget.configure(state="disabled")
        self.root.after(0, _do)

    def _make_tree(self, parent, cols, widths=None, height=None):
        f = tk.Frame(parent, bg=BG)
        kw = {}
        if height:
            kw["height"] = height
        t = ttk.Treeview(f, columns=cols, show="headings", selectmode="extended", **kw)
        for i, col in enumerate(cols):
            w = widths[i] if widths else 150
            t.heading(col, text=col)
            t.column(col, width=w)
        sy = ttk.Scrollbar(f, orient="vertical", command=t.yview)
        sx = ttk.Scrollbar(f, orient="horizontal", command=t.xview)
        t.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        t.pack(side="left", fill="both", expand=True)
        sy.pack(side="right", fill="y")
        return f, t

    def _entry(self, parent, var=None, width=20, **kw):
        v = var or tk.StringVar()
        e = tk.Entry(parent, textvariable=v, bg=PANEL, fg=TEXT, font=FONT,
                    insertbackground=GREEN, relief="flat", width=width, **kw)
        return e, v

    def _setstatus(self, msg):
        def _do():
            self.status_var.set(msg)
            self.bot_var.set(msg)
        self.root.after(0, _do)

    def _start_prog(self):
        self.root.after(0, self.progress.start)

    def _stop_prog(self):
        self.root.after(0, self.progress.stop)

    def _set_text(self, widget, content):
        widget.configure(state="normal")
        widget.delete("1.0","end")
        widget.insert("1.0", content)
        widget.configure(state="disabled")

    def _show_popup(self, title, content):
        d = tk.Toplevel(self.root)
        d.title(title)
        d.geometry("700x500")
        d.configure(bg=BG)
        t = scrolledtext.ScrolledText(d, bg="#07070f", fg=TEXT, font=("Consolas",9), relief="flat")
        t.pack(fill="both", expand=True, padx=8, pady=8)
        t.insert("1.0", content)
        t.configure(state="disabled")
        ttk.Button(d, text="📋 Copy", command=lambda: (self.root.clipboard_clear(), self.root.clipboard_append(content))).pack(pady=5)
