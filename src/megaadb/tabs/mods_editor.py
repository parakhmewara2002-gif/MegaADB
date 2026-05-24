"""Mods Editor tab — build.prop/hosts/DNS/MAC/fonts/bootanim/ringtone/wallpaper.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import os
import random
import subprocess
import sys
import threading
import tkinter as tk
import urllib.request
from tkinter import ttk, messagebox, simpledialog, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, BLUE, GREEN, RED, YELLOW,
    FONT_B, FONT_BIG,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


def _project_root() -> str:
    return os.path.dirname(os.path.abspath(getattr(sys.modules.get("__main__"), "__file__", ""))) or os.getcwd()


class ModsEditorTabMixin(TabMixinBase):
    """Adds the '🎛 Mods' tab to MegaADB."""

    def _tab_mods_editor(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🎛 Mods")

        tk.Label(frame, text="🎛 Mods Editor — System tweaks (mostly root)",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))

        bp = tk.Frame(frame, bg=BG3, pady=4); bp.pack(fill="x", padx=10, pady=4)
        tk.Label(bp, text="🛠 build.prop:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(bp, "📥 Pull build.prop",
                  lambda: self._md_buildprop_pull(), "G.TButton").pack(side="left", padx=2)
        self._btn(bp, "📤 Push (with backup)",
                  lambda: self._md_buildprop_push(), "R.TButton").pack(side="left", padx=2)
        self._btn(bp, "📜 Show getprop",
                  lambda: self._md_show_getprop(), "B.TButton").pack(side="left", padx=2)
        self._btn(bp, "⚡ Common Tweaks",
                  lambda: self._md_buildprop_tweaks(), "P.TButton").pack(side="left", padx=2)

        ho = tk.Frame(frame, bg=BG3, pady=4); ho.pack(fill="x", padx=10, pady=4)
        tk.Label(ho, text="🌐 hosts file:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(ho, "📥 Pull",
                  lambda: self._md_hosts_pull(), "G.TButton").pack(side="left", padx=2)
        self._btn(ho, "📤 Push",
                  lambda: self._md_hosts_push(), "R.TButton").pack(side="left", padx=2)
        self._btn(ho, "🚫 Block Ads (preset)",
                  lambda: self._md_hosts_adblock(), "P.TButton").pack(side="left", padx=2)
        self._btn(ho, "🧹 Reset hosts",
                  lambda: self._md_hosts_reset(), "Y.TButton").pack(side="left", padx=2)

        dns = tk.Frame(frame, bg=BG3, pady=4); dns.pack(fill="x", padx=10, pady=4)
        tk.Label(dns, text="📡 Private DNS:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        for label, host in [
            ("Cloudflare", "1dot1dot1dot1.cloudflare-dns.com"),
            ("Google",     "dns.google"),
            ("Quad9",      "dns.quad9.net"),
            ("AdGuard",    "dns.adguard.com"),
            ("NextDNS",    "dns.nextdns.io"),
        ]:
            self._btn(dns, label, lambda h=host: self._md_set_dns(h), "B.TButton").pack(side="left", padx=2)
        self._btn(dns, "Off (auto)",
                  lambda: self._md_dns_off(), "R.TButton").pack(side="left", padx=2)

        mac = tk.Frame(frame, bg=BG3, pady=4); mac.pack(fill="x", padx=10, pady=4)
        tk.Label(mac, text="🔌 MAC / WiFi:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(mac, "Show MAC",
                  lambda: self._md_show_mac(), "G.TButton").pack(side="left", padx=2)
        self._btn(mac, "Change MAC (root)",
                  lambda: self._md_change_mac(), "R.TButton").pack(side="left", padx=2)
        self._btn(mac, "Random MAC",
                  lambda: self._md_random_mac(), "P.TButton").pack(side="left", padx=2)

        cust = tk.Frame(frame, bg=BG3, pady=4); cust.pack(fill="x", padx=10, pady=4)
        tk.Label(cust, text="🎨 Customize:", bg=BG3, fg=BLUE,
                 font=FONT_B).pack(side="left", padx=6)
        self._btn(cust, "🔤 Install Font (TTF)",
                  lambda: self._md_install_font(), "G.TButton").pack(side="left", padx=2)
        self._btn(cust, "🎬 Boot Animation (ZIP)",
                  lambda: self._md_bootanim(), "B.TButton").pack(side="left", padx=2)
        self._btn(cust, "🔔 Set Ringtone (MP3)",
                  lambda: self._md_ringtone(), "P.TButton").pack(side="left", padx=2)
        self._btn(cust, "🖼 Set Wallpaper",
                  lambda: self._md_wallpaper(), "Y.TButton").pack(side="left", padx=2)

        lf, self.md_log = self._log_widget(frame)
        lf.pack(fill="both", expand=True, padx=10, pady=(4,8))

    def _md_buildprop_pull(self):
        dest = filedialog.asksaveasfilename(defaultextension=".prop", initialfile="build.prop")
        if not dest: return
        def _do():
            self._start_prog()
            self._adb(["shell","su","-c","cp /system/build.prop /sdcard/_bp && chmod 644 /sdcard/_bp"], timeout=15)
            self._adb(["pull","/sdcard/_bp",dest], timeout=30)
            self._adb(["shell","rm","/sdcard/_bp"], timeout=5)
            self._log(self.md_log, f"📥 build.prop → {dest}\n", GREEN)
            try:
                if sys.platform == "win32": os.startfile(dest)
                elif sys.platform == "darwin": subprocess.Popen(["open", dest])
                else: subprocess.Popen(["xdg-open", dest])
            except Exception: pass
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_buildprop_push(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        src = filedialog.askopenfilename(filetypes=[("prop","*.prop"),("All","*.*")])
        if not src: return
        if not messagebox.askyesno("⚠ DANGER",
            "Replace /system/build.prop?\nWill backup to /system/build.prop.bak.\nReboot needed."):
            return
        def _do():
            self._start_prog()
            self._adb(["push",src,"/sdcard/_new_bp"], timeout=30)
            cmds = [
                "mount -o remount,rw /system",
                "cp /system/build.prop /system/build.prop.bak",
                "cp /sdcard/_new_bp /system/build.prop",
                "chmod 644 /system/build.prop",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=15)
                self._log(self.md_log, f"$ {c}\n{out}{err}\n")
            self._log(self.md_log, "✅ Pushed. REBOOT now.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_show_getprop(self):
        def _do():
            self._start_prog()
            out, _, _ = self._adb(["shell","getprop"], timeout=15)
            self._show_popup("📜 getprop output", out or "(empty)")
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_buildprop_tweaks(self):
        guide = """⚡ Common build.prop Tweaks
═══════════════════════════════

Add at end of /system/build.prop (root needed):

# Better signal
ro.ril.disable.power.collapse=1
ro.config.hw_quickpoweron=true

# Smooth UI
ro.min_pointer_dur=8
ro.max.fling_velocity=12000
ro.min.fling_velocity=8000

# Battery
ro.config.hw_power_saving=true
pm.sleep_mode=1
ro.ril.disable.power.collapse=0

# Lock for HD calls
persist.dbg.volte_avail_ovr=1
persist.dbg.vt_avail_ovr=1
persist.dbg.wfc_avail_ovr=1

# Fake high RAM (for some apps)
dalvik.vm.heapsize=512m

# Faster boot
debug.atrace.tags.enableflags=0

⚠ Wrong values can soft-brick — keep .bak backup!
"""
        self._show_popup("⚡ build.prop Tweaks", guide)

    def _md_hosts_pull(self):
        dest = filedialog.asksaveasfilename(defaultextension="", initialfile="hosts")
        if not dest: return
        def _do():
            self._adb(["pull","/system/etc/hosts",dest], timeout=20)
            self._log(self.md_log, f"📥 hosts → {dest}\n", GREEN)
            try:
                if sys.platform == "win32": os.startfile(dest)
                elif sys.platform == "darwin": subprocess.Popen(["open", dest])
                else: subprocess.Popen(["xdg-open", dest])
            except Exception: pass
        threading.Thread(target=_do, daemon=True).start()

    def _md_hosts_push(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        src = filedialog.askopenfilename()
        if not src: return
        def _do():
            self._start_prog()
            self._adb(["push",src,"/sdcard/_hosts"], timeout=30)
            cmds = [
                "mount -o remount,rw /system",
                "cp /sdcard/_hosts /system/etc/hosts",
                "chmod 644 /system/etc/hosts",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=15)
                self._log(self.md_log, f"$ {c}\n{out}{err}\n")
            self._log(self.md_log, "✅ hosts updated. Toggle WiFi.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_hosts_adblock(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        if not messagebox.askyesno("🚫","Apply StevenBlack ad-block hosts list (~150k entries)?"):
            return
        def _do():
            self._start_prog()
            url = "https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts"
            self._log(self.md_log, f"⬇ Downloading {url}...\n", BLUE)
            try:
                local = os.path.join(_project_root(), ".adblock_hosts")
                urllib.request.urlretrieve(url, local)
                self._log(self.md_log, f"✅ Downloaded ({os.path.getsize(local)} bytes)\n", GREEN)
                self._adb(["push",local,"/sdcard/_hosts"], timeout=60)
                for c in ("mount -o remount,rw /system",
                           "cp /sdcard/_hosts /system/etc/hosts",
                           "chmod 644 /system/etc/hosts",
                           "mount -o remount,ro /system"):
                    self._adb(["shell","su","-c",c], timeout=20)
                self._log(self.md_log, "🚫 Ad-block hosts applied!\n", GREEN)
            except Exception as e:
                self._log(self.md_log, f"❌ {e}\n", RED)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_hosts_reset(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        if not messagebox.askyesno("🧹","Reset hosts to default (127.0.0.1 localhost)?"): return
        def _do():
            self._adb(["shell","su","-c",
                       "mount -o remount,rw /system && echo '127.0.0.1 localhost' > /system/etc/hosts && mount -o remount,ro /system"],
                      timeout=15)
            self._log(self.md_log, "🧹 hosts reset.\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_set_dns(self, host):
        def _do():
            self._adb(["shell","settings","put","global","private_dns_mode","hostname"], timeout=10)
            self._adb(["shell","settings","put","global","private_dns_specifier",host], timeout=10)
            self._log(self.md_log, f"📡 Private DNS → {host}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_dns_off(self):
        def _do():
            self._adb(["shell","settings","put","global","private_dns_mode","off"], timeout=10)
            self._log(self.md_log, "📡 Private DNS → Off\n", YELLOW)
        threading.Thread(target=_do, daemon=True).start()

    def _md_show_mac(self):
        def _do():
            out, _, _ = self._adb(["shell","ip","link","show","wlan0"], timeout=10)
            out2, _, _ = self._adb(["shell","cat","/sys/class/net/wlan0/address"], timeout=8)
            self._log(self.md_log, "🔌 MAC:\n" + (out2.strip() or out) + "\n", BLUE)
        threading.Thread(target=_do, daemon=True).start()

    def _md_change_mac(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        mac = simpledialog.askstring("Change MAC","New MAC (AA:BB:CC:DD:EE:FF):", parent=self.root)
        if not mac: return
        def _do():
            cmds = [
                "ip link set wlan0 down",
                f"ip link set wlan0 address {mac}",
                "ip link set wlan0 up",
            ]
            for c in cmds:
                out, err, _ = self._adb(["shell","su","-c",c], timeout=10)
                self._log(self.md_log, f"$ {c}\n{out}{err}\n")
            self._log(self.md_log, f"🔌 MAC set to {mac}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_random_mac(self):
        mac = ":".join(f"{random.randint(0,255):02x}" for _ in range(6))
        first = int(mac[:2],16) | 0x02
        mac = f"{first:02x}" + mac[2:]
        self._md_change_mac_inner(mac)

    def _md_change_mac_inner(self, mac):
        def _do():
            for c in (f"ip link set wlan0 down",
                       f"ip link set wlan0 address {mac}",
                       f"ip link set wlan0 up"):
                self._adb(["shell","su","-c",c], timeout=10)
            self._log(self.md_log, f"🎲 Random MAC: {mac}\n", GREEN)
        threading.Thread(target=_do, daemon=True).start()

    def _md_install_font(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        f = filedialog.askopenfilename(filetypes=[("TTF","*.ttf")])
        if not f: return
        if not messagebox.askyesno("⚠", "Replace Roboto-Regular.ttf?\n(System default font — backup made)"): return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/_font.ttf"], timeout=30)
            cmds = [
                "mount -o remount,rw /system",
                "cp /system/fonts/Roboto-Regular.ttf /system/fonts/Roboto-Regular.ttf.bak",
                "cp /sdcard/_font.ttf /system/fonts/Roboto-Regular.ttf",
                "chmod 644 /system/fonts/Roboto-Regular.ttf",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                self._adb(["shell","su","-c",c], timeout=15)
            self._log(self.md_log, "✅ Font replaced. Reboot to see.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_bootanim(self):
        if self.safe_mode.get():
            messagebox.showwarning("🛡 Safe Mode","Safe Mode ON"); return
        f = filedialog.askopenfilename(filetypes=[("Boot animation","*.zip")])
        if not f: return
        if not messagebox.askyesno("🎬", "Replace bootanimation.zip?\n(Backup made)"): return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/_boot.zip"], timeout=60)
            cmds = [
                "mount -o remount,rw /system",
                "cp /system/media/bootanimation.zip /system/media/bootanimation.zip.bak 2>/dev/null",
                "cp /sdcard/_boot.zip /system/media/bootanimation.zip",
                "chmod 644 /system/media/bootanimation.zip",
                "mount -o remount,ro /system",
            ]
            for c in cmds:
                self._adb(["shell","su","-c",c], timeout=15)
            self._log(self.md_log, "🎬 Boot animation replaced. Reboot to see.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_ringtone(self):
        f = filedialog.askopenfilename(filetypes=[("Audio","*.mp3 *.ogg *.wav *.m4a")])
        if not f: return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/Ringtones/" + os.path.basename(f)], timeout=120)
            self._adb(["shell","am","broadcast","-a","android.intent.action.MEDIA_SCANNER_SCAN_FILE",
                       "-d", f"file:///sdcard/Ringtones/{os.path.basename(f)}"], timeout=10)
            self._log(self.md_log, "🔔 Ringtone added to /sdcard/Ringtones/. Set in Settings → Sound.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()

    def _md_wallpaper(self):
        f = filedialog.askopenfilename(filetypes=[("Image","*.jpg *.png *.webp")])
        if not f: return
        def _do():
            self._start_prog()
            self._adb(["push",f,"/sdcard/_wp.jpg"], timeout=60)
            out, err, _ = self._adb(["shell","cmd","wallpaper","set-file","/sdcard/_wp.jpg"], timeout=15)
            self._log(self.md_log, (out+err) + "\n🖼 Wallpaper set.\n", GREEN)
            self._stop_prog()
        threading.Thread(target=_do, daemon=True).start()
