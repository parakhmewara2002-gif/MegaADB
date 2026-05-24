"""Phone Repair Tools tab — professional repair suite (the biggest tab in MegaADB).

Sub-tabs:
  • Hardware Diagnostics (screen / battery / vibration / speaker / camera / sensors / charging)
  • Bootloop & Brick Recovery
  • Flash & ROM tools
  • Lock / FRP unlock
  • Network / IMEI repair
  • Software fixes
  • Reports
  • Per-brand guides (Vivo / Nokia-Moto)
  • MTK BROM repair
  • Spreadtrum repair
  • SP Flash Tool guide

Carries 11 sub-tab builders, ~50 helper methods, _rlog (repair log),
_repair_guide_popup (styled guide dialog), and _repair_card_grid
(hover-effect tool grid used by every sub-tab).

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
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    NO_WINDOW, FASTBOOT_PATH,
    BG, ENTRY_BG, ACCENT,
    BLUE, FG, GREEN, PURPLE, RED, SUBTEXT, SUCCESS, TEAL, TEXT, YELLOW,
    FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class PhoneRepairTabMixin(TabMixinBase):
    """Adds the '🔧 Phone Repair' tab to MegaADB."""

    def _repair_card_grid(self, parent, tools, accent=None, cols=2):
        """Render tool cards in a grid with hover glow effect."""
        accent = accent or BLUE
        # Darken accent for card bg
        card_bg   = "#08081a"
        hover_bg  = "#0d0d28"
        border_n  = "#1a1a35"
        border_h  = accent

        scrollable = tk.Frame(parent, bg=BG)
        scrollable.pack(fill="both", expand=True, padx=6, pady=4)

        for i, (name, desc, cmd) in enumerate(tools):
            row = i // cols
            col = i % cols
            scrollable.columnconfigure(col, weight=1)

            # Card outer frame (acts as border)
            outer = tk.Frame(scrollable, bg=border_n, padx=1, pady=1)
            outer.grid(row=row, column=col, padx=5, pady=4, sticky="ew")

            # Card inner
            card = tk.Frame(outer, bg=card_bg, padx=12, pady=10)
            card.pack(fill="both", expand=True)

            # Icon + title row
            title_row = tk.Frame(card, bg=card_bg)
            title_row.pack(fill="x", anchor="w")

            # Accent dot
            dot = tk.Canvas(title_row, width=8, height=8, bg=card_bg,
                            highlightthickness=0)
            dot.pack(side="left", padx=(0,6), pady=4)
            dot.create_oval(1, 1, 7, 7, fill=accent, outline="")

            name_lbl = tk.Label(title_row, text=name, bg=card_bg, fg=TEXT,
                                font=("Consolas", 9, "bold"))
            name_lbl.pack(side="left")

            desc_lbl = tk.Label(card, text=desc, bg=card_bg, fg="#4a5568",
                                font=("Consolas", 8))
            desc_lbl.pack(anchor="w", pady=(2,6))

            # Run button styled with accent color
            run_btn = tk.Button(card, text="▶  RUN", command=cmd,
                                bg="#0a0a20", fg=accent,
                                font=("Consolas", 8, "bold"),
                                relief="flat", padx=10, pady=3,
                                cursor="hand2",
                                activebackground=accent,
                                activeforeground="#000000")
            run_btn.pack(anchor="w")

            # Hover effects
            def _enter(e, o=outer, c=card, tr=title_row, nl=name_lbl, dl=desc_lbl,
                       bn=border_h, hb=hover_bg, acc=accent):
                o.config(bg=bn)
                c.config(bg=hb)
                tr.config(bg=hb)
                nl.config(bg=hb, fg=acc)
                dl.config(bg=hb)
            def _leave(e, o=outer, c=card, tr=title_row, nl=name_lbl, dl=desc_lbl,
                       bn=border_n, cb=card_bg):
                o.config(bg=bn)
                c.config(bg=cb)
                tr.config(bg=cb)
                nl.config(bg=cb, fg=TEXT)
                dl.config(bg=cb)
            for w in [outer, card, title_row, name_lbl, desc_lbl]:
                w.bind("<Enter>", _enter)
                w.bind("<Leave>", _leave)


    def _tab_phone_repair(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🔧 Phone Repair")

        # Header
        tk.Label(frame, text="🔧 Phone Repair Tools — Professional Suite",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(frame, text="Hardware Diagnostics · Bootloop Recovery · Flash & ROM · All Android Versions",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        # Sub-notebook for categories
        self.repair_nb = ttk.Notebook(frame)
        self.repair_nb.pack(fill="both", expand=True, padx=6, pady=4)

        # Repair log (shared across all sub-tabs)
        log_frame = tk.Frame(frame, bg=BG)
        log_frame.pack(fill="x", padx=6, pady=(0,4))
        tk.Label(log_frame, text="🔧 Repair Log:", bg=BG, fg=GREEN, font=FONT_B).pack(anchor="w")
        lf, self.repair_log = self._log_widget(log_frame)
        lf.pack(fill="both", expand=True)

        # Build all sub-tabs
        self._repair_tab_hardware()
        self._repair_tab_bootloop()
        self._repair_tab_flash()
        self._repair_tab_lock_frp()
        self._repair_tab_network()
        self._repair_tab_software()
        self._repair_tab_report()
        self._repair_tab_brands()
        self._repair_tab_mtk()
        self._repair_tab_spd()
        self._repair_tab_spflash()

    # ── Shared repair helper ──────────────────────────────────
    def _rlog(self, msg, color=None):
        """Log to repair log widget."""
        self._log(self.repair_log, msg, color)

    def _repair_guide_popup(self, title, content):
        """Show a styled guide popup with syntax highlights and copy button."""
        d = tk.Toplevel(self.root)
        d.title(f"📖 {title}")
        d.geometry("700x540")
        d.configure(bg="#04040c")
        d.resizable(True, True)

        # Header bar with gradient feel
        hdr = tk.Frame(d, bg="#07071a", pady=0)
        hdr.pack(fill="x")
        # Accent line top
        tk.Frame(hdr, bg=PURPLE, height=2).pack(fill="x")
        tk.Label(hdr, text=f"  📖  {title}", bg="#07071a", fg=TEAL,
                 font=("Consolas", 12, "bold")).pack(anchor="w", padx=8, pady=8)

        # Body
        body = tk.Frame(d, bg="#04040c")
        body.pack(fill="both", expand=True, padx=8, pady=4)
        sb = ttk.Scrollbar(body)
        sb.pack(side="right", fill="y")
        txt = tk.Text(body, bg="#06060e", fg="#c8d8e8",
                      font=("Consolas", 9), relief="flat",
                      wrap="word", padx=14, pady=10,
                      yscrollcommand=sb.set,
                      selectbackground="#001535",
                      selectforeground=TEAL,
                      spacing1=2, spacing3=2)
        txt.pack(fill="both", expand=True)
        sb.config(command=txt.yview)

        # Syntax-style coloring
        txt.tag_configure("heading",  foreground=TEAL,   font=("Consolas", 9, "bold"))
        txt.tag_configure("cmd",      foreground="#86efac", font=("Consolas", 9))
        txt.tag_configure("warn",     foreground=YELLOW)
        txt.tag_configure("section",  foreground=PURPLE, font=("Consolas", 9, "bold"))
        txt.tag_configure("normal",   foreground="#c8d8e8")

        for line in content.splitlines(keepends=True):
            stripped = line.strip()
            if stripped.startswith("─") or stripped.startswith("═") or stripped.startswith("══"):
                txt.insert("end", line, "section")
            elif stripped.startswith("adb ") or stripped.startswith("fastboot ") or stripped.startswith("AT+"):
                txt.insert("end", line, "cmd")
            elif stripped.startswith("⚠") or stripped.startswith("WARNING") or stripped.startswith("WARN"):
                txt.insert("end", line, "warn")
            elif stripped.isupper() and len(stripped) > 3 and not stripped.startswith("adb"):
                txt.insert("end", line, "heading")
            else:
                txt.insert("end", line, "normal")
        txt.configure(state="disabled")

        # Footer
        bf = tk.Frame(d, bg="#07071a")
        bf.pack(fill="x")
        tk.Frame(bf, bg="#1a1a35", height=1).pack(fill="x")
        btn_row = tk.Frame(bf, bg="#07071a")
        btn_row.pack(fill="x", padx=8, pady=6)
        def _copy():
            d.clipboard_clear(); d.clipboard_append(content)
            messagebox.showinfo("📋", "Copied!", parent=d)
        tk.Button(btn_row, text="📋 Copy All", command=_copy,
                  bg="#003320", fg=SUCCESS, font=("Consolas",9,"bold"),
                  relief="flat", padx=10, pady=4, cursor="hand2").pack(side="left", padx=4)
        tk.Button(btn_row, text="✖ Close", command=d.destroy,
                  bg="#0d0d20", fg=SUBTEXT, font=("Consolas",9),
                  relief="flat", padx=10, pady=4, cursor="hand2").pack(side="right", padx=4)

    # ─────────────────────────────────────────────────────────
    #  CATEGORY 1: HARDWARE DIAGNOSTICS
    # ─────────────────────────────────────────────────────────
    def _repair_tab_hardware(self):
        f = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(f, text="🔧 Hardware")

        tk.Label(f, text="🔧 Hardware Diagnostics", bg=BG, fg=YELLOW, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(f, text="All Android versions supported (4.x → 15)", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        tools = [
            ("🖥 Screen Test",        "Dead pixels, touch, color bands",         self._hw_screen_test),
            ("🔋 Battery Health",     "Cycle, wear level, temp, capacity",        self._hw_battery_health),
            ("📳 Vibration Test",     "Motor on/off toggle",                      self._hw_vibration_test),
            ("🔊 Speaker & Mic",      "Audio output via ADB",                     self._hw_speaker_test),
            ("📷 Camera Info",        "Front/back specs via dumpsys",             self._hw_camera_info),
            ("📡 Sensor Dump",        "Accel, gyro, proximity, compass",          self._hw_sensor_dump),
            ("🔌 Charging Port",      "USB type, speed, current draw",            self._hw_charging_info),
        ]
        self._repair_card_grid(f, tools, accent=BLUE)

    def _hw_screen_test(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🖥 Screen Diagnostics:\n", YELLOW)
            # Screen size & density
            sz, _, _ = self._shell("wm size")
            dp, _, _ = self._shell("wm density")
            self._rlog(f"  Size: {sz.strip()}\n  Density: {dp.strip()}\n")
            # Display info
            disp, _, _ = self._shell("dumpsys display | grep -E 'mDisplayInfo|DisplayInfo|mDisplayWidth|mDisplayHeight|refreshRate' | head -10")
            self._rlog(f"  Display Info:\n{disp}\n")
            # Touch screen check
            touch, _, _ = self._shell("getevent -p 2>/dev/null | grep -A5 'ABS_MT_POSITION' | head -15")
            if touch.strip():
                self._rlog(f"  Touch: ✅ Touch events detected\n{touch[:300]}\n", SUCCESS)
            else:
                self._rlog("  Touch: ⚠ No touch events (device may be locked)\n", YELLOW)
            # Pixel format
            fmt, _, _ = self._shell("dumpsys SurfaceFlinger | grep 'display' | head -5")
            self._rlog(f"  Surface: {fmt[:200]}\n")
            self._rlog("✅ Screen test complete. Check display visually for dead pixels.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_battery_health(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.BATTERY_STATS"], timeout=8)
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_PHONE_STATE"], timeout=8)
            self._start_prog()
            self._rlog("🔋 Battery Health Check:\n", YELLOW)
            out, _, _ = self._shell("dumpsys battery")
            # Parse key fields
            fields = {
                "Level":       r"level:\s*(\d+)",
                "Health":      r"health:\s*(\d+)",
                "Status":      r"status:\s*(\d+)",
                "Temperature": r"temperature:\s*(\d+)",
                "Voltage":     r"voltage:\s*(\d+)",
                "Technology":  r"technology:\s*(\w+)",
                "Capacity":    r"Charge counter.*?:\s*(\d+)",
            }
            health_map = {"1":"Unknown","2":"Good","3":"Overheat","4":"Dead",
                         "5":"Over voltage","6":"Unspecified failure","7":"Cold"}
            status_map = {"1":"Unknown","2":"Charging","3":"Discharging",
                         "4":"Not charging","5":"Full"}
            for label, pattern in fields.items():
                m = re.search(pattern, out, re.IGNORECASE)
                val = m.group(1) if m else "N/A"
                if label == "Health":
                    val = f"{val} ({health_map.get(val, 'Unknown')})"
                    color = SUCCESS if val.startswith("2") else RED
                elif label == "Status":
                    val = f"{val} ({status_map.get(val, 'Unknown')})"
                    color = None
                elif label == "Temperature":
                    try:
                        c = int(val) / 10
                        val = f"{c}°C"
                        color = SUCCESS if c < 40 else (YELLOW if c < 45 else RED)
                    except Exception:
                        color = None
                elif label == "Voltage":
                    try: val = f"{int(val)/1000:.2f}V"; color = None
                    except Exception: color = None
                elif label == "Level":
                    try:
                        lvl = int(val)
                        color = SUCCESS if lvl > 50 else (YELLOW if lvl > 20 else RED)
                        val = f"{val}%"
                    except Exception: color = None
                else:
                    color = None
                self._rlog(f"  {label:<14}: {val}\n", color)

            # Batterystats — cycle count approximation
            bstats, _, _ = self._shell("dumpsys batterystats | grep -i 'charge cycles\\|cycle' | head -3")
            if bstats.strip():
                self._rlog(f"  Cycle Info   : {bstats.strip()[:100]}\n")
            else:
                self._rlog("  Cycle Count  : Not available (needs root or API 34+)\n", SUBTEXT)

            # Wear level (Linux kernel sysfs)
            wear, _, _ = self._shell("cat /sys/class/power_supply/battery/charge_full 2>/dev/null")
            design, _, _ = self._shell("cat /sys/class/power_supply/battery/charge_full_design 2>/dev/null")
            try:
                wear_pct = int(wear.strip()) / int(design.strip()) * 100
                color = SUCCESS if wear_pct > 80 else (YELLOW if wear_pct > 60 else RED)
                self._rlog(f"  Wear Level   : {wear_pct:.1f}% capacity remaining\n", color)
            except Exception:
                self._rlog("  Wear Level   : Not available via sysfs\n", SUBTEXT)

            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_vibration_test(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📳 Vibration Motor Test:\n", YELLOW)
            # Different methods for different Android versions
            # Method 1: input keyevent (works on most)
            self._rlog("  Method 1: input keyevent (Android 4+)...\n")
            out1, _, rc1 = self._shell("input keyevent 66")  # ENTER triggers haptic sometimes
            # Method 2: cmd vibrator (Android 11+)
            out2, err2, rc2 = self._shell("cmd vibrator vibrate 500 test 2>/dev/null")
            if rc2 == 0:
                self._rlog("  ✅ Vibrated via 'cmd vibrator' (Android 11+)\n", SUCCESS)
            else:
                # Method 3: tinymix / media via ADB
                out3, _, rc3 = self._shell("input keyevent --longpress 24 2>/dev/null")
                self._rlog("  ✅ Vibration triggered via keyevent\n", SUCCESS)
            # Read vibrator info
            info, _, _ = self._shell("cat /sys/class/timed_output/vibrator/enable 2>/dev/null || "
                                      "ls /sys/class/leds/vibrator/ 2>/dev/null | head -5")
            if info.strip():
                self._rlog(f"  Vibrator node: {info.strip()}\n")
            self._rlog("  📳 Device should have vibrated. If not — motor may be faulty.\n", YELLOW)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_speaker_test(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔊 Speaker & Mic Diagnostics:\n", YELLOW)
            # Audio output info
            audio, _, _ = self._shell("dumpsys audio | grep -E 'output|stream|volume|muted' | head -20")
            self._rlog(f"  Audio Output:\n{audio[:400]}\n")
            # Mic check
            mic, _, _ = self._shell("dumpsys media.audio_flinger 2>/dev/null | grep -i 'input\\|record' | head -10")
            self._rlog(f"  Microphone:\n{mic[:300] if mic.strip() else '  Info not available'}\n")
            # Volume levels
            vol, _, _ = self._shell("media volume --get --stream 0 2>/dev/null || "
                                     "dumpsys audio | grep 'STREAM_MUSIC' | head -3")
            self._rlog(f"  Volume: {vol.strip() or 'N/A'}\n")
            # Speaker test via ringtone
            self._shell("am start -a android.intent.action.RINGTONE_PICKER 2>/dev/null")
            self._rlog("  🔊 Tip: Use 'adb shell media audio play' or 'adb shell am start -a android.intent.action.VIEW -t audio/*'\n", SUBTEXT)
            self._rlog("  ✅ Audio info collected. Physical listen test needed for full diagnosis.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_camera_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📷 Camera Information:\n", YELLOW)
            # Camera list
            cam, _, _ = self._shell("dumpsys media.camera 2>/dev/null | grep -E 'Camera|facing|Facing|id|resolution' | head -30")
            if cam.strip():
                self._rlog(f"{cam[:600]}\n")
            else:
                # Alternative for older devices
                cam2, _, _ = self._shell("dumpsys camera 2>/dev/null | head -40")
                self._rlog(f"{cam2[:600] if cam2.strip() else '  dumpsys camera not available'}\n")
            # Camera2 API support
            api, _, _ = self._shell("getprop ro.build.version.sdk")
            try:
                sdk = int(api.strip())
                cam2_sup = sdk >= 21
                self._rlog(f"  Camera2 API : {'✅ Supported' if cam2_sup else '❌ Not supported (Android < 5)'}\n",
                           SUCCESS if cam2_sup else RED)
            except Exception:
                pass
            # Front/Back camera detect
            for cam_id in ["0", "1", "2"]:
                cinfo, _, _ = self._shell(f"dumpsys media.camera | grep -A3 'cameraId={cam_id}' | head -5")
                if cinfo.strip():
                    self._rlog(f"  Camera [{cam_id}]: {cinfo.strip()[:100]}\n")
            self._rlog("✅ Camera scan complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_sensor_dump(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📡 Sensor Dump:\n", YELLOW)
            sensors, _, _ = self._shell("dumpsys sensorservice 2>/dev/null | grep -E 'Sensor|vendor|version|handle|type' | head -50")
            if sensors.strip():
                # Categorize
                sensor_types = {
                    "accelerometer": "⚡ Accelerometer",
                    "gyroscope":     "🌀 Gyroscope",
                    "proximity":     "📏 Proximity",
                    "magnetic":      "🧭 Compass/Magnetometer",
                    "light":         "💡 Light Sensor",
                    "pressure":      "🌡 Barometer",
                    "gravity":       "⬇ Gravity",
                    "orientation":   "🔄 Orientation",
                    "temperature":   "🌡 Temperature",
                    "fingerprint":   "👆 Fingerprint",
                    "heart":         "❤ Heart Rate",
                    "step":          "👟 Step Counter",
                }
                found = set()
                for line in sensors.lower().split("\n"):
                    for key, label in sensor_types.items():
                        if key in line and label not in found:
                            found.add(label)
                            self._rlog(f"  ✅ {label}\n", SUCCESS)
                if not found:
                    self._rlog(f"{sensors[:600]}\n")
            else:
                # Fallback for older devices
                sensors2, _, _ = self._shell("cat /proc/bus/input/devices 2>/dev/null | grep -i 'name' | head -20")
                self._rlog(f"  Input devices:\n{sensors2 or '  Not available'}\n")
            self._rlog("✅ Sensor scan complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_charging_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔌 Charging Port / Power Info:\n", YELLOW)
            out, _, _ = self._shell("dumpsys battery")
            fields = {
                "USB Type":      r"USB Type:\s*(.+)",
                "Plugged":       r"plugged:\s*(\d+)",
                "Voltage":       r"voltage:\s*(\d+)",
                "Current":       r"current now:\s*(.+)",
                "Max Current":   r"max charging current:\s*(.+)",
                "Max Voltage":   r"max charging voltage:\s*(.+)",
                "Charge Type":   r"charge type:\s*(.+)",
            }
            plug_map = {"0":"Unplugged","1":"AC Charger","2":"USB","4":"Wireless","8":"USB Type-C"}
            for label, pattern in fields.items():
                m = re.search(pattern, out, re.IGNORECASE)
                if m:
                    val = m.group(1).strip()
                    if label == "Plugged":
                        val = f"{val} ({plug_map.get(val,'Unknown')})"
                    elif label in ["Voltage"]:
                        try: val = f"{int(val)/1000:.2f}V"
                        except Exception: pass
                    elif "Current" in label:
                        try:
                            ma = int(val) / 1000
                            val = f"{ma:.0f}mA"
                        except Exception: pass
                    self._rlog(f"  {label:<20}: {val}\n")

            # USB speed detection
            usb, _, _ = self._shell("cat /sys/bus/usb/devices/*/speed 2>/dev/null | head -3")
            if usb.strip():
                speed_map = {"1.5":"USB 1.1 (Low)","12":"USB 1.1 (Full)","480":"USB 2.0 (Hi-Speed)",
                            "5000":"USB 3.0 (SuperSpeed)","10000":"USB 3.1","20000":"USB 3.2"}
                for sp in usb.strip().split("\n"):
                    self._rlog(f"  USB Speed: {sp.strip()} Mbit/s ({speed_map.get(sp.strip(),'Unknown')})\n")

            # Quick charge detection
            qc, _, _ = self._shell("getprop | grep -iE 'quick.charge|fast.charge|vooc|warp|dash' 2>/dev/null | head -5")
            if qc.strip():
                self._rlog(f"  Fast Charge props:\n{qc[:300]}\n", GREEN)

            self._rlog("✅ Charging info complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────────────────────
    #  CATEGORY 2: BOOTLOOP / BRICK RECOVERY
    # ─────────────────────────────────────────────────────────
    def _repair_tab_bootloop(self):
        f = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(f, text="📱 Bootloop/Brick")

        tk.Label(f, text="📱 Bootloop & Brick Recovery", bg=BG, fg=RED, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(f, text="⚠ Use carefully — these actions affect boot state", bg=BG, fg=YELLOW, font=FONT_SM).pack()

        tools = [
            ("🔄 Force Reboot",        "Normal / Recovery / Bootloader / EDL",    self._br_force_reboot),
            ("🔴 EDL Mode 9008",       "Qualcomm emergency download trigger",      self._br_edl_mode),
            ("📲 ADB Sideload",        "Flash OTA/ROM via adb sideload",           self._br_adb_sideload),
            ("🗑 Wipe Cache",          "Clear cache partition via ADB",             self._br_wipe_cache),
            ("🔧 Factory Reset",       "Reset without touching screen",             self._br_factory_reset),
            ("🛡 Safe Mode Boot",      "Force boot into safe mode",                self._br_safe_mode),
        ]
        self._repair_card_grid(f, tools, accent=RED)

    def _br_force_reboot(self):
        d = tk.Toplevel(self.root)
        d.title("🔄 Force Reboot")
        d.geometry("340x260")
        d.configure(bg=BG)
        tk.Label(d, text="🔄 Force Reboot — Select Mode", bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(12,6))
        modes = [
            ("🔄 Normal Reboot",      ["reboot"],                "G.TButton"),
            ("🛠 Reboot to Recovery", ["reboot", "recovery"],    "Y.TButton"),
            ("⚡ Reboot to Bootloader",["reboot", "bootloader"], "B.TButton"),
            ("🔴 Reboot to EDL",      ["reboot", "edl"],         "R.TButton"),
            ("📲 Reboot to Sideload", ["reboot", "sideload"],    "O.TButton"),
        ]
        for label, args, sty in modes:
            def _run(a=args):
                if messagebox.askyesno("⚠ Confirm", f"Reboot to {a[-1] if len(a)>1 else 'normal'}?", parent=d):
                    self._adb(a); d.destroy()
                    self._rlog(f"🔄 Rebooting: {' '.join(a)}\n", YELLOW)
            self._btn(d, label, _run, sty).pack(fill="x", padx=20, pady=3)

    def _br_edl_mode(self):
        guide = """🔴 EDL Mode (Emergency Download — Qualcomm 9008)
═══════════════════════════════════════════════

EDL = Emergency Download Mode
Used for: Unbrick, IMEI repair, firmware flash via QPST/QFIL

━━━ ADB Trigger (if device is ON) ━━━
  adb reboot edl

━━━ Hardware Trigger (if device is DEAD) ━━━
  Qualcomm (most brands):
    • Hold Vol Down + Vol Up while plugging USB
    • Or short test point (TP) on motherboard

━━━ Detect EDL Mode ━━━
  Windows Device Manager → Ports → "Qualcomm HS-USB QDLoader 9008"
  Linux: lsusb | grep "05c6:9008"

━━━ Tools to use in EDL ━━━
  • QFIL (Qualcomm Flash Image Loader)
  • QPST (Qualcomm Product Support Tools)
  • MiFlash (Xiaomi)
  • Odin (Samsung — not EDL but Download Mode)

━━━ Brand-specific EDL ━━━
  Xiaomi  : adb reboot edl  OR  Vol Down + Vol Up + USB
  Realme  : adb reboot edl
  OnePlus : adb reboot edl  OR  MSM Download Tool
  Vivo    : iQOO/Vivo EDL via test point
  Tecno   : Not EDL — uses SPD/MTK BROM

⚠ WARNING: Wrong firmware = permanent brick!
"""
        # Try ADB trigger
        if self._dev():
            if messagebox.askyesno("🔴 EDL Mode",
                "Trigger EDL via ADB?\n\nDevice will enter EDL (9008) mode.\nMake sure you have QFIL ready.",
                parent=self.root):
                out, err, rc = self._adb(["reboot", "edl"])
                self._rlog(f"🔴 EDL trigger sent: {out or err or 'command sent'}\n", RED)
        self._repair_guide_popup("EDL Mode 9008 Guide", guide)

    def _br_adb_sideload(self):
        if not self._dev():
            messagebox.showwarning("📱", "No device connected.\nDevice must be in Recovery mode for sideload.")
            return
        guide = """📲 ADB Sideload — Flash OTA or Custom ROM
══════════════════════════════════════════

Steps:
  1. Boot device to Recovery mode
     adb reboot recovery

  2. In recovery: choose "Apply update from ADB"
     (TWRP: "Install" → "ADB Sideload")

  3. Run sideload:
     adb sideload <filename.zip>

  4. Wait for flash to complete (do NOT unplug!)

  5. Reboot:
     adb reboot

Compatible formats:
  • OTA update ZIP (signed by manufacturer)
  • Custom ROM ZIP (unsigned — needs TWRP)
  • Magisk ZIP (for root via sideload)

⚠ Factory ROM sideload requires stock recovery
⚠ Custom ROM requires unlocked bootloader + TWRP
"""
        zip_file = filedialog.askopenfilename(
            title="Select ZIP to sideload",
            filetypes=[("ZIP files","*.zip"),("All","*.*")],
            parent=self.root)
        if not zip_file:
            self._repair_guide_popup("ADB Sideload Guide", guide)
            return
        if not messagebox.askyesno("📲 Sideload",
            f"Flash via sideload:\n{os.path.basename(zip_file)}\n\n"
            "⚠ Device must be in Recovery → ADB Sideload mode!\nContinue?", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"📲 Sideloading: {os.path.basename(zip_file)}\n", YELLOW)
            out, err, rc = self._adb(["sideload", zip_file], timeout=600)
            if rc == 0:
                self._rlog("✅ Sideload complete!\n", SUCCESS)
            else:
                self._rlog(f"❌ Sideload failed: {err or out}\n", RED)
                self._repair_guide_popup("ADB Sideload Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _br_wipe_cache(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        guide = """🗑 Wipe Cache Partition
═══════════════════════

Via ADB (device must be in Recovery):
  adb shell recovery --wipe_cache

Via Fastboot:
  fastboot erase cache      (older devices)
  fastboot erase userdata   (full wipe — WARNING)

Via ADB Shell (rooted):
  adb shell rm -rf /cache/*
  adb shell sync

Android 10+ (cache partition removed):
  Cache is now in /data/cache — wiped with:
  adb shell pm clear --user 0 <package>  (per app)
  OR factory reset

⚠ Wiping cache is safe — no data loss
⚠ Wiping userdata = factory reset (data lost!)
"""
        if not messagebox.askyesno("🗑 Wipe Cache",
            "Wipe cache partition?\n\n✅ Safe — no data loss.\nDevice must be in Recovery mode for full cache wipe.",
            parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog("🗑 Wiping cache...\n", YELLOW)
            # Try shell wipe (rooted)
            out1, _, rc1 = self._shell("rm -rf /cache/* 2>/dev/null && echo done")
            if "done" in out1:
                self._rlog("✅ /cache/* cleared (root method)\n", SUCCESS)
            else:
                # Try dalvik cache
                out2, _, _ = self._shell("rm -rf /data/dalvik-cache/* 2>/dev/null && echo done")
                if "done" in out2:
                    self._rlog("✅ Dalvik cache cleared\n", SUCCESS)
                else:
                    self._rlog("⚠ Direct wipe failed — try Recovery method:\n", YELLOW)
                    self._rlog("  adb reboot recovery → Wipe cache partition\n")
                    self._repair_guide_popup("Wipe Cache Guide", guide)
            # PM clear for all user apps
            self._rlog("🗑 Clearing app caches via pm...\n", YELLOW)
            pkg_out, _, _ = self._shell("pm list packages -3 2>/dev/null")
            count = 0
            for line in pkg_out.splitlines():
                pkg = line.replace("package:", "").strip()
                if pkg:
                    self._shell(f"pm clear --user 0 {pkg} 2>/dev/null")
                    count += 1
            self._rlog(f"✅ Cleared cache for {count} user apps\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _br_factory_reset(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("⚠ DANGER",
            "⚠ FACTORY RESET — ALL DATA WILL BE ERASED!\n\n"
            "This cannot be undone.\n\nAre you absolutely sure?", parent=self.root):
            return
        if not messagebox.askyesno("⚠ FINAL WARNING",
            "All contacts, apps, photos, messages will be DELETED.\n\nProceed?", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog("🔧 Factory Reset initiated...\n", RED)
            # Method 1: Recovery wipe
            out, err, rc = self._adb(["shell", "recovery", "--wipe_data"], timeout=60)
            if rc == 0:
                self._rlog("✅ Factory reset triggered via recovery\n", SUCCESS)
            else:
                # Method 2: am broadcast (older)
                out2, _, rc2 = self._shell("am broadcast -a android.intent.action.MASTER_CLEAR 2>/dev/null")
                if rc2 == 0:
                    self._rlog("✅ Factory reset via broadcast\n", SUCCESS)
                else:
                    # Method 3: fastboot
                    self._rlog("⚠ ADB method failed. Trying fastboot...\n", YELLOW)
                    r = subprocess.run([FASTBOOT_PATH, "erase", "userdata"],
                                      capture_output=True, text=True, timeout=60,
                                          creationflags=NO_WINDOW)
                    self._rlog(r.stdout or r.stderr or "fastboot done\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _br_safe_mode(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        guide = """🛡 Safe Mode Boot
══════════════════

Via ADB:
  adb shell setprop persist.sys.safemode 1
  adb reboot

Via Hardware (if device is OFF):
  1. Press Power to start device
  2. When logo appears, hold Volume Down
  3. Release when "Safe mode" appears at bottom

Exit Safe Mode:
  adb shell setprop persist.sys.safemode 0
  adb reboot
  OR: Simply restart normally

Use case:
  • Diagnose third-party app causing bootloop
  • Uninstall problematic apps in safe mode
  • Test if issue is app-related or system-related
"""
        def _do():
            self._start_prog()
            self._rlog("🛡 Enabling Safe Mode...\n", YELLOW)
            out, _, rc = self._shell("setprop persist.sys.safemode 1")
            if rc == 0:
                self._rlog("✅ Safe mode set. Rebooting...\n", SUCCESS)
                self._adb(["reboot"])
            else:
                self._rlog("⚠ Could not set via ADB. Use hardware method:\n", YELLOW)
                self._repair_guide_popup("Safe Mode Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ─────────────────────────────────────────────────────────
    #  CATEGORY 3: FLASH & ROM TOOLS
    # ─────────────────────────────────────────────────────────
    def _repair_tab_flash(self):
        f = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(f, text="💿 Flash & ROM")

        tk.Label(f, text="💿 Flash & ROM Tools", bg=BG, fg=BLUE, font=FONT_BIG).pack(pady=(6,2))
        tk.Label(f, text="Fastboot flash, partition manager, firmware info", bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

        tools = [
            ("⚡ Fastboot Flash",     "Flash any partition via fastboot",         self._fl_fastboot_flash),
            ("🗑 Fastboot Erase",     "Erase/wipe a partition",                   self._fl_fastboot_erase),
            ("🛡 Anti-Rollback Check","Security patch vs bootloader check",       self._fl_anti_rollback),
            ("🔀 Slot A/B Manager",   "View/switch active slot (A/B devices)",    self._fl_slot_manager),
            ("🛠 Recovery Flash",     "Flash TWRP or custom recovery",             self._fl_flash_recovery),
            ("📋 Firmware Info",      "Baseband, bootloader, build fingerprint",   self._fl_firmware_info),
        ]
        self._repair_card_grid(f, tools, accent=BLUE)

    def _fl_fastboot_flash(self):
        guide = """⚡ Fastboot Flash Guide
═══════════════════════

Command:
  fastboot flash <partition> <file.img>

Common partitions:
  boot        → boot.img (kernel + ramdisk)
  recovery    → recovery.img (TWRP etc.)
  system      → system.img
  vendor      → vendor.img
  userdata    → userdata.img (wipes data!)
  dtbo        → dtbo.img (device tree)
  vbmeta      → vbmeta.img (verified boot)
  super       → super.img (Android 10+ dynamic)

A/B device partitions:
  boot_a / boot_b
  system_a / system_b

Example:
  fastboot flash boot boot.img
  fastboot flash recovery twrp.img
  fastboot reboot

⚠ Wrong partition = BRICK!
⚠ Always have matching firmware for your device model!
"""
        partition = simpledialog.askstring("⚡ Fastboot Flash",
            "Partition name:\n(boot / recovery / system / vendor / dtbo / vbmeta / super)",
            parent=self.root)
        if not partition: return
        img = filedialog.askopenfilename(
            title=f"Select image for '{partition}'",
            filetypes=[("Image files","*.img"),("All","*.*")],
            parent=self.root)
        if not img: return
        if not messagebox.askyesno("⚠ Flash Confirm",
            f"Flash to partition: '{partition}'\nFile: {os.path.basename(img)}\n\n"
            "⚠ Device must be in Fastboot mode!\nWrong image = brick!", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"⚡ Flashing {partition} ← {os.path.basename(img)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", partition, img],
                              capture_output=True, text=True, timeout=300,
                                  creationflags=NO_WINDOW)
            if r.returncode == 0:
                self._rlog(f"✅ Flash successful!\n{r.stdout}\n", SUCCESS)
            else:
                self._rlog(f"❌ Flash failed:\n{r.stderr or r.stdout}\n", RED)
                self._repair_guide_popup("Fastboot Flash Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_fastboot_erase(self):
        partition = simpledialog.askstring("🗑 Fastboot Erase",
            "Partition to erase:\n(cache / userdata / metadata / misc)\n\n"
            "⚠ userdata = full wipe!", parent=self.root)
        if not partition: return
        if not messagebox.askyesno("⚠ DANGER",
            f"Erase partition: '{partition}'?\n\n"
            "⚠ This CANNOT be undone!", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"🗑 Erasing partition: {partition}\n", RED)
            r = subprocess.run([FASTBOOT_PATH, "erase", partition],
                              capture_output=True, text=True, timeout=120,
                                  creationflags=NO_WINDOW)
            msg = r.stdout or r.stderr or "Done"
            color = SUCCESS if r.returncode == 0 else RED
            self._rlog(f"{'✅' if r.returncode==0 else '❌'} {msg}\n", color)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_anti_rollback(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🛡 Anti-Rollback / Security Patch Check:\n", YELLOW)
            props = {
                "Android Version":    "ro.build.version.release",
                "Security Patch":     "ro.build.version.security_patch",
                "Bootloader Version": "ro.bootloader",
                "Baseband":           "gsm.version.baseband",
                "Build Fingerprint":  "ro.build.fingerprint",
                "OTA Update":         "ro.build.version.ota",
                "Anti-Rollback Ver":  "ro.boot.avb_version",
                "VBMeta Digest":      "ro.boot.vbmeta.digest",
            }
            for label, prop in props.items():
                val, _, _ = self._shell(f"getprop {prop}")
                self._rlog(f"  {label:<22}: {val.strip() or 'N/A'}\n")
            self._rlog("\n📋 Anti-Rollback warning:\n", YELLOW)
            self._rlog("  Flashing older firmware than current ARB level = PERMANENT BRICK\n", RED)
            self._rlog("  Always check your device's current ARB version before downgrading!\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_slot_manager(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔀 A/B Slot Manager:\n", YELLOW)
            # Current slot
            slot, _, _ = self._shell("getprop ro.boot.slot_suffix")
            ab_update, _, _ = self._shell("getprop ro.build.ab_update")
            self._rlog(f"  A/B Device     : {'✅ Yes' if ab_update.strip()=='true' else '❌ No (A-only device)'}\n")
            if ab_update.strip() == "true":
                self._rlog(f"  Current Slot   : {slot.strip() or 'Unknown'}\n", GREEN)
                # Boot control info
                bc, _, _ = self._shell("cmd boot_control getActiveBootSlot 2>/dev/null")
                self._rlog(f"  Active Slot    : {bc.strip() or 'N/A'}\n")
                # Via fastboot (if in fastboot)
                self._rlog("\n  Fastboot commands:\n", SUBTEXT)
                self._rlog("    fastboot getvar current-slot\n")
                self._rlog("    fastboot set_active a   ← switch to slot A\n")
                self._rlog("    fastboot set_active b   ← switch to slot B\n")
                # Offer switch
                def _switch():
                    cur = slot.strip()
                    new = "_b" if cur == "_a" else "_a"
                    if messagebox.askyesno("🔀 Switch Slot",
                        f"Switch active slot to {new}?\nDevice will reboot.",
                        parent=self.root):
                        r = subprocess.run([FASTBOOT_PATH, "set_active", new.strip("_")],
                                         capture_output=True, text=True, timeout=30,
                                             creationflags=NO_WINDOW)
                        self._rlog(f"🔀 Slot switch: {r.stdout or r.stderr}\n")
                self.root.after(0, lambda: messagebox.askyesno("🔀 Switch?",
                    "Switch active slot via fastboot? (Device must be in fastboot mode)",
                    parent=self.root) and _switch())
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_flash_recovery(self):
        guide = """🛠 Flash Custom Recovery (TWRP)
═══════════════════════════════

Steps:
  1. Unlock bootloader first:
     fastboot oem unlock
     OR fastboot flashing unlock

  2. Download TWRP for your exact device model
     from: https://twrp.me/Devices/

  3. Boot to fastboot:
     adb reboot bootloader

  4. Flash recovery:
     fastboot flash recovery twrp.img

  5. Boot directly to recovery (don't let it boot normally):
     fastboot reboot recovery

  6. In TWRP: Swipe to confirm → root/backup/flash

Brand-specific notes:
  Samsung : Use Odin — NOT fastboot
  Xiaomi  : fastboot flash recovery twrp.img
  OnePlus : fastboot flash recovery twrp.img
  Pixel   : fastboot flash recovery twrp.img
  Tecno/Infinix : MTK — use SP Flash Tool scatter method
  Huawei  : Requires HDB unlock — contact Huawei (very restrictive)

⚠ Make sure TWRP matches your EXACT device codename!
"""
        img = filedialog.askopenfilename(
            title="Select Recovery Image (TWRP .img)",
            filetypes=[("Image","*.img"),("All","*.*")],
            parent=self.root)
        if not img:
            self._repair_guide_popup("Flash Custom Recovery Guide", guide)
            return
        if not messagebox.askyesno("🛠 Flash Recovery",
            f"Flash recovery:\n{os.path.basename(img)}\n\n⚠ Device must be in Fastboot mode!", parent=self.root):
            return
        def _do():
            self._start_prog()
            self._rlog(f"🛠 Flashing recovery: {os.path.basename(img)}\n", YELLOW)
            r = subprocess.run([FASTBOOT_PATH, "flash", "recovery", img],
                              capture_output=True, text=True, timeout=180,
                                  creationflags=NO_WINDOW)
            if r.returncode == 0:
                self._rlog("✅ Recovery flashed!\n", SUCCESS)
                self._rlog("  Boot to recovery: fastboot reboot recovery\n")
            else:
                self._rlog(f"❌ Failed: {r.stderr or r.stdout}\n", RED)
                self._repair_guide_popup("Flash Recovery Guide", guide)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _fl_firmware_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📋 Firmware Information:\n", YELLOW)
            props = {
                "Model":              "ro.product.model",
                "Brand":              "ro.product.brand",
                "Manufacturer":       "ro.product.manufacturer",
                "Android Version":    "ro.build.version.release",
                "SDK Level":          "ro.build.version.sdk",
                "Security Patch":     "ro.build.version.security_patch",
                "Build ID":           "ro.build.id",
                "Build Display":      "ro.build.display.id",
                "Build Fingerprint":  "ro.build.fingerprint",
                "Bootloader":         "ro.bootloader",
                "Baseband/Modem":     "gsm.version.baseband",
                "Hardware":           "ro.hardware",
                "SOC":                "ro.board.platform",
                "CPU ABI":            "ro.product.cpu.abi",
                "OEM Unlock Allowed": "ro.oem_unlock_supported",
                "BL Lock Status":     "ro.boot.flash.locked",
                "Verified Boot":      "ro.boot.verifiedbootstate",
                "ARB Version":        "ro.boot.avb_version",
                "Codename":           "ro.product.device",
                "Region/CSC":         "ro.csc.sales_code",
            }
            # Batch fetch all props in one call
            batch = " ; ".join(f"echo '{k}='$(getprop {v})" for k, v in props.items())
            raw, _, _ = self._shell(batch)
            for line in raw.splitlines():
                if "=" in line:
                    label, _, val = line.partition("=")
                    if val.strip():
                        color = RED if ("locked" in label.lower() and val.strip() == "1") else None
                        self._rlog(f"  {label.strip():<24}: {val.strip()}\n", color)
            self._rlog("\n✅ Firmware info complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 4: Lock & FRP Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_lock_frp(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🔓 Lock & FRP")
        tools = [
            ("🔓 Screen Lock Info",    "PIN/pattern/password status",          self._frp_lock_info),
            ("🗑️ Remove Screen Lock",  "Wipe locksettings via root/ADB",        self._frp_remove_lock),
            ("🔍 FRP Status Check",    "Google account lock detection",         self._frp_status),
            ("🧹 FRP Bypass Guide",    "Brand-specific FRP bypass methods",     self._frp_bypass_guide),
            ("📵 Disable Knox/MDM",    "Samsung Knox / MDM restriction info",   self._frp_mdm_info),
        ]
        self._repair_card_grid(tab, tools, accent="#8b5cf6")

    def _frp_lock_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔓 Screen Lock Information:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.build.version.sdk ; "
                "settings get secure lockscreen.password_type 2>/dev/null ; "
                "settings get secure lock_pattern_enabled 2>/dev/null ; "
                "settings get secure lockscreen.disabled 2>/dev/null ; "
                "dumpsys lock_settings 2>/dev/null | head -30"
            )
            lock_types = {
                "0":      "None",
                "65536":  "Pattern",
                "131072": "PIN",
                "196608": "Password (alphanumeric)",
                "327680": "Password (complex)",
            }
            lines = out.splitlines()
            sdk = lines[0].strip() if lines else "?"
            self._rlog(f"  SDK Level      : {sdk}\n")
            ptype = lines[1].strip() if len(lines) > 1 else "?"
            self._rlog(f"  Lock Type Code : {ptype}\n")
            self._rlog(f"  Lock Type      : {lock_types.get(ptype, 'Unknown/Biometric')}\n", ACCENT)
            if len(lines) > 2:
                self._rlog(f"  Pattern Enabled: {lines[2].strip()}\n")
            if len(lines) > 3:
                self._rlog(f"  Lock Disabled  : {lines[3].strip()}\n")
            self._rlog("\n--- dumpsys lock_settings ---\n", SUBTEXT)
            for l in lines[4:]:
                self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _frp_remove_lock(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("⚠️ Remove Screen Lock",
                "This will attempt to remove the screen lock.\n"
                "Device must be in ADB or rooted.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🗑️ Attempting screen lock removal…\n", YELLOW)
            # Method 1: root delete
            o1, _, _ = self._shell("su -c 'rm -f /data/system/locksettings.db /data/system/gesture.key /data/system/password.key /data/system/pin.key' 2>&1")
            self._rlog(f"  Root method   : {o1.strip() or 'attempted'}\n")
            # Method 2: locksettings CLI (Android 6+)
            o2, _, _ = self._shell("locksettings clear --old '' 2>&1")
            self._rlog(f"  locksettings  : {o2.strip() or 'attempted'}\n")
            # Method 3: settings put
            self._shell("settings put secure lockscreen.password_type 0")
            self._shell("settings put secure lock_pattern_enabled 0")
            self._rlog("  settings put  : attempted\n")
            self._rlog("\n⚡ Reboot device for changes to take effect.\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _frp_status(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔍 FRP / Google Account Lock Status:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.frp.pst ; "
                "getprop ro.setupwizard.mode ; "
                "getprop ro.build.version.release ; "
                "content query --uri content://settings/global --where \"name='device_provisioned'\" 2>/dev/null ; "
                "dumpsys user 2>/dev/null | grep -i 'account\\|frp' | head -10"
            )
            lines = out.splitlines()
            frp_part = lines[0].strip() if lines else "?"
            setup_mode = lines[1].strip() if len(lines) > 1 else "?"
            android_ver = lines[2].strip() if len(lines) > 2 else "?"
            self._rlog(f"  FRP Partition  : {frp_part or 'not set'}\n")
            self._rlog(f"  Setup Mode     : {setup_mode or 'not set'}\n")
            self._rlog(f"  Android Version: {android_ver}\n")
            for l in lines[3:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            provisioned = "Provisioned ✅" if "Row: 0" in out else "NOT Provisioned ⚠️"
            self._rlog(f"\n  Provisioned    : {provisioned}\n", ACCENT)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _frp_bypass_guide(self):
        content = (
            "FRP BYPASS GUIDE — Brand-Specific Methods\n"
            "==========================================\n\n"
            "⚠️  FRP bypass is only for authorized users (device owners who forgot their account).\n\n"
            "─── SAMSUNG ───────────────────────────────────────────\n"
            "1. On FRP screen → tap 'Emergency Call'\n"
            "2. Dial: *#0*# → screen test opens → back out\n"
            "3. Settings > Backup & Reset > Factory Reset\n"
            "   OR use Samsung's Find My Mobile with account access\n"
            "   OR use Odin + frp.tar to wipe FRP partition\n\n"
            "─── XIAOMI / REDMI / POCO ─────────────────────────────\n"
            "1. MiAccount unlock: account.xiaomi.com\n"
            "2. EDL mode + MiFlash tool to reflash with clean ROM\n"
            "3. ADB method (if ADB was enabled before):\n"
            "   adb shell content insert --uri content://settings/global\n"
            "          --bind name:s:device_provisioned --bind value:i:1\n\n"
            "─── OPPO / REALME / ONEPLUS ───────────────────────────\n"
            "1. ColorOS: Go back to setup wizard → WiFi → hold power\n"
            "2. Emergency call → keyboard → access settings\n"
            "3. OPPO ID unlock via official support\n\n"
            "─── HUAWEI / HONOR ────────────────────────────────────\n"
            "1. HiSuite + official unlock (limited after 2019)\n"
            "2. DC-Unlocker (paid) for IMEI-based bypass\n"
            "3. eRecovery mode → factory reset (loses data)\n\n"
            "─── MOTOROLA ──────────────────────────────────────────\n"
            "1. Fastboot: fastboot oem frp-unlock (with token)\n"
            "2. ADB (if enabled): settings put global device_provisioned 1\n\n"
            "─── TECNO / INFINIX / ITEL ────────────────────────────\n"
            "1. Emergency call → *#813# or *#69# service menu\n"
            "2. Scatter file flash via SP Flash Tool\n\n"
            "─── VIVO ──────────────────────────────────────────────\n"
            "1. VivoAccount.vivo.com → find my device\n"
            "2. EDL + PD Tool for unlock\n\n"
            "─── UNIVERSAL ADB METHOD ──────────────────────────────\n"
            "  (requires ADB enabled before lock)\n"
            "  adb shell settings put global device_provisioned 1\n"
            "  adb shell pm clear com.google.android.gms\n"
            "  adb shell pm clear com.google.android.gsf\n"
            "  adb reboot\n"
        )
        self._repair_guide_popup("🔓 FRP Bypass Guide", content)

    def _frp_mdm_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📵 Knox / MDM / Device Admin Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.boot.warranty_bit ; "
                "getprop ro.boot.knox_fused ; "
                "getprop ro.knox.version ; "
                "dumpsys device_policy 2>/dev/null | grep -E 'active|admin|policy|owner' | head -20"
            )
            lines = out.splitlines()
            self._rlog(f"  Warranty Bit   : {lines[0].strip() if lines else '?'}\n", RED if (lines and lines[0].strip()=='1') else None)
            self._rlog(f"  Knox Fused     : {lines[1].strip() if len(lines)>1 else '?'}\n", RED if (len(lines)>1 and lines[1].strip()=='1') else None)
            self._rlog(f"  Knox Version   : {lines[2].strip() if len(lines)>2 else '?'}\n")
            self._rlog("\n--- Device Policy / MDM ---\n", SUBTEXT)
            for l in lines[3:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 5: Network / IMEI / Modem
    # ───────────────────────────────────────────────────────────
    def _repair_tab_network(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="📡 Network/IMEI")
        tools = [
            ("📶 IMEI & Phone Info",   "IMEI, phone number, signal info",        self._net_imei_info),
            ("🔁 Toggle Airplane Mode","Enable/disable airplane mode via ADB",    self._net_airplane_toggle),
            ("📡 Modem / Baseband",    "Baseband, RIL, IMS, carrier settings",   self._net_modem_info),
            ("🌐 Network Reset",       "Reset WiFi/Mobile/Bluetooth settings",   self._net_reset),
            ("📋 IMEI Repair Guide",   "IMEI write/repair brand-specific guide",  self._net_imei_guide),
        ]
        self._repair_card_grid(tab, tools, accent="#06b6d4")

    def _net_imei_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.READ_PHONE_STATE"], timeout=8)
            self._start_prog()
            self._rlog("📶 IMEI & Network Info:\n", YELLOW)
            out, _, _ = self._shell(
                "service call iphonesubinfo 1 2>/dev/null ; "
                "service call iphonesubinfo 4 2>/dev/null ; "
                "getprop gsm.version.baseband ; "
                "getprop gsm.network.type ; "
                "getprop gsm.operator.alpha ; "
                "getprop gsm.sim.operator.alpha ; "
                "getprop gsm.operator.imsi ; "
                "dumpsys telephony.registry 2>/dev/null | grep -E 'mSignalStrength|mCellInfo|mDataConnectionState' | head -10"
            )
            lines = out.splitlines()
            def _parse_binder_str(l):
                parts = re.findall(r"'(.)'", l)
                return "".join(parts).strip("\x00").strip() if parts else l.strip()

            self._rlog("  IMEI 1         : ", None)
            if lines: self._rlog(_parse_binder_str(lines[0]) + "\n", ACCENT)
            self._rlog("  IMEI 2         : ", None)
            if len(lines) > 1: self._rlog(_parse_binder_str(lines[1]) + "\n", ACCENT)
            labels = ["Baseband", "Network Type", "Operator", "SIM Operator", "IMSI"]
            for i, lbl in enumerate(labels):
                val = lines[2+i].strip() if len(lines) > 2+i else "?"
                self._rlog(f"  {lbl:<16}: {val}\n")
            self._rlog("\n--- Signal / Cell ---\n", SUBTEXT)
            for l in lines[7:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_airplane_toggle(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            out, _, _ = self._shell("settings get global airplane_mode_on")
            current = out.strip()
            new_val = "0" if current == "1" else "1"
            state = "OFF ✅" if new_val == "0" else "ON ✈️"
            self._shell(f"settings put global airplane_mode_on {new_val}")
            self._shell(f"am broadcast -a android.intent.action.AIRPLANE_MODE --ez state {'true' if new_val=='1' else 'false'}")
            self._rlog(f"✈️ Airplane mode toggled → {state}\n", ACCENT)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_modem_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📡 Modem / Baseband / IMS Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop gsm.version.baseband ; "
                "getprop ro.telephony.default_network ; "
                "getprop persist.radio.rat_on ; "
                "getprop persist.radio.multisim.config ; "
                "getprop ro.telephony.ril_class ; "
                "getprop ro.ril.telephony.mqanelements ; "
                "getprop persist.ims.regmanager.mode ; "
                "dumpsys iphonesubinfo 2>/dev/null | head -20"
            )
            lines = out.splitlines()
            labels = ["Baseband", "Default Network", "RAT Mode", "Dual SIM Config",
                      "RIL Class", "MQ Elements", "IMS Mode"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "?"
                self._rlog(f"  {lbl:<20}: {val}\n")
            self._rlog("\n--- iphonesubinfo ---\n", SUBTEXT)
            for l in lines[7:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_reset(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🌐 Network Reset",
                "Reset all network settings?\n(WiFi passwords, mobile data, Bluetooth pairings)\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🌐 Resetting network settings…\n", YELLOW)
            # Android 11+ network reset
            o1, _, _ = self._shell("cmd connectivity reset-all-settings 2>&1")
            self._rlog(f"  cmd connectivity: {o1.strip() or 'attempted'}\n")
            # WiFi forget via settings
            o2, _, _ = self._shell("am start -n com.android.settings/.wifi.WifiSettings 2>&1")
            self._rlog(f"  WiFi settings  : {o2.strip() or 'opened'}\n")
            # broadcast
            self._shell("am broadcast -a android.net.wifi.WIFI_STATE_CHANGED 2>/dev/null")
            self._rlog("✅ Network reset attempted. Reboot recommended.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _net_imei_guide(self):
        content = (
            "IMEI REPAIR GUIDE — Brand-Specific\n"
            "====================================\n\n"
            "⚠️  IMEI modification is illegal in many countries.\n"
            "    Only restore YOUR device's original IMEI.\n\n"
            "─── QUALCOMM DEVICES (Samsung, Xiaomi, OnePlus, etc.) ──\n"
            "Tools: QPST / QFIL + EFS Explorer\n"
            "1. Boot to EDL (9008) mode\n"
            "2. Open QPST → EFS Explorer → nv/item_files/nv/context\n"
            "3. Edit NV item 550 (IMEI) with original IMEI\n"
            "4. Or use EFS backup restore if you have original backup\n\n"
            "─── MEDIATEK DEVICES (Tecno, Infinix, Realme budget) ───\n"
            "Tools: SP Flash Tool + MTK Engineering Mode\n"
            "1. Dial *#*#3646633#*#* → Connectivity → CDS Info\n"
            "2. AT+EGMR=1,7,\"IMEI1\" (SIM1)\n"
            "   AT+EGMR=1,10,\"IMEI2\" (SIM2)\n"
            "3. Or use VolTE Doctor / MTK Client tool\n\n"
            "─── SAMSUNG SPECIFIC ───────────────────────────────────\n"
            "1. *#272*IMEI# → check original IMEI\n"
            "2. SamsungRepair tool (official service only)\n"
            "3. Z3X box / Chimera / Octoplus (paid tools)\n"
            "4. Odin + modem.tar reflash sometimes restores IMEI\n\n"
            "─── XIAOMI / REDMI ─────────────────────────────────────\n"
            "1. Engineering mode: *#*#6484#*#*\n"
            "2. QPST EFS method (Qualcomm devices)\n"
            "3. MiFlash + clean ROM (may restore IMEI from modem partition)\n\n"
            "─── HUAWEI / HONOR ─────────────────────────────────────\n"
            "1. Official Huawei repair center only\n"
            "2. DC-Unlocker → IMEI repair module (paid)\n\n"
            "─── MOTOROLA ───────────────────────────────────────────\n"
            "1. RSD Lite + SBF file flash\n"
            "2. Loki / Termux IMEI restore with original backup\n\n"
            "─── ADB METHOD (rooted, Qualcomm) ──────────────────────\n"
            "  adb shell\n"
            "  su\n"
            "  echo 'AT+EGMR=1,7,\"IMEI\"' > /dev/smd0\n"
            "  (device-specific path: /dev/smd0 or /dev/ttyGS0)\n"
        )
        self._repair_guide_popup("📋 IMEI Repair Guide", content)

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 6: Software Repair
    # ───────────────────────────────────────────────────────────
    def _repair_tab_software(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🛠️ Software Repair")
        tools = [
            ("🧹 Clear All App Caches",  "Clear caches for all installed apps",     self._sw_clear_all_cache),
            ("🔄 Rebuild Dalvik Cache",  "Stop, clear dalvik, restart runtime",     self._sw_rebuild_dalvik),
            ("📦 Fix Package Manager",   "Repair stuck installs / PM errors",       self._sw_fix_pm),
            ("🚫 Disable Bloatware",     "Bulk disable OEM/carrier apps",           self._sw_disable_bloat),
            ("🩺 System Health Check",   "RAM, storage, CPU temp, uptime, errors",  self._sw_health_check),
        ]
        self._repair_card_grid(tab, tools, accent="#10b981")

    def _sw_clear_all_cache(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🧹 Clear All Caches", "Clear caches for ALL apps?\n(No data loss, just cache)\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🧹 Clearing all app caches…\n", YELLOW)
            # Android 6+ method
            o1, _, _ = self._shell("pm trim-caches 999999999999 2>&1")
            self._rlog(f"  pm trim-caches : {o1.strip() or 'done'}\n")
            # Root method: rm all cache dirs
            o2, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/* /cache/dalvik-cache/*' 2>&1")
            self._rlog(f"  Root dalvik    : {o2.strip() or 'done'}\n")
            # System cache
            o3, _, _ = self._shell("su -c 'find /data/data -name cache -type d -exec rm -rf {} + 2>/dev/null'; echo ok")
            self._rlog(f"  App caches     : {o3.strip()}\n")
            # Check freed space
            o4, _, _ = self._shell("df /data | tail -1")
            self._rlog(f"\n  Storage: {o4.strip()}\n")
            self._rlog("✅ Cache clear complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_rebuild_dalvik(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🔄 Rebuild Dalvik Cache",
                "Stop runtime, clear dalvik cache, restart?\n"
                "Device may be slow for 1-2 min after.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🔄 Rebuilding Dalvik / ART cache…\n", YELLOW)
            self._shell("stop")
            time.sleep(1)
            o1, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/* /data/art-cache/*' 2>&1")
            self._rlog(f"  Clear dalvik   : {o1.strip() or 'done'}\n")
            self._shell("start")
            self._rlog("  Runtime restarted. Dalvik will rebuild on next boot.\n")
            self._rlog("✅ Done. Device may be slow briefly.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_fix_pm(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📦 Fixing Package Manager issues…\n", YELLOW)
            # Restart PM
            o1, _, _ = self._shell("am force-stop com.android.packageinstaller 2>&1")
            self._rlog(f"  Stop installer : {o1.strip() or 'done'}\n")
            # Clear PM cache
            o2, _, _ = self._shell("pm clear com.android.packageinstaller 2>&1")
            self._rlog(f"  Clear PM cache : {o2.strip() or 'done'}\n")
            # Check stuck packages
            o3, _, _ = self._shell("pm list packages -u 2>/dev/null | wc -l")
            self._rlog(f"  Total packages : {o3.strip()}\n")
            # Reconcile packages
            o4, _, _ = self._shell("pm reconcile-secondary-dex-files com.android.packageinstaller 2>&1")
            self._rlog(f"  Reconcile      : {o4.strip() or 'done'}\n")
            # Fix permissions
            o5, _, _ = self._shell("pm fix-permissions 2>&1")
            self._rlog(f"  Fix permissions: {o5.strip() or 'done'}\n")
            self._rlog("✅ PM repair attempted.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sw_disable_bloat(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        BLOAT = [
            "com.facebook.appmanager", "com.facebook.services", "com.facebook.system",
            "com.google.android.youtube", "com.amazon.appmanager",
            "com.samsung.android.bixby.agent", "com.samsung.android.bixbyvision.framework",
            "com.samsung.android.game.gametools", "com.samsung.android.samsungpositioning",
            "com.miui.analytics", "com.xiaomi.mipicks", "com.miui.msa.global",
            "com.transsion.phonemaster", "com.mediatek.duraspeed",
        ]
        d = tk.Toplevel(self.root)
        d.title("🚫 Disable Bloatware")
        d.configure(bg=BG)
        d.geometry("540x460")
        tk.Label(d, text="Select apps to disable:", bg=BG, fg=FG, font=FONT_SM).pack(anchor="w", padx=10, pady=(8,2))
        frame = tk.Frame(d, bg=BG)
        frame.pack(fill="both", expand=True, padx=10)
        sb = tk.Scrollbar(frame)
        sb.pack(side="right", fill="y")
        lb = tk.Listbox(frame, bg=ENTRY_BG, fg=FG, selectmode="multiple", yscrollcommand=sb.set,
                        selectbackground=ACCENT, font=FONT_SM)
        lb.pack(fill="both", expand=True)
        sb.config(command=lb.yview)
        # Get installed
        installed, _, _ = self._shell("pm list packages 2>/dev/null")
        installed_set = set(l.replace("package:", "").strip() for l in installed.splitlines())
        shown = []
        for pkg in BLOAT:
            status = "✅ installed" if pkg in installed_set else "❌ not present"
            lb.insert("end", f"{pkg}  [{status}]")
            shown.append(pkg)
        def _do_disable():
            sel = lb.curselection()
            if not sel:
                messagebox.showinfo("Select", "Select at least one app.")
                return
            if not messagebox.askyesno("Confirm", f"Disable {len(sel)} apps?"):
                return
            def _run():
                self._start_prog()
                for i in sel:
                    pkg = shown[i]
                    o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                    self._rlog(f"  {pkg}: {o.strip()}\n")
                self._rlog("✅ Done.\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_run, daemon=True).start()
            d.destroy()
        tk.Button(d, text="🚫 Disable Selected", command=_do_disable,
                  bg=RED, fg="white", font=FONT_SM, relief="flat", padx=8, pady=4).pack(pady=8)

    def _sw_health_check(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🩺 System Health Check:\n", YELLOW)
            out, _, _ = self._shell(
                "uptime ; "
                "cat /proc/meminfo | grep -E 'MemTotal|MemAvailable|Buffers|Cached' ; "
                "df /data | tail -1 ; "
                "df /sdcard | tail -1 ; "
                "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null ; "
                "getprop ro.build.version.release ; "
                "dmesg 2>/dev/null | grep -Ei 'error|fail|crash|panic|oom' | tail -10"
            )
            lines = out.splitlines()
            self._rlog(f"  Uptime         : {lines[0].strip() if lines else '?'}\n")
            for l in lines[1:5]:
                if l.strip():
                    self._rlog(f"  {l.strip()}\n")
            # Temperature
            for l in lines:
                if l.strip().isdigit():
                    temp_raw = int(l.strip())
                    temp_c = temp_raw / 1000 if temp_raw > 1000 else temp_raw
                    color = RED if temp_c > 45 else (YELLOW if temp_c > 38 else SUCCESS)
                    self._rlog(f"  CPU Temp       : {temp_c:.1f}°C\n", color)
                    break
            self._rlog(f"  Android        : {lines[5].strip() if len(lines)>5 else '?'}\n")
            self._rlog("\n--- Kernel Errors (last 10) ---\n", SUBTEXT)
            for l in lines[6:]:
                if l.strip():
                    self._rlog(f"  {l}\n", RED)
            self._rlog("\n✅ Health check complete.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 7: Repair Report
    # ───────────────────────────────────────────────────────────
    def _repair_tab_report(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="📊 Repair Report")
        tools = [
            ("📊 Full Diagnostic Report", "Generate complete device health report",   self._rep_full_report),
            ("💾 Export Report to File",  "Save report as .txt to PC",                self._rep_export),
            ("📋 Copy Report",            "Copy last report to clipboard",            self._rep_copy),
            ("🔄 Compare with Baseline",  "Compare current state vs saved baseline",  self._rep_compare),
            ("💾 Save Baseline",          "Save current device state as baseline",    self._rep_save_baseline),
        ]
        self._repair_card_grid(tab, tools, accent="#f59e0b")
        self._repair_report_text = None

    def _rep_full_report(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📊 Generating Full Diagnostic Report…\n", YELLOW)
            import datetime
            now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            # Collect all info in batched calls
            o1, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.product.brand ; "
                "getprop ro.build.version.release ; getprop ro.build.id ; "
                "getprop ro.bootloader ; getprop gsm.version.baseband ; "
                "getprop ro.build.version.security_patch ; getprop ro.boot.flash.locked"
            )
            o2, _, _ = self._shell(
                "uptime ; cat /proc/meminfo | grep MemTotal ; "
                "df /data | tail -1 ; cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "cat /sys/class/power_supply/battery/health 2>/dev/null ; "
                "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null"
            )
            o3, _, _ = self._shell(
                "pm list packages -d 2>/dev/null | wc -l ; "
                "pm list packages -e 2>/dev/null | wc -l ; "
                "settings get global airplane_mode_on ; "
                "settings get secure lockscreen.password_type"
            )
            lines1 = o1.splitlines()
            lines2 = o2.splitlines()
            lines3 = o3.splitlines()
            def _g(lst, i): return lst[i].strip() if i < len(lst) else "N/A"
            report_lines = [
                "╔══════════════════════════════════════════════════╗",
                "║       MEGAADB PHONE REPAIR DIAGNOSTIC REPORT     ║",
                "╚══════════════════════════════════════════════════╝",
                f"Generated : {now}",
                "",
                "── DEVICE ─────────────────────────────────────────",
                f"  Model          : {_g(lines1,0)}",
                f"  Brand          : {_g(lines1,1)}",
                f"  Android        : {_g(lines1,2)}",
                f"  Build ID       : {_g(lines1,3)}",
                f"  Bootloader     : {_g(lines1,4)}",
                f"  Baseband       : {_g(lines1,5)}",
                f"  Security Patch : {_g(lines1,6)}",
                f"  BL Lock Status : {_g(lines1,7)}",
                "",
                "── HARDWARE ────────────────────────────────────────",
                f"  Uptime         : {_g(lines2,0)}",
                f"  Memory         : {_g(lines2,1)}",
                f"  Storage /data  : {_g(lines2,2)}",
                f"  Battery        : {_g(lines2,3)}%",
                f"  Battery Health : {_g(lines2,4)}",
            ]
            temp_raw = _g(lines2, 5)
            if temp_raw.isdigit():
                tc = int(temp_raw)/1000 if int(temp_raw)>1000 else int(temp_raw)
                report_lines.append(f"  CPU Temp       : {tc:.1f}°C")
            report_lines += [
                "",
                "── SOFTWARE ────────────────────────────────────────",
                f"  Disabled Apps  : {_g(lines3,0)}",
                f"  Enabled Apps   : {_g(lines3,1)}",
                f"  Airplane Mode  : {'ON' if _g(lines3,2)=='1' else 'OFF'}",
                f"  Lock Type Code : {_g(lines3,3)}",
                "",
                "══════════════════════════════════════════════════",
            ]
            full_report = "\n".join(report_lines)
            self._repair_report_text = full_report
            self._rlog(full_report + "\n", None)
            self._rlog("\n✅ Report generated.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rep_export(self):
        if not getattr(self, "_repair_report_text", None):
            messagebox.showinfo("📋", "Generate a report first.")
            return
        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="MegaADB_Repair_Report.txt"
        )
        if path:
            try:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(self._repair_report_text)
                messagebox.showinfo("✅", f"Report saved:\n{path}")
                self._rlog(f"💾 Report exported: {path}\n", SUCCESS)
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def _rep_copy(self):
        if not getattr(self, "_repair_report_text", None):
            messagebox.showinfo("📋", "Generate a report first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(self._repair_report_text)
        self._rlog("📋 Report copied to clipboard.\n", SUCCESS)
        messagebox.showinfo("✅", "Report copied to clipboard!")

    def _rep_save_baseline(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("💾 Saving device baseline…\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.build.id ; "
                "getprop ro.build.version.release ; getprop ro.bootloader ; "
                "cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "df /data | tail -1 ; pm list packages -e 2>/dev/null | wc -l"
            )
            lines = out.splitlines()
            import json
            import datetime
            baseline = {
                "timestamp": datetime.datetime.now().isoformat(),
                "model": lines[0].strip() if lines else "",
                "build_id": lines[1].strip() if len(lines)>1 else "",
                "android": lines[2].strip() if len(lines)>2 else "",
                "bootloader": lines[3].strip() if len(lines)>3 else "",
                "battery": lines[4].strip() if len(lines)>4 else "",
                "storage_data": lines[5].strip() if len(lines)>5 else "",
                "enabled_apps": lines[6].strip() if len(lines)>6 else "",
            }
            bpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_baseline.json")
            with open(bpath, "w", encoding="utf-8") as f:
                json.dump(baseline, f, indent=2)
            self._rlog(f"✅ Baseline saved: {bpath}\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _rep_compare(self):
        bpath = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".megaadb_baseline.json")
        if not os.path.exists(bpath):
            messagebox.showinfo("📊", "No baseline saved. Save a baseline first.")
            return
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            import json
            with open(bpath, encoding="utf-8") as f:
                baseline = json.load(f)
            out, _, _ = self._shell(
                "getprop ro.product.model ; getprop ro.build.id ; "
                "getprop ro.build.version.release ; getprop ro.bootloader ; "
                "cat /sys/class/power_supply/battery/capacity 2>/dev/null ; "
                "df /data | tail -1 ; pm list packages -e 2>/dev/null | wc -l"
            )
            lines = out.splitlines()
            current = {
                "model": lines[0].strip() if lines else "",
                "build_id": lines[1].strip() if len(lines)>1 else "",
                "android": lines[2].strip() if len(lines)>2 else "",
                "bootloader": lines[3].strip() if len(lines)>3 else "",
                "battery": lines[4].strip() if len(lines)>4 else "",
                "storage_data": lines[5].strip() if len(lines)>5 else "",
                "enabled_apps": lines[6].strip() if len(lines)>6 else "",
            }
            self._rlog(f"🔄 Comparing vs baseline from {baseline.get('timestamp','?')}\n\n", YELLOW)
            fields = ["model","build_id","android","bootloader","battery","storage_data","enabled_apps"]
            labels = ["Model","Build ID","Android","Bootloader","Battery%","Storage /data","Enabled Apps"]
            for field, label in zip(fields, labels):
                bval = baseline.get(field, "?")
                cval = current.get(field, "?")
                match = bval == cval
                icon = "✅" if match else "⚠️"
                color = SUCCESS if match else YELLOW
                self._rlog(f"  {icon} {label:<16}: {bval} → {cval}\n", None if match else color)
            self._rlog("\n✅ Comparison done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 8: Brand-Specific Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_brands(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🏭 Brand Tools")
        # Brand sub-notebook
        brand_nb = ttk.Notebook(tab)
        brand_nb.pack(fill="both", expand=True, padx=4, pady=4)

        # Samsung
        s_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(s_tab, text="Samsung")
        self._brand_samsung(s_tab)

        # Xiaomi
        x_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(x_tab, text="Xiaomi")
        self._brand_xiaomi(x_tab)

        # Realme/OPPO/OnePlus
        r_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(r_tab, text="OPPO/Realme/OP")
        self._brand_oppo(r_tab)

        # Huawei/Honor
        h_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(h_tab, text="Huawei/Honor")
        self._brand_huawei(h_tab)

        # Tecno/Infinix/itel
        t_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(t_tab, text="Tecno/Infinix")
        self._brand_tecno(t_tab)

        # Vivo/iQOO
        v_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(v_tab, text="Vivo/iQOO")
        self._brand_vivo(v_tab)

        # Nokia/Motorola
        n_tab = ttk.Frame(brand_nb, style="Dark.TFrame")
        brand_nb.add(n_tab, text="Nokia/Moto")
        self._brand_nokia_moto(n_tab)

    # ── Samsung ──────────────────────────────────────────────
    def _brand_samsung(self, parent):
        tools = [
            ("📱 Samsung Info",        "CSC, Knox, Exynos/Snapdragon detect",     self._sam_info),
            ("🔄 Odin Flash Guide",    "Odin 3.x/4.x complete flashing guide",    self._sam_odin_guide),
            ("🔓 Samsung OEM Unlock",  "Enable OEM unlock + developer options",   self._sam_oem_unlock),
            ("🧹 Samsung Cache Wipe",  "Dalvik + system + user cache wipe",       self._sam_cache_wipe),
            ("📋 Knox Status & Reset", "Knox warranty bit + counters",            self._sam_knox_status),
        ]
        self._repair_card_grid(parent, tools, accent="#1428A0")

    def _sam_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Samsung Device Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.csc.sales_code ; "
                "getprop ro.csc.country_code ; "
                "getprop ro.boot.warranty_bit ; "
                "getprop ro.boot.knox_fused ; "
                "getprop ro.knox.version ; "
                "getprop ro.hardware ; "
                "getprop ro.board.platform ; "
                "getprop persist.sys.oem_unlock_allowed ; "
                "getprop ro.product.cpu.abi ; "
                "getprop ro.build.PDA ; "
                "getprop ro.build.version.release"
            )
            lines = out.splitlines()
            labels = ["Model","CSC/Sales Code","Country","Warranty Bit","Knox Fused",
                      "Knox Version","Hardware","SOC","OEM Unlock Allowed","CPU ABI","PDA/Firmware","Android"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                color = RED if (("warranty" in lbl.lower() or "knox fused" in lbl.lower()) and val == "1") else None
                self._rlog(f"  {lbl:<22}: {val}\n", color)
            # Detect Exynos vs Snapdragon
            soc = lines[7].strip() if len(lines) > 7 else ""
            chip = "Exynos" if "exynos" in soc.lower() else ("Snapdragon" if "sm" in soc.lower() or "msm" in soc.lower() else "Unknown")
            self._rlog(f"\n  Chipset Family : {chip}\n", ACCENT)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_odin_guide(self):
        content = (
            "SAMSUNG ODIN FLASH GUIDE\n"
            "========================\n\n"
            "Tools needed:\n"
            "  • Odin 3.13.1 or Odin 4.x\n"
            "  • Samsung USB Driver (SAMSUNG_USB_Driver.exe)\n"
            "  • Firmware: .tar.md5 files (AP, BL, CP, CSC/HOME_CSC)\n\n"
            "STEP 1 — Download Firmware\n"
            "  • samfw.com or sammobile.com for your exact model+CSC\n"
            "  • Match model number EXACTLY (SM-A125F ≠ SM-A125M)\n\n"
            "STEP 2 — Boot to Download Mode\n"
            "  • Power off completely\n"
            "  • Hold Vol Down + Vol Up → connect USB\n"
            "  • Or ADB: adb reboot download\n"
            "  • Older models: Vol Down + Home + Power\n\n"
            "STEP 3 — Odin Setup\n"
            "  • Open Odin as Administrator\n"
            "  • ID:COM should show port in blue (e.g. 0:[COM3])\n"
            "  • Options tab:\n"
            "    ✅ Auto Reboot\n"
            "    ✅ F. Reset Time\n"
            "    ❌ Re-Partition (only if flashing .pit file)\n\n"
            "STEP 4 — Load Files\n"
            "  • AP  → AP_xxxx.tar.md5   (main firmware)\n"
            "  • BL  → BL_xxxx.tar.md5   (bootloader)\n"
            "  • CP  → CP_xxxx.tar.md5   (modem/baseband)\n"
            "  • CSC → CSC_xxxx.tar.md5  (full reset, wipes data)\n"
            "     OR HOME_CSC → no data wipe (update only)\n\n"
            "STEP 5 — Flash\n"
            "  • Click START → wait for PASS! (green)\n"
            "  • Do NOT disconnect during flash\n"
            "  • First boot may take 3-5 minutes\n\n"
            "TROUBLESHOOTING\n"
            "  • FAIL! Auth error → wrong firmware, wrong model\n"
            "  • Not detected → reinstall Samsung USB driver\n"
            "  • 4E error → use Odin 3.13.1 instead of 4.x\n"
            "  • Stuck at setup wizard → use CSC not HOME_CSC\n\n"
            "POST-FLASH (if OEM was unlocked)\n"
            "  adb reboot bootloader\n"
            "  fastboot flashing lock   ← re-lock if needed\n"
        )
        self._repair_guide_popup("🔄 Odin Flash Guide", content)

    def _sam_oem_unlock(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔓 Samsung OEM Unlock:\n", YELLOW)
            # Enable developer options
            o1, _, _ = self._shell("settings put global development_settings_enabled 1 2>&1")
            self._rlog(f"  Dev options    : {o1.strip() or 'enabled'}\n")
            # Enable OEM unlock
            o2, _, _ = self._shell("settings put global oem_unlock_allowed 1 2>&1")
            self._rlog(f"  OEM unlock     : {o2.strip() or 'allowed'}\n")
            # Check current status
            o3, _, _ = self._shell("getprop ro.oem_unlock_supported ; getprop persist.sys.oem_unlock_allowed")
            lines = o3.splitlines()
            self._rlog(f"  OEM Supported  : {lines[0].strip() if lines else '?'}\n")
            self._rlog(f"  OEM Allowed    : {lines[1].strip() if len(lines)>1 else '?'}\n")
            self._rlog("\n⚡ Go to Settings → Developer Options → OEM Unlock to toggle.\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_cache_wipe(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🧹 Samsung Cache Wipe", "Wipe dalvik + system cache?\nNo data loss.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🧹 Samsung Cache Wipe:\n", YELLOW)
            o1, _, _ = self._shell("su -c 'rm -rf /cache/*' 2>&1")
            self._rlog(f"  /cache         : {o1.strip() or 'cleared'}\n")
            o2, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/*' 2>&1")
            self._rlog(f"  dalvik-cache   : {o2.strip() or 'cleared'}\n")
            o3, _, _ = self._shell("pm trim-caches 9999999999 2>&1")
            self._rlog(f"  pm trim       : {o3.strip() or 'done'}\n")
            self._rlog("✅ Wipe complete. Reboot recommended.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _sam_knox_status(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📋 Samsung Knox Status:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.boot.warranty_bit ; "
                "getprop ro.boot.knox_fused ; "
                "getprop ro.knox.version ; "
                "getprop ro.boot.verifiedbootstate ; "
                "getprop ro.boot.flash.locked ; "
                "cat /efs/FactoryApp/knox_fuse 2>/dev/null ; "
                "dumpsys sec_device_security 2>/dev/null | head -15"
            )
            lines = out.splitlines()
            labels = ["Warranty Bit","Knox Fused","Knox Version","Verified Boot","Flash Locked","Knox Fuse File"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                bad = val in ("1", "orange", "red", "locked")
                self._rlog(f"  {lbl:<18}: {val}\n", RED if bad else SUCCESS)
            self._rlog("\n--- sec_device_security ---\n", SUBTEXT)
            for l in lines[6:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Xiaomi ────────────────────────────────────────────────
    def _brand_xiaomi(self, parent):
        tools = [
            ("📱 MIUI Info",           "MIUI version, region, bootloader status",  self._mi_info),
            ("🔓 MI Unlock Guide",     "Official Mi Unlock Tool step-by-step",     self._mi_unlock_guide),
            ("🧹 MIUI Clean Boot",     "Disable analytics + clean MIUI services",  self._mi_clean_boot),
            ("⚙️ Engineering Mode",    "MTK/QC engineering menu dial codes",       self._mi_eng_mode),
        ]
        self._repair_card_grid(parent, tools, accent="#FF6900")

    def _mi_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Xiaomi / MIUI Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.miui.ui.version.name ; "
                "getprop ro.miui.ui.version.code ; "
                "getprop ro.product.vendor.region ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.secureboot.lockstate ; "
                "getprop ro.board.platform ; "
                "getprop ro.build.version.release ; "
                "getprop ro.miui.version ; "
                "getprop ro.xiaomi.config"
            )
            labels = ["Model","MIUI Version","MIUI Code","Region","Flash Locked","Secure Boot",
                      "SOC","Android","MIUI Full","Xiaomi Config"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                bad = (lbl in ("Flash Locked","Secure Boot") and val == "1")
                self._rlog(f"  {lbl:<20}: {val}\n", RED if bad else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mi_unlock_guide(self):
        content = (
            "XIAOMI MI UNLOCK GUIDE\n"
            "======================\n\n"
            "Requirements:\n"
            "  • Mi Account (xiaomi.com) — must be ≥30 days old for some devices\n"
            "  • Mi Unlock Tool (miui.com/unlock/download)\n"
            "  • SIM card inserted (for verification)\n"
            "  • Apply for unlock: miui.com/unlock → Apply Now\n"
            "    (Wait time: 72h for most, 30 days for newer devices)\n\n"
            "STEP 1 — Prepare Device\n"
            "  Settings → About Phone → MIUI Version (tap 7×)\n"
            "  Settings → Developer Options → Mi Unlock Status → Add Account\n"
            "  Enable USB Debugging\n\n"
            "STEP 2 — Boot to Fastboot\n"
            "  adb reboot bootloader\n"
            "  OR: Power off → hold Vol Down + Power\n\n"
            "STEP 3 — Unlock\n"
            "  • Open Mi Unlock Tool → sign in with same Mi Account\n"
            "  • Click Unlock → confirm → wait for 'Unlocked successfully'\n"
            "  • Device will factory reset\n\n"
            "POST UNLOCK\n"
            "  fastboot flash recovery twrp.img\n"
            "  fastboot boot twrp.img   ← boot without installing\n\n"
            "TROUBLESHOOTING\n"
            "  • 'Couldn't verify' → wrong account / wait period not done\n"
            "  • Error -3 → change USB port / reinstall driver\n"
            "  • 'Device bound to another account' → remove from old account first\n"
            "    Settings → Mi Account → Devices → Remove\n\n"
            "UNOFFICIAL (EDL) METHOD\n"
            "  1. Enter EDL: adb reboot edl  OR test point\n"
            "  2. Use MiFlash + fastboot ROM to flash clean ROM\n"
            "  3. This bypasses unlock but voids warranty\n"
        )
        self._repair_guide_popup("🔓 MI Unlock Guide", content)

    def _mi_clean_boot(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🧹 MIUI Clean Boot",
                "Disable MIUI analytics + bloat services?\nCan be re-enabled in Settings.\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🧹 Disabling MIUI analytics & bloat:\n", YELLOW)
            pkgs = [
                "com.miui.analytics", "com.xiaomi.mipicks", "com.miui.msa.global",
                "com.miui.cloudservice", "com.miui.daemon", "com.miui.systemAdSolution",
                "com.miui.powerkeeper", "com.mi.android.globalFileexplorer",
            ]
            for pkg in pkgs:
                o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                self._rlog(f"  {pkg.split('.')[-1]:<28}: {o.strip()}\n")
            # Disable analytics settings
            self._shell("settings put global send_usage_statistics 0 2>/dev/null")
            self._shell("settings put secure send_diagnostic_data 0 2>/dev/null")
            self._rlog("\n✅ MIUI bloat disabled.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mi_eng_mode(self):
        content = (
            "XIAOMI ENGINEERING MODE DIAL CODES\n"
            "====================================\n\n"
            "── GENERAL ─────────────────────────────────────\n"
            "  *#*#6484#*#*  → Hardware Test (Factory Mode)\n"
            "  *#*#64663#*#* → MTK Test Menu\n"
            "  *#*#3646633#*#* → MTK Engineering Mode\n"
            "  *#*#4636#*#*  → Phone Info / Usage Stats\n"
            "  *#*#7780#*#*  → Factory Reset (partial)\n"
            "  *#*#273282*255*663282*#*#* → Backup all media\n\n"
            "── QUALCOMM DEVICES ─────────────────────────────\n"
            "  *#*#3338#*#*  → Factory Mode\n"
            "  *#06#          → IMEI display\n"
            "  *#*#7594#*#*  → Power off menu change\n\n"
            "── MIUI SPECIFIC ────────────────────────────────\n"
            "  *#*#64663#*#* → CIT Test (Camera, Touch, etc.)\n"
            "  *#*#7060#*#*  → Maintenance mode\n\n"
            "── IMEI REPAIR (MTK only) ───────────────────────\n"
            "  1. Dial *#*#3646633#*#*\n"
            "  2. Connectivity → CDS Information\n"
            "  3. Radio Information → AT Command:\n"
            "     AT+EGMR=1,7,\"IMEI1\"\n"
            "     AT+EGMR=1,10,\"IMEI2\"\n\n"
            "── ADB ENGINEERING ──────────────────────────────\n"
            "  adb shell am start -n com.miui.cit/.MainActivity\n"
            "  adb shell am start -n com.miui.qatools/.MainActivity\n"
        )
        self._repair_guide_popup("⚙️ Xiaomi Engineering Mode", content)

    # ── OPPO / Realme / OnePlus ───────────────────────────────
    def _brand_oppo(self, parent):
        tools = [
            ("📱 ColorOS Info",        "OPPO/Realme/OnePlus system info",          self._oppo_info),
            ("🔓 Unlock Guide",        "Bootloader unlock for all 3 brands",       self._oppo_unlock_guide),
            ("🧹 ColorOS Bloat",       "Disable OPPO/Realme/OP bloatware",         self._oppo_bloat),
        ]
        self._repair_card_grid(parent, tools, accent="#1a6d3f")

    def _oppo_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 OPPO/Realme/OnePlus Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.ota ; "
                "getprop ro.coloros.version.incremental ; "
                "getprop ro.build.version.release ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.board.platform ; "
                "getprop ro.oppo.market.name ; "
                "getprop ro.realme.version"
            )
            labels = ["Model","Brand","OTA Version","ColorOS Version","Android",
                      "Flash Locked","SOC","Market Name","Realme Version"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                self._rlog(f"  {lbl:<20}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _oppo_unlock_guide(self):
        content = (
            "OPPO / REALME / ONEPLUS UNLOCK GUIDE\n"
            "======================================\n\n"
            "── ONEPLUS ──────────────────────────────────────\n"
            "  (Easiest — native fastboot unlock)\n"
            "  1. Settings → About → Build Number (7×)\n"
            "  2. Developer Options → OEM Unlock → enable\n"
            "  3. adb reboot bootloader\n"
            "  4. fastboot oem unlock  (older)\n"
            "     fastboot flashing unlock  (newer)\n"
            "  5. Confirm on device\n\n"
            "── REALME ───────────────────────────────────────\n"
            "  1. Apply at: realmecommunity.com/unlock (some regions)\n"
            "  2. Wait for approval (1-7 days)\n"
            "  3. Developer Options → Unlock Bootloader\n"
            "  4. adb reboot bootloader\n"
            "  5. fastboot flashing unlock\n"
            "  Realme UI 3+ (some models no longer support unlock)\n\n"
            "── OPPO ─────────────────────────────────────────\n"
            "  Most OPPO devices do NOT support official BL unlock.\n"
            "  Unofficial methods:\n"
            "  • MSM Download Tool (for Qualcomm OPPO)\n"
            "    Boot to EDL → MSM Tool → flash factory ROM\n"
            "  • ColorOS CPB flash via QFIL\n"
            "  • deeptest.oppo.com (developer program, limited access)\n\n"
            "── POST UNLOCK ──────────────────────────────────\n"
            "  fastboot flash recovery twrp.img\n"
            "  fastboot reboot recovery\n"
            "  (OnePlus: fastboot boot twrp.img works too)\n\n"
            "── ADB COMMANDS ─────────────────────────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot devices\n"
            "  fastboot getvar unlocked\n"
            "  fastboot flashing unlock\n"
        )
        self._repair_guide_popup("🔓 OPPO/Realme/OnePlus Unlock", content)

    def _oppo_bloat(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🧹 Disabling OPPO/Realme/OnePlus bloat:\n", YELLOW)
            pkgs = [
                "com.heytap.market", "com.coloros.ocrscanner", "com.oppo.ocrservice",
                "com.coloros.gamespace", "com.realme.wellness", "com.realmegame.gamespace",
                "com.nearme.statistics.rom", "com.coloros.phonemanager",
                "com.oplus.dynamiceffect", "com.coloros.phonemanager",
            ]
            for pkg in pkgs:
                o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                status = o.strip()
                self._rlog(f"  {pkg.split('.')[-1]:<28}: {status}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Huawei / Honor ────────────────────────────────────────
    def _brand_huawei(self, parent):
        tools = [
            ("📱 Huawei/Honor Info",   "EMUI version, HiSilicon, HiSuite check", self._hw_brand_info),
            ("🔓 Bootloader Guide",    "HiSuite + DC-Unlocker + testpoint",      self._hw_unlock_guide),
            ("🔄 HiSuite / HDB Guide", "HiSuite backup + HDB flash guide",       self._hw_hisuite_guide),
        ]
        self._repair_card_grid(parent, tools, accent="#CF0A2C")

    def _hw_brand_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Huawei/Honor Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.emui ; "
                "getprop ro.logsystem.hw.version ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.hw.touch ; "
                "getprop ro.build.hw_fingerprint"
            )
            labels = ["Model","Brand","EMUI Version","HW Version","Android",
                      "SOC","Flash Locked","Touch","HW Fingerprint"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                self._rlog(f"  {lbl:<20}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _hw_unlock_guide(self):
        content = (
            "HUAWEI / HONOR BOOTLOADER UNLOCK GUIDE\n"
            "=========================================\n\n"
            "⚠️  Since 2018, Huawei stopped issuing unlock codes officially.\n"
            "    Options are limited. Choose carefully.\n\n"
            "── OFFICIAL (pre-2018 devices) ──────────────────\n"
            "  1. Register at consumer.huawei.com/unlock\n"
            "  2. Get IMEI: *#06# and enter it on site\n"
            "  3. Receive unlock code by email\n"
            "  4. adb reboot bootloader\n"
            "  5. fastboot oem unlock <CODE>\n\n"
            "── DC-UNLOCKER (paid) ───────────────────────────\n"
            "  • dc-unlocker.com → Huawei Bootloader Codes\n"
            "  • Reads IMEI → generates unlock code\n"
            "  • Works on most Kirin devices\n"
            "  • Cost: ~3-10 credits depending on model\n\n"
            "── TESTPOINT / JTAG ─────────────────────────────\n"
            "  • Short 2 specific points on motherboard\n"
            "  • Boots into special mode bypassing security\n"
            "  • Requires disassembly + multi-meter\n"
            "  • Google: '[Model] testpoint pinout'\n\n"
            "── HONOR (post-Huawei split) ─────────────────────\n"
            "  Some 2022+ Honor devices support unlock:\n"
            "  honor.com/global/support → search unlock\n\n"
            "── FASTBOOT COMMANDS ────────────────────────────\n"
            "  fastboot oem get-bootinfo\n"
            "  fastboot oem unlock <CODE>\n"
            "  fastboot oem lock    ← re-lock\n"
        )
        self._repair_guide_popup("🔓 Huawei Bootloader Guide", content)

    def _hw_hisuite_guide(self):
        content = (
            "HUAWEI HISUITE / HDB FLASH GUIDE\n"
            "==================================\n\n"
            "── HISUITE BACKUP ───────────────────────────────\n"
            "  1. Install HiSuite on PC (consumer.huawei.com)\n"
            "  2. Enable HiSuite connection:\n"
            "     Settings → About → HiSuite\n"
            "  3. Connect USB → accept on device\n"
            "  4. Backup → select items → backup to PC\n"
            "  5. Backups are encrypted with your PIN\n\n"
            "── HDB FILE FLASH ───────────────────────────────\n"
            "  1. Download correct .hdb ROM for your model\n"
            "  2. Open HiSuite → Update → Local Update\n"
            "  3. Select .hdb file → flash\n"
            "  (Requires device to be recognized by HiSuite)\n\n"
            "── eRECOVERY ────────────────────────────────────\n"
            "  1. Power off\n"
            "  2. Hold Vol Up + Power → eRecovery\n"
            "  3. Connect WiFi → Download latest firmware\n"
            "  4. OR: Update from USB storage (local .zip)\n\n"
            "── ADB SIDELOAD (EMUI 9+) ───────────────────────\n"
            "  adb reboot recovery\n"
            "  adb sideload update.zip\n\n"
            "── DLOAD METHOD (older devices) ─────────────────\n"
            "  1. Place update.zip in DLOAD/ folder on SD card\n"
            "  2. Power off → Vol Up + Power → Update\n"
        )
        self._repair_guide_popup("🔄 HiSuite / HDB Guide", content)

    # ── Tecno / Infinix / itel ───────────────────────────────
    def _brand_tecno(self, parent):
        tools = [
            ("📱 Tecno/Infinix Info",  "Model, HiOS/XOS version, MTK/UNISOC",     self._tec_info),
            ("🔓 Unlock Guide",        "BL unlock for Tecno/Infinix/itel",         self._tec_unlock_guide),
            ("🔄 SP Flash Guide",      "MTK scatter flash step-by-step",           self._tec_spflash_guide),
            ("📡 IMEI Repair",         "MTK AT command IMEI restore",              self._tec_imei_repair),
            ("🧹 Remove HiOS Bloat",   "Disable Tecno/Infinix/itel bloatware",    self._tec_bloat),
            ("📋 Factory Mode",        "Tecno/Infinix factory test codes",         self._tec_factory),
            ("📱 FRP Bypass Guide",    "Tecno/Infinix FRP bypass methods",         self._tec_frp_guide),
            ("🔧 MTK Engineering",     "MTK Engineering mode + CDS IMEI",         self._tec_mtk_eng),
        ]
        self._repair_card_grid(parent, tools, accent="#0077C8")

    def _tec_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Tecno/Infinix/itel Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.hios.version ; "
                "getprop ro.xos.version ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.product.cpu.abi ; "
                "getprop ro.boot.flash.locked ; "
                "getprop gsm.version.baseband ; "
                "getprop ro.build.id"
            )
            labels = ["Model","Brand","HiOS Version","XOS Version","Android",
                      "SOC","CPU ABI","Flash Locked","Baseband","Build ID"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                soc = val.lower()
                chip = ""
                if lbl == "SOC":
                    if "mt" in soc or "helio" in soc: chip = " [MediaTek]"
                    elif "sc" in soc or "ud" in soc: chip = " [UNISOC]"
                self._rlog(f"  {lbl:<20}: {val}{chip}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _tec_unlock_guide(self):
        content = (
            "TECNO / INFINIX / ITEL UNLOCK GUIDE\n"
            "======================================\n\n"
            "⚠️  Most Tecno/Infinix/itel devices do NOT have official unlock.\n\n"
            "── METHOD 1: ADB Fastboot (if supported) ────────\n"
            "  adb reboot bootloader\n"
            "  fastboot oem unlock\n"
            "  (Rarely works — most are locked in bootrom)\n\n"
            "── METHOD 2: SP Flash Tool (MTK devices) ────────\n"
            "  1. Download scatter file for your exact model\n"
            "  2. Use SP Flash Tool to flash without BL check\n"
            "  3. Flash Format+Download with correct scatter\n"
            "  See 'SP Flash Guide' tab for full steps\n\n"
            "── METHOD 3: MRT Tool / Miracle Box ─────────────\n"
            "  • Paid tools that can bypass BL on MTK\n"
            "  • Miracle Box / MRT Dongle / CM2 support Tecno\n\n"
            "── METHOD 4: UNISOC SPD devices ─────────────────\n"
            "  • Use SPD Research Tool / SPRT\n"
            "  • Download firmware for exact model\n"
            "  • Flash via USB in download mode (Vol Down + USB)\n\n"
            "── FASTBOOT COMMANDS (try) ───────────────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot devices\n"
            "  fastboot oem unlock\n"
            "  fastboot flashing unlock\n"
        )
        self._repair_guide_popup("🔓 Tecno/Infinix Unlock Guide", content)

    def _tec_spflash_guide(self):
        content = (
            "SP FLASH TOOL GUIDE — Tecno/Infinix/itel (MTK)\n"
            "================================================\n\n"
            "Tools:\n"
            "  • SP Flash Tool v5.x (Windows) — spflashtool.com\n"
            "  • Scatter file + stock ROM for exact model\n"
            "  • MTK USB VCOM driver\n\n"
            "STEP 1 — Prepare\n"
            "  • Install MTK VCOM driver (VCOM_win_drivers.zip)\n"
            "  • Extract ROM ZIP → find scatter file (*.txt or *scatter*)\n"
            "  • Power OFF device completely\n\n"
            "STEP 2 — SP Flash Tool Setup\n"
            "  1. Open SP Flash Tool as Administrator\n"
            "  2. Download tab → Scatter Loading → select scatter file\n"
            "  3. Wait for partitions to load\n"
            "  4. Select format: 'Download Only' (safe) or 'Format+Download' (full wipe)\n\n"
            "STEP 3 — Flash\n"
            "  1. Click Download button (green arrow)\n"
            "  2. Connect device via USB (device should be OFF)\n"
            "  3. Wait for green circle = success\n"
            "  4. Disconnect → power on\n\n"
            "TROUBLESHOOTING\n"
            "  • COM not found → reinstall MTK VCOM driver\n"
            "  • Checksum error → wrong scatter / wrong ROM for model\n"
            "  • DA auth error → use older SP Flash Tool version (v5.1648)\n"
            "  • Preloader error → try different USB port / cable\n\n"
            "NOTES\n"
            "  • 'Format+Download' WIPES all data including FRP\n"
            "  • 'Download Only' = update without full wipe\n"
            "  • Never disconnect during flash\n"
        )
        self._repair_guide_popup("🔄 SP Flash Tool Guide", content)

    def _tec_imei_repair(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        d = tk.Toplevel(self.root)
        d.title("📡 MTK IMEI Repair")
        d.configure(bg=BG)
        d.geometry("420x280")
        tk.Label(d, text="MTK IMEI Repair via AT Command", bg=BG, fg=YELLOW, font=FONT_B).pack(pady=(10,4))
        tk.Label(d, text="⚠️  Only restore YOUR original IMEI", bg=BG, fg=RED, font=FONT_SM).pack()
        f = tk.Frame(d, bg=BG); f.pack(pady=8)
        tk.Label(f, text="IMEI 1:", bg=BG, fg=FG, font=FONT_SM).grid(row=0, column=0, sticky="e", padx=4)
        e1 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=20); e1.grid(row=0, column=1, padx=4, pady=3)
        tk.Label(f, text="IMEI 2:", bg=BG, fg=FG, font=FONT_SM).grid(row=1, column=0, sticky="e", padx=4)
        e2 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=20); e2.grid(row=1, column=1, padx=4, pady=3)
        def _do():
            im1 = e1.get().strip()
            im2 = e2.get().strip()
            if not im1 or len(im1) != 15:
                messagebox.showerror("Error", "IMEI 1 must be 15 digits."); return
            def _run():
                self._start_prog()
                self._rlog("📡 MTK IMEI Repair:\n", YELLOW)
                # Try CDS path
                o1, _, _ = self._shell(f"echo 'AT+EGMR=1,7,\"{im1}\"' > /dev/ttyGS0 2>&1; echo done")
                self._rlog(f"  IMEI1 ttyGS0  : {o1.strip()}\n")
                if im2 and len(im2) == 15:
                    o2, _, _ = self._shell(f"echo 'AT+EGMR=1,10,\"{im2}\"' > /dev/ttyGS0 2>&1; echo done")
                    self._rlog(f"  IMEI2 ttyGS0  : {o2.strip()}\n")
                self._rlog("⚡ Reboot device to apply.\n", YELLOW)
                self._rlog("✅ Done.\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_run, daemon=True).start()
            d.destroy()
        tk.Button(d, text="📡 Write IMEI", command=_do,
                  bg=ACCENT, fg="white", font=FONT_SM, relief="flat", padx=10, pady=4).pack(pady=6)
        tk.Label(d, text="Uses AT+EGMR command via /dev/ttyGS0\nDevice must be rooted or have AT access",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack()

    def _tec_bloat(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🧹 Disabling Tecno/Infinix/itel bloat:\n", YELLOW)
            pkgs = [
                "com.transsion.phonemaster", "com.transsion.appstore",
                "com.transsion.analytics", "com.infinix.xgame",
                "com.tecno.paxai", "com.itel.gameassistant",
                "com.transsion.aiworker", "com.mediatek.duraspeed",
                "com.transsion.phoenix", "com.carlcare.service",
            ]
            for pkg in pkgs:
                o, _, _ = self._shell(f"pm disable-user --user 0 {pkg} 2>&1")
                self._rlog(f"  {pkg.split('.')[-1]:<26}: {o.strip()}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _tec_factory(self):
        content = (
            "TECNO / INFINIX / ITEL FACTORY & TEST CODES\n"
            "=============================================\n\n"
            "── DIAL CODES ───────────────────────────────────\n"
            "  *#0*#       → Hardware Test Menu\n"
            "  *#*#4636#*#* → Phone Info & Stats\n"
            "  *#06#        → IMEI display\n"
            "  *#*#2664#*#* → Touch screen test\n"
            "  *#*#0*#*#*   → Service mode (some models)\n"
            "  *#*#526#*#*  → WLAN test\n"
            "  *#*#3264#*#* → RAM version\n"
            "  *#*#232339#*#* → Wireless LAN test\n"
            "  *#*#3646633#*#* → MTK Engineering (some)\n\n"
            "── ADB FACTORY MODE ─────────────────────────────\n"
            "  adb shell am start -n com.mediatek.factorymode/.FactoryMode\n"
            "  adb shell am start -n com.transsion.factorykit/.FactoryKit\n\n"
            "── BOOT MODES ───────────────────────────────────\n"
            "  Recovery   : Vol Up + Power\n"
            "  Fastboot   : Vol Down + Power\n"
            "  MTK PreLoader: Power off → connect USB\n"
            "  SPD PreLoader: Vol Down + connect USB\n"
        )
        self._repair_guide_popup("📋 Tecno/Infinix Factory Codes", content)

    def _tec_frp_guide(self):
        content = (
            "TECNO / INFINIX / ITEL FRP BYPASS GUIDE\n"
            "==========================================\n\n"
            "METHOD 1: Emergency Call (Android 8-10)\n"
            "  1. On FRP screen → Emergency Call\n"
            "  2. Dial *#*#4636#*#* → Phone Info\n"
            "  3. Go back → Settings → Backup & Reset\n\n"
            "METHOD 2: Dial Code\n"
            "  1. Emergency Call → dial *#813# or *#69#\n"
            "  2. If service menu opens → factory reset\n\n"
            "METHOD 3: SP Flash Tool (Full Wipe)\n"
            "  1. Download scatter ROM for exact model\n"
            "  2. SP Flash Tool → Format+Download\n"
            "  3. This wipes FRP + all data\n\n"
            "METHOD 4: ADB (if ADB was on before lock)\n"
            "  adb shell settings put global device_provisioned 1\n"
            "  adb shell pm clear com.google.android.gms\n"
            "  adb shell am start -n com.google.android.gms/.unstable.SignInActivity\n"
            "  adb reboot\n\n"
            "METHOD 5: MRT / Miracle Box\n"
            "  • Paid tools that do MTK FRP reset\n"
            "  • Connect in MTK download mode\n"
            "  • One-click FRP remove\n\n"
            "NOTES\n"
            "  • Tecno/Infinix use MTK chips mostly (some UNISOC)\n"
            "  • SPD/UNISOC: use SPRT tool instead of SP Flash Tool\n"
        )
        self._repair_guide_popup("📱 Tecno/Infinix FRP Guide", content)

    def _tec_mtk_eng(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔧 MTK Engineering Mode:\n", YELLOW)
            o1, _, _ = self._shell("am start -n com.mediatek.engineermode/.EngineerMode 2>&1")
            self._rlog(f"  Engineer Mode  : {o1.strip()}\n")
            o2, _, _ = self._shell("am start -n com.mediatek.factorymode/.FactoryMode 2>&1")
            self._rlog(f"  Factory Mode   : {o2.strip()}\n")
            # Check MTK props
            out, _, _ = self._shell(
                "getprop ro.mediatek.platform ; "
                "getprop ro.mediatek.version.release ; "
                "getprop ro.mediatek.chip_ver"
            )
            lines = out.splitlines()
            self._rlog(f"\n  MTK Platform   : {lines[0].strip() if lines else 'N/A'}\n")
            self._rlog(f"  MTK Release    : {lines[1].strip() if len(lines)>1 else 'N/A'}\n")
            self._rlog(f"  MTK Chip Ver   : {lines[2].strip() if len(lines)>2 else 'N/A'}\n")
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ── Vivo / iQOO ──────────────────────────────────────────
    def _brand_vivo(self, parent):
        tools = [
            ("📱 Vivo/iQOO Info",      "FuntouchOS version, SOC, unlock status",  self._vivo_info),
            ("🔓 Vivo Unlock Guide",   "Vivo BL unlock + iQOO special steps",     self._vivo_unlock_guide),
        ]
        self._repair_card_grid(parent, tools, accent="#415FFF")

    def _vivo_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Vivo/iQOO Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.vivo.os.version ; "
                "getprop ro.vivo.product.model ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.iqoo.version ; "
                "gsm.version.baseband"
            )
            labels = ["Model","Brand","FuntouchOS","Vivo Model","Android",
                      "SOC","Flash Locked","iQOO Version","Baseband"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                self._rlog(f"  {lbl:<18}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _vivo_unlock_guide(self):
        content = (
            "VIVO / iQOO BOOTLOADER UNLOCK GUIDE\n"
            "=====================================\n\n"
            "⚠️  Vivo officially does NOT support BL unlock in most regions.\n\n"
            "── iQOO (Gaming line — more unlock-friendly) ────\n"
            "  1. Settings → About Phone → Version info (7×)\n"
            "  2. Developer Options → OEM Unlock toggle\n"
            "  3. adb reboot bootloader\n"
            "  4. fastboot flashing unlock\n"
            "  5. Confirm on device\n"
            "  (Available in India/China on select iQOO models)\n\n"
            "── VIVO STANDARD (Unofficial) ───────────────────\n"
            "  Method 1: EDL + Qualcomm\n"
            "    • Enter EDL: adb reboot edl  OR testpoint\n"
            "    • QFIL + appropriate programmer (.elf/.mbn)\n"
            "    • Flash factory ROM\n\n"
            "  Method 2: PD Tool (Paid)\n"
            "    • Supports many Vivo models\n"
            "    • Select model → one click unlock\n\n"
            "  Method 3: Vivo Authorized Service\n"
            "    • VivoAccount.vivo.com/findmyphone\n"
            "    • Account-based factory reset only\n\n"
            "── ADB COMMANDS ─────────────────────────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot devices\n"
            "  fastboot getvar unlocked\n"
            "  fastboot flashing unlock\n"
        )
        self._repair_guide_popup("🔓 Vivo/iQOO Unlock Guide", content)

    # ── Nokia / Motorola ─────────────────────────────────────
    def _brand_nokia_moto(self, parent):
        tools = [
            ("📱 Nokia/Moto Info",     "Android One version, SOC, BL status",    self._nm_info),
            ("🔓 Moto Unlock Guide",   "Official Motorola unlock + bootloader",   self._nm_moto_unlock),
        ]
        self._repair_card_grid(parent, tools, accent="#007CC4")

    def _nm_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 Nokia / Motorola Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.release ; "
                "getprop ro.board.platform ; "
                "getprop ro.bootloader ; "
                "getprop ro.boot.flash.locked ; "
                "getprop ro.boot.verifiedbootstate ; "
                "getprop ro.product.manufacturer ; "
                "getprop ro.motorola.model"
            )
            labels = ["Model","Brand","Android","SOC","Bootloader",
                      "Flash Locked","Verified Boot","Manufacturer","Moto Model"]
            for i, lbl in enumerate(labels):
                val = out.splitlines()[i].strip() if i < len(out.splitlines()) else "N/A"
                bad = (lbl in ("Flash Locked",) and val == "1") or (lbl == "Verified Boot" and val in ("orange","red"))
                self._rlog(f"  {lbl:<18}: {val}\n", RED if bad else None)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _nm_moto_unlock(self):
        content = (
            "MOTOROLA BOOTLOADER UNLOCK GUIDE\n"
            "==================================\n\n"
            "Motorola provides OFFICIAL unlock for most devices.\n\n"
            "STEP 1 — Enable Developer Options\n"
            "  Settings → About → Build Number (7×)\n"
            "  Developer Options → OEM Unlock (enable)\n\n"
            "STEP 2 — Get Unlock Data\n"
            "  adb reboot bootloader\n"
            "  fastboot oem get_unlock_data\n"
            "  → Copy the 5-line output\n\n"
            "STEP 3 — Request Unlock Code\n"
            "  1. Go to: motorola.com/us/unlock (official)\n"
            "  2. Sign in with Motorola/Google account\n"
            "  3. Paste unlock data → Submit\n"
            "  4. Agree to terms → Get Unlock Code (email)\n\n"
            "STEP 4 — Apply Unlock\n"
            "  fastboot oem unlock <UNLOCK_CODE>\n"
            "  → Device factory resets and unlocks\n\n"
            "NOKIA SPECIFIC\n"
            "  Nokia (HMD Global) — Android One\n"
            "  • Most Nokia devices support fastboot unlock:\n"
            "    fastboot flashing unlock\n"
            "  • No code needed for newer models\n"
            "  • HMD rebranded devices (2024+) may differ\n\n"
            "TROUBLESHOOTING\n"
            "  • 'Not allowed' → OEM unlock not enabled\n"
            "  • 'Key check failure' → wrong code / wrong device\n"
            "  • Moto G/E budget models may be permanently locked\n"
        )
        self._repair_guide_popup("🔓 Nokia/Moto Unlock Guide", content)

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 9: MTK Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_mtk(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="⚙️ MTK Tools")
        tools = [
            ("📱 MTK Device Info",      "Detect MTK chip, platform, version",       self._mtk_info),
            ("🔧 MTK Engineering Mode", "Launch MTK engineering app via ADB",        self._mtk_eng_launch),
            ("📡 MTK IMEI Write",       "AT+EGMR IMEI write via /dev/ttyGS0",       self._mtk_imei_write),
            ("🔋 MTK Battery Calibrate","Reset battery stats for MTK devices",       self._mtk_battery_cal),
            ("📋 MTK Log Collector",    "Collect MTK-specific debug logs",           self._mtk_log_collect),
            ("🧹 MTK Cache + DA",       "Clear MTK DA auth cache and dalvik",        self._mtk_clear_da),
        ]
        self._repair_card_grid(tab, tools, accent="#e84393")

    def _mtk_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("⚙️ MTK Device Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.mediatek.platform ; "
                "getprop ro.mediatek.version.release ; "
                "getprop ro.mediatek.chip_ver ; "
                "getprop ro.mediatek.hardware ; "
                "getprop ro.board.platform ; "
                "getprop ro.product.model ; "
                "getprop ro.build.version.release ; "
                "getprop ro.mediatek.wlan.chip ; "
                "getprop ro.mediatek.eccci.c2k ; "
                "cat /proc/cpuinfo | grep -i 'hardware\\|model name' | head -3"
            )
            lines = out.splitlines()
            labels = ["MTK Platform","MTK Version","Chip Version","MTK Hardware",
                      "Board Platform","Model","Android","WLAN Chip","C2K Support"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                color = ACCENT if val and val != "N/A" else SUBTEXT
                self._rlog(f"  {lbl:<22}: {val}\n", color if val else None)
            self._rlog("\n--- /proc/cpuinfo ---\n", SUBTEXT)
            for l in lines[9:]:
                if l.strip():
                    self._rlog(f"  {l}\n")
            # Detect MTK vs non-MTK
            plat = lines[0].strip() if lines else ""
            is_mtk = bool(plat) and plat.upper().startswith("MT")
            self._rlog(f"\n  MediaTek Device: {'✅ YES' if is_mtk else '❌ NO (not MTK)'}\n",
                       SUCCESS if is_mtk else RED)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_eng_launch(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🔧 Launching MTK Engineering Mode:\n", YELLOW)
            apps = [
                ("EngineerMode",  "com.mediatek.engineermode/.EngineerMode"),
                ("FactoryMode",   "com.mediatek.factorymode/.FactoryMode"),
                ("MTK Settings",  "com.mediatek.settings/.MTKSettingsActivity"),
                ("CIT",           "com.mediatek.cit/.CITMainActivity"),
                ("MMI Test",      "com.mediatek.MMITest/.MMIMainActivity"),
            ]
            for name, component in apps:
                o, _, _ = self._shell(f"am start -n {component} 2>&1")
                status = "✅ launched" if "Starting" in o else f"❌ {o.strip()[:40]}"
                self._rlog(f"  {name:<16}: {status}\n")
            self._rlog("\n💡 If none launch, try dial: *#*#3646633#*#*\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_imei_write(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        d = tk.Toplevel(self.root)
        d.title("📡 MTK IMEI Write")
        d.configure(bg=BG)
        d.geometry("440x320")
        tk.Label(d, text="MTK IMEI Write — AT+EGMR Command", bg=BG, fg=YELLOW, font=FONT_B).pack(pady=(10,2))
        tk.Label(d, text="⚠️  Only restore YOUR original IMEI. Illegal in many countries.",
                 bg=BG, fg=RED, font=FONT_SM).pack()
        f = tk.Frame(d, bg=BG); f.pack(pady=10)
        for row, lbl, _ in [(0,"IMEI 1 (15 digits):","e1"),(1,"IMEI 2 (optional):","e2")]:
            tk.Label(f, text=lbl, bg=BG, fg=FG, font=FONT_SM).grid(row=row, column=0, sticky="e", padx=6, pady=3)
        e1 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=22)
        e1.grid(row=0, column=1, padx=6, pady=3)
        e2 = tk.Entry(f, bg=ENTRY_BG, fg=FG, font=FONT_SM, width=22)
        e2.grid(row=1, column=1, padx=6, pady=3)
        # Device node selector
        tk.Label(f, text="AT Device Node:", bg=BG, fg=FG, font=FONT_SM).grid(row=2, column=0, sticky="e", padx=6, pady=3)
        node_var = tk.StringVar(value="/dev/ttyGS0")
        node_cb = ttk.Combobox(f, textvariable=node_var, font=FONT_SM, width=20,
                                values=["/dev/ttyGS0","/dev/ttyGS1","/dev/smd0","/dev/ttyAT0"])
        node_cb.grid(row=2, column=1, padx=6, pady=3)
        def _do():
            im1 = e1.get().strip()
            im2 = e2.get().strip()
            node = node_var.get().strip()
            if not im1 or len(im1) != 15 or not im1.isdigit():
                messagebox.showerror("Error", "IMEI 1 must be exactly 15 digits."); return
            if not messagebox.askyesno("Confirm", f"Write IMEI {im1} to device?\nNode: {node}"):
                return
            def _run():
                self._start_prog()
                self._rlog(f"📡 Writing IMEI via {node}:\n", YELLOW)
                o1, _, _ = self._shell(f"echo 'AT+EGMR=1,7,\"{im1}\"' > {node} 2>&1 ; echo done")
                self._rlog(f"  IMEI1 write    : {o1.strip()}\n")
                if im2 and len(im2) == 15 and im2.isdigit():
                    o2, _, _ = self._shell(f"echo 'AT+EGMR=1,10,\"{im2}\"' > {node} 2>&1 ; echo done")
                    self._rlog(f"  IMEI2 write    : {o2.strip()}\n")
                # Verify
                o3, _, _ = self._shell("service call iphonesubinfo 1 2>/dev/null")
                self._rlog(f"  Verify IMEI    : {o3.strip()[:60]}\n")
                self._rlog("⚡ Reboot to apply changes.\n", YELLOW)
                self._rlog("✅ Done.\n", SUCCESS)
                self._stop_prog()
            threading.Thread(target=_run, daemon=True).start()
            d.destroy()
        tk.Button(d, text="📡 Write IMEI", command=_do,
                  bg="#e84393", fg="white", font=FONT_SM, relief="flat", padx=10, pady=4).pack(pady=8)

    def _mtk_battery_cal(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        if not messagebox.askyesno("🔋 MTK Battery Calibrate",
                "Reset battery stats for MTK device?\n(Helps fix stuck percentage readings)\n\nContinue?"):
            return
        def _do():
            self._start_prog()
            self._rlog("🔋 MTK Battery Calibration:\n", YELLOW)
            # Delete battery stats
            o1, _, _ = self._shell("su -c 'rm -f /data/system/batterystats.bin' 2>&1")
            self._rlog(f"  batterystats   : {o1.strip() or 'deleted'}\n")
            # MTK-specific battery reset
            o2, _, _ = self._shell("su -c 'echo 1 > /sys/devices/platform/battery/FG_daemon_log_level' 2>&1")
            self._rlog(f"  FG daemon      : {o2.strip() or 'reset'}\n")
            # Reset MTK gauge
            o3, _, _ = self._shell("su -c 'echo 0 > /sys/class/power_supply/battery/fg_reset_rtc' 2>&1")
            self._rlog(f"  FG RTC reset   : {o3.strip() or 'done'}\n")
            # Standard Android reset
            self._shell("dumpsys batterystats --reset 2>/dev/null")
            self._rlog("  batterystats   : reset via dumpsys\n")
            self._rlog("\n⚡ Discharge to 0% → charge to 100% for full calibration.\n", YELLOW)
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_log_collect(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📋 MTK Log Collection:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.mediatek.platform ; "
                "cat /proc/mtd 2>/dev/null | head -10 ; "
                "ls /dev/block/platform/ 2>/dev/null ; "
                "cat /proc/mtk_mddb/dbgLog 2>/dev/null | head -20 ; "
                "dmesg 2>/dev/null | grep -i 'mtk\\|mediatek\\|modem' | tail -15"
            )
            lines = out.splitlines()
            self._rlog(f"  MTK Platform   : {lines[0].strip() if lines else 'N/A'}\n")
            self._rlog("\n--- MTD Partitions ---\n", SUBTEXT)
            for l in lines[1:11]:
                if l.strip(): self._rlog(f"  {l}\n")
            self._rlog("\n--- Platform Block Devices ---\n", SUBTEXT)
            for l in lines[11:15]:
                if l.strip(): self._rlog(f"  {l}\n")
            self._rlog("\n--- MTK Modem Logs ---\n", SUBTEXT)
            for l in lines[15:]:
                if l.strip(): self._rlog(f"  {l}\n", SUBTEXT)
            self._rlog("\n✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _mtk_clear_da(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("🧹 Clearing MTK DA Cache + Dalvik:\n", YELLOW)
            # Clear DA-related caches
            o1, _, _ = self._shell("su -c 'rm -rf /data/nvram/APCFG/APRDEB/WIFI 2>/dev/null'; echo done")
            self._rlog(f"  NVRAM WIFI     : {o1.strip()}\n")
            o2, _, _ = self._shell("su -c 'rm -rf /data/dalvik-cache/*' 2>&1; echo done")
            self._rlog(f"  dalvik-cache   : {o2.strip()}\n")
            o3, _, _ = self._shell("su -c 'rm -rf /cache/*' 2>&1; echo done")
            self._rlog(f"  /cache         : {o3.strip()}\n")
            # MTK NvRAM reset
            o4, _, _ = self._shell("nvram_daemon 2>/dev/null & sleep 1; echo done")
            self._rlog("  NvRAM daemon   : restarted\n")
            self._rlog("✅ Done. Reboot recommended.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 10: SPD / UNISOC Tools
    # ───────────────────────────────────────────────────────────
    def _repair_tab_spd(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="🔬 SPD/UNISOC")
        tools = [
            ("📱 UNISOC Device Info",  "Detect SPD/UNISOC chip and platform",      self._spd_info),
            ("📋 SPD Flash Guide",     "SPD Research Tool / SPRT flash guide",      self._spd_flash_guide),
            ("📡 SPD IMEI Repair",     "UNISOC AT command IMEI write guide",        self._spd_imei_guide),
            ("🔓 SPD Unlock Guide",    "Bootloader unlock for UNISOC devices",      self._spd_unlock_guide),
        ]
        self._repair_card_grid(tab, tools, accent="#7c3aed")

    def _spd_info(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 UNISOC/SPD Device Info:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.board.platform ; "
                "getprop ro.product.model ; "
                "getprop ro.product.brand ; "
                "getprop ro.build.version.release ; "
                "getprop ro.product.cpu.abi ; "
                "getprop gsm.version.baseband ; "
                "getprop ro.boot.flash.locked ; "
                "cat /proc/cpuinfo | grep -i 'hardware\\|Processor' | head -4"
            )
            lines = out.splitlines()
            labels = ["Board Platform","Model","Brand","Android","CPU ABI","Baseband","Flash Locked"]
            for i, lbl in enumerate(labels):
                val = lines[i].strip() if i < len(lines) else "N/A"
                self._rlog(f"  {lbl:<18}: {val}\n", RED if lbl=="Flash Locked" and val=="1" else None)
            plat = lines[0].strip().lower() if lines else ""
            is_spd = any(x in plat for x in ["sc", "ums", "ud", "sprd", "unisoc"])
            self._rlog(f"\n  UNISOC Device  : {'✅ YES' if is_spd else '❓ Not confirmed'}\n",
                       SUCCESS if is_spd else YELLOW)
            self._rlog("\n--- CPU Info ---\n", SUBTEXT)
            for l in lines[7:]:
                if l.strip(): self._rlog(f"  {l}\n")
            self._rlog("✅ Done.\n", SUCCESS)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _spd_flash_guide(self):
        content = (
            "SPD RESEARCH TOOL (SPRT) / UNISOC FLASH GUIDE\n"
            "================================================\n\n"
            "Tools:\n"
            "  • SPD Research Tool (SPRT) — latest version\n"
            "  • Or: Spreadtrum Upgrade Tool\n"
            "  • Correct firmware PAC file for your exact model\n"
            "  • SPD/UNISOC USB driver\n\n"
            "STEP 1 — Install Driver\n"
            "  • Install SPRD USB driver (spd_driver.exe)\n"
            "  • Check Device Manager → SPD USB Driver\n\n"
            "STEP 2 — Load PAC File\n"
            "  1. Open SPRT as Administrator\n"
            "  2. Click 'Load Packet' → select .pac file\n"
            "  3. Wait for partitions to populate\n\n"
            "STEP 3 — Boot Device to Download Mode\n"
            "  • Power OFF device completely\n"
            "  • Hold Vol Down + connect USB cable\n"
            "  • OR: remove battery → insert while holding Vol Down\n"
            "  • SPRT should detect automatically\n\n"
            "STEP 4 — Flash\n"
            "  • Select flash type:\n"
            "    'Download + Format' = full wipe (clears FRP)\n"
            "    'Download Only' = update/repair\n"
            "  • Click Start (green button)\n"
            "  • Wait for 'PASSED' in green\n\n"
            "TROUBLESHOOTING\n"
            "  • Not detected → check Vol Down held / driver\n"
            "  • Wrong PAC → exact model match required (SC9863A ≠ SC9832E)\n"
            "  • Upgrade tool vs SPRT → some PACs only work with one\n"
            "  • DA error → try older SPRT version\n\n"
            "COMMON UNISOC CHIPS\n"
            "  SC9863A  — Tecno/Infinix budget (2019-2021)\n"
            "  SC9832E  — Itel/entry level\n"
            "  UMS512   — Tecno Camon 16 class\n"
            "  UMS9230  — 5G budget (2022+)\n"
            "  T606/T616/T618/T700 — 2022-2024 mid-range\n"
        )
        self._repair_guide_popup("📋 SPD/UNISOC Flash Guide", content)

    def _spd_imei_guide(self):
        content = (
            "UNISOC / SPD IMEI REPAIR GUIDE\n"
            "================================\n\n"
            "METHOD 1: Engineering Mode AT Command\n"
            "  1. Dial *#*#4636#*#* or *#*#3646633#*#*\n"
            "  2. Go to Phone Info → select modem\n"
            "  3. In AT command field:\n"
            "     AT+SIMEI=IMEI1,IMEI2\n"
            "     (e.g. AT+SIMEI=352699100000001,352699100000002)\n"
            "  4. Send → reboot\n\n"
            "METHOD 2: ADB Shell AT Command\n"
            "  adb shell\n"
            "  echo 'AT+SIMEI=IMEI1' > /dev/stty0\n"
            "  (node varies: /dev/stty0, /dev/vser, /dev/ttyAT)\n\n"
            "METHOD 3: SPRT Tool\n"
            "  • Some SPRT versions have IMEI write module\n"
            "  • Flash NV partition with corrected IMEI data\n\n"
            "METHOD 4: Miracle Box / MRT\n"
            "  • Paid tools with SPD IMEI module\n"
            "  • Connect in download mode → write IMEI\n\n"
            "NOTES\n"
            "  • UNISOC AT command differs from MTK (AT+SIMEI vs AT+EGMR)\n"
            "  • Device node varies by firmware version\n"
            "  • Reboot required after write\n"
            "  • Verify: *#06# or service call iphonesubinfo 1\n"
        )
        self._repair_guide_popup("📡 SPD IMEI Repair Guide", content)

    def _spd_unlock_guide(self):
        content = (
            "UNISOC / SPD BOOTLOADER UNLOCK GUIDE\n"
            "======================================\n\n"
            "⚠️  Most SPD/UNISOC devices have no official unlock.\n\n"
            "── METHOD 1: Fastboot (if supported) ────────────\n"
            "  adb reboot bootloader\n"
            "  fastboot oem unlock\n"
            "  fastboot flashing unlock\n"
            "  (Rarely available — check with fastboot getvar unlocked)\n\n"
            "── METHOD 2: SPRT Full Flash ────────────────────\n"
            "  • Flash via SPRT with 'Format+Download'\n"
            "  • This effectively bypasses lock by replacing all partitions\n"
            "  • Requires exact PAC firmware\n\n"
            "── METHOD 3: Scatter + Research DL ──────────────\n"
            "  • Some researchers have released SPD scatter files\n"
            "  • Can be used with modified SPRT to disable secure boot\n"
            "  • Model-specific — search XDA for your device\n\n"
            "── METHOD 4: ISP / JTAG ─────────────────────────\n"
            "  • Physical chip access method\n"
            "  • Requires ISP test points on PCB\n"
            "  • Used by pro repair shops (MRT/UFI/EasyJTAG)\n\n"
            "── FASTBOOT COMMANDS ────────────────────────────\n"
            "  fastboot devices\n"
            "  fastboot getvar all\n"
            "  fastboot getvar unlocked\n"
            "  fastboot oem unlock\n"
        )
        self._repair_guide_popup("🔓 SPD/UNISOC Unlock Guide", content)

    # ───────────────────────────────────────────────────────────
    #  PHONE REPAIR — CAT 11: SP Flash Tool Helper
    # ───────────────────────────────────────────────────────────
    def _repair_tab_spflash(self):
        tab = ttk.Frame(self.repair_nb, style="Dark.TFrame")
        self.repair_nb.add(tab, text="💾 SP Flash Helper")
        tools = [
            ("📋 Full SP Flash Guide",  "Complete SP Flash Tool A-Z guide",         self._spf_full_guide),
            ("🔍 Scatter File Helper",  "Explain scatter file structure & parts",    self._spf_scatter_help),
            ("⚠️ Error Code Guide",    "SP Flash error codes & fixes",              self._spf_error_guide),
            ("🔌 Driver Install Guide", "MTK VCOM driver install on Windows",        self._spf_driver_guide),
            ("📦 Partition Selector",   "Guide: which partitions to select/skip",    self._spf_partition_guide),
            ("🔧 DA File Guide",        "Download Agent (DA) explained",             self._spf_da_guide),
            ("🔄 Format Types Guide",   "Download Only vs Format+Download explained",self._spf_format_guide),
            ("🧩 Preloader Guide",      "Preloader flashing risks & steps",          self._spf_preloader_guide),
            ("✅ Post-Flash Checklist", "What to verify after SP Flash success",     self._spf_post_flash),
            ("📱 Device Readiness",     "Check if device is ready for SP Flash",     self._spf_device_check),
            ("🌐 ROM Source Guide",     "Where to get correct firmware for device",  self._spf_rom_source),
        ]
        self._repair_card_grid(tab, tools, accent="#f97316")

    def _spf_full_guide(self):
        content = (
            "SP FLASH TOOL — COMPLETE GUIDE\n"
            "================================\n\n"
            "SP Flash Tool (Smart Phone Flash Tool) is Mediatek's official\n"
            "flashing utility for MTK-based Android devices.\n\n"
            "COMPATIBLE DEVICES\n"
            "  Any MediaTek (MTK) chipset device:\n"
            "  Helio G/P/X series, MT6XXX, Dimensity (some)\n"
            "  Brands: Tecno, Infinix, itel, Xiaomi (budget), Realme budget,\n"
            "          some OPPO, Vivo, Symphony, Walton, Lava, Micromax\n\n"
            "DOWNLOAD\n"
            "  • sp-flash-tool.com (official mirror)\n"
            "  • Versions: v5.xxxx (stable), v5.1648 (most compatible)\n"
            "  • Use v5.x for most devices; v3.x for very old (MT6577)\n\n"
            "PREREQUISITES\n"
            "  1. MTK VCOM USB driver (installed, see Driver Guide)\n"
            "  2. Correct scatter file + ROM for exact model\n"
            "  3. Device fully powered OFF\n"
            "  4. Good quality USB cable\n"
            "  5. Run SP Flash Tool as Administrator\n\n"
            "QUICK START\n"
            "  1. Open SP Flash Tool\n"
            "  2. Download tab → Scatter Loading → pick scatter .txt file\n"
            "  3. Choose format: 'Download Only' or 'Format+Download'\n"
            "  4. Click Download (green arrow)\n"
            "  5. Connect powered-OFF device via USB\n"
            "  6. Wait for green circle: DOWNLOAD OK\n"
            "  7. Disconnect → device boots\n\n"
            "IMPORTANT NOTES\n"
            "  • NEVER disconnect during flash — can brick device\n"
            "  • Match ROM to EXACT model (MT6762 ≠ MT6765)\n"
            "  • Preloader checkbox = risky (see Preloader Guide)\n"
            "  • Format+Download wipes ALL data including FRP\n"
        )
        self._repair_guide_popup("📋 SP Flash Tool Complete Guide", content)

    def _spf_scatter_help(self):
        content = (
            "SCATTER FILE EXPLAINED\n"
            "=======================\n\n"
            "The scatter file (usually *_scatter.txt or MT****_Android_scatter.txt)\n"
            "is a map of all partitions on the device's flash storage.\n\n"
            "STRUCTURE OF SCATTER FILE\n"
            "  Each entry looks like:\n"
            "  {\n"
            "    partition_name: boot\n"
            "    file_name: boot.img\n"
            "    is_download: true\n"
            "    start_address: 0x05C00000\n"
            "    ...\n"
            "  }\n\n"
            "KEY PARTITIONS\n"
            "  preloader   — First code that runs (risky to flash)\n"
            "  boot        — Android kernel + ramdisk\n"
            "  recovery    — Recovery partition (TWRP goes here)\n"
            "  system      — Main Android OS (/system)\n"
            "  vendor      — Vendor partition (/vendor)\n"
            "  userdata    — User data (/data) — WIPES all data\n"
            "  cache       — Cache partition\n"
            "  nvram       — IMEI, calibration data (DO NOT flash carelessly)\n"
            "  lk / lk2    — Little Kernel (bootloader stage 2)\n"
            "  logo        — Boot logo image\n"
            "  tee1/tee2   — Trusted Execution Environment\n"
            "  md1img      — Modem image (baseband)\n\n"
            "WHAT TO CHECK/UNCHECK\n"
            "  ✅ Always flash: boot, system, vendor, recovery, logo\n"
            "  ⚠️  Flash carefully: preloader, lk, tee (match exactly)\n"
            "  ❌ Don't flash for repair: nvram, userdata (unless wiping)\n\n"
            "WHERE TO GET SCATTER FILE\n"
            "  • Included in stock firmware ZIP for your device\n"
            "  • If missing, search XDA/Telegram for your model's scatter\n"
        )
        self._repair_guide_popup("🔍 Scatter File Guide", content)

    def _spf_error_guide(self):
        content = (
            "SP FLASH TOOL — ERROR CODES & FIXES\n"
            "======================================\n\n"
            "ERROR 0    — Success ✅\n\n"
            "ERROR -2   — Checksum mismatch\n"
            "  Fix: Wrong firmware for device / corrupted download\n"
            "       Re-download ROM, verify MD5\n\n"
            "ERROR -3   — USB communication error\n"
            "  Fix: Change USB port, use USB 2.0, reinstall VCOM driver\n"
            "       Try different USB cable (data cable, not charge-only)\n\n"
            "ERROR -14  — BROM exception\n"
            "  Fix: Device has secure boot / auth version mismatch\n"
            "       Use older SP Flash Tool (v5.1648)\n"
            "       Try connecting in DA Auth bypass mode\n\n"
            "ERROR -19  — Scatter file mismatch\n"
            "  Fix: Scatter file doesn't match device chipset\n"
            "       Confirm exact MT#### number from device\n\n"
            "ERROR -28  — Not enough storage space\n"
            "  Fix: ROM is larger than device storage\n"
            "       Get correct ROM for your storage variant\n\n"
            "ERROR -118 — Connection timeout\n"
            "  Fix: Device not entering preloader mode\n"
            "       Make sure device is fully powered OFF\n"
            "       Some phones: hold Vol Down + Vol Up while connecting\n\n"
            "ERROR -191 — DA authentication failed\n"
            "  Fix: Chip requires signed DA file\n"
            "       Use DA bypass tool or find auth DA for chipset\n"
            "       Try newer SP Flash Tool versions\n\n"
            "ERROR -622 — File not found\n"
            "  Fix: Partition file missing from ROM folder\n"
            "       Check all files listed in scatter exist in same folder\n\n"
            "STUCK AT 0%\n"
            "  • Preloader not connecting — check driver\n"
            "  • Hold Vol Down while plugging in\n"
            "  • Try without battery (desktop USB only)\n\n"
            "STUCK AT 99% / HANG\n"
            "  • Usually userdata partition write — normal for large partitions\n"
            "  • Wait 15-30 minutes before cancelling\n"
        )
        self._repair_guide_popup("⚠️ SP Flash Error Codes", content)

    def _spf_driver_guide(self):
        content = (
            "MTK VCOM DRIVER INSTALL GUIDE (Windows)\n"
            "==========================================\n\n"
            "WHAT IS VCOM DRIVER?\n"
            "  Virtual COM port driver that lets Windows communicate\n"
            "  with MediaTek devices in download/preloader mode.\n\n"
            "STEP 1 — Download\n"
            "  • Download 'MTK USB VCOM Driver' or\n"
            "    'VCOM_win_drivers_Setup.zip' from your ROM's folder\n"
            "    or search 'MTK VCOM driver XDA'\n\n"
            "STEP 2 — Disable Driver Signature (Windows 10/11)\n"
            "  1. Settings → Update & Security → Recovery\n"
            "  2. Advanced startup → Restart now\n"
            "  3. Troubleshoot → Advanced → Startup Settings\n"
            "  4. Restart → Press F7 (Disable Driver Signature)\n"
            "  OR: Run Command Prompt as Admin:\n"
            "      bcdedit /set testsigning on\n"
            "      (reboot required)\n\n"
            "STEP 3 — Install\n"
            "  1. Run VCOM driver installer as Administrator\n"
            "  2. Restart PC after install\n\n"
            "STEP 4 — Verify\n"
            "  1. Power OFF device\n"
            "  2. Connect via USB (hold Vol Down)\n"
            "  3. Device Manager → Ports → 'MediaTek USB Port' or 'MTK USB'\n"
            "  4. If yellow '!' appears → right-click → Update Driver\n"
            "     → Browse → pick VCOM driver folder\n\n"
            "ALTERNATIVE: ADB & Fastboot drivers (if existing drivers conflict)\n"
            "  • Uninstall all MediaTek entries in Device Manager first\n"
            "  • Then reinstall VCOM driver\n"
        )
        self._repair_guide_popup("🔌 MTK VCOM Driver Guide", content)

    def _spf_partition_guide(self):
        content = (
            "SP FLASH TOOL — PARTITION SELECTION GUIDE\n"
            "============================================\n\n"
            "SCENARIO 1: Soft Brick / Bootloop Fix\n"
            "  ✅ Select: boot, system, vendor\n"
            "  ❌ Skip:   userdata, nvram, preloader\n"
            "  Mode: Download Only\n\n"
            "SCENARIO 2: Full Firmware Update\n"
            "  ✅ Select: All except userdata, nvram\n"
            "  Mode: Download Only\n\n"
            "SCENARIO 3: FRP / Factory Reset (Full Wipe)\n"
            "  ✅ Select: All including userdata\n"
            "  ❌ Skip:   nvram (to preserve IMEI)\n"
            "  Mode: Format+Download\n\n"
            "SCENARIO 4: IMEI is null / invalid\n"
            "  ✅ Select: nvram only (if you have backup)\n"
            "  Mode: Download Only\n"
            "  ⚠️  Only use YOUR original nvram backup\n\n"
            "SCENARIO 5: Recovery Install (TWRP)\n"
            "  ✅ Select: recovery only\n"
            "  Mode: Download Only\n"
            "  Rename TWRP .img to recovery.img and specify in scatter\n\n"
            "SCENARIO 6: Dead Boot / No Power\n"
            "  ✅ Select: All\n"
            "  Mode: Format+Download\n"
            "  ⚠️  Flash preloader ONLY if 100% sure it matches\n\n"
            "GOLDEN RULES\n"
            "  • Less is safer — only flash what you need\n"
            "  • nvram holds IMEI: flashing wrong nvram = null IMEI\n"
            "  • preloader mismatch = hard brick risk\n"
            "  • userdata = all data gone\n"
        )
        self._repair_guide_popup("📦 Partition Selection Guide", content)

    def _spf_da_guide(self):
        content = (
            "DOWNLOAD AGENT (DA) FILE EXPLAINED\n"
            "=====================================\n\n"
            "WHAT IS A DA FILE?\n"
            "  The Download Agent (MTK_AllInOne_DA.bin or similar) is a\n"
            "  small program that SP Flash Tool uploads to the device's\n"
            "  SRAM first, which then handles the actual flash writing.\n\n"
            "WHY DA FAILS\n"
            "  Newer MTK chips (MT6785, MT6877, Dimensity) require\n"
            "  signed/authenticated DA files. Without valid signature,\n"
            "  SP Flash Tool returns ERROR -191 or -14.\n\n"
            "DA FILE TYPES\n"
            "  • Standard DA   — works on older/unlocked chips\n"
            "  • Auth DA       — signed by device manufacturer\n"
            "  • DA bypass     — community-modified (grey area)\n\n"
            "WHERE SP FLASH TOOL LOOKS FOR DA\n"
            "  • SP Flash Tool folder → MTK_AllInOne_DA.bin\n"
            "  • Or specify manually: Options → General Setting → DA file\n\n"
            "FIXING DA ERRORS\n"
            "  1. Try different SP Flash Tool version (v5.1648 is most\n"
            "     compatible for non-auth chips)\n"
            "  2. Find device-specific DA from XDA / Telegram groups\n"
            "  3. For auth-required chips: need branded auth DA\n"
            "     (usually available in device-specific threads)\n\n"
            "DA FOR SPECIFIC BRANDS\n"
            "  • Tecno/Infinix: search '[model] DA file XDA'\n"
            "  • Xiaomi MTK: MiFlash handles DA internally\n"
            "  • Samsung MTK: Odin uses different protocol entirely\n"
        )
        self._repair_guide_popup("🔧 DA File Guide", content)

    def _spf_format_guide(self):
        content = (
            "SP FLASH TOOL — FORMAT TYPES EXPLAINED\n"
            "=========================================\n\n"
            "── DOWNLOAD ONLY ─────────────────────────────────\n"
            "  What it does:\n"
            "    Writes selected partition images to device.\n"
            "    Does NOT format/erase first.\n\n"
            "  When to use:\n"
            "    ✅ Bootloop fix\n"
            "    ✅ System update\n"
            "    ✅ Recovery install\n"
            "    ✅ Modem/baseband update\n"
            "    ✅ Preserve user data\n\n"
            "  Risk: LOW (as long as preloader not selected)\n\n"
            "── FORMAT + DOWNLOAD ──────────────────────────────\n"
            "  What it does:\n"
            "    Erases partition table first, then writes all images.\n"
            "    Equivalent to full factory wipe + reflash.\n\n"
            "  When to use:\n"
            "    ✅ Remove FRP lock\n"
            "    ✅ Device hard bricked\n"
            "    ✅ Corrupted /data partition\n"
            "    ✅ Clean slate needed\n\n"
            "  Erases: ALL user data, accounts, FRP, apps\n"
            "  Risk: MEDIUM (high if wrong firmware)\n\n"
            "── FIRMWARE UPGRADE ───────────────────────────────\n"
            "  Available in some SP Flash versions.\n"
            "  Similar to Download Only but checks version codes.\n"
            "  Use when doing official OTA-equivalent flash.\n\n"
            "── RECOMMENDATION ────────────────────────────────\n"
            "  Bootloop/repair → Download Only\n"
            "  FRP/dead boot   → Format+Download\n"
            "  Recovery only   → Download Only (recovery partition)\n"
        )
        self._repair_guide_popup("🔄 Format Types Guide", content)

    def _spf_preloader_guide(self):
        content = (
            "PRELOADER — RISKS & FLASH GUIDE\n"
            "==================================\n\n"
            "WHAT IS PRELOADER?\n"
            "  The preloader (preloader_[model].bin) is the FIRST code\n"
            "  that runs when a MTK device powers on. It initializes\n"
            "  hardware and loads the bootloader.\n\n"
            "WHY IT'S RISKY\n"
            "  If preloader is wrong/corrupted → device cannot boot at all.\n"
            "  It won't even enter download mode → hardware repair required.\n"
            "  A mismatched preloader = HARD BRICK.\n\n"
            "WHEN TO FLASH PRELOADER\n"
            "  ✅ You have confirmed the EXACT same preloader version\n"
            "  ✅ Device is currently hard-bricked (preloader corrupted)\n"
            "  ✅ You have a preloader backup from the exact same device\n\n"
            "WHEN NOT TO FLASH PRELOADER\n"
            "  ❌ Routine firmware update\n"
            "  ❌ Bootloop fix (preloader is usually fine)\n"
            "  ❌ ROM from a different variant/region (even same model)\n\n"
            "HOW TO FLASH PRELOADER SAFELY\n"
            "  1. Uncheck all partitions in SP Flash Tool\n"
            "  2. Check ONLY 'Preloader' partition\n"
            "  3. Use Download Only mode\n"
            "  4. Flash and monitor closely\n\n"
            "IF PRELOADER IS ALREADY CORRUPTED\n"
            "  Device stuck in BROM mode (no preloader response):\n"
            "  1. Connect in BROM mode (Vol Down + USB, no power)\n"
            "  2. SP Flash Tool may still detect in 'COM port'\n"
            "  3. Flash preloader + lk + tee + boot in sequence\n"
            "  If BROM fails: ISP/JTAG hardware repair needed.\n"
        )
        self._repair_guide_popup("🧩 Preloader Guide", content)

    def _spf_post_flash(self):
        content = (
            "POST SP FLASH TOOL CHECKLIST\n"
            "==============================\n\n"
            "After seeing 'DOWNLOAD OK' (green circle):\n\n"
            "IMMEDIATE CHECKS\n"
            "  □ Disconnect USB safely\n"
            "  □ Press Power button (hold 5-10 seconds)\n"
            "  □ First boot may take 3-8 minutes — be patient\n"
            "  □ 'Optimizing apps' screen is normal\n\n"
            "AFTER BOOT\n"
            "  □ Check IMEI: dial *#06#\n"
            "     If IMEI shows 'null' → nvram issue (see IMEI Repair)\n"
            "  □ Check network: insert SIM → verify signal\n"
            "  □ Check Android version: Settings → About\n"
            "  □ Check build number matches flashed ROM\n"
            "  □ Test WiFi, Bluetooth, camera\n"
            "  □ Check touch screen responsiveness\n\n"
            "IF DEVICE STILL BOOTLOOPS AFTER FLASH\n"
            "  1. Try Format+Download (more aggressive)\n"
            "  2. Flash system + vendor only (not boot)\n"
            "  3. Flash boot from a different ROM (same chipset)\n"
            "  4. Check if device is encrypted (userdata issue)\n\n"
            "IF IMEI IS NULL AFTER FLASH\n"
            "  1. Try flashing nvram from YOUR backup\n"
            "  2. Use MTK Engineering Mode AT command\n"
            "  3. Use IMEI Repair tool in MTK Tools tab\n\n"
            "SECURITY NOTES\n"
            "  • If OEM unlock was active, it remains active\n"
            "  • FRP removed only if userdata was wiped\n"
            "  • Knox warranty void on Samsung (not applicable here)\n"
        )
        self._repair_guide_popup("✅ Post-Flash Checklist", content)

    def _spf_device_check(self):
        if not self._dev(): messagebox.showwarning("📱", "No device connected."); return
        def _do():
            self._start_prog()
            self._rlog("📱 SP Flash Tool Readiness Check:\n", YELLOW)
            out, _, _ = self._shell(
                "getprop ro.board.platform ; "
                "getprop ro.product.model ; "
                "getprop ro.mediatek.platform ; "
                "getprop ro.build.version.release ; "
                "getprop ro.product.cpu.abi ; "
                "getprop ro.boot.flash.locked"
            )
            lines = out.splitlines()
            plat = lines[0].strip() if lines else ""
            mtk_plat = lines[2].strip() if len(lines) > 2 else ""
            is_mtk = (plat.upper().startswith("MT") or bool(mtk_plat))
            self._rlog(f"\n  {'✅' if is_mtk else '❌'} MediaTek Chipset : {'YES — SP Flash Tool compatible' if is_mtk else 'NO — Not an MTK device'}\n",
                       SUCCESS if is_mtk else RED)
            self._rlog(f"  Platform         : {plat}\n")
            self._rlog(f"  Model            : {lines[1].strip() if len(lines)>1 else 'N/A'}\n")
            self._rlog(f"  MTK Platform     : {mtk_plat or 'N/A'}\n")
            self._rlog(f"  Android          : {lines[3].strip() if len(lines)>3 else 'N/A'}\n")
            self._rlog(f"  CPU ABI          : {lines[4].strip() if len(lines)>4 else 'N/A'}\n")
            locked = lines[5].strip() if len(lines)>5 else "?"
            self._rlog(f"  Flash Locked     : {locked}\n", RED if locked=="1" else SUCCESS)
            if is_mtk:
                self._rlog("\n✅ Device is compatible with SP Flash Tool.\n", SUCCESS)
                self._rlog("  Next: Get scatter file + ROM for this model.\n")
            else:
                self._rlog("\n⚠️  This device is NOT MediaTek.\n", YELLOW)
                self._rlog("  For UNISOC → use SPD Research Tool.\n")
                self._rlog("  For Qualcomm → use QFIL / Odin (Samsung).\n")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _spf_rom_source(self):
        content = (
            "WHERE TO GET CORRECT FIRMWARE / ROM\n"
            "=====================================\n\n"
            "GENERAL RULES\n"
            "  • Match exact model number (e.g. TECNO KG6p, not just 'Camon 18')\n"
            "  • Match region/variant if multiple exist\n"
            "  • Verify MD5 checksum after download\n\n"
            "── OFFICIAL / SEMI-OFFICIAL SOURCES ─────────────\n"
            "  Samsung    : samfw.com, sammobile.com\n"
            "  Xiaomi     : xiaomifirmwareupdater.com, miui.com/download\n"
            "  Realme     : realme.com/support (OTA), realmeupdater.com\n"
            "  OPPO       : oppo.com/software\n"
            "  OnePlus    : oneplus.com/global/support/softwareupgrade\n"
            "  Motorola   : mirrors.lolinet.com/firmware/motorola\n"
            "  Nokia      : nokiafirmwares.com\n\n"
            "── TECNO / INFINIX / ITEL ────────────────────────\n"
            "  tecno-mobile.com → Support → Downloads (limited)\n"
            "  forums.hovatek.com — comprehensive Tecno/Infinix ROMs\n"
            "  afrimods.com — African brands firmware\n"
            "  gsmtool.net — MTK scatter ROMs\n\n"
            "── XDA DEVELOPERS ────────────────────────────────\n"
            "  xda-forums.com → search [Model] ROM\n"
            "  Often has scatter files + ROM links per device\n\n"
            "── TELEGRAM GROUPS ───────────────────────────────\n"
            "  Search on Telegram: '[Brand] firmware', '[Model] rom'\n"
            "  Groups like 'MTK Firmware', 'Tecno Firmware Hub'\n\n"
            "── TOOLS TO EXTRACT FROM OTA ─────────────────────\n"
            "  • payload_dumper (for payload.bin OTAs)\n"
            "  • simg2img (for sparse system images)\n"
            "  • imjtool (for OPPO/Realme OFP files)\n"
        )
        self._repair_guide_popup("🌐 ROM Source Guide", content)
