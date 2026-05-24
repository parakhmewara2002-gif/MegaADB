"""Cam+Mic→PC tab — use phone camera and mic as PC peripherals.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import threading
import time
import tkinter as tk
import urllib.request
import webbrowser
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW,
    BG, ENTRY_BG, PANEL, BLUE, GREEN, PURPLE, RED, SUBTEXT, TEXT,
    FONT, FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class CamMicPcTabMixin(TabMixinBase):
    """Adds the '🎥 Cam+Mic→PC' tab to MegaADB."""

    def _tab_cam_mic_pc(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🎥 Cam+Mic→PC")

        tk.Label(frame, text="🎥 Phone Camera + Mic as PC peripheral",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Phone ka mic + camera PC pe use karo — wired (USB) ya wireless (WiFi)",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        mc = tk.Frame(frame, bg=PANEL,
                      highlightbackground=GREEN, highlightthickness=1,
                      padx=10, pady=8)
        mc.pack(fill="x", padx=10, pady=4)
        tk.Label(mc, text="🎤 Phone MIC → PC speakers / virtual mic",
                 bg=PANEL, fg=GREEN, font=FONT_B).pack(anchor="w")
        tk.Label(mc, text="Uses scrcpy --audio-source=mic --no-video. Phone mic ka audio PC ke speakers se aata hai (Android 11+).",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM).pack(anchor="w", pady=2)
        mb = tk.Frame(mc, bg=PANEL); mb.pack(fill="x", pady=4)
        self._btn(mb, "▶ Start MIC → PC (scrcpy)",
                  lambda: self._cmp_mic_start(), "G.TButton").pack(side="left", padx=2)
        self._btn(mb, "⏹ Stop",
                  lambda: self._cmp_mic_stop(), "R.TButton").pack(side="left", padx=2)
        self._btn(mb, "📖 Virtual mic setup (Zoom/Meet)",
                  lambda: self._cmp_vmic_guide(), "Y.TButton").pack(side="left", padx=2)
        self._btn(mb, "🔊 Record mic to WAV",
                  lambda: self._cmp_mic_record(), "P.TButton").pack(side="left", padx=2)

        cc = tk.Frame(frame, bg=PANEL,
                      highlightbackground=BLUE, highlightthickness=1,
                      padx=10, pady=8)
        cc.pack(fill="x", padx=10, pady=4)
        tk.Label(cc, text="📷 Phone CAMERA → PC viewer / virtual webcam",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        tk.Label(cc, text="2 methods: (1) DroidCam (recommended) — installs app on phone, gives virtual webcam on PC. (2) IP Webcam — MJPEG in browser.",
                 bg=PANEL, fg=SUBTEXT, font=FONT_SM, wraplength=900,
                 justify="left").pack(anchor="w", pady=2)
        cb1 = tk.Frame(cc, bg=PANEL); cb1.pack(fill="x", pady=4)
        tk.Label(cb1, text="DroidCam:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=2)
        self._btn(cb1, "📦 Install on phone (Play Store link)",
                  lambda: webbrowser.open("https://play.google.com/store/apps/details?id=com.dev47apps.obsdroidcam"), "B.TButton").pack(side="left", padx=2)
        self._btn(cb1, "💻 PC client download",
                  lambda: webbrowser.open("https://www.dev47apps.com/droidcam/linux/"), "G.TButton").pack(side="left", padx=2)
        self._btn(cb1, "▶ Launch droidcam-cli (USB)",
                  lambda: self._cmp_droidcam_usb(), "P.TButton").pack(side="left", padx=2)
        self._btn(cb1, "📡 Launch droidcam-cli (WiFi)",
                  lambda: self._cmp_droidcam_wifi(), "Y.TButton").pack(side="left", padx=2)
        cb2 = tk.Frame(cc, bg=PANEL); cb2.pack(fill="x", pady=4)
        tk.Label(cb2, text="IP Webcam:", bg=PANEL, fg=BLUE, font=FONT_B).pack(side="left", padx=2)
        self._btn(cb2, "📦 Install on phone",
                  lambda: webbrowser.open("https://play.google.com/store/apps/details?id=com.pas.webcam"), "B.TButton").pack(side="left", padx=2)
        self.cmp_ipcam = tk.StringVar(value="http://192.168.1.100:8080")
        tk.Entry(cb2, textvariable=self.cmp_ipcam, bg=ENTRY_BG, fg=TEXT,
                 font=FONT, width=30).pack(side="left", padx=4)
        self._btn(cb2, "👁 Open viewer (browser)",
                  lambda: webbrowser.open(self.cmp_ipcam.get()), "G.TButton").pack(side="left", padx=2)
        self._btn(cb2, "📺 Open MJPEG stream inline",
                  lambda: self._cmp_ipcam_inline(), "P.TButton").pack(side="left", padx=2)

        vc = tk.Frame(frame, bg=PANEL,
                      highlightbackground=PURPLE, highlightthickness=1,
                      padx=10, pady=8)
        vc.pack(fill="x", padx=10, pady=4)
        tk.Label(vc, text="🎥 Virtual webcam setup (for Zoom/Meet/Teams)",
                 bg=PANEL, fg=PURPLE, font=FONT_B).pack(anchor="w")
        vb = tk.Frame(vc, bg=PANEL); vb.pack(fill="x", pady=4)
        self._btn(vb, "📖 Linux (v4l2loopback)",
                  lambda: self._cmp_vcam_linux_guide(), "B.TButton").pack(side="left", padx=2)
        self._btn(vb, "📖 Windows (OBS Virtual Cam)",
                  lambda: self._cmp_vcam_win_guide(), "B.TButton").pack(side="left", padx=2)
        self._btn(vb, "📖 macOS",
                  lambda: self._cmp_vcam_mac_guide(), "B.TButton").pack(side="left", padx=2)
        self._btn(vb, "⚙ Detect installed tools",
                  lambda: self._cmp_detect_tools(), "G.TButton").pack(side="left", padx=2)

        lf, self.cmp_log = self._log_widget(frame); lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

        self._cmp_mic_proc = None
        self._cmp_dc_proc = None

    def _cmp_mic_start(self):
        if not shutil.which("scrcpy"):
            messagebox.showerror("❌","scrcpy not installed. Tab '🪞 Scrcpy Pro' → install guide"); return
        if self._cmp_mic_proc:
            messagebox.showinfo("▶","Already running"); return
        cmd = ["scrcpy","--audio-source=mic","--no-video","--no-control"]
        if self._dev(): cmd += ["-s", self._dev()]
        self._cmp_mic_proc = subprocess.Popen(cmd, creationflags=NO_WINDOW)
        self._log(self.cmp_log, "🎤 ▶ " + " ".join(cmd) + "\n  Phone mic audio now plays on PC speakers.\n", GREEN)

    def _cmp_mic_stop(self):
        if self._cmp_mic_proc:
            try: self._cmp_mic_proc.terminate()
            except Exception: pass
            self._cmp_mic_proc = None
            self._log(self.cmp_log, "⏹ Mic stopped\n", RED)

    def _cmp_mic_record(self):
        dest = filedialog.asksaveasfilename(defaultextension=".wav",
                                             initialfile=f"phone_mic_{int(time.time())}.wav")
        if not dest: return
        if not shutil.which("scrcpy"):
            messagebox.showerror("❌","scrcpy not installed"); return
        cmd = ["scrcpy","--audio-source=mic","--no-video","--no-control",
                "--record", dest, "--record-format=wav"]
        if self._dev(): cmd += ["-s", self._dev()]
        if not messagebox.askyesno("🔴 Record","Recording. Click STOP scrcpy window when done."): return
        subprocess.Popen(cmd, creationflags=NO_WINDOW)
        self._log(self.cmp_log, f"🎙 Recording to {dest}\n  Close scrcpy window to stop.\n", BLUE)

    def _cmp_vmic_guide(self):
        guide = """📖 Virtual MIC Setup (use phone mic in Zoom/Meet/Teams)
═══════════════════════════════════════════════════════

ISSUE: scrcpy mic plays on PC SPEAKERS, but apps like Zoom
need a MIC input. Use loopback / virtual audio device.

━━━ LINUX (PulseAudio) ━━━
  1. Create virtual sink:
     pactl load-module module-null-sink sink_name=virtmic
  2. Create loopback from scrcpy output → virtual sink:
     # Find scrcpy's output stream
     pactl list short sink-inputs
     # Loopback that source-output to virtmic
     pactl load-module module-loopback source=virtmic.monitor sink=@DEFAULT_SINK@
  3. In Zoom: Mic = "Monitor of virtmic"

━━━ LINUX (Pipewire — modern) ━━━
  qpwgraph (GUI) — drag scrcpy output → into a virtual mic node

━━━ WINDOWS ━━━
  Install VB-Audio Cable: https://vb-audio.com/Cable/
  Set scrcpy default output → CABLE Input
  In Zoom: Mic = CABLE Output

━━━ macOS ━━━
  Install BlackHole: https://existential.audio/blackhole/
  Aggregate Device in Audio MIDI Setup
  In Zoom: Mic = BlackHole 2ch

━━━ OBS-BASED (cross-platform) ━━━
  Add scrcpy as audio source in OBS
  Use OBS audio monitoring → virtual cable
  Capture in Zoom from that cable

━━━ ALTERNATIVE: Use phone as Bluetooth mic ━━━
  Pair phone to PC via Bluetooth → use HFP profile
"""
        self._show_popup("📖 Virtual Mic Setup", guide)

    def _cmp_droidcam_usb(self):
        dc = shutil.which("droidcam-cli")
        if not dc:
            messagebox.showerror("❌","droidcam-cli not installed.\n  Linux: download from dev47apps.com/droidcam/linux/\n  Windows: install DroidCam Client"); return
        if self._cmp_dc_proc:
            messagebox.showinfo("▶","Already running"); return
        self._adb(["forward","tcp:4747","tcp:4747"], timeout=10)
        cmd = ["droidcam-cli","-a","127.0.0.1","4747"]
        self._cmp_dc_proc = subprocess.Popen(cmd, creationflags=NO_WINDOW)
        self._log(self.cmp_log, f"📷 DroidCam USB started → /dev/video0 (Linux)\n  Use in Zoom/Meet as 'DroidCam' webcam\n", GREEN)

    def _cmp_droidcam_wifi(self):
        ip = simpledialog.askstring("DroidCam WiFi","Phone IP shown in DroidCam app:", parent=self.root, initialvalue="192.168.1.100")
        if not ip: return
        dc = shutil.which("droidcam-cli")
        if not dc:
            messagebox.showerror("❌","droidcam-cli not installed"); return
        cmd = ["droidcam-cli", ip, "4747"]
        self._cmp_dc_proc = subprocess.Popen(cmd, creationflags=NO_WINDOW)
        self._log(self.cmp_log, f"📷 DroidCam WiFi {ip}:4747 → /dev/video0\n", GREEN)

    def _cmp_ipcam_inline(self):
        url = self.cmp_ipcam.get().rstrip("/") + "/video"
        d = tk.Toplevel(self.root); d.title(f"📺 IP Webcam — {url}"); d.geometry("680x540"); d.configure(bg=BG)
        try:
            from PIL import Image, ImageTk
            cv = tk.Canvas(d, width=640, height=480, bg="#000005", highlightthickness=0)
            cv.pack(padx=10, pady=10)
            tk.Label(d, text=f"Stream: {url}", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()
            running = [True]
            tk.Button(d, text="⏹ Stop", command=lambda: running.__setitem__(0, False),
                      bg="#0d0d20", fg=RED, font=FONT_B, relief="flat").pack(pady=4)
            d.protocol("WM_DELETE_WINDOW", lambda: (running.__setitem__(0, False), d.destroy()))
            def _stream():
                try:
                    stream = urllib.request.urlopen(url, timeout=10)
                    bytes_buf = b""
                    while running[0]:
                        bytes_buf += stream.read(4096)
                        a = bytes_buf.find(b"\xff\xd8"); b = bytes_buf.find(b"\xff\xd9")
                        if a != -1 and b != -1 and b > a:
                            jpg = bytes_buf[a:b+2]; bytes_buf = bytes_buf[b+2:]
                            img = Image.open(io.BytesIO(jpg)); img.thumbnail((640,480))
                            photo = ImageTk.PhotoImage(img)
                            try:
                                cv.image = photo
                                cv.create_image(320, 240, image=photo)
                            except Exception: break
                except Exception as e:
                    self._log(self.cmp_log, f"❌ stream: {e}\n", RED)
            threading.Thread(target=_stream, daemon=True).start()
        except ImportError:
            messagebox.showerror("❌","pip install pillow")

    def _cmp_detect_tools(self):
        tools = {
            "scrcpy": shutil.which("scrcpy"),
            "droidcam-cli": shutil.which("droidcam-cli"),
            "v4l2loopback (Linux)": os.path.exists("/dev/video0"),
            "pactl (PulseAudio)": shutil.which("pactl"),
            "pw-cli (Pipewire)": shutil.which("pw-cli"),
            "obs": shutil.which("obs"),
            "ffmpeg": shutil.which("ffmpeg"),
        }
        text = "\n".join(f"  {'✅' if v else '❌'} {k}: {v or 'not found'}" for k, v in tools.items())
        self._show_popup("⚙ Detected tools", text)

    def _cmp_vcam_linux_guide(self):
        guide = """📖 Virtual Webcam — Linux (v4l2loopback)
═══════════════════════════════════════════

INSTALL:
  sudo apt install v4l2loopback-dkms v4l-utils
  sudo modprobe v4l2loopback devices=1 video_nr=42 card_label="DroidCam"
  # Verify: ls /dev/video*

DROIDCAM (USB):
  adb forward tcp:4747 tcp:4747
  droidcam-cli -v -a 127.0.0.1 4747

DROIDCAM (WiFi):
  droidcam-cli -v <phone-ip> 4747
  # Now /dev/video42 has phone camera

SCRCPY CAMERA (if supported):
  scrcpy --video-source=camera --camera-id=0

IP WEBCAM + ffmpeg → v4l2:
  ffmpeg -i http://<phone-ip>:8080/video -f v4l2 /dev/video42

USE IN ZOOM/MEET/TEAMS:
  Select camera: "DroidCam" or "v4l2loopback"

PERSIST modprobe ON BOOT:
  echo "v4l2loopback" | sudo tee /etc/modules-load.d/v4l2loopback.conf
  echo "options v4l2loopback devices=1 video_nr=42 card_label='DroidCam'" \\
    | sudo tee /etc/modprobe.d/v4l2loopback.conf
"""
        self._show_popup("📖 Linux v4l2loopback", guide)

    def _cmp_vcam_win_guide(self):
        guide = """📖 Virtual Webcam — Windows
═══════════════════════════════════════════

DROIDCAM (easiest):
  1. Install DroidCam from dev47apps.com
  2. Install DroidCam Client on PC
  3. Plug phone via USB OR enter phone WiFi IP in PC client
  4. Click Connect
  5. Phone appears as "DroidCam Video" in Zoom/Meet/Teams

IRIUN WEBCAM (alternative):
  https://iriun.com/ — same workflow

OBS VIRTUAL CAMERA (advanced):
  1. Install OBS Studio
  2. Add Source: "Video Capture Device" — choose DroidCam output
  3. Tools → Virtual Camera → Start
  4. Apps see "OBS Virtual Camera"

SCRCPY CAMERA:
  scrcpy --video-source=camera --camera-id=0
  (records phone camera in scrcpy window; combine with OBS for virtual cam)
"""
        self._show_popup("📖 Windows Virtual Cam", guide)

    def _cmp_vcam_mac_guide(self):
        guide = """📖 Virtual Webcam — macOS
═══════════════════════════════════════

CAMOSDX (recommended):
  https://reincubate.com/camo/
  Cable + app combo — phone becomes high-quality webcam

DROIDCAM macOS:
  Available; same setup as Linux/Windows

OBS + macOS Virtual Camera (built-in to OBS 26+):
  Add DroidCam source → Start Virtual Camera

EpocCam:
  https://www.elgato.com/en/epoccam
  Easy iOS/Android → Mac webcam

iOS Continuity Camera (macOS Ventura+):
  iPhone wireless camera built-in to macOS
"""
        self._show_popup("📖 macOS Virtual Cam", guide)
