"""WhatsApp tab — WhatsApp + WA Business backup/restore.

Helpers (_detect_wa, _backup_wa, _restore_wa, etc.) live in main MegaADB.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL,
    GREEN, SUBTEXT, SUCCESS, TEXT, WARNING,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class WhatsappTabMixin(TabMixinBase):
    """Adds the '💬 WhatsApp' tab to MegaADB."""

    def _tab_whatsapp(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="💬 WhatsApp")
        tk.Label(frame, text="WhatsApp & Business Transfer", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=10)

        cards = tk.Frame(frame, bg=BG)
        cards.pack(fill="x", padx=15)

        for title, key, fg_col in [("💬 WhatsApp","wa",SUCCESS), ("💼 WA Business","wab",WARNING)]:
            card = tk.LabelFrame(cards, text=f" {title} ", bg=PANEL, fg=fg_col, font=FONT_B, labelanchor="n")
            card.pack(side="left", fill="both", expand=True, padx=8, pady=8, ipady=8)
            setattr(self, f"{key}_status", tk.StringVar(value="❓ Not checked"))
            tk.Label(card, textvariable=getattr(self, f"{key}_status"), bg=PANEL, fg=TEXT, font=FONT).pack(pady=5)
            setattr(self, f"{key}_size", tk.StringVar(value="Size: Unknown"))
            tk.Label(card, textvariable=getattr(self, f"{key}_size"), bg=PANEL, fg=SUBTEXT, font=FONT).pack()
            for txt, cmd, sty in [
                ("🔍 Detect", lambda k=key: self._detect_wa(k), "B.TButton"),
                ("💾 Backup to PC", lambda k=key: self._backup_wa(k), "G.TButton"),
                ("📲 Restore to Phone", lambda k=key: self._restore_wa(k), "B.TButton"),
                ("📁 Browse Folder", lambda k=key: self._browse_wa(k), "TButton"),
                ("🗑 Clear WA Cache", lambda k=key: self._clear_wa_cache(k), "R.TButton"),
            ]:
                self._btn(card, txt, cmd, sty).pack(pady=2, fill="x", padx=15)

        # Backup location
        bl = tk.Frame(frame, bg=BG3, pady=8)
        bl.pack(fill="x", padx=15, pady=5)
        tk.Label(bl, text="📁 Backup Folder:", bg=BG3, fg=GREEN, font=FONT_B).pack(side="left", padx=8)
        self.wa_backup_var = tk.StringVar(value=self.backup_dir)
        tk.Label(bl, textvariable=self.wa_backup_var, bg=BG3, fg=TEXT, font=FONT).pack(side="left", padx=5)
        self._btn(bl, "Change", self._change_backup_loc).pack(side="left", padx=8)
        self._btn(bl, "📂 Open", self._open_backup_folder, "G.TButton").pack(side="left")

        # Log
        tk.Label(frame, text="Transfer Log:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w", padx=20, pady=(8,2))
        lf, self.wa_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=15, pady=(0,8))
