#!/usr/bin/env python3
"""Render the MegaADB logo into every icon format the build pipeline needs.

Outputs (into assets/):
  • logo_16.png, logo_32.png, ... logo_1024.png   (raw raster sizes)
  • megaadb.ico                                   (Windows multi-size)
  • megaadb.iconset/  + megaadb.icns              (macOS, if iconutil avail)

The logo is drawn programmatically with Pillow so we don't pull in
cairosvg / inkscape just to render the SVG. The visual matches
`assets/logo.svg` closely (cyberpunk gradient "M" on a rounded panel
with a USB plug + wordmark).

Usage:
    python scripts/build_icons.py
    python scripts/build_icons.py --sizes 64,256          # subset
    python scripts/build_icons.py --no-ico --no-icns      # PNG only

Requires: Pillow (pip install Pillow). iconutil is bundled with macOS;
on Linux/Windows the .icns step is skipped automatically.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.stderr.write("Pillow not installed. Run: pip install Pillow\n")
    sys.exit(1)

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "assets"

DEFAULT_SIZES = [16, 32, 48, 64, 128, 256, 512, 1024]
ICO_SIZES = [16, 32, 48, 64, 128, 256]

# Colour palette (matches assets/logo.svg)
BG_TOP = (10, 14, 26)
BG_BOTTOM = (26, 14, 42)
RING = (169, 96, 238, 64)
M_GRAD = [(0, 240, 255), (169, 96, 238), (255, 60, 172)]
USB_TOP = (0, 255, 136)
USB_BOTTOM = (0, 184, 96)
TEXT = (255, 255, 255)


def gradient_rect(size: int, top: tuple, bottom: tuple) -> Image.Image:
    """Vertical gradient background, base[size]² RGB."""
    img = Image.new("RGB", (size, size), top)
    for y in range(size):
        t = y / max(1, size - 1)
        r = int(top[0] * (1 - t) + bottom[0] * t)
        g = int(top[1] * (1 - t) + bottom[1] * t)
        b = int(top[2] * (1 - t) + bottom[2] * t)
        ImageDraw.Draw(img).line([(0, y), (size, y)], fill=(r, g, b))
    return img


def rounded_mask(size: int, radius: int) -> Image.Image:
    """Alpha mask for a rounded square."""
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return m


def gradient_stroke(draw: ImageDraw.ImageDraw, points: list[tuple[int, int]],
                    width: int, palette: list[tuple]) -> None:
    """Stroke a polyline with a 3-stop colour gradient along the path."""
    if len(points) < 2:
        return
    # Pre-compute cumulative length so colour is parameterised by t.
    lengths = [0.0]
    for i in range(1, len(points)):
        dx = points[i][0] - points[i - 1][0]
        dy = points[i][1] - points[i - 1][1]
        lengths.append(lengths[-1] + (dx * dx + dy * dy) ** 0.5)
    total = lengths[-1] or 1.0

    # Walk each segment in tiny steps; pick colour by t along the full path.
    for i in range(1, len(points)):
        x0, y0 = points[i - 1]
        x1, y1 = points[i]
        steps = max(2, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5))
        for s in range(steps + 1):
            u = s / steps
            x = x0 + (x1 - x0) * u
            y = y0 + (y1 - y0) * u
            t = (lengths[i - 1] + (lengths[i] - lengths[i - 1]) * u) / total
            colour = _gradient_colour(t, palette)
            draw.ellipse(
                (x - width // 2, y - width // 2, x + width // 2, y + width // 2),
                fill=colour + (255,),
            )


def _gradient_colour(t: float, palette: list[tuple]) -> tuple[int, int, int]:
    if t <= 0:
        return palette[0]
    if t >= 1:
        return palette[-1]
    seg = t * (len(palette) - 1)
    i = int(seg)
    f = seg - i
    a = palette[i]
    b = palette[i + 1]
    return (
        int(a[0] * (1 - f) + b[0] * f),
        int(a[1] * (1 - f) + b[1] * f),
        int(a[2] * (1 - f) + b[2] * f),
    )


def _font(size: int) -> "ImageFont.ImageFont":
    """Try to find a bold system font; fall back to PIL default."""
    candidates = [
        # macOS
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        # Linux (Debian/Ubuntu)
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        # Windows
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ]
    for path in candidates:
        if Path(path).is_file():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def render_logo(size: int) -> Image.Image:
    """Render the logo at `size`×`size`. Returns an RGBA Image."""
    s = size
    # Background gradient inside a rounded mask
    bg = gradient_rect(s, BG_TOP, BG_BOTTOM).convert("RGBA")
    mask = rounded_mask(s, int(s * 0.19))
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    canvas.paste(bg, (0, 0), mask)

    draw = ImageDraw.Draw(canvas)

    # Inner glow ring
    ring_inset = int(s * 0.062)
    ring_w = max(1, int(s * 0.004))
    draw.rounded_rectangle(
        (ring_inset, ring_inset, s - ring_inset - 1, s - ring_inset - 1),
        radius=int(s * 0.164),
        outline=RING,
        width=ring_w,
    )

    # The big "M"
    # Coordinates in 512-space, scaled to current size.
    def pt(x: float, y: float) -> tuple[int, int]:
        return (int(x * s / 512), int(y * s / 512))

    m_pts = [pt(120, 380), pt(120, 150), pt(256, 300), pt(392, 150), pt(392, 380)]
    stroke = max(2, int(s * 0.078))
    gradient_stroke(draw, m_pts, stroke, M_GRAD)

    # USB plug at top
    u_x, u_y = pt(216, 60)
    u_w = int(80 * s / 512)
    u_h = int(36 * s / 512)
    draw.rounded_rectangle(
        (u_x, u_y, u_x + u_w, u_y + u_h),
        radius=max(1, int(6 * s / 512)),
        fill=USB_TOP,
    )
    # Pins
    pin_y = u_y + u_h
    for offset, width, height in [(14, 14, 22), (32, 16, 34), (52, 14, 22)]:
        px = u_x + int(offset * s / 512)
        pw = max(1, int(width * s / 512))
        ph = max(1, int(height * s / 512))
        draw.rectangle((px, pin_y, px + pw, pin_y + ph), fill=USB_BOTTOM)

    # Wordmark — only legible above ~64px; skip for very small icons.
    if s >= 64:
        font_size = max(8, int(s * 0.086))
        font = _font(font_size)
        text = "MEGA ADB"
        try:
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
        except AttributeError:  # very old PIL
            tw, th = draw.textsize(text, font=font)
        tx = (s - tw) // 2
        ty = int(s * 0.85)
        draw.text((tx, ty), text, fill=TEXT, font=font)

    return canvas


def write_png(size: int) -> Path:
    img = render_logo(size)
    out = OUT / f"logo_{size}.png"
    img.save(out, "PNG")
    return out


def write_ico(sizes: list[int]) -> Path:
    """Multi-size Windows .ico."""
    imgs = [render_logo(s) for s in sizes]
    out = OUT / "megaadb.ico"
    imgs[0].save(out, format="ICO", sizes=[(s, s) for s in sizes], append_images=imgs[1:])
    return out


def write_icns() -> Path | None:
    """macOS .icns via iconutil (skipped on non-mac)."""
    if not shutil.which("iconutil"):
        print("  [i]  iconutil not found — skipping .icns (run on macOS to build)")
        return None
    iconset = OUT / "megaadb.iconset"
    iconset.mkdir(exist_ok=True)
    # Apple wants 16,32,128,256,512 plus @2x variants
    pairs = [(16, "16x16"), (32, "16x16@2x"), (32, "32x32"), (64, "32x32@2x"),
             (128, "128x128"), (256, "128x128@2x"), (256, "256x256"),
             (512, "256x256@2x"), (512, "512x512"), (1024, "512x512@2x")]
    for size, name in pairs:
        render_logo(size).save(iconset / f"icon_{name}.png", "PNG")
    out = OUT / "megaadb.icns"
    rc = subprocess.call(["iconutil", "-c", "icns", str(iconset), "-o", str(out)])
    if rc != 0:
        print(f"  [!]  iconutil failed (rc={rc})")
        return None
    return out


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--sizes", help="comma-separated PNG sizes (default: all standard sizes)")
    ap.add_argument("--no-ico", action="store_true", help="skip Windows .ico generation")
    ap.add_argument("--no-icns", action="store_true", help="skip macOS .icns generation")
    args = ap.parse_args(argv[1:])

    OUT.mkdir(exist_ok=True)
    sizes = ([int(s) for s in args.sizes.split(",")] if args.sizes else DEFAULT_SIZES)

    print(f"  [>>] Rendering {len(sizes)} PNG sizes into {OUT}/")
    for s in sizes:
        path = write_png(s)
        print(f"       {path.relative_to(ROOT)}  ({s}×{s})")

    if not args.no_ico:
        ico_sizes = [s for s in ICO_SIZES if s in set(sizes) | set(DEFAULT_SIZES)]
        path = write_ico(ico_sizes)
        print(f"  [OK] Windows icon: {path.relative_to(ROOT)}  ({','.join(str(s) for s in ico_sizes)})")

    if not args.no_icns:
        path = write_icns()
        if path:
            print(f"  [OK] macOS icon:   {path.relative_to(ROOT)}")

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
