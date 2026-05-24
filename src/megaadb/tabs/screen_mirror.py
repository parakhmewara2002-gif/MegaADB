"""Screen Mirror tab — scrcpy launcher (mirror, record, screenshot).

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
import webbrowser
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, BG2, BG3, PANEL,
    GREEN, RED, SUBTEXT, SUCCESS, TEXT, YELLOW,
    FONT, FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class ScreenMirrorTabMixin(TabMixinBase):
    """Adds the '📱 Screen Mirror' tab to MegaADB."""

    def _tab_screen_mirror(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📱 Screen Mirror")
        tk.Label(frame,text="📱 Screen Mirror & Control (scrcpy)",bg=BG,fg=GREEN,font=FONT_BIG).pack(pady=(8,4))
        self.mirror_status_var = tk.StringVar(value="❓ scrcpy: Not checked")
        tk.Label(frame,textvariable=self.mirror_status_var,bg=BG,fg=YELLOW,font=FONT_B).pack(pady=2)
        cfg=tk.Frame(frame,bg=PANEL,padx=12,pady=8); cfg.pack(fill="x",padx=8,pady=4)
        r1=tk.Frame(cfg,bg=PANEL); r1.pack(fill="x",pady=2)
        tk.Label(r1,text="Resolution:",bg=PANEL,fg=TEXT,font=FONT,width=12,anchor="w").pack(side="left")
        self.mirror_res_var=tk.StringVar(value="1280")
        ttk.Combobox(r1,textvariable=self.mirror_res_var,values=["720","1080","1280","1920","original"],
                     width=10,state="readonly").pack(side="left")
        tk.Label(r1,text="  Bitrate:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left",padx=(10,4))
        self.mirror_bit_var=tk.StringVar(value="8")
        ttk.Combobox(r1,textvariable=self.mirror_bit_var,values=["2","4","8","16","32"],
                     width=6,state="readonly").pack(side="left")
        tk.Label(r1,text=" Mbps  FPS:",bg=PANEL,fg=TEXT,font=FONT).pack(side="left",padx=2)
        self.mirror_fps_var=tk.StringVar(value="60")
        ttk.Combobox(r1,textvariable=self.mirror_fps_var,values=["15","30","60","120"],
                     width=6,state="readonly").pack(side="left")
        r2=tk.Frame(cfg,bg=PANEL); r2.pack(fill="x",pady=2)
        self.mirror_touch_var=tk.BooleanVar(value=True)
        tk.Checkbutton(r2,text="Show touches",variable=self.mirror_touch_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left",padx=4)
        self.mirror_always_var=tk.BooleanVar(value=False)
        tk.Checkbutton(r2,text="Always on top",variable=self.mirror_always_var,
                       bg=PANEL,fg=TEXT,font=FONT,selectcolor=PANEL).pack(side="left",padx=10)
        btn_row=tk.Frame(frame,bg=BG3,pady=6); btn_row.pack(fill="x",padx=8)
        for txt,cmd,sty in [("🔍 Check scrcpy",self._mirror_check,"B.TButton"),
                             ("📥 Download",self._mirror_download,"G.TButton"),
                             ("▶ Start Mirror",self._mirror_start,"G.TButton"),
                             ("⏹ Stop",self._mirror_stop,"R.TButton"),
                             ("🎬 Record",self._mirror_record,"P.TButton"),
                             ("📸 Screenshot",self._mirror_screenshot,"O.TButton")]:
            self._btn(btn_row,txt,cmd,sty).pack(side="left",padx=3)
        info=tk.Frame(frame,bg=BG2,padx=12,pady=6); info.pack(fill="x",padx=8,pady=2)
        for t in ["💡 scrcpy: github.com/Genymobile/scrcpy — Free, open-source",
                  "💡 USB Debugging ON hona chahiye | Mouse se phone control karo",
                  "💡 Drag & Drop se APK install karo scrcpy window mein"]:
            tk.Label(info,text=t,bg=BG2,fg=SUBTEXT,font=("Consolas",8)).pack(anchor="w")
        lf,self.mirror_log = self._log_widget(frame); lf.pack(fill="both",expand=True,padx=8,pady=4)
        self.scrcpy_proc = None

    def _get_scrcpy_path(self):
        try:
            r=subprocess.run(["scrcpy","--version"],capture_output=True,timeout=5,
                creationflags=NO_WINDOW)
            if r.returncode==0: return "scrcpy"
        except Exception: pass
        local=os.path.join(_project_root(),"scrcpy","scrcpy.exe")
        return local if os.path.exists(local) else None

    def _mirror_check(self):
        def _do():
            p=self._get_scrcpy_path()
            if p:
                r=subprocess.run([p,"--version"],capture_output=True,text=True,timeout=10,
                    creationflags=NO_WINDOW)
                ver=r.stdout.strip().split("\n")[0] if r.returncode==0 else "found"
                self._log(self.mirror_log,f"✅ scrcpy: {ver}\n",SUCCESS)
                self.root.after(0,lambda:self.mirror_status_var.set(f"✅ {ver}"))
            else:
                self._log(self.mirror_log,"❌ scrcpy not found. Click Download.\n",RED)
                self.root.after(0,lambda:self.mirror_status_var.set("❌ Not installed"))
        threading.Thread(target=_do,daemon=True).start()

    def _mirror_download(self):
        webbrowser.open("https://github.com/Genymobile/scrcpy/releases/latest")
        messagebox.showinfo("📥","Browser mein scrcpy download page khul gaya!\n"
                            "Windows: scrcpy-win64-vX.XX.zip download karo\n"
                            "Usi folder mein 'scrcpy' naam se extract karo")

    def _mirror_start(self):
        if not self._require_device(): return
        p=self._get_scrcpy_path()
        if not p: messagebox.showerror("❌","scrcpy not found!"); return
        cmd=[p,"-s",self._dev()]
        if self.mirror_res_var.get()!="original": cmd+=["--max-size",self.mirror_res_var.get()]
        cmd+=["--video-bit-rate",f"{self.mirror_bit_var.get()}M","--max-fps",self.mirror_fps_var.get()]
        if self.mirror_touch_var.get(): cmd+=["--show-touches"]
        if self.mirror_always_var.get(): cmd+=["--always-on-top"]
        self._log(self.mirror_log,f"▶ {' '.join(cmd)}\n",GREEN)
        def _do():
            self.scrcpy_proc=subprocess.Popen(cmd, creationflags=NO_WINDOW); self.scrcpy_proc.wait()
            self._log(self.mirror_log,"⏹ scrcpy exited.\n",YELLOW)
        threading.Thread(target=_do,daemon=True).start()

    def _mirror_stop(self):
        if self.scrcpy_proc:
            self.scrcpy_proc.terminate(); self.scrcpy_proc=None
            self._log(self.mirror_log,"⏹ Stopped.\n",YELLOW)

    def _mirror_record(self):
        if not self._require_device(): return
        p=self._get_scrcpy_path()
        if not p: messagebox.showerror("❌","scrcpy not found!"); return
        dest=filedialog.asksaveasfilename(defaultextension=".mp4",
             filetypes=[("MP4","*.mp4")],initialfile=f"rec_{int(time.time())}.mp4")
        if not dest: return
        cmd=[p,"-s",self._dev(),"--record",dest,"--no-display"]
        def _do():
            proc=subprocess.Popen(cmd); self._log(self.mirror_log,"🔴 Recording...\n",RED,
                creationflags=NO_WINDOW)
            proc.wait(); self._log(self.mirror_log,f"✅ Saved: {dest}\n",SUCCESS)
        threading.Thread(target=_do,daemon=True).start()

    def _mirror_screenshot(self):
        if not self._require_device(): return
        remote="/sdcard/_ss.png"
        dest=os.path.join(os.path.expanduser("~"),"Desktop",f"ss_{int(time.time())}.png")
        def _do():
            self._adb(["shell",f"screencap -p {remote}"],timeout=15)
            _,err,rc=self._adb(["pull",remote,dest],timeout=30)
            self._adb(["shell",f"rm {remote}"],timeout=5)
            if rc==0:
                self._log(self.mirror_log,f"📸 Saved: {dest}\n",SUCCESS)
                if sys.platform=="win32": os.startfile(dest)
            else: self._log(self.mirror_log,f"❌ {err}\n",RED)
        threading.Thread(target=_do,daemon=True).start()
