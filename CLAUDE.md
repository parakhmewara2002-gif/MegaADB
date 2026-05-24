# MegaADB — Claude project context

> This file is read automatically by Claude Code at the start of every
> session. It explains the project so a new Claude can pick up work
> without prior conversation context.

## Project at a glance

**MegaADB Ultra Pro** — single-file Tkinter GUI that wraps ADB / fastboot
for Android device management. Started as ~14k lines, grew to ~28k lines
with 47 new feature tabs added in v7.1-v7.17. Currently mid-refactor to
modular package layout.

**Author**: UGGAMER
**License**: MIT (see LICENSE)
**Current version**: 7.18.0 (see CHANGELOG.md)
**Platforms**: Windows / Linux / macOS (Tkinter on all 3)

## Repository layout

```
/home/xczer/mega/
├── MegaADB_V7_ULTRA_PRO.py    ← MAIN FILE (25k lines, shrinking)
├── MegaADB_V7_ULTRA_PRO.py.backup  ← original 14.5k pre-refactor (gitignored)
├── README.md                   ← user-facing docs (all 47+ tabs catalogued)
├── CHANGELOG.md                ← version history v7.0 → v7.17
├── LICENSE                     ← MIT + third-party tool notices
├── requirements.txt            ← pinned Python deps
├── pyproject.toml              ← PEP 621 metadata + tool config
├── CLAUDE.md                   ← THIS FILE
├── PHASE_2B_TODO.md            ← extraction recipe + remaining tab list
├── Run_MegaADB_V7_ULTRA.bat    ← Windows launcher
├── run_megaadb.sh              ← Linux/mac launcher
└── src/megaadb/                ← PACKAGE (Phase 2A foundation + 2B tabs)
    ├── __init__.py             ← re-exports public API
    ├── __main__.py             ← `python -m megaadb` entry
    ├── config.py               ← colors, fonts, paths, NO_WINDOW
    ├── logging_setup.py        ← rotating file logger + global excepthook
    ├── deps.py                 ← auto-install pip deps
    ├── core/
    │   ├── __init__.py
    │   └── usb_db.py           ← USB VID:PID database
    ├── ui/                     ← (stub for Phase 2C widget helpers)
    └── tabs/                   ← 91 extracted tab mixin classes ✅
        ├── _base.py            ← TabMixinBase marker class
        ├── tutorial.py
        ├── display_lab.py
        └── ... 61 more tab files
```

## Architecture & patterns

### Mixin pattern (Phase 2B)
Tab methods live in `src/megaadb/tabs/<name>.py` as mixin classes.
The `MegaADB` class inherits from all of them via multiple inheritance:

```python
class MegaADB(
    TutorialTabMixin,
    DisplayLabTabMixin,
    # ... 20 more mixins ...
):
    def __init__(self, root): ...
```

Tab methods freely call `self._adb`, `self._btn`, `self._log_widget`,
`self.nb`, `self.root` — all defined on `MegaADB`. Python MRO resolves
attribute lookups transparently.

### Fallback pattern
The main file uses `try/except ImportError` so the legacy script still
runs even if `src/megaadb/` is missing (empty stub classes are used as
fallbacks). This means edits to either location won't break the other.

### Coding conventions in mixin files
- Use `from megaadb.config import BG, GREEN, ...` (NOT inline color hex)
- Use `NO_WINDOW` (NOT `_NO_WINDOW` — the old underscore alias is
  deprecated; `config.py` still exports `_NO_WINDOW` for back-compat)
- Replace `import re as _re` with module-level `import re`
- Replace `os.path.dirname(os.path.abspath(__file__))` with a
  `_project_root()` helper (file lives in package, not next to script)
- Add `from typing import TYPE_CHECKING` block at top for IDE hints
- Each mixin class extends `TabMixinBase`

## Current phase status

| Phase | Status | Progress |
|---|---|---|
| Features (47 tabs) | ✅ done | 100% |
| Phase 1 — Hygiene (git/license/docs/logging) | ✅ done | 100% |
| Phase 2A — Foundation extract (6 modules) | ✅ done | 100% |
| Phase 2B — Tab mixin extraction | ✅ done | **91 / 91 (100%)** |
| Phase 2C — Helper extract (`_btn`, `_log_widget`, `_adb`, ...) | ✅ done | **8 sub-mixins; main = 1,353 lines (−95% from 28,164)** |
| Phase 2C — Helper extract (`_btn`, `_log_widget`, `_adb`) | ⏳ pending | 0% |
| Phase 3 — Tests + CI (pytest + GitHub Actions) | ✅ done | 100% |
| Phase 4 — Distribution (.exe / AppImage / .app / wheel + release CI) | ✅ done | 100% |
| Phase 5 — Polish (logo, CONTRIBUTING/SECURITY/CoC, templates, landing) | ✅ done | 100% |

## How to continue Phase 2B in this session

1. **Read `PHASE_2B_TODO.md`** — has the full recipe + remaining 68 tab
   list + suggested batch order + special cases.
2. Pick the next batch of 4-6 tabs (see "Suggested extraction order").
3. For each tab: read code → write mixin file → bulk-delete from main →
   bulk-update imports → compile check → commit.
4. The user prefers small chunks per batch (5 tabs) with a commit between,
   not 20 tabs in one giant commit.

## Build / test commands

```bash
# Compile-check the main file (catches syntax errors)
python3 -m py_compile MegaADB_V7_ULTRA_PRO.py

# Compile-check all extracted mixins
python3 -m py_compile src/megaadb/tabs/*.py

# Line counts
wc -l MegaADB_V7_ULTRA_PRO.py src/megaadb/tabs/*.py

# Find tab boundaries
grep -n "^    def _tab_" MegaADB_V7_ULTRA_PRO.py

# Verify package imports (needs tkinter installed)
python3 -c "import sys; sys.path.insert(0, 'src'); import megaadb; print(megaadb.__version__)"

# Run the app (needs tkinter + display)
python3 MegaADB_V7_ULTRA_PRO.py
```

## User communication preferences

- The user (UGGAMER) writes in **Hinglish** (Hindi + English mix).
  Respond in Hinglish to match. Use simple words.
- The user is **not a professional developer** — explain technical
  things in simple terms. Don't dump jargon.
- The user wants **fast progress** but also **honest scope estimates**.
  If something can't fit in one session, say so clearly.
- The user prefers **small commits** (one batch at a time) and
  **compile-pass discipline** (check `python3 -m py_compile` after edits).

## Things NOT to do

- ❌ Don't add tracking / stalkerware / SS7-attack / non-consensual
  surveillance features. The user has asked for these — refuse politely.
  Stalkerware **detector** (defensive) is OK and already implemented.
- ❌ Don't break the fallback pattern. Mixins must have empty-stub
  fallback in the `except ImportError` block of main file.
- ❌ Don't add features in the main file during refactor — every new
  feature must go into `src/megaadb/tabs/`.
- ❌ Don't delete the `.backup` file (it's the v7.0 baseline before
  any of this session's work).
- ❌ Don't push to GitHub without the user explicitly providing
  username + repo + asking to push. They haven't given that yet.

## External tools the app invokes

These are NOT bundled — users install separately (via 🚀 Auto Setup tab):

- **adb / fastboot** — Google platform-tools (auto-downloadable)
- **scrcpy** — screen mirror
- **Heimdall** — Samsung Download Mode
- **edlclient** / **mtkclient** — Qualcomm EDL / MediaTek BROM
- **rclone** — Cloud sync
- **DroidCam** — Phone camera as PC webcam
- **whisper + pyaudio + pyttsx3** — Voice features
- **ClamAV / Defender / etc.** — PC AntiVirus integration

## Git commit message convention

```
refactor(phase-2B): extract <name> tab (<N> of 91 — <PCT>%)

<optional body>
```

Other types: `chore` (docs/build/deps), `feat` (new functionality),
`fix` (bug), `docs` (docs only), `test`, `ci`.

## Known issues / quirks

- The `tabs/__init__.py` is intentionally empty (mixins are imported
  by main file, not by package re-export).
- Some mixin files use `import sys` + `getattr(sys.modules.get("__main__"))`
  trick to locate the main script's directory for state files. This is
  needed because `__file__` of the mixin module points to `src/megaadb/tabs/`
  not the project root.
- `setup_logging()` is idempotent — safe to call multiple times.
- The fallback `_auto_install_deps` inside main file IS used when the
  package fails to import — keep it functional, don't delete.

---

**Phase 2B COMPLETE** as of 2026-05-24 — all 91 tabs extracted. Main file: 28,164 → 4,828 lines (−83%). Ready for Phase 2C (shared helper extract).
**Phase 2C/3/4 COMPLETE** as of 2026-05-24 — main file 1,353 lines (−95%); pytest + ruff + GitHub Actions CI live; PyInstaller spec + `build_helper.py` + AppImage script + `release.yml` (Windows .exe / Linux AppImage / macOS .app / wheel) ready for tag-triggered builds.
**Phase 5 COMPLETE** as of 2026-05-24 — CONTRIBUTING.md, SECURITY.md, CODE_OF_CONDUCT.md, GitHub issue/PR templates, cyberpunk logo (SVG + Pillow renderer → PNG/.ico/.icns), GitHub Pages landing site (`docs/index.html` + auto-deploy `pages.yml`), README banner. Refactor narrative shipped in CHANGELOG.md `[Unreleased]` ready for v7.18.0 tag.
**Last updated**: 2026-05-24.
