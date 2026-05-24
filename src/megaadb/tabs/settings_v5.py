"""Settings V5 tab — theme / language / alerts / about sub-tabs.

`_apply_theme` (called by Apply button) stays in main MegaADB as a shared helper.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import sys
import tkinter as tk
from tkinter import ttk, messagebox
from typing import TYPE_CHECKING

from megaadb.config import (
    APP_VERSION,
    BG, BG2, PANEL,
    GREEN, TEXT,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class SettingsV5TabMixin(TabMixinBase):
    """Adds the '⚙️ Settings' tab to MegaADB."""

    def _tab_settings_v5(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="⚙️ Settings")
        tk.Label(frame,text="⚙️ Settings & Preferences",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        nb2=ttk.Notebook(frame); nb2.pack(fill="both",expand=True,padx=6,pady=4)
        ft=ttk.Frame(nb2); nb2.add(ft,text="🎨 Theme")
        tk.Label(ft,text="Choose theme:",bg=BG,fg=GREEN,font=FONT_B).pack(anchor="w",padx=15,pady=8)
        tg=tk.Frame(ft,bg=BG); tg.pack(padx=15)
        for i,(key,label,bgc,fgc) in enumerate([("dark","🌙 Dark","#0d0d1a","#00ff88"),
                                                 ("light","☀️ Light","#f0f2f5","#00aa55"),
                                                 ("amoled","⬛ AMOLED","#000000","#00ff00"),
                                                 ("uggamer","⚡ UGGAMER","#0a0015","#aa00ff")]):
            card=tk.Frame(tg,bg=bgc,padx=18,pady=12); card.grid(row=0,column=i,padx=8,pady=6)
            tk.Label(card,text=label,bg=bgc,fg=fgc,font=FONT_BIG).pack()
            self._btn(card,"Apply",lambda k=key:self._apply_theme(k),"G.TButton").pack(pady=4)
        fl=ttk.Frame(nb2); nb2.add(fl,text="🌐 Language")
        tk.Label(fl,text="Select Language / زبان / भाषा:",bg=BG,fg=GREEN,font=FONT_B).pack(anchor="w",padx=15,pady=8)
        self.lang_var=tk.StringVar(value=self.language)
        for code,name in [("en","🇬🇧 English"),("ur","🇵🇰 اردو (Urdu)"),("hi","🇮🇳 हिंदी (Hindi)")]:
            tk.Radiobutton(fl,text=name,variable=self.lang_var,value=code,
                           bg=BG,fg=TEXT,font=FONT_B,selectcolor=BG,activebackground=BG,
                           command=lambda c=code:setattr(self,"language",c)).pack(anchor="w",padx=20,pady=6)
        fa=ttk.Frame(nb2); nb2.add(fa,text="🔔 Alerts")
        af=tk.Frame(fa,bg=PANEL,padx=15,pady=10); af.pack(fill="x",padx=8,pady=8)
        self.alert_batt_var=tk.BooleanVar(value=True)
        r1=tk.Frame(af,bg=PANEL); r1.pack(fill="x",pady=3)
        tk.Checkbutton(r1,text="🔋 Battery low alert at %:",variable=self.alert_batt_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left")
        self.alert_batt_lvl=tk.IntVar(value=20)
        tk.Spinbox(r1,from_=5,to=50,textvariable=self.alert_batt_lvl,width=5,
                   bg=BG2,fg=TEXT,font=FONT).pack(side="left",padx=6)
        self.alert_disc_var=tk.BooleanVar(value=True)
        tk.Checkbutton(af,text="🔌 Device disconnect alert",variable=self.alert_disc_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(anchor="w",pady=3)
        self.alert_crash_var=tk.BooleanVar(value=False)
        tk.Checkbutton(af,text="💥 App crash detection (logcat)",variable=self.alert_crash_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(anchor="w",pady=3)
        self._btn(af,"💾 Save",lambda:(setattr(self,"alert_battery_pct",self.alert_batt_lvl.get()),
                                       messagebox.showinfo("✅","Saved!")),"G.TButton").pack(pady=8)
        fab=ttk.Frame(nb2); nb2.add(fab,text="ℹ️ About")
        about=f"""
  ⚡ MEGA ADB Explorer {APP_VERSION}
  ━━━━━━━━━━━━━━━━━━━━━━━━━
  Powered by UGGAMER
  All-in-One Android ADB Tool
  Python {sys.version.split()[0]} + tkinter

  ✅ 30+ Tabs | AI Agent Mode
  ✅ Real-Time Dashboard
  ✅ Health Center (Battery+Storage)
  ✅ Screen Mirror (scrcpy)
  ✅ SMS Backup Pro
  ✅ Photo Bulk Transfer
  ✅ Auto Backup Scheduler
  ✅ Malware Scanner
  ✅ App Locker & Bloatware
  ✅ Command History & Favorites
  ✅ WiFi ADB Auto-Connect
  ✅ Web Remote Control
  ✅ 4 Themes | 3 Languages
  ✅ Multi-AI (Claude/GPT/Gemini/Groq)
"""
        tk.Label(fab,text=about,bg=BG,fg=TEXT,font=("Consolas",9),justify="left").pack(padx=20,pady=10,anchor="w")
