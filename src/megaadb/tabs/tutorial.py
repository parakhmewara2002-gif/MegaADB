"""Tutorial + ADB Cheat Sheet tab.

Provides 7 categorized sections of ADB commands, PDF export via reportlab,
adb --help dump, and interactive walkthrough for first-time users.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    ADB_PATH, NO_WINDOW,
    BG, BG3, GREEN, BLUE,
    FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    # The mixin references methods/attributes defined on MegaADB
    # (self.nb, self._btn, self._log_widget, self._log, self._show_popup).
    # This import is purely for type-checkers; at runtime these come from
    # the MegaADB class via MRO.
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class TutorialTabMixin(TabMixinBase):
    """Adds the '📖 Tutorial' tab to MegaADB."""

    TU_CONTENT = {
        "📱 Device basics": """📱 DEVICE BASICS
─────────────────────────────────────
adb devices                  # list connected
adb -s <serial> shell        # target specific device
adb wait-for-device          # block until ready
adb reboot                   # normal reboot
adb reboot recovery          # to recovery
adb reboot bootloader        # to fastboot
adb reboot download          # Samsung Odin mode
adb reboot edl               # Qualcomm 9008
adb get-state                # device/offline/unauthorized
adb get-serialno             # show serial
adb root                     # restart adbd as root (eng builds)
""",
        "📦 Apps": """📦 APPS
─────────────────────────────────────
adb shell pm list packages          # all packages
adb shell pm list packages -3       # 3rd-party only
adb shell pm list packages -s       # system only
adb shell pm path <pkg>             # APK path on device
adb install -r app.apk              # install/reinstall
adb install -g app.apk              # auto-grant all perms
adb uninstall <pkg>                 # remove
adb uninstall --user 0 <pkg>        # remove for user 0 only
adb shell am start -n <pkg>/<class> # launch activity
adb shell am force-stop <pkg>       # kill app
adb shell pm clear <pkg>            # clear app data
adb shell pm disable-user <pkg>     # disable app
""",
        "📂 Files": """📂 FILES
─────────────────────────────────────
adb push local remote               # PC → phone
adb pull remote local               # phone → PC
adb shell ls -la /sdcard/           # list
adb shell mkdir /sdcard/foo         # create dir
adb shell rm /sdcard/file           # delete file
adb shell rm -rf /sdcard/dir        # recursive delete
adb shell mv old new                # move
adb shell cp src dst                # copy
adb shell df -h                     # disk usage
adb shell du -sh /sdcard            # size of dir
""",
        "🛠 Shell": """🛠 SHELL
─────────────────────────────────────
adb shell <cmd>                     # one-shot
adb shell                           # interactive
adb shell su                        # become root (needs Magisk)
adb shell getprop ro.product.model  # device model
adb shell setprop key value         # set property
adb shell input text "hello"        # type text
adb shell input tap 500 1000        # tap at coords
adb shell input swipe x1 y1 x2 y2 ms # swipe gesture
adb shell input keyevent KEYCODE_*  # press key
adb shell screencap /sdcard/s.png   # screenshot
adb shell screenrecord /sdcard/v.mp4 # record screen
""",
        "🔌 Network": """🔌 NETWORK
─────────────────────────────────────
adb tcpip 5555                      # listen on TCP/IP
adb connect <ip>:5555               # connect wirelessly
adb disconnect                      # disconnect all
adb forward tcp:8080 tcp:80         # PC:8080 → phone:80
adb reverse tcp:3000 tcp:3000       # phone:3000 → PC:3000
adb shell ip addr                   # phone IP
adb shell ping 8.8.8.8              # ping
adb shell cmd wifi list-scan-results # WiFi scan
""",
        "🔥 Fastboot": """🔥 FASTBOOT
─────────────────────────────────────
fastboot devices                    # list
fastboot reboot                     # reboot
fastboot reboot-bootloader          # stay in fastboot
fastboot flash <part> <img>         # flash partition
fastboot flashing unlock            # unlock bootloader (wipes)
fastboot flashing lock              # re-lock
fastboot oem unlock                 # OEM unlock
fastboot -w                         # erase userdata + cache
fastboot erase <part>               # erase partition
fastboot getvar all                 # all bootloader vars
""",
        "🧪 Debugging": """🧪 DEBUGGING
─────────────────────────────────────
adb logcat                          # stream logs
adb logcat -c                       # clear log buffer
adb logcat -d                       # dump and exit
adb logcat *:E                      # errors only
adb logcat -s MyTag                 # filter by tag
adb bugreport                       # full bugreport.zip
adb shell dumpsys                   # all system info
adb shell dumpsys battery           # battery info
adb shell dumpsys meminfo <pkg>     # app memory
adb shell top                       # process list
adb shell ps -A                     # all processes
""",
    }

    def _tab_tutorial(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="📖 Tutorial")
        tk.Label(frame, text="📖 ADB Tutorial + Cheat Sheet",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10, 2))

        tu = tk.Frame(frame, bg=BG3, pady=4)
        tu.pack(fill="x", padx=10, pady=4)
        for label, content in [
            ("📱 Device basics", "📱 Device basics"),
            ("📦 Apps", "📦 Apps"),
            ("📂 Files", "📂 Files"),
            ("🛠 Shell", "🛠 Shell"),
            ("🔌 Network", "🔌 Network"),
            ("🔥 Fastboot", "🔥 Fastboot"),
            ("🧪 Debugging", "🧪 Debugging"),
        ]:
            self._btn(tu, label, lambda c=content: self._tu_show(c), "B.TButton").pack(side="left", padx=2)

        tu2 = tk.Frame(frame, bg=BG3, pady=4)
        tu2.pack(fill="x", padx=10, pady=4)
        self._btn(tu2, "💾 Export PDF cheat sheet",
                  lambda: self._tu_export_pdf(), "G.TButton").pack(side="left", padx=2)
        self._btn(tu2, "📖 Full ADB man page",
                  lambda: self._tu_man(), "Y.TButton").pack(side="left", padx=2)
        self._btn(tu2, "🎓 Interactive walkthrough",
                  lambda: self._tu_walkthrough(), "P.TButton").pack(side="left", padx=2)

        lf, self.tu_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4, 8))
        self._tu_show("📱 Device basics")

    def _tu_show(self, key):
        self._log(self.tu_log, "\n" + self.TU_CONTENT.get(key, "?"), BLUE)

    def _tu_export_pdf(self):
        dest = filedialog.asksaveasfilename(defaultextension=".pdf", initialfile="adb_cheatsheet.pdf")
        if not dest:
            return
        try:
            from reportlab.pdfgen import canvas as _rc
            from reportlab.lib.pagesizes import A4
            c = _rc.Canvas(dest, pagesize=A4)
            c.setFont("Courier", 9)
            y = 800
            c.setFont("Courier-Bold", 14)
            c.drawString(50, y, "MegaADB Cheat Sheet")
            y -= 20
            c.setFont("Courier", 8)
            for k, v in self.TU_CONTENT.items():
                if y < 80:
                    c.showPage(); c.setFont("Courier", 8); y = 800
                c.setFont("Courier-Bold", 10); c.drawString(50, y, k); y -= 14
                c.setFont("Courier", 8)
                for line in v.splitlines():
                    if y < 80:
                        c.showPage(); c.setFont("Courier", 8); y = 800
                    c.drawString(50, y, line[:100])
                    y -= 11
                y -= 10
            c.save()
            messagebox.showinfo("💾", f"PDF saved: {dest}")
        except ImportError:
            messagebox.showerror("❌", "Install: pip install reportlab")
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _tu_man(self):
        try:
            r = subprocess.run([ADB_PATH, "--help"], capture_output=True, text=True,
                               timeout=10, creationflags=NO_WINDOW)
            self._show_popup("📖 adb --help", r.stdout or r.stderr)
        except Exception as e:
            messagebox.showerror("❌", str(e))

    def _tu_walkthrough(self):
        steps = [
            "1. Enable Developer Options: Settings → About → tap Build Number 7x",
            "2. Enable USB Debugging: Dev Options → USB Debugging",
            "3. Connect USB cable → Allow on phone dialog",
            "4. Run: adb devices  → should see your device",
            "5. Try: adb shell getprop ro.product.model",
            "6. List apps: adb shell pm list packages",
            "7. Screenshot: adb shell screencap /sdcard/s.png && adb pull /sdcard/s.png",
            "8. Done! Now explore tabs above.",
        ]
        self._log(self.tu_log, "\n\n🎓 Walkthrough:\n" + "\n".join(f"  {s}" for s in steps) + "\n", GREEN)
