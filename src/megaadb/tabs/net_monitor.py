"""Net Monitor tab — live per-app network usage with mini graph.

Extracted from MegaADB_V7_ULTRA_PRO.py in Phase 2B refactor.
"""

from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import TYPE_CHECKING

from megaadb.config import (
    BG, BG3, PANEL, BLUE, GREEN, SUBTEXT, TEXT,
    FONT_B, FONT_BIG, FONT_SM,
)
from megaadb.tabs._base import TabMixinBase

if TYPE_CHECKING:  # pragma: no cover
    from MegaADB_V7_ULTRA_PRO import MegaADB  # noqa: F401


class NetMonitorTabMixin(TabMixinBase):
    """Adds the '🌐 Net Monitor' tab to MegaADB."""

    def _tab_net_monitor(self):
        frame = ttk.Frame(self.nb, style="Dark.TFrame")
        self.nb.add(frame, text="🌐 Net Monitor")

        tk.Label(frame, text="🌐 Live Per-App Network Monitor",
                 bg=BG, fg=GREEN, font=FONT_BIG).pack(pady=(10,2))
        tk.Label(frame, text="Konsi app kitna data use kar rahi hai — refresh every 3s",
                 bg=BG, fg=SUBTEXT, font=FONT_SM).pack(pady=(0,8))

        ctrl = tk.Frame(frame, bg=BG3, pady=4); ctrl.pack(fill="x", padx=10, pady=4)
        self.nm_running = tk.BooleanVar(value=False)
        tk.Checkbutton(ctrl, text="🔴 Auto-refresh (3s)", variable=self.nm_running,
                       bg=BG3, fg=GREEN, selectcolor=BG3, activebackground=BG3,
                       font=FONT_B, command=lambda: self._nm_tick()).pack(side="left", padx=4)
        self._btn(ctrl, "🔄 Refresh now",
                  lambda: self._nm_refresh(), "B.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "📊 Reset counters",
                  lambda: self._nm_reset(), "P.TButton").pack(side="left", padx=2)
        self._btn(ctrl, "💾 Export",
                  lambda: self._nm_export(), "Y.TButton").pack(side="left", padx=2)

        tot = tk.Frame(frame, bg=PANEL,
                       highlightbackground=BLUE, highlightthickness=1,
                       padx=10, pady=6)
        tot.pack(fill="x", padx=10, pady=4)
        self.nm_total_var = tk.StringVar(value="(idle)")
        tk.Label(tot, textvariable=self.nm_total_var,
                 bg=PANEL, fg=BLUE, font=("Consolas", 11, "bold"),
                 anchor="w", justify="left").pack(fill="x")

        tf, self.nm_tree = self._make_tree(frame,
            ("Package","RX (down)","TX (up)","Total","Δ RX/s","Δ TX/s"),
            (280, 100, 100, 100, 100, 100))
        tf.pack(fill="both", expand=True, padx=10, pady=4)

        self.nm_canvas = tk.Canvas(frame, height=100, bg="#000005",
                                    highlightthickness=1, highlightbackground=GREEN)
        self.nm_canvas.pack(fill="x", padx=10, pady=4)
        self.nm_history_rx = []
        self.nm_history_tx = []

        self._nm_last = {}
        self._nm_last_time = 0

    def _nm_tick(self):
        if self.nm_running.get():
            self._nm_refresh()
            self.root.after(3000, self._nm_tick)

    def _nm_refresh(self):
        def _do():
            self._adb(["shell", "pm", "grant", "com.android.shell", "android.permission.DUMP"], timeout=8)
            out, _, _ = self._adb(["shell","cat","/sys/class/net/wlan0/statistics/rx_bytes",
                                    ";echo;cat /sys/class/net/wlan0/statistics/tx_bytes"], timeout=10)
            parts = (out or "").split()
            total_rx = total_tx = 0
            if len(parts) >= 2:
                try:
                    total_rx = int(parts[0]); total_tx = int(parts[1])
                except Exception: pass
            out2, _, _ = self._adb(["shell","cat","/sys/class/net/rmnet_data0/statistics/rx_bytes",
                                     ";echo;cat /sys/class/net/rmnet_data0/statistics/tx_bytes"], timeout=10)
            parts2 = (out2 or "").split()
            mob_rx = mob_tx = 0
            if len(parts2) >= 2:
                try: mob_rx = int(parts2[0]); mob_tx = int(parts2[1])
                except Exception: pass
            self.nm_total_var.set(
                f"📶 WiFi RX/TX: {self._fmt_bytes(total_rx)} / {self._fmt_bytes(total_tx)}    "
                f"📱 Mobile RX/TX: {self._fmt_bytes(mob_rx)} / {self._fmt_bytes(mob_tx)}")
            out3, _, _ = self._adb(["shell","cat","/proc/net/xt_qtaguid/stats"], timeout=15)
            if not out3 or "No such" in out3:
                out3, _, _ = self._shell("dumpsys netstats detail | head -300", timeout=15)
            uid_stats = {}
            for line in (out3 or "").splitlines():
                parts = line.split()
                if len(parts) < 6: continue
                try:
                    uid = int(parts[3])
                    rx = int(parts[5])
                    tx = int(parts[7]) if len(parts) > 7 else 0
                except Exception: continue
                if uid < 10000: continue
                if uid not in uid_stats: uid_stats[uid] = [0, 0]
                uid_stats[uid][0] += rx
                uid_stats[uid][1] += tx
            pkg_map = {}
            out4, _, _ = self._adb(["shell","pm","list","packages","-U"], timeout=15)
            for line in (out4 or "").splitlines():
                m = line.replace("package:","").split()
                pkg = m[0] if m else ""
                uid_str = next((p.replace("uid:","") for p in m if p.startswith("uid:")), "")
                if uid_str.isdigit():
                    pkg_map[int(uid_str)] = pkg
            now = time.time()
            dt = max(1, now - self._nm_last_time) if self._nm_last_time else 1
            rows = []
            for uid, (rx, tx) in uid_stats.items():
                pkg = pkg_map.get(uid, f"uid:{uid}")
                last = self._nm_last.get(uid, (0, 0))
                d_rx = (rx - last[0]) / dt if last[0] else 0
                d_tx = (tx - last[1]) / dt if last[1] else 0
                rows.append((pkg, rx, tx, d_rx, d_tx))
            rows.sort(key=lambda r: -(r[1] + r[2]))
            self._nm_last = {uid: (rx, tx) for uid, (rx, tx) in uid_stats.items()}
            self._nm_last_time = now
            try: self.nm_tree.delete(*self.nm_tree.get_children())
            except Exception: return
            for pkg, rx, tx, d_rx, d_tx in rows[:50]:
                self.nm_tree.insert("","end", values=(
                    pkg, self._fmt_bytes(rx), self._fmt_bytes(tx),
                    self._fmt_bytes(rx+tx),
                    f"{self._fmt_bytes(d_rx)}/s" if d_rx else "-",
                    f"{self._fmt_bytes(d_tx)}/s" if d_tx else "-"))
            self.nm_history_rx.append(total_rx)
            self.nm_history_tx.append(total_tx)
            if len(self.nm_history_rx) > 60:
                self.nm_history_rx.pop(0); self.nm_history_tx.pop(0)
            self._nm_draw_graph()
        threading.Thread(target=_do, daemon=True).start()

    def _nm_draw_graph(self):
        c = self.nm_canvas
        try: c.delete("all")
        except Exception: return
        if not self.nm_history_rx: return
        w = c.winfo_width() or 800; h = 100
        rx_deltas = [self.nm_history_rx[i] - self.nm_history_rx[i-1] for i in range(1, len(self.nm_history_rx))]
        tx_deltas = [self.nm_history_tx[i] - self.nm_history_tx[i-1] for i in range(1, len(self.nm_history_tx))]
        if not rx_deltas: return
        mx = max(max(rx_deltas, default=1), max(tx_deltas, default=1)) or 1
        n = len(rx_deltas)
        pts = []
        for i, v in enumerate(rx_deltas):
            x = int(w * i / max(1, n-1))
            y = int(h - (v/mx) * (h-10))
            pts += [x, y]
        if len(pts) >= 4: c.create_line(*pts, fill=GREEN, width=2)
        pts = []
        for i, v in enumerate(tx_deltas):
            x = int(w * i / max(1, n-1))
            y = int(h - (v/mx) * (h-10))
            pts += [x, y]
        if len(pts) >= 4: c.create_line(*pts, fill=BLUE, width=1, dash=(2,2))
        c.create_text(8, 8, anchor="w",
                       text=f"⬇ RX (green) ⬆ TX (blue dashed) — max {self._fmt_bytes(mx)}/3s",
                       fill=TEXT, font=("Consolas",8))

    def _nm_reset(self):
        self._nm_last = {}; self._nm_last_time = 0
        self.nm_history_rx.clear(); self.nm_history_tx.clear()
        self._nm_refresh()

    def _nm_export(self):
        dest = filedialog.asksaveasfilename(defaultextension=".csv",
                                             initialfile=f"net_stats_{int(time.time())}.csv")
        if not dest: return
        try:
            with open(dest,"w",encoding="utf-8") as f:
                f.write("package,rx_bytes,tx_bytes\n")
                for iid in self.nm_tree.get_children():
                    v = self.nm_tree.item(iid)["values"]
                    f.write(f'"{v[0]}","{v[1]}","{v[2]}"\n')
            messagebox.showinfo("💾", f"Saved {dest}")
        except Exception as e:
            messagebox.showerror("❌", str(e))
