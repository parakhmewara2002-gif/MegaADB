"""Display & Input tab — resolution, brightness, key events, gestures.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
from typing import TYPE_CHECKING

from megaadb.config import BG3, TEXT
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class DisplayTabMixin(TabMixinBase):
    """Adds the '🖥 Display' tab to MegaADB."""

    def _tab_display(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🖥 Display")

        top = tk.Frame(frame, bg=BG3, pady=6)
        top.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("📐 Get Resolution", self._get_resolution, "B.TButton"),
            ("📐 Set Resolution", self._set_resolution, "TButton"),
            ("🔆 Get Brightness", self._get_brightness, "Y.TButton"),
            ("🔆 Set Brightness", self._set_brightness, "Y.TButton"),
            ("💤 Screen Timeout", self._screen_timeout, "TButton"),
            ("🔒 Lock Screen", self._lock_screen, "R.TButton"),
            ("🔓 Unlock Screen", self._unlock_screen, "G.TButton"),
            ("↩ Back", self._press_back, "TButton"),
            ("🏠 Home", self._press_home, "TButton"),
            ("📋 Recents", self._press_recents, "TButton"),
        ]:
            self._btn(top, txt, cmd, sty).pack(side="left", padx=2)

        top2 = tk.Frame(frame, bg=BG3, pady=4)
        top2.pack(fill="x", padx=4)
        for txt, cmd, sty in [
            ("🎹 Type Text", self._type_text, "G.TButton"),
            ("👆 Tap XY", self._tap_xy, "B.TButton"),
            ("👆 Swipe", self._swipe, "TButton"),
            ("🔊 Vol Up", lambda: self._press_key(24), "TButton"),
            ("🔉 Vol Down", lambda: self._press_key(25), "TButton"),
            ("🔇 Mute", lambda: self._press_key(164), "TButton"),
            ("📸 Screenshot", self._take_screenshot, "P.TButton"),
            ("🌙 Dark Mode ON", lambda: self._dark_mode(True), "TButton"),
            ("☀ Dark Mode OFF", lambda: self._dark_mode(False), "TButton"),
            ("🔄 Rotate 0°", lambda: self._set_rotation(0), "TButton"),
            ("🔄 Rotate 90°", lambda: self._set_rotation(1), "TButton"),
        ]:
            self._btn(top2, txt, cmd, sty).pack(side="left", padx=2)

        self.disp_text = scrolledtext.ScrolledText(frame, bg="#07070f", fg=TEXT, font=("Consolas",9),
                                                   relief="flat", state="disabled")
        self.disp_text.pack(fill="both", expand=True, padx=4, pady=4)

    # ─────────────────────────────────────────
    #  DISPLAY & INPUT helpers
    # ─────────────────────────────────────────
    def _get_resolution(self):
        out,_,_ = self._shell("wm size && wm density")
        self._set_text(self.disp_text, out)

    def _set_resolution(self):
        res = simpledialog.askstring("Set Resolution","Enter WxH (e.g. 1080x1920) or 'reset':", parent=self.root)
        if res:
            if res.lower()=="reset":
                self._shell("wm size reset && wm density reset")
            else:
                self._shell(f"wm size {res}")
            messagebox.showinfo("✅","Resolution set! Reboot to apply.")

    def _get_brightness(self):
        out,_,_ = self._shell("settings get system screen_brightness")
        messagebox.showinfo("🔆 Brightness",f"Current brightness: {out}\n(0-255)")

    def _set_brightness(self):
        val = simpledialog.askinteger("Set Brightness","Value (0-255):", minvalue=0, maxvalue=255, parent=self.root)
        if val is not None:
            self._shell("settings put system screen_brightness_mode 0")
            self._shell(f"settings put system screen_brightness {val}")
            messagebox.showinfo("✅",f"Brightness set to {val}!")

    def _screen_timeout(self):
        ms = simpledialog.askinteger("Screen Timeout","Timeout in milliseconds (e.g. 30000=30s):", parent=self.root)
        if ms:
            self._shell(f"settings put system screen_off_timeout {ms}")
            messagebox.showinfo("✅",f"Screen timeout set to {ms}ms!")

    def _lock_screen(self):
        self._shell("input keyevent 26")
        messagebox.showinfo("✅","Screen locked!")

    def _unlock_screen(self):
        self._shell("input keyevent 82 && input swipe 540 1600 540 800")

    def _press_back(self):
        self._shell("input keyevent 4")

    def _press_home(self):
        self._shell("input keyevent 3")

    def _press_recents(self):
        self._shell("input keyevent 187")

    def _press_key(self, code):
        self._shell(f"input keyevent {code}")

    def _type_text(self):
        text = simpledialog.askstring("⌨ Type Text","Text to type on phone:", parent=self.root)
        if text:
            safe = text.replace(" ","%s")
            self._shell(f"input text '{safe}'")
            messagebox.showinfo("✅",f"Typed: {text}")

    def _tap_xy(self):
        x = simpledialog.askinteger("Tap","X coordinate:", parent=self.root)
        y = simpledialog.askinteger("Tap","Y coordinate:", parent=self.root)
        if x is not None and y is not None:
            self._shell(f"input tap {x} {y}")

    def _swipe(self):
        coords = simpledialog.askstring("Swipe","x1 y1 x2 y2 duration_ms (e.g. 540 1600 540 800 300):", parent=self.root)
        if coords:
            self._shell(f"input swipe {coords}")

    def _dark_mode(self, enable):
        val = "yes" if enable else "no"
        self._shell(f"cmd uimode night {val}")
        messagebox.showinfo("✅",f"Dark mode {'enabled' if enable else 'disabled'}!")

    def _set_rotation(self, val):
        self._shell(f"settings put system user_rotation {val}")
        self._shell("settings put system accelerometer_rotation 0")
