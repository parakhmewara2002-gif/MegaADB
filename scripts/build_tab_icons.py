#!/usr/bin/env python3
"""Generate the 20 category icons used on the notebook tab strip.

Each icon is a small cyberpunk badge — a glyph drawn over a rounded
dark panel with the same cyan→purple→magenta accent palette as the
main `assets/logo.svg` mark. Produces:

    assets/tabs/<category>.png        (24×24, used on the tab strip)
    assets/tabs/<category>@2x.png     (48×48, for HiDPI screens)

Categories (must match the ones referenced from src/megaadb/ui/icons.py):
    files apps flash repair security diagnostics devtools ai network
    backup comms multidevice misc settings detector automation display
    bootloader dashboard generic

Usage:
    python scripts/build_tab_icons.py
    python scripts/build_tab_icons.py --size 32        # custom base size
    python scripts/build_tab_icons.py --only files,ai  # subset
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    sys.stderr.write("Pillow not installed. Run: pip install Pillow\n")
    sys.exit(1)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "assets" / "tabs"

BG_TOP = (10, 14, 26)
BG_BOTTOM = (26, 14, 42)
ACCENT_CYAN = (0, 240, 255)
ACCENT_PURPLE = (169, 96, 238)
ACCENT_PINK = (255, 60, 172)
ACCENT_GREEN = (0, 255, 136)
ACCENT_ORANGE = (255, 184, 0)
ACCENT_RED = (255, 80, 80)

# Per-category accent palette (foreground colour for the glyph).
# Each entry: (fg_solid, secondary) — secondary is used for accents.
PALETTE = {
    "files":       (ACCENT_CYAN,   ACCENT_PURPLE),
    "apps":        (ACCENT_PURPLE, ACCENT_CYAN),
    "flash":       (ACCENT_ORANGE, ACCENT_PINK),
    "repair":      (ACCENT_GREEN,  ACCENT_CYAN),
    "security":    (ACCENT_GREEN,  ACCENT_CYAN),
    "diagnostics": (ACCENT_CYAN,   ACCENT_GREEN),
    "devtools":    (ACCENT_PURPLE, ACCENT_PINK),
    "ai":          (ACCENT_PINK,   ACCENT_PURPLE),
    "network":     (ACCENT_CYAN,   ACCENT_PURPLE),
    "backup":      (ACCENT_PURPLE, ACCENT_GREEN),
    "comms":       (ACCENT_GREEN,  ACCENT_CYAN),
    "multidevice": (ACCENT_PINK,   ACCENT_CYAN),
    "misc":        (ACCENT_ORANGE, ACCENT_PURPLE),
    "settings":    (ACCENT_PURPLE, ACCENT_CYAN),
    "detector":    (ACCENT_CYAN,   ACCENT_PINK),
    "automation":  (ACCENT_PINK,   ACCENT_GREEN),
    "display":     (ACCENT_CYAN,   ACCENT_PURPLE),
    "bootloader":  (ACCENT_RED,    ACCENT_ORANGE),
    "dashboard":   (ACCENT_PURPLE, ACCENT_CYAN),
    "generic":     (ACCENT_CYAN,   ACCENT_PURPLE),
}

CATEGORIES = list(PALETTE.keys())


def _bg(size: int) -> Image.Image:
    """Rounded dark gradient panel."""
    img = Image.new("RGB", (size, size), BG_TOP)
    d = ImageDraw.Draw(img)
    for y in range(size):
        t = y / max(1, size - 1)
        c = (
            int(BG_TOP[0] * (1 - t) + BG_BOTTOM[0] * t),
            int(BG_TOP[1] * (1 - t) + BG_BOTTOM[1] * t),
            int(BG_TOP[2] * (1 - t) + BG_BOTTOM[2] * t),
        )
        d.line([(0, y), (size, y)], fill=c)
    # Round corners via mask
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size - 1, size - 1), radius=int(size * 0.22), fill=255
    )
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    return out


def _draw_files(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """📁 — folder shape with a small tab."""
    # Folder back tab
    d.rounded_rectangle((s * 0.18, s * 0.32, s * 0.52, s * 0.42), radius=2, fill=fg2 + (255,))
    # Folder body
    d.rounded_rectangle((s * 0.18, s * 0.38, s * 0.82, s * 0.76), radius=3, fill=fg + (255,))


def _draw_apps(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """📦 — four-square app grid."""
    w = s * 0.28
    gap = s * 0.06
    x0 = (s - w * 2 - gap) / 2
    y0 = (s - w * 2 - gap) / 2
    for ix in range(2):
        for iy in range(2):
            x = x0 + ix * (w + gap)
            y = y0 + iy * (w + gap)
            colour = fg if (ix + iy) % 2 == 0 else fg2
            d.rounded_rectangle((x, y, x + w, y + w), radius=2, fill=colour + (255,))


def _draw_flash(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🔥 — lightning bolt."""
    # Classic zigzag bolt — drawn as a filled polygon
    pts = [
        (s * 0.56, s * 0.18),
        (s * 0.28, s * 0.52),
        (s * 0.46, s * 0.52),
        (s * 0.36, s * 0.82),
        (s * 0.72, s * 0.44),
        (s * 0.52, s * 0.44),
        (s * 0.62, s * 0.18),
    ]
    d.polygon(pts, fill=fg + (255,))
    # Inner highlight
    pts2 = [(p[0] + s * 0.02, p[1] + s * 0.03) for p in pts[:4]]
    if len(pts2) >= 3:
        d.polygon(pts2, fill=fg2 + (180,))


def _draw_repair(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🔧 — crossed screwdriver + wrench."""
    w = max(2, int(s * 0.10))
    # Wrench (\): diagonal bar with C-shaped head at top-left
    d.line([(s * 0.32, s * 0.30), (s * 0.74, s * 0.72)], fill=fg + (255,), width=w)
    # Wrench head — open jaw at top-left
    d.polygon([
        (s * 0.18, s * 0.22), (s * 0.36, s * 0.22),
        (s * 0.42, s * 0.30), (s * 0.30, s * 0.42),
        (s * 0.22, s * 0.36),
    ], fill=fg + (255,))
    d.polygon([
        (s * 0.24, s * 0.28), (s * 0.32, s * 0.28),
        (s * 0.34, s * 0.32), (s * 0.30, s * 0.36),
    ], fill=(10, 14, 26, 255))

    # Screwdriver (/): perpendicular bar with handle at bottom-left
    d.line([(s * 0.30, s * 0.74), (s * 0.66, s * 0.34)], fill=fg2 + (255,), width=w)
    # Screwdriver handle — rounded blob
    d.rounded_rectangle(
        (s * 0.18, s * 0.68, s * 0.36, s * 0.86),
        radius=int(s * 0.04),
        fill=fg2 + (255,),
    )
    # Screwdriver tip
    d.polygon([
        (s * 0.62, s * 0.30), (s * 0.74, s * 0.18),
        (s * 0.78, s * 0.22), (s * 0.70, s * 0.36),
    ], fill=fg2 + (255,))


def _draw_security(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🛡 — shield with checkmark hint."""
    pts = [
        (s * 0.5, s * 0.18),
        (s * 0.82, s * 0.32),
        (s * 0.78, s * 0.62),
        (s * 0.5, s * 0.82),
        (s * 0.22, s * 0.62),
        (s * 0.18, s * 0.32),
    ]
    d.polygon(pts, fill=fg + (255,))
    # Checkmark
    d.line(
        [(s * 0.34, s * 0.50), (s * 0.46, s * 0.62), (s * 0.66, s * 0.40)],
        fill=fg2 + (255,), width=max(2, int(s * 0.07)),
    )


def _draw_diagnostics(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """📊 — bar chart with 3 bars + axis."""
    base = s * 0.78
    d.line([(s * 0.18, base), (s * 0.82, base)], fill=fg + (255,), width=max(1, int(s * 0.04)))
    bw = s * 0.14
    heights = [0.36, 0.54, 0.44]
    for i, h in enumerate(heights):
        x = s * (0.22 + i * 0.22)
        top = base - s * h
        c = fg if i % 2 == 0 else fg2
        d.rectangle((x, top, x + bw, base), fill=c + (255,))


def _draw_devtools(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🧰 — code brackets < / >."""
    w = max(2, int(s * 0.08))
    # <
    d.line([(s * 0.40, s * 0.30), (s * 0.22, s * 0.50)], fill=fg + (255,), width=w)
    d.line([(s * 0.22, s * 0.50), (s * 0.40, s * 0.70)], fill=fg + (255,), width=w)
    # /
    d.line([(s * 0.56, s * 0.26), (s * 0.44, s * 0.74)], fill=fg2 + (255,), width=w)
    # >
    d.line([(s * 0.60, s * 0.30), (s * 0.78, s * 0.50)], fill=fg + (255,), width=w)
    d.line([(s * 0.78, s * 0.50), (s * 0.60, s * 0.70)], fill=fg + (255,), width=w)


def _draw_ai(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🧠 — sparkle/star burst (AI accent)."""
    cx, cy = s * 0.5, s * 0.5
    # Big diamond
    pts = [(cx, cy - s * 0.32), (cx + s * 0.16, cy), (cx, cy + s * 0.32), (cx - s * 0.16, cy)]
    d.polygon(pts, fill=fg + (255,))
    # Small diamond bottom-right
    cx2, cy2 = s * 0.74, s * 0.74
    pts2 = [(cx2, cy2 - s * 0.10), (cx2 + s * 0.06, cy2), (cx2, cy2 + s * 0.10), (cx2 - s * 0.06, cy2)]
    d.polygon(pts2, fill=fg2 + (255,))
    # Small diamond top-left
    cx3, cy3 = s * 0.26, s * 0.26
    pts3 = [(cx3, cy3 - s * 0.08), (cx3 + s * 0.05, cy3), (cx3, cy3 + s * 0.08), (cx3 - s * 0.05, cy3)]
    d.polygon(pts3, fill=fg2 + (255,))


def _draw_network(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🌐 — globe with longitude/latitude lines."""
    cx, cy = s * 0.5, s * 0.5
    r = s * 0.30
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=fg + (255,), width=max(2, int(s * 0.06)))
    # Equator
    d.line([(cx - r, cy), (cx + r, cy)], fill=fg2 + (255,), width=max(1, int(s * 0.05)))
    # Vertical meridian (squashed)
    d.ellipse(
        (cx - r * 0.45, cy - r, cx + r * 0.45, cy + r),
        outline=fg2 + (255,), width=max(1, int(s * 0.04)),
    )


def _draw_backup(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """💾 — cloud + down arrow."""
    # Cloud (3 overlapping circles)
    for cx, cy, r in [
        (s * 0.36, s * 0.40, s * 0.13),
        (s * 0.50, s * 0.34, s * 0.16),
        (s * 0.64, s * 0.40, s * 0.13),
    ]:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fg + (255,))
    d.rectangle((s * 0.28, s * 0.40, s * 0.72, s * 0.52), fill=fg + (255,))
    # Down arrow
    d.line([(s * 0.5, s * 0.54), (s * 0.5, s * 0.78)], fill=fg2 + (255,), width=max(2, int(s * 0.07)))
    d.polygon(
        [(s * 0.40, s * 0.70), (s * 0.50, s * 0.84), (s * 0.60, s * 0.70)],
        fill=fg2 + (255,),
    )


def _draw_comms(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """💬 — speech bubble."""
    d.rounded_rectangle(
        (s * 0.16, s * 0.24, s * 0.84, s * 0.66),
        radius=int(s * 0.12),
        fill=fg + (255,),
    )
    # Tail
    d.polygon(
        [(s * 0.30, s * 0.64), (s * 0.30, s * 0.82), (s * 0.46, s * 0.64)],
        fill=fg + (255,),
    )
    # Dots inside
    for cx in [s * 0.35, s * 0.50, s * 0.65]:
        d.ellipse((cx - s * 0.04, s * 0.42, cx + s * 0.04, s * 0.50), fill=fg2 + (255,))


def _draw_multidevice(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """📱 — two stacked phone outlines."""
    # Back phone
    d.rounded_rectangle(
        (s * 0.20, s * 0.18, s * 0.58, s * 0.68),
        radius=int(s * 0.08),
        outline=fg2 + (255,), width=max(2, int(s * 0.05)),
    )
    # Front phone (filled)
    d.rounded_rectangle(
        (s * 0.40, s * 0.30, s * 0.80, s * 0.84),
        radius=int(s * 0.08),
        fill=fg + (255,),
    )
    # Front screen
    d.rounded_rectangle(
        (s * 0.46, s * 0.38, s * 0.74, s * 0.74),
        radius=int(s * 0.04),
        fill=(10, 14, 26, 255),
    )


def _draw_misc(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🎮 — game controller (d-pad + face buttons)."""
    # Body — wider rounded rect
    d.rounded_rectangle(
        (s * 0.12, s * 0.32, s * 0.88, s * 0.72),
        radius=int(s * 0.18),
        fill=fg + (255,),
    )
    # Left d-pad (cross shape)
    cx, cy = s * 0.30, s * 0.52
    bar = s * 0.06
    d.rectangle((cx - bar, cy - s * 0.10, cx + bar, cy + s * 0.10), fill=fg2 + (255,))
    d.rectangle((cx - s * 0.10, cy - bar, cx + s * 0.10, cy + bar), fill=fg2 + (255,))
    # Right face buttons (2 circles diagonal)
    for cx2, cy2 in [(s * 0.62, s * 0.46), (s * 0.74, s * 0.58)]:
        r = s * 0.06
        d.ellipse((cx2 - r, cy2 - r, cx2 + r, cy2 + r), fill=fg2 + (255,))


def _draw_settings(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """⚙ — gear (8-point star approximation)."""
    cx, cy = s * 0.5, s * 0.5
    import math
    teeth = 8
    r_out = s * 0.32
    r_in = s * 0.20
    pts = []
    for i in range(teeth * 2):
        a = (i / (teeth * 2)) * 2 * math.pi
        r = r_out if i % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fg + (255,))
    # Inner hole
    r_hole = s * 0.10
    d.ellipse(
        (cx - r_hole, cy - r_hole, cx + r_hole, cy + r_hole),
        fill=(10, 14, 26, 255),
    )


def _draw_detector(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🔎 — magnifying glass."""
    cx, cy = s * 0.42, s * 0.42
    r = s * 0.22
    d.ellipse(
        (cx - r, cy - r, cx + r, cy + r),
        outline=fg + (255,), width=max(2, int(s * 0.06)),
    )
    d.line(
        [(cx + r * 0.7, cy + r * 0.7), (s * 0.80, s * 0.80)],
        fill=fg2 + (255,), width=max(3, int(s * 0.10)),
    )


def _draw_automation(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🤖 — robot head."""
    # Head
    d.rounded_rectangle(
        (s * 0.22, s * 0.26, s * 0.78, s * 0.72),
        radius=int(s * 0.10),
        fill=fg + (255,),
    )
    # Eyes
    for cx in [s * 0.36, s * 0.64]:
        d.ellipse(
            (cx - s * 0.06, s * 0.40, cx + s * 0.06, s * 0.52),
            fill=fg2 + (255,),
        )
    # Antenna
    d.line(
        [(s * 0.5, s * 0.16), (s * 0.5, s * 0.26)],
        fill=fg2 + (255,), width=max(2, int(s * 0.05)),
    )
    d.ellipse(
        (s * 0.46, s * 0.12, s * 0.54, s * 0.20),
        fill=fg2 + (255,),
    )


def _draw_display(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🖥 — monitor on a stand."""
    d.rounded_rectangle(
        (s * 0.14, s * 0.22, s * 0.86, s * 0.62),
        radius=int(s * 0.06),
        fill=fg + (255,),
    )
    # Screen inset
    d.rounded_rectangle(
        (s * 0.22, s * 0.30, s * 0.78, s * 0.54),
        radius=int(s * 0.02),
        fill=fg2 + (255,),
    )
    # Stand
    d.rectangle((s * 0.44, s * 0.62, s * 0.56, s * 0.72), fill=fg + (255,))
    d.rectangle((s * 0.32, s * 0.72, s * 0.68, s * 0.78), fill=fg + (255,))


def _draw_bootloader(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """🔓 — padlock open."""
    # Shackle (open)
    d.arc(
        (s * 0.30, s * 0.18, s * 0.70, s * 0.50),
        start=180, end=350,
        fill=fg2 + (255,),
        width=max(2, int(s * 0.07)),
    )
    # Body
    d.rounded_rectangle(
        (s * 0.26, s * 0.46, s * 0.74, s * 0.82),
        radius=int(s * 0.06),
        fill=fg + (255,),
    )
    # Keyhole
    cx, cy = s * 0.5, s * 0.60
    d.ellipse((cx - s * 0.05, cy - s * 0.05, cx + s * 0.05, cy + s * 0.05), fill=(10, 14, 26, 255))
    d.rectangle((cx - s * 0.03, cy, cx + s * 0.03, cy + s * 0.12), fill=(10, 14, 26, 255))


def _draw_dashboard(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """📋 — dashboard grid (header + 3 panels)."""
    # Header bar
    d.rounded_rectangle(
        (s * 0.18, s * 0.20, s * 0.82, s * 0.32),
        radius=int(s * 0.03),
        fill=fg + (255,),
    )
    # Big panel left
    d.rounded_rectangle(
        (s * 0.18, s * 0.38, s * 0.50, s * 0.80),
        radius=int(s * 0.03),
        fill=fg2 + (255,),
    )
    # Two small panels right
    d.rounded_rectangle(
        (s * 0.54, s * 0.38, s * 0.82, s * 0.56),
        radius=int(s * 0.03),
        fill=fg + (255,),
    )
    d.rounded_rectangle(
        (s * 0.54, s * 0.62, s * 0.82, s * 0.80),
        radius=int(s * 0.03),
        fill=fg + (255,),
    )


def _draw_generic(d: ImageDraw.ImageDraw, s: int, fg, fg2):
    """Fallback — single centred dot."""
    cx, cy = s * 0.5, s * 0.5
    r = s * 0.18
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fg + (255,))


DRAWERS = {
    "files": _draw_files, "apps": _draw_apps, "flash": _draw_flash,
    "repair": _draw_repair, "security": _draw_security,
    "diagnostics": _draw_diagnostics, "devtools": _draw_devtools,
    "ai": _draw_ai, "network": _draw_network, "backup": _draw_backup,
    "comms": _draw_comms, "multidevice": _draw_multidevice,
    "misc": _draw_misc, "settings": _draw_settings,
    "detector": _draw_detector, "automation": _draw_automation,
    "display": _draw_display, "bootloader": _draw_bootloader,
    "dashboard": _draw_dashboard, "generic": _draw_generic,
}


def render(category: str, size: int) -> Image.Image:
    if category not in DRAWERS:
        raise ValueError(f"unknown category: {category}")
    fg, fg2 = PALETTE[category]
    bg = _bg(size)
    d = ImageDraw.Draw(bg)
    DRAWERS[category](d, size, fg, fg2)
    return bg


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--size", type=int, default=24, help="base icon size (default 24)")
    ap.add_argument("--only", help="comma-separated category subset")
    args = ap.parse_args(argv[1:])

    cats = args.only.split(",") if args.only else CATEGORIES
    OUT.mkdir(parents=True, exist_ok=True)

    print(f"  [>>] Rendering {len(cats)} tab icons at {args.size}px (+{args.size * 2}px @2x) into {OUT.relative_to(ROOT)}/")
    for cat in cats:
        if cat not in DRAWERS:
            print(f"  [!]  Skip unknown: {cat}")
            continue
        for scale, suffix in [(1, ""), (2, "@2x")]:
            size = args.size * scale
            img = render(cat, size)
            path = OUT / f"{cat}{suffix}.png"
            img.save(path, "PNG")
        print(f"       {cat}.png ({args.size}×{args.size}) + @2x")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
