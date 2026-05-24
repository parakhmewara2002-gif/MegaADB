"""Auto Backup tab — scheduled backup of WhatsApp/Photos/Music/Documents.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL, GREEN, RED, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class AutoBackupTabMixin(TabMixinBase):
    """Adds the '🔄 Auto Backup' tab to MegaADB."""

    def _tab_auto_backup(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="🔄 Auto Backup")
        tk.Label(frame,text="🔄 Auto Backup Scheduler",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        cfg=tk.Frame(frame,bg=PANEL,padx=15,pady=10); cfg.pack(fill="x",padx=8,pady=4)
        tk.Label(cfg,text="📦 What to backup:",bg=PANEL,fg=GREEN,font=FONT_B).pack(anchor="w")
        items_frame=tk.Frame(cfg,bg=PANEL); items_frame.pack(fill="x",pady=4)
        self.ab_items={}
        for item in ["📱 WhatsApp","📸 Photos","📄 Documents","🎵 Music","📇 Contacts"]:
            var=tk.BooleanVar(value=True); self.ab_items[item]=var
            tk.Checkbutton(items_frame,text=item,variable=var,bg=PANEL,fg=TEXT,font=FONT,
                           selectcolor=PANEL,activebackground=PANEL).pack(side="left",padx=8)
        sf=tk.Frame(cfg,bg=PANEL,pady=4); sf.pack(fill="x")
        tk.Label(sf,text="⏰ Schedule:",bg=PANEL,fg=GREEN,font=FONT_B,width=12,anchor="w").pack(side="left")
        self.ab_freq_var=tk.StringVar(value="Daily")
        ttk.Combobox(sf,textvariable=self.ab_freq_var,values=["Manual","Daily","Weekly","Monthly"],
                     width=10,state="readonly").pack(side="left",padx=4)
        tk.Label(sf,text=" Time:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left")
        self.ab_time_var=tk.StringVar(value="02:00")
        tk.Entry(sf,textvariable=self.ab_time_var,width=8,bg=BG2,fg=TEXT,font=FONT,relief="flat").pack(side="left",padx=4)
        tk.Label(sf,text=" Dest:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left")
        self.ab_dest_var=tk.StringVar(value=self.backup_dir)
        tk.Entry(sf,textvariable=self.ab_dest_var,width=28,bg=BG2,fg=TEXT,font=FONT,relief="flat").pack(side="left",padx=4)
        self._btn(sf,"📁",lambda:self.ab_dest_var.set(filedialog.askdirectory() or self.ab_dest_var.get()),"TButton").pack(side="left")
        btn_row=tk.Frame(frame,bg=BG3,pady=6); btn_row.pack(fill="x",padx=8)
        self._ab_status_var = tk.StringVar(value="⏹ Scheduler: Off")
        for txt,cmd,sty in [("▶ Backup Now",self._ab_run_now,"G.TButton"),
                             ("⏰ Start Scheduler",self._ab_start_scheduler,"B.TButton"),
                             ("⏹ Stop Scheduler",self._ab_stop_scheduler,"R.TButton"),
                             ("📂 Open Folder",self._ab_open_dir,"TButton"),
                             ("📄 Export Session",self._export_session,"TButton"),
                             ("📲 Migration Wizard",self._device_migration_wizard,"P.TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=4)
        tk.Label(frame, textvariable=self._ab_status_var, bg=BG, fg=YELLOW, font=FONT_SM).pack(pady=2)
        lf,self.ab_log=self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=6)

    def _ab_run_now(self):
        if not self._require_device(): return
        dest=self.ab_dest_var.get(); os.makedirs(dest,exist_ok=True)
        selected=[k for k,v in self.ab_items.items() if v.get()]
        def _do():
            self._start_prog()
            self._log(self.ab_log,f"🔄 Backup → {dest}\n",GREEN)
            for item in selected:
                self._log(self.ab_log,f"  📦 {item}...\n",YELLOW)
                if "WhatsApp" in item:
                    for p in ["/sdcard/WhatsApp","/sdcard/Android/media/com.whatsapp"]:
                        out,_,rc=self._adb(["shell",f"ls '{p}' 2>/dev/null"],timeout=5)
                        if rc==0:
                            self._adb(["pull",p,os.path.join(dest,"WhatsApp")],timeout=300)
                            self._log(self.ab_log,"    ✅ WhatsApp done\n",SUCCESS); break
                elif "Photos" in item:
                    self._adb(["pull","/sdcard/DCIM",os.path.join(dest,"Photos")],timeout=600)
                    self._log(self.ab_log,"    ✅ Photos done\n",SUCCESS)
                elif "Music" in item:
                    self._adb(["pull","/sdcard/Music",os.path.join(dest,"Music")],timeout=300)
                    self._log(self.ab_log,"    ✅ Music done\n",SUCCESS)
                elif "Documents" in item:
                    self._adb(["pull","/sdcard/Documents",os.path.join(dest,"Documents")],timeout=300)
                    self._log(self.ab_log,"    ✅ Documents done\n",SUCCESS)
            self._log(self.ab_log,f"\n✅ Backup complete! {time.strftime('%H:%M:%S')}\n",SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _ab_start_scheduler(self):
        """Phase 5: Cross-platform in-app backup scheduler using threading."""
        t = self.ab_time_var.get().strip()
        if not re.fullmatch(r'\d{2}:\d{2}', t):
            messagebox.showerror("❌", "Time HH:MM format mein hona chahiye (e.g. 02:00)"); return
        freq = self.ab_freq_var.get()
        if freq == "Manual":
            messagebox.showinfo("ℹ️", "Manual mode mein scheduler nahi chalta.\nSirf 'Backup Now' use karein."); return
        self._ab_timer_active = True
        self._ab_status_var.set(f"✅ Scheduler ON: {freq} at {t}")
        self._log(self.ab_log, f"⏰ Scheduler started: {freq} at {t}\n", GREEN)
        self._log_session("Auto Backup Scheduler", f"{freq} at {t}")

        def _scheduler_loop():
            while self._ab_timer_active:
                now = time.strftime("%H:%M")
                today = time.strftime("%a")
                dom   = time.strftime("%d")
                should_run = False
                if freq == "Daily" and now == t:
                    should_run = True
                elif freq == "Weekly" and today == "Mon" and now == t:
                    should_run = True
                elif freq == "Monthly" and dom == "01" and now == t:
                    should_run = True
                if should_run:
                    self.root.after(0, lambda: self._log(self.ab_log, f"⏰ Scheduled backup triggered: {time.strftime('%Y-%m-%d %H:%M')}\n", YELLOW))
                    self.root.after(100, self._ab_run_now)
                    time.sleep(65)
                else:
                    time.sleep(30)

        threading.Thread(target=_scheduler_loop, daemon=True).start()

    def _ab_stop_scheduler(self):
        self._ab_timer_active = False
        self._ab_status_var.set("⏹ Scheduler: Off")
        self._log(self.ab_log, "⏹ Scheduler stopped.\n", RED)

    def _ab_schedule(self):
        self._ab_start_scheduler()

    def _ab_unschedule(self):
        self._ab_stop_scheduler()

    def _ab_open_dir(self):
        d=self.ab_dest_var.get(); os.makedirs(d,exist_ok=True)
        if sys.platform=="win32": os.startfile(d)
        else: subprocess.run(["xdg-open",d],check=False)
