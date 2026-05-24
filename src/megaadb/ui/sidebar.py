"""SidebarNotebook — drop-in replacement for ttk.Notebook with a left-side
category-grouped tab list.

Designed specifically for MegaADB's 91-tab UI: a horizontal `ttk.Notebook`
wraps into 5-7 rows of text-heavy tabs and becomes both ugly and slow
(every resize recomputes the layout of every tab strip entry).

This widget keeps the same external API the main file already uses:

    nb = SidebarNotebook(root)
    nb.add(frame, text="🔥 Flash", image=icon, compound=tk.LEFT)
    nb.select()                       # → current tab id
    nb.select(tab_id)                 # switch to tab
    nb.tabs()                         # → [tab_id, ...]
    nb.index(tab_id) / nb.index("current")
    nb.forget(tab_id)
    nb.insert(pos, tab_id)
    nb.tab(tab_id, image=...)         # get/set tab options
    nb.bind("<<NotebookTabChanged>>", cb)

…so the 91 existing tab mixin methods that internally call
`self.nb.add(...)` keep working unchanged.

Visual layout:

    ┌──────────────────┬─────────────────────────────────────────────┐
    │ 🔎 search…       │                                             │
    │ ─────────────    │                                             │
    │ 📁 Files       ▸ │                                             │
    │ 📦 Apps        ▸ │           [ content of current tab ]        │
    │ 🔥 Flash       ▾ │                                             │
    │   🔑 Bootldr     │                                             │
    │   💿 ROM Flash   │                                             │
    │   🔥 Any FW   ◀  │                                             │
    │ 🛡 Security    ▸ │                                             │
    │ … 16 more cats   │                                             │
    └──────────────────┴─────────────────────────────────────────────┘

Performance note:
  * Treeview only renders visible rows — collapsing categories means
    we draw ~20 items at startup instead of all 91.
  * Tab content frames are packed via `pack(in_=...)` so re-parenting
    isn't needed when switching tabs.
  * No 300-ms indicator-redraw poll: selection styling is handled
    natively by the Treeview.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Optional

from megaadb.config import BG, BG2, BG3, PANEL, TEXT, SUBTEXT, BLUE, GREEN


# Category → display label (icon + name) — order here determines sidebar order.
_CATEGORY_ORDER = [
    ("dashboard",    "📋 Dashboard"),
    ("files",        "📁 Files"),
    ("apps",         "📦 Apps"),
    ("flash",        "🔥 Flash"),
    ("bootloader",   "🔓 Bootloader"),
    ("repair",       "🔧 Repair"),
    ("security",     "🛡 Security"),
    ("diagnostics",  "📊 Diagnostics"),
    ("ai",           "🧠 AI"),
    ("network",      "🌐 Network"),
    ("backup",       "💾 Backup / Cloud"),
    ("comms",        "💬 Comms"),
    ("multidevice",  "📱 Multi-device"),
    ("display",      "🖥 Display"),
    ("devtools",     "🧰 Dev Tools"),
    ("automation",   "🤖 Automation"),
    ("detector",     "🔎 Detector"),
    ("misc",         "🎮 Misc"),
    ("settings",     "⚙ Settings"),
    ("generic",      "✨ Other"),
]


class SidebarNotebook(tk.Frame):
    """A tk.Frame that behaves like a ttk.Notebook but renders as a
    left sidebar + right content area."""

    def __init__(self, master: tk.Misc, sidebar_width: int = 240, **kw):
        super().__init__(master, bg=BG, **kw)

        # ── Layout: PanedWindow so user can resize the sidebar
        self._panes = ttk.PanedWindow(self, orient="horizontal")
        self._panes.pack(fill="both", expand=True)

        self._sidebar_frame = tk.Frame(self._panes, bg=BG2, width=sidebar_width)
        self._content_frame = tk.Frame(self._panes, bg=BG)
        self._sidebar_frame.pack_propagate(False)
        self._panes.add(self._sidebar_frame, weight=0)
        self._panes.add(self._content_frame, weight=1)

        # ── Search box at top of sidebar
        self._search_var = tk.StringVar()
        search_frame = tk.Frame(self._sidebar_frame, bg=BG2)
        search_frame.pack(fill="x", padx=4, pady=(6, 4))
        tk.Label(search_frame, text="🔎", bg=BG2, fg=SUBTEXT,
                 font=("Segoe UI", 10)).pack(side="left", padx=(2, 4))
        ent = tk.Entry(search_frame, textvariable=self._search_var,
                       bg=BG3, fg=TEXT, insertbackground=TEXT,
                       relief="flat", font=("Segoe UI", 9))
        ent.pack(side="left", fill="x", expand=True)
        ent.bind("<KeyRelease>", lambda _e: self._apply_filter())

        # ── Treeview holding category groups + tabs
        tree_wrap = tk.Frame(self._sidebar_frame, bg=BG2)
        tree_wrap.pack(fill="both", expand=True, padx=2, pady=(0, 4))

        style = ttk.Style()
        # Treeview colours — best-effort, theme dependent
        try:
            style.configure("Sidebar.Treeview",
                            background=BG2, fieldbackground=BG2,
                            foreground=TEXT, rowheight=24,
                            borderwidth=0)
            style.map("Sidebar.Treeview",
                      background=[("selected", PANEL)],
                      foreground=[("selected", BLUE)])
        except Exception:  # noqa: BLE001 — style API errors are fatal-but-non-blocking
            pass

        self._tree = ttk.Treeview(
            tree_wrap, show="tree", selectmode="browse",
            style="Sidebar.Treeview",
        )
        sb = ttk.Scrollbar(tree_wrap, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=sb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        self._tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        # ── State
        self._tabs: dict[str, dict[str, Any]] = {}   # tab_id → record
        self._tab_order: list[str] = []
        self._category_items: dict[str, str] = {}     # category → tree item id
        self._current: Optional[str] = None
        self._tab_callbacks: list[Callable[[Any], None]] = []
        self._pending_category: Optional[str] = None  # main file sets this before nb.add()

    # ── Public ttk.Notebook-compatible API ────────────────────────────

    def add(self, child: tk.Misc, text: str = "", image: Any = None,
            compound: Any = None, category: Optional[str] = None) -> str:
        """Register `child` as a new tab and return its tab id (str(child))."""
        tab_id = str(child)

        if tab_id in self._tabs:
            # Re-add same widget: just update label/image
            self.tab(tab_id, text=text, image=image, compound=compound)
            return tab_id

        cat = category or self._pending_category or "generic"
        cat_item = self._ensure_category(cat)
        tree_item = self._tree.insert(
            cat_item, "end", text=text, image=image if image else "",
        )

        self._tabs[tab_id] = {
            "frame":     child,
            "label":     text,
            "image":     image,
            "compound":  compound,
            "category":  cat,
            "tree_item": tree_item,
        }
        self._tab_order.append(tab_id)

        # Pre-pack the frame inside the content area but keep it hidden.
        # First-added tab becomes the visible one.
        if self._current is None:
            self.select(tab_id)
        return tab_id

    def select(self, tab_id: Optional[str] = None) -> Optional[str]:
        """Get current (no arg) or set selected tab."""
        if tab_id is None:
            return self._current
        if tab_id not in self._tabs:
            return None
        if self._current and self._current != tab_id:
            prev = self._tabs.get(self._current)
            if prev:
                try:
                    prev["frame"].pack_forget()
                except Exception:
                    pass

        info = self._tabs[tab_id]
        try:
            info["frame"].pack(in_=self._content_frame, fill="both", expand=True)
        except Exception:
            pass
        self._current = tab_id

        # Sync tree selection (without re-firing select handler)
        item = info["tree_item"]
        if self._tree.selection() != (item,):
            self._tree.selection_set(item)
            self._tree.see(item)

        self._fire_tab_changed()
        return tab_id

    def tabs(self) -> tuple[str, ...]:
        return tuple(self._tab_order)

    def index(self, tab_id: str) -> int:
        if tab_id == "current":
            tab_id = self._current or ""
        try:
            return self._tab_order.index(tab_id)
        except ValueError:
            return -1

    def forget(self, tab_id: str) -> None:
        if tab_id not in self._tabs:
            return
        info = self._tabs.pop(tab_id)
        try:
            self._tree.delete(info["tree_item"])
        except Exception:
            pass
        try:
            info["frame"].pack_forget()
        except Exception:
            pass
        try:
            self._tab_order.remove(tab_id)
        except ValueError:
            pass
        if self._current == tab_id:
            self._current = None

    def insert(self, pos: Any, tab_id: str) -> None:
        """Move existing `tab_id` to position `pos` in the tab-order list.

        The Treeview position stays grouped by category — `insert()` only
        affects the iteration order used by tabs()/index(), which is what
        the main file's lazy-build code relies on for re-positioning a
        rebuilt tab.
        """
        if tab_id not in self._tab_order:
            return
        self._tab_order.remove(tab_id)
        if isinstance(pos, str):
            pos = self.index(pos)
        if pos < 0 or pos > len(self._tab_order):
            pos = len(self._tab_order)
        self._tab_order.insert(pos, tab_id)

    def tab(self, tab_id: str, **opts) -> Any:
        """Get tab options dict (no kwargs) or update them (with kwargs)."""
        if tab_id not in self._tabs:
            return None
        info = self._tabs[tab_id]
        if not opts:
            return dict(info)
        if "text" in opts and opts["text"] is not None:
            info["label"] = opts["text"]
            try:
                self._tree.item(info["tree_item"], text=opts["text"])
            except Exception:
                pass
        if "image" in opts and opts["image"] is not None:
            info["image"] = opts["image"]
            try:
                self._tree.item(info["tree_item"], image=opts["image"])
            except Exception:
                pass
        if "compound" in opts:
            info["compound"] = opts["compound"]
        return None

    def bind(self, sequence: str, func: Callable[[Any], None],
             add: Optional[bool] = None) -> str:
        """Intercept `<<NotebookTabChanged>>`; delegate everything else."""
        if sequence == "<<NotebookTabChanged>>":
            self._tab_callbacks.append(func)
            return ""
        return super().bind(sequence, func, add)

    # ── Helpers used by the main file ─────────────────────────────────

    def set_pending_category(self, cat: Optional[str]) -> None:
        """Main file sets this before invoking a tab builder so the next
        `nb.add()` call routes into the right category group."""
        self._pending_category = cat

    # ── Internals ─────────────────────────────────────────────────────

    def _ensure_category(self, cat: str) -> str:
        """Create the category group in the tree on first use."""
        if cat in self._category_items:
            return self._category_items[cat]
        label = next((lbl for c, lbl in _CATEGORY_ORDER if c == cat), cat.capitalize())
        # Insert in the canonical order — find the right position
        target_idx = next(
            (i for i, (c, _) in enumerate(_CATEGORY_ORDER) if c == cat),
            len(_CATEGORY_ORDER),
        )
        existing = [self._tree.item(iid)["text"] for iid in self._tree.get_children("")]
        existing_cats = [c for c, _ in _CATEGORY_ORDER if c in self._category_items]
        # Find insertion index in the visible tree
        insert_at = 0
        for c in existing_cats:
            c_idx = next((i for i, (cc, _) in enumerate(_CATEGORY_ORDER) if cc == c), -1)
            if c_idx < target_idx:
                insert_at += 1
        item = self._tree.insert("", insert_at, text=label, open=False, tags=("category",))
        self._tree.tag_configure("category", foreground=GREEN)
        self._category_items[cat] = item
        return item

    def _on_tree_select(self, _event: Any = None) -> None:
        sel = self._tree.selection()
        if not sel:
            return
        item = sel[0]
        # Find tab matching this tree item
        for tab_id, info in self._tabs.items():
            if info["tree_item"] == item:
                if tab_id != self._current:
                    self.select(tab_id)
                return
        # If it's a category header, just toggle open/close
        is_open = self._tree.item(item, "open")
        self._tree.item(item, open=not is_open)

    def _fire_tab_changed(self) -> None:
        """Run all `<<NotebookTabChanged>>` callbacks (post-task to avoid
        re-entering from within a select() call)."""
        for cb in self._tab_callbacks:
            try:
                self.after(0, lambda c=cb: c(None))
            except Exception:
                pass

    def _apply_filter(self) -> None:
        """Sidebar search — hides non-matching tab rows + empty categories."""
        query = self._search_var.get().lower().strip()
        if not query:
            # Re-attach everything in canonical order
            for cat, item in self._category_items.items():
                try:
                    self._tree.reattach(item, "", "end")
                except Exception:
                    pass
                for tab_id, info in self._tabs.items():
                    if info["category"] == cat:
                        try:
                            self._tree.reattach(info["tree_item"], item, "end")
                        except Exception:
                            pass
            return

        # Hide non-matching tabs; collapse empty categories
        matching_cats: set[str] = set()
        for tab_id, info in self._tabs.items():
            if query in info["label"].lower():
                matching_cats.add(info["category"])
                try:
                    self._tree.reattach(info["tree_item"], self._category_items[info["category"]], "end")
                except Exception:
                    pass
            else:
                try:
                    self._tree.detach(info["tree_item"])
                except Exception:
                    pass
        for cat, item in self._category_items.items():
            if cat in matching_cats:
                try:
                    self._tree.reattach(item, "", "end")
                    self._tree.item(item, open=True)
                except Exception:
                    pass
            else:
                try:
                    self._tree.detach(item)
                except Exception:
                    pass
