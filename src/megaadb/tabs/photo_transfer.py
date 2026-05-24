"""Photo & Video Bulk Transfer tab.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG2, BG3, PANEL, GREEN, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class PhotoTransferTabMixin(TabMixinBase):
    """Adds the '📸 Photos' tab to MegaADB."""

    def _tab_photo_transfer(self):
        frame=ttk.Frame(self.nb,style="Dark.TFrame"); self.nb.add(frame,text="📸 Photos")
        tk.Label(frame,text="📸 Photo & Video Bulk Transfer",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        cfg=tk.Frame(frame,bg=PANEL,padx=12,pady=8); cfg.pack(fill="x",padx=8,pady=4)
        r1=tk.Frame(cfg,bg=PANEL); r1.pack(fill="x",pady=2)
        tk.Label(r1,text="Save to:",bg=PANEL,fg=TEXT,font=FONT_B,width=10,anchor="w").pack(side="left")
        self.photo_dest_var=tk.StringVar(value=os.path.join(os.path.expanduser("~"),"Desktop","Phone_Photos"))
        tk.Entry(r1,textvariable=self.photo_dest_var,bg=BG2,fg=TEXT,font=FONT,
                 width=42,relief="flat",insertbackground=GREEN).pack(side="left",padx=4)
        self._btn(r1,"📁",lambda:self.photo_dest_var.set(filedialog.askdirectory() or self.photo_dest_var.get()),
                  "B.TButton").pack(side="left")
        r2=tk.Frame(cfg,bg=PANEL); r2.pack(fill="x",pady=2)
        self.photo_by_date_var=tk.BooleanVar(value=True)
        self.photo_skip_dup_var=tk.BooleanVar(value=True)
        self.photo_videos_var=tk.BooleanVar(value=True)
        for txt,var in [("📅 Organize by date",self.photo_by_date_var),
                        ("⏭ Skip duplicates",self.photo_skip_dup_var),
                        ("🎬 Include videos",self.photo_videos_var)]:
            tk.Checkbutton(r2,text=txt,variable=var,bg=PANEL,fg=TEXT,font=FONT,
                           selectcolor=PANEL,activebackground=PANEL).pack(side="left",padx=8)
        btn_row=tk.Frame(frame,bg=BG3,pady=6); btn_row.pack(fill="x",padx=8)
        for txt,cmd,sty in [("🔍 Scan Photos",self._photo_scan,"B.TButton"),
                             ("📥 Transfer All",self._photo_transfer,"G.TButton"),
                             ("⏹ Stop",self._photo_stop,"R.TButton"),
                             ("📂 Open Folder",self._photo_open,"TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=4)
        pf=tk.Frame(frame,bg=BG,padx=8); pf.pack(fill="x",padx=8,pady=2)
        self.photo_prog_var=tk.StringVar(value="Ready")
        tk.Label(pf,textvariable=self.photo_prog_var,bg=BG,fg=GREEN,font=FONT_B).pack(side="left")
        self.photo_bar=ttk.Progressbar(pf,length=380,maximum=100,value=0); self.photo_bar.pack(side="left",padx=10)
        lf,self.photo_log=self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=4)
        self.photo_stop_flag=False

    def _photo_scan(self):
        def _do():
            self._start_prog()
            self._log(self.photo_log,"🔍 Scanning photos...\n",GREEN)
            total=0
            for path in ["/sdcard/DCIM/Camera","/sdcard/DCIM","/sdcard/Pictures","/sdcard/Download"]:
                out,_,_=self._adb(["shell",f"find '{path}' -type f 2>/dev/null | wc -l"],timeout=15)
                n=int(out.strip() or 0)
                if n>0: self._log(self.photo_log,f"  📁 {path}: {n} files\n"); total+=n
            self._log(self.photo_log,f"\n✅ Total: {total} files\n",SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _photo_transfer(self):
        if not self._require_device(): return
        dest_root=self.photo_dest_var.get()
        os.makedirs(dest_root,exist_ok=True); self.photo_stop_flag=False
        def _do():
            self._start_prog()
            self._log(self.photo_log,f"📥 Transferring to: {dest_root}\n",GREEN)
            all_files=[]
            for src_path in ["/sdcard/DCIM/Camera","/sdcard/DCIM","/sdcard/Pictures","/sdcard/Download"]:
                out,_,_=self._adb(["shell",f"find '{src_path}' -type f 2>/dev/null"],timeout=30)
                for f in out.strip().splitlines():
                    f=f.strip()
                    if os.path.splitext(f)[1].lower() in [".jpg",".jpeg",".png",".webp",".gif",
                                                           ".mp4",".mkv",".avi",".mov",".3gp"]:
                        all_files.append(f)
            total=len(all_files); tx=sk=er=0
            for idx,rf in enumerate(all_files):
                if self.photo_stop_flag: break
                fname=os.path.basename(rf)
                if self.photo_by_date_var.get():
                    m=re.search(r"(\d{4})[_\-](\d{2})",fname)
                    folder=f"{m.group(1)}-{m.group(2)}" if m else "Other"
                    dd=os.path.join(dest_root,folder)
                else: dd=dest_root
                os.makedirs(dd,exist_ok=True)
                lp=os.path.join(dd,fname)
                if self.photo_skip_dup_var.get() and os.path.exists(lp): sk+=1
                else:
                    _,_,rc=self._adb(["pull",rf,lp],timeout=60)
                    if rc==0: tx+=1
                    else: er+=1
                pct=round((idx+1)/max(total,1)*100)
                self.root.after(0,lambda p=pct,t=f"📥 {idx+1}/{total} ✅{tx} ⏭{sk} ❌{er}":
                    (self.photo_bar.__setitem__("value",p),self.photo_prog_var.set(t)))
            self._log(self.photo_log,f"\n✅ Done! ✅{tx} transferred ⏭{sk} skipped ❌{er} errors\n",SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do,daemon=True).start()

    def _photo_stop(self): self.photo_stop_flag=True; self._log(self.photo_log,"⏹ Stopping...\n",YELLOW)
    def _photo_open(self):
        d=self.photo_dest_var.get(); os.makedirs(d,exist_ok=True)
        if sys.platform=="win32": os.startfile(d)
        else: subprocess.run(["xdg-open",d],check=False)
