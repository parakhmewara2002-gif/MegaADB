"""Scrcpy Pro Screen Mirror tab — full PC control + audio + recording."""

from __future__ import annotations

import re
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, BG, BG3, PANEL, ENTRY_BG, BLUE, GREEN, RED, PURPLE, TEXT, SUBTEXT,
    FONT, FONT_B, FONT_SM, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class ScrcpyProTabMixin(TabMixinBase):
    """Adds the '🪞 Scrcpy Pro' tab to MegaADB."""

    def _tab_scrcpy_pro(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🪞 Scrcpy Pro")
        tk.Label(frame, text="🪞 Scrcpy Pro — Full PC control + audio + recording",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))
        tk.Label(frame, text="Install: sudo apt install scrcpy (Linux) | choco install scrcpy (Windows) | brew install scrcpy (mac)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0, 8))

        st = tk.Frame(frame, bg=PANEL, highlightbackground=BLUE,
                      highlightthickness=1, padx=10, pady=6)
        st.pack(fill="x", padx=10, pady=4)
        self.sc_status_var = tk.StringVar(value="⏳ Checking scrcpy...")
        tk.Label(st, textvariable=self.sc_status_var,
                 bg=PANEL, fg=TEXT, font=("Consolas", 9)).pack(side="left")
        self._btn(st, "🔄 Recheck", lambda: self._sc_check(), "B.TButton").pack(side="right", padx=2)

        opts = tk.Frame(frame, bg=PANEL, padx=10, pady=8); opts.pack(fill="x", padx=10, pady=4)
        tk.Label(opts, text="⚙ Options:", bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        self.sc_audio = tk.BooleanVar(value=True)
        self.sc_record = tk.BooleanVar(value=False)
        self.sc_borderless = tk.BooleanVar(value=False)
        self.sc_always_top = tk.BooleanVar(value=False)
        self.sc_show_touches = tk.BooleanVar(value=False)
        self.sc_stay_awake = tk.BooleanVar(value=True)
        self.sc_turn_screen_off = tk.BooleanVar(value=False)
        self.sc_max_size = tk.StringVar(value="0")
        self.sc_bitrate = tk.StringVar(value="8")
        self.sc_max_fps = tk.StringVar(value="60")
        self.sc_video_codec = tk.StringVar(value="h264")
        self.sc_rotation = tk.StringVar(value="0")
        self.sc_window_title = tk.StringVar(value="")
        self.sc_render_driver = tk.StringVar(value="(default)")

        for label, var in (("🔊 Audio forward", self.sc_audio),
                            ("🎬 Record video", self.sc_record),
                            ("🖼 Borderless", self.sc_borderless),
                            ("📌 Always on top", self.sc_always_top),
                            ("👆 Show touches", self.sc_show_touches),
                            ("☀ Stay awake", self.sc_stay_awake),
                            ("🌙 Turn screen OFF", self.sc_turn_screen_off)):
            tk.Checkbutton(opts, text=label, variable=var,
                           bg=PANEL, fg=TEXT, selectcolor=PANEL,
                           activebackground=PANEL, font=FONT).pack(anchor="w", padx=4)
        nr = tk.Frame(opts, bg=PANEL); nr.pack(fill="x", pady=4)
        for label, var, w in (("Max size px (0=native):", self.sc_max_size, 6),
                                ("Bitrate Mbps:", self.sc_bitrate, 4),
                                ("Max FPS:", self.sc_max_fps, 4),
                                ("Rotation (0/90/180/270):", self.sc_rotation, 4)):
            tk.Label(nr, text=label, bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=(8, 2))
            tk.Entry(nr, textvariable=var, bg=ENTRY_BG, fg=TEXT, font=FONT, width=w).pack(side="left")
        nr2 = tk.Frame(opts, bg=PANEL); nr2.pack(fill="x", pady=4)
        tk.Label(nr2, text="Codec:", bg=PANEL, fg=TEXT, font=FONT).pack(side="left", padx=2)
        ttk.Combobox(nr2, textvariable=self.sc_video_codec,
                     values=["h264", "h265", "av1"], width=8, state="readonly").pack(side="left")

        act = tk.Frame(frame, bg=BG3, pady=6); act.pack(fill="x", padx=10, pady=4)
        self._btn(act, "▶ LAUNCH Scrcpy", lambda: self._sc_launch(), "G.TButton").pack(side="left", padx=2)
        self._btn(act, "🎬 Launch + Record",
                  lambda: self._sc_launch(record=True), "P.TButton").pack(side="left", padx=2)
        self._btn(act, "🔇 Audio only (no display)",
                  lambda: self._sc_launch(audio_only=True), "B.TButton").pack(side="left", padx=2)
        self._btn(act, "🛑 Kill all scrcpy", lambda: self._sc_kill(), "R.TButton").pack(side="left", padx=2)
        self._btn(act, "📋 Show command", lambda: self._sc_show_cmd(), "Y.TButton").pack(side="left", padx=2)

        ws = tk.Frame(frame, bg=PANEL, padx=10, pady=6); ws.pack(fill="x", padx=10, pady=4)
        tk.Label(ws, text="📡 Wireless scrcpy (no USB):",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        wsr = tk.Frame(ws, bg=PANEL); wsr.pack(fill="x", pady=4)
        self._btn(wsr, "Enable tcpip:5555 + launch",
                  lambda: self._sc_wireless(), "G.TButton").pack(side="left", padx=2)
        self._btn(wsr, "Disconnect wireless",
                  lambda: self._sc_disc_wireless(), "R.TButton").pack(side="left", padx=2)

        lf, self.sc_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._sc_check()

    def _sc_check(self):
        import shutil
        path = shutil.which("scrcpy")
        if path:
            try:
                r = subprocess.run(["scrcpy", "--version"], capture_output=True, text=True,
                                    timeout=5, creationflags=NO_WINDOW)
                v = (r.stdout or "").splitlines()[0] if r.stdout else "unknown"
            except Exception:
                v = "?"
            self.sc_status_var.set(f"✅ scrcpy found: {path}  ({v})")
        else:
            self.sc_status_var.set("❌ scrcpy NOT installed.\n   Linux:   sudo apt install scrcpy\n   Windows: choco install scrcpy\n   macOS:   brew install scrcpy")

    def _sc_build_cmd(self, record=False, audio_only=False):
        import shutil
        if not shutil.which("scrcpy"):
            return None
        args = ["scrcpy"]
        if not self.sc_audio.get(): args.append("--no-audio")
        if self.sc_borderless.get(): args.append("--window-borderless")
        if self.sc_always_top.get(): args.append("--always-on-top")
        if self.sc_show_touches.get(): args.append("--show-touches")
        if self.sc_stay_awake.get(): args.append("--stay-awake")
        if self.sc_turn_screen_off.get(): args.append("--turn-screen-off")
        ms = self.sc_max_size.get().strip()
        if ms and ms != "0": args += ["--max-size", ms]
        br = self.sc_bitrate.get().strip()
        if br: args += ["--video-bit-rate", f"{br}M"]
        mf = self.sc_max_fps.get().strip()
        if mf: args += ["--max-fps", mf]
        codec = self.sc_video_codec.get()
        if codec and codec != "h264": args += ["--video-codec", codec]
        rot = self.sc_rotation.get().strip()
        if rot and rot != "0": args += ["--orientation", rot]
        if record or self.sc_record.get():
            dest = filedialog.asksaveasfilename(defaultextension=".mp4",
                                                 initialfile=f"scrcpy_{int(time.time())}.mp4")
            if not dest: return None
            args += ["--record", dest]
        if audio_only:
            args += ["--no-video"]
        if self._dev():
            args += ["-s", self._dev()]
        return args

    def _sc_launch(self, record=False, audio_only=False):
        cmd = self._sc_build_cmd(record, audio_only)
        if not cmd:
            messagebox.showerror("❌", "scrcpy not installed"); return
        self._log(self.sc_log, "▶ " + " ".join(cmd) + "\n", BLUE)
        subprocess.Popen(cmd, creationflags=NO_WINDOW if sys.platform == "win32" else 0)

    def _sc_show_cmd(self):
        cmd = self._sc_build_cmd()
        if not cmd: return
        msg = " ".join(cmd)
        self.root.clipboard_clear(); self.root.clipboard_append(msg)
        messagebox.showinfo("📋", "Copied to clipboard:\n\n" + msg)

    def _sc_kill(self):
        try:
            if sys.platform == "win32":
                subprocess.run(["taskkill", "/F", "/IM", "scrcpy.exe"],
                                capture_output=True, creationflags=NO_WINDOW)
            else:
                subprocess.run(["pkill", "-f", "scrcpy"], capture_output=True)
            self._log(self.sc_log, "🛑 All scrcpy killed\n", RED)
        except Exception as e:
            self._log(self.sc_log, f"❌ {e}\n", RED)

    def _sc_wireless(self):
        if not self._dev():
            messagebox.showwarning("📱", "Connect via USB first"); return

        def _do():
            self._start_prog()
            self._log(self.sc_log, "📡 Enabling tcpip:5555...\n", BLUE)
            self._adb(["tcpip", "5555"], timeout=10); time.sleep(1)
            out, _, _ = self._adb(["shell", "ip", "-f", "inet", "addr", "show", "wlan0"], timeout=10)
            m = re.search(r"inet (\d+\.\d+\.\d+\.\d+)", out or "")
            if not m:
                self._log(self.sc_log, "❌ Couldn't get phone IP — connect to WiFi first\n", RED)
                self._stop_prog(); return
            ip = m.group(1)
            self._log(self.sc_log, f"📡 Phone IP: {ip}\n", GREEN)
            self._adb(["connect", f"{ip}:5555"], timeout=10)
            self._log(self.sc_log, "📡 Connected. Now unplug USB.\n", GREEN)
            self._sc_launch()
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sc_disc_wireless(self):
        out, _, _ = self._adb(["disconnect"], timeout=10)
        self._log(self.sc_log, "🔌 Wireless disconnected\n", RED)
