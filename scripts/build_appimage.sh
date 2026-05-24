#!/usr/bin/env bash
# Build a single-file Linux AppImage for MegaADB.
#
# Uses appimagetool (downloaded on first run) + the PyInstaller onedir
# build as the AppDir payload. Produces dist/MegaADB-x86_64.AppImage.
#
# Usage:
#   scripts/build_appimage.sh [BUILD_NAME]
#
set -euo pipefail

NAME="${1:-MegaADB_V7_K3AI_UGGAMER}"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ "$(uname -s)" != "Linux" ]]; then
    echo "[!] AppImage builds only run on Linux."
    exit 2
fi

ARCH="${ARCH:-$(uname -m)}"
DIST="$ROOT/dist"
APPDIR="$DIST/AppDir"
TOOL="$ROOT/build_temp/appimagetool-${ARCH}.AppImage"

mkdir -p "$DIST" "$ROOT/build_temp"

echo "[>>] Building onedir PyInstaller bundle..."
python3 "$ROOT/build_helper.py" "$NAME" --onedir

if [[ ! -d "$DIST/$NAME" ]]; then
    echo "[!] onedir build missing: $DIST/$NAME"
    exit 1
fi

echo "[>>] Assembling AppDir..."
rm -rf "$APPDIR"
mkdir -p "$APPDIR/usr/bin"
cp -r "$DIST/$NAME"/* "$APPDIR/usr/bin/"

# AppRun shim
cat > "$APPDIR/AppRun" <<'EOF'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
export PATH="$HERE/usr/bin:$PATH"
exec "$HERE/usr/bin/MegaADB_V7_K3AI_UGGAMER" "$@"
EOF
chmod +x "$APPDIR/AppRun"

# .desktop entry
cat > "$APPDIR/megaadb.desktop" <<EOF
[Desktop Entry]
Name=MegaADB V7 ULTRA PRO
Comment=Universal Android device management toolkit
Exec=AppRun
Icon=megaadb
Terminal=false
Type=Application
Categories=Utility;System;Development;
EOF

# Placeholder icon (1x1 PNG) — replaced by real logo in Phase 5
if [[ ! -f "$APPDIR/megaadb.png" ]]; then
    printf '\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xfa\xcf\x00\x00\x00\x02\x00\x01H\xaf\xa4q\x00\x00\x00\x00IEND\xaeB`\x82' \
        > "$APPDIR/megaadb.png"
fi

if [[ ! -x "$TOOL" ]]; then
    echo "[>>] Downloading appimagetool..."
    URL="https://github.com/AppImage/AppImageKit/releases/download/continuous/appimagetool-${ARCH}.AppImage"
    if command -v curl &>/dev/null; then
        curl -sSL "$URL" -o "$TOOL"
    else
        wget -q "$URL" -O "$TOOL"
    fi
    chmod +x "$TOOL"
fi

OUTPUT="$DIST/MegaADB-${ARCH}.AppImage"
echo "[>>] Running appimagetool..."
# --appimage-extract-and-run avoids needing FUSE in CI containers.
ARCH="$ARCH" "$TOOL" --appimage-extract-and-run "$APPDIR" "$OUTPUT"

echo "[OK] AppImage built: $OUTPUT"
