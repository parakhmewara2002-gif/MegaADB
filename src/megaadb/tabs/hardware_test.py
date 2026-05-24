"""Hardware Test tab — display/touch/sensor/audio/camera/GPS/vibrator tests.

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
    ADB_PATH, NO_WINDOW,
    BG, BG3, PANEL, BLUE, GREEN, RED, SUBTEXT, YELLOW,
    FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class HardwareTestTabMixin(TabMixinBase):
    """Adds the '🧪 HW Test' tab to MegaADB."""

    def _tab_hardware_test(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🧪 HW Test")

        tk.Label(frame, text="🧪 Hardware Test Suite",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame,
                 text="Test phone hardware: touch, display, sensors, mic, speaker, camera, GPS, vibrator.",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        disp = tk.Frame(frame, bg=PANEL, padx=10, pady=8)
        disp.pack(fill="x", padx=10, pady=4)
        tk.Label(disp, text="🖥 Display Tests",
                 bg=PANEL, fg=BLUE, font=FONT_B).pack(anchor="w")
        d1 = tk.Frame(disp, bg=PANEL); d1.pack(fill="x", pady=2)
        for color, label, sty in [
            ("#ff0000", "🔴 Red Test",   "R.TButton"),
            ("#00ff00", "🟢 Green Test", "G.TButton"),
            ("#0000ff", "🔵 Blue Test",  "B.TButton"),
            ("#ffffff", "⚪ White Test", "TButton"),
            ("#000000", "⚫ Black Test", "TButton"),
        ]:
            self._btn(d1, label, lambda c=color: self._ht_color_test(c), sty).pack(side="left", padx=2)
        self._btn(d1, "🎨 RGB Cycle (dead pixel)",
                  lambda: self._ht_rgb_cycle(), "P.TButton").pack(side="left", padx=2)
        self._btn(d1, "📏 Grid (touch test)",
                  lambda: self._ht_touch_grid(), "Y.TButton").pack(side="left", padx=2)

        touch = tk.Frame(frame, bg=BG3, pady=4)
        touch.pack(fill="x", padx=10, pady=4)
        tk.Label(touch, text="✋ Touch / Input:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(touch, "Touch Coords (real-time)",
                  lambda: self._ht_touch_events(), "G.TButton").pack(side="left", padx=2)
        self._btn(touch, "Multitouch Slot Count",
                  lambda: self._ht_multitouch_info(), "B.TButton").pack(side="left", padx=2)
        self._btn(touch, "Calibration Info",
                  lambda: self._ht_calibration(), "P.TButton").pack(side="left", padx=2)

        sens = tk.Frame(frame, bg=BG3, pady=4)
        sens.pack(fill="x", padx=10, pady=4)
        tk.Label(sens, text="📡 Sensors:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(sens, "List All Sensors",
                  lambda: self._ht_sensor_list(), "G.TButton").pack(side="left", padx=2)
        self._btn(sens, "Live Accel/Gyro",
                  lambda: self._ht_sensor_live(), "B.TButton").pack(side="left", padx=2)
        self._btn(sens, "Proximity",
                  lambda: self._ht_sensor_proximity(), "P.TButton").pack(side="left", padx=2)
        self._btn(sens, "Light",
                  lambda: self._ht_sensor_light(), "Y.TButton").pack(side="left", padx=2)
        self._btn(sens, "Compass",
                  lambda: self._ht_sensor_compass(), "O.TButton").pack(side="left", padx=2)

        audio = tk.Frame(frame, bg=BG3, pady=4)
        audio.pack(fill="x", padx=10, pady=4)
        tk.Label(audio, text="🔊 Audio:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(audio, "🎤 Mic Record 5s",
                  lambda: self._ht_mic_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(audio, "🔊 Speaker Tone",
                  lambda: self._ht_speaker_test(), "B.TButton").pack(side="left", padx=2)
        self._btn(audio, "📻 Audio Routes",
                  lambda: self._ht_audio_routes(), "P.TButton").pack(side="left", padx=2)

        misc = tk.Frame(frame, bg=BG3, pady=4)
        misc.pack(fill="x", padx=10, pady=4)
        tk.Label(misc, text="📸 Camera / GPS / Other:",
                 bg=BG3, fg=BLUE, font=FONT_B).pack(side="left", padx=6)
        self._btn(misc, "📸 Open Camera",
                  lambda: self._ht_camera_test(), "G.TButton").pack(side="left", padx=2)
        self._btn(misc, "📡 GPS Status",
                  lambda: self._ht_gps_status(), "B.TButton").pack(side="left", padx=2)
        self._btn(misc, "📳 Vibrator Test",
                  lambda: self._ht_vibrator(), "P.TButton").pack(side="left", padx=2)
        self._btn(misc, "🔵 Bluetooth Info",
                  lambda: self._ht_bluetooth_info(), "Y.TButton").pack(side="left", padx=2)
        self._btn(misc, "🔋 Battery Health",
                  lambda: self._ht_battery_health(), "O.TButton").pack(side="left", padx=2)
        self._btn(misc, "🌡 Temperatures",
                  lambda: self._ht_temperatures(), "R.TButton").pack(side="left", padx=2)

        rep = tk.Frame(frame, bg=BG3, pady=4)
        rep.pack(fill="x", padx=10, pady=4)
        self._btn(rep, "📊 Run Full Test Report",
                  lambda: self._ht_full_report(), "G.TButton").pack(side="left", padx=2)
        self._btn(rep, "💾 Save Report",
                  lambda: self._ht_save_report(), "B.TButton").pack(side="left", padx=2)

        lf, self.ht_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _ht_color_test(self, color):
        d = tk.Toplevel(self.root)
        d.title(f"Color Test — {color}")
        d.attributes("-fullscreen", True)
        d.configure(bg=color)
        tk.Label(d, text="Click anywhere to close",
                 bg=color, fg=("#000" if color in ("#ffffff","#ffe600") else "#fff"),
                 font=("Consolas", 10)).pack(side="bottom", pady=10)
        d.bind("<Button-1>", lambda e: d.destroy())
        d.bind("<Escape>",   lambda e: d.destroy())

    def _ht_rgb_cycle(self):
        d = tk.Toplevel(self.root)
        d.title("RGB Cycle — Dead Pixel Hunt")
        d.attributes("-fullscreen", True)
        colors = ["#ff0000","#00ff00","#0000ff","#ffffff","#000000","#ffff00","#00ffff","#ff00ff"]
        idx = [0]
        d.configure(bg=colors[0])
        d.bind("<Button-1>", lambda e: d.destroy())
        d.bind("<Escape>",   lambda e: d.destroy())
        def _cycle():
            try:
                if d.winfo_exists():
                    idx[0] = (idx[0]+1) % len(colors)
                    d.configure(bg=colors[idx[0]])
                    d.after(1500, _cycle)
            except Exception:
                pass
        d.after(1500, _cycle)

    def _ht_touch_grid(self):
        d = tk.Toplevel(self.root)
        d.title("Touch Grid Test")
        d.geometry("600x500")
        d.configure(bg="#000")
        c = tk.Canvas(d, bg="#000", highlightthickness=0)
        c.pack(fill="both", expand=True)
        W, H = 600, 500
        for x in range(0, W, 40):
            c.create_line(x, 0, x, H, fill="#0a4")
        for y in range(0, H, 40):
            c.create_line(0, y, W, y, fill="#0a4")
        def _draw(e):
            c.create_oval(e.x-6, e.y-6, e.x+6, e.y+6, fill="#0f0", outline="")
        c.bind("<B1-Motion>", _draw)
        c.bind("<Button-1>",  _draw)
        tk.Label(d, text="Drag to test touch — dead zones won't draw",
                 bg="#000", fg="#0f0", font=FONT_SM).pack(side="bottom", pady=4)

    def _ht_touch_events(self):
        if not self._dev():
            messagebox.showwarning("📱","No device."); return
        def _do():
            self._log(self.ht_log, "✋ Live touch events (touch device screen)...\n", BLUE)
            try:
                p = subprocess.Popen([ADB_PATH,"shell","getevent","-lt","/dev/input/event2"],
                                     stdout=subprocess.PIPE, text=True, creationflags=NO_WINDOW)
                start = time.time()
                for line in iter(p.stdout.readline, ""):
                    if time.time() - start > 15:
                        p.terminate(); break
                    self._log(self.ht_log, line)
                self._log(self.ht_log, "⏹ Stopped (15s).\n", YELLOW)
            except Exception as e:
                self._log(self.ht_log, f"❌ {e}\n", RED)
        threading.Thread(target=_do, daemon=True).start()

    def _ht_multitouch_info(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","getevent","-i"], timeout=10)
            self._log(self.ht_log, "✋ Multitouch device info:\n" + (out or "(empty)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_calibration(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","input"], timeout=15)
            lines = (out or "").splitlines()[:80]
            self._log(self.ht_log, "🎯 Input/calibration (truncated):\n" + "\n".join(lines) + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_list(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=15)
            lines = []
            for ln in (out or "").splitlines():
                if any(k in ln for k in ("Sensor List","handle=","TYPE_","vendor","Vendor:")):
                    lines.append(ln)
            txt = "\n".join(lines[:200]) if lines else (out[:3000] if out else "(empty)")
            self._log(self.ht_log, "📡 Sensors:\n" + txt + "\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_live(self):
        def _do():
            self._start_prog()
            self._log(self.ht_log, "📡 Reading accel/gyro snapshot (move device for change)...\n", BLUE)
            for label, _ in (("Accelerometer","accelerometer"),
                              ("Gyroscope","gyroscope"),
                              ("Magnetic","magnetic_field")):
                out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
                m = re.search(rf"{label}.*?([+-]?\d+\.\d+).*?([+-]?\d+\.\d+).*?([+-]?\d+\.\d+)", out, re.S|re.I)
                if m:
                    self._log(self.ht_log, f"  {label}: x={m.group(1)} y={m.group(2)} z={m.group(3)}\n")
                else:
                    self._log(self.ht_log, f"  {label}: (no recent data)\n", SUBTEXT)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_proximity(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
            m = re.search(r"[Pp]roximity.*?([\d.]+)", out)
            if m:
                self._log(self.ht_log, f"📡 Proximity: {m.group(1)} cm\n", GREEN)
            else:
                self._log(self.ht_log, "📡 Cover sensor → wave hand → re-run.\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_light(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
            m = re.search(r"[Ll]ight.*?([\d.]+)\s*lux", out)
            if m:
                self._log(self.ht_log, f"💡 Light: {m.group(1)} lux\n", YELLOW)
            else:
                self._log(self.ht_log, "💡 Move to bright/dark → re-run.\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_sensor_compass(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","sensorservice"], timeout=10)
            self._log(self.ht_log, "🧭 Rotate device to north & re-run. Snapshot:\n", BLUE)
            for line in (out or "").splitlines():
                if "Magnetic" in line or "Compass" in line or "Orientation" in line:
                    self._log(self.ht_log, "  "+line+"\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_mic_test(self):
        if not self._dev():
            messagebox.showwarning("📱","No device."); return
        dest = filedialog.asksaveasfilename(defaultextension=".amr", initialfile="mic_test.amr")
        if not dest:
            return
        def _do():
            self._start_prog()
            remote = "/sdcard/_mic_test.amr"
            self._log(self.ht_log, "🎤 Recording 5 seconds from mic...\n", BLUE)
            out, err, _ = self._adb(["shell","timeout","5","tinycap",remote,"-r","16000","-c","1","-b","16"], timeout=12)
            self._log(self.ht_log, (out+err)+"\n")
            self._log(self.ht_log, "If tinycap missing, install 'TinyAlsa' or use 'screenrecord' with audio.\n", SUBTEXT)
            self._adb(["pull", remote, dest], timeout=30)
            self._log(self.ht_log, f"💾 Saved: {dest}\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_speaker_test(self):
        def _do():
            self._start_prog()
            self._log(self.ht_log, "🔊 Playing test tone (1kHz, 3s) via PC speakers as fallback...\n", BLUE)
            self._adb(["shell","am","start","-a","android.intent.action.VIEW",
                       "-d","file:///system/media/audio/ringtones/Backroad.ogg",
                       "-t","audio/ogg"], timeout=8)
            try:
                if sys.platform == "win32":
                    import winsound
                    winsound.Beep(1000, 1000); winsound.Beep(1500, 1000); winsound.Beep(2000, 1000)
                else:
                    os.system("(speaker-test -t sine -f 1000 -l 1 2>/dev/null || beep) &")
            except Exception: pass
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_audio_routes(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","audio"], timeout=15)
            self._log(self.ht_log, "📻 Audio routes:\n" + (out[:3000] if out else "(empty)") + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_camera_test(self):
        def _do():
            self._start_prog()
            self._adb(["shell","am","start","-a","android.media.action.STILL_IMAGE_CAMERA"], timeout=8)
            self._log(self.ht_log, "📸 Camera intent sent — check device screen.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_gps_status(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","dumpsys","location"], timeout=15)
            lines = (out or "").splitlines()
            keep = [l for l in lines if any(k in l for k in ("gps","GPS","location","Location","provider"))][:60]
            self._log(self.ht_log, "📡 GPS / Location:\n" + "\n".join(keep) + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_vibrator(self):
        def _do():
            self._start_prog()
            out, err, _ = self._adb(["shell","cmd","vibrator","vibrate","oneshot","500"], timeout=8)
            if "Unknown" in (out+err):
                self._adb(["shell","input","keyevent","KEYCODE_BACK"], timeout=3)
                self._adb(["shell","am","start","-a","android.intent.action.SHOW_ALARMS"], timeout=3)
            self._log(self.ht_log, "📳 Vibrator pulse sent (500ms).\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_bluetooth_info(self):
        def _do():
            self._start_prog()
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BLUETOOTH_SCAN"], timeout=8)
            out, _, _ = self._adb(["shell","dumpsys","bluetooth_manager"], timeout=15)
            lines = (out or "").splitlines()
            keep = [l for l in lines if any(k in l for k in ("address","state","scan","name","Adapter","enabled"))][:60]
            self._log(self.ht_log, "🔵 Bluetooth:\n" + "\n".join(keep) + "\n", BLUE)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_battery_health(self):
        def _do():
            self._start_prog()
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            out, _, _ = self._adb(["shell","dumpsys","battery"], timeout=10)
            self._log(self.ht_log, "🔋 Battery:\n" + (out or "(empty)") + "\n", GREEN)
            for prop in ("ro.product.battery.capacity","persist.vendor.bat_health",
                         "sys.battery.full_charge_capacity"):
                p,_,_ = self._adb(["shell","getprop",prop], timeout=5)
                if p.strip():
                    self._log(self.ht_log, f"  {prop} = {p.strip()}\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_temperatures(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","cat","/sys/class/thermal/thermal_zone*/type",";",
                                    "echo","'-----'",";",
                                    "cat","/sys/class/thermal/thermal_zone*/temp"], timeout=10)
            self._log(self.ht_log, "🌡 Temperatures:\n" + (out or "(no access)") + "\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_full_report(self):
        if not self._dev():
            messagebox.showwarning("📱","No device."); return
        def _do():
            self._start_prog()
            self._log(self.ht_log, "━━━━━━━━━━━━ FULL HW TEST ━━━━━━━━━━━━\n", GREEN)
            self._ht_battery_health()
            time.sleep(0.5)
            self._ht_sensor_list()
            time.sleep(0.5)
            self._ht_audio_routes()
            time.sleep(0.5)
            self._ht_bluetooth_info()
            time.sleep(0.5)
            self._ht_gps_status()
            self._log(self.ht_log, "━━━━━━━━━ Report complete ━━━━━━━━━\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _ht_save_report(self):
        dest = filedialog.asksaveasfilename(defaultextension=".txt",
            initialfile=f"hw_report_{int(time.time())}.txt")
        if not dest: return
        try:
            text = self.ht_log.get("1.0","end")
            with open(dest,"w",encoding="utf-8") as f: f.write(text)
            messagebox.showinfo("💾","Report saved.")
        except Exception as e:
            messagebox.showerror("❌", str(e))
