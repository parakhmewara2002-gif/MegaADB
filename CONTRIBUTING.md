# Contributing to MegaADB

Thanks for thinking about contributing! MegaADB is an open-source Android
device-management toolkit built by [UGGAMER](https://github.com/Tecno2P)
and the community. This guide covers how to file good bug reports, what
contributions are welcome, and how the codebase is laid out so you can
find your way around quickly.

## Ways to help

| Kind of help | Where it goes |
|---|---|
| 🐛 Bug report | [Issues](https://github.com/Tecno2P/megaadb/issues/new?template=bug_report.yml) |
| 💡 Feature idea | [Issues](https://github.com/Tecno2P/megaadb/issues/new?template=feature_request.yml) |
| 🔧 Patch / Pull Request | See "Sending a PR" below |
| 📚 Docs / translations | PR to `README.md`, `docs/`, or a new `README.<lang>.md` |
| 🧪 Device testing | Comment on issues you have repro hardware for |

## What we **won't** accept

- Tracking / stalkerware / unconsented surveillance features (the
  Anti-Stalkerware tab is defensive and stays defensive).
- Features that bypass payment / DRM on apps you don't own.
- Anything that hard-codes user credentials or telemetry.
- Code that calls `eval()` / `exec()` on remote-fetched strings.

## Codebase layout

```
mega/
├── MegaADB_V7_ULTRA_PRO.py   # thin entry point (~1.3k lines)
├── src/megaadb/              # main package
│   ├── config.py             # colors, fonts, paths, ADB_PATH
│   ├── logging_setup.py
│   ├── deps.py               # auto pip-install for optional libs
│   ├── ai/core.py            # multi-provider AI (Anthropic, OpenAI, ...)
│   ├── ui/{widgets,theme,adb_core,tools}.py   # shared GUI helpers
│   ├── autofix.py            # global try/except wrapper + recipes
│   ├── state.py              # config / chat history / nicknames
│   └── tabs/                 # 91 tab mixins (one file per tab)
├── tests/                    # pytest suite (smoke + helpers)
├── .github/workflows/        # CI (ci.yml) + release pipeline (release.yml)
├── build_helper.py           # PyInstaller .spec generator
├── MegaADB.spec              # static PyInstaller spec (fallback)
├── scripts/build_appimage.sh # Linux AppImage builder
└── Makefile                  # dev shortcuts
```

The `MegaADB` class inherits from all the tab mixins via Python's MRO.
A new feature goes in a new file under `src/megaadb/tabs/<name>.py` and
gets wired into `MegaADB_V7_ULTRA_PRO.py` in three places: the import,
the ImportError fallback stub, and the bases tuple.

## Local setup

```bash
git clone https://github.com/Tecno2P/megaadb
cd megaadb

# install runtime + dev deps
make deps-dev          # = pip install -e ".[dev]"

# run the GUI
make run

# fast syntax check
make compile

# tests
make test

# linter (matches CI)
make lint
```

You'll need Python 3.8+ with Tkinter (`sudo apt install python3-tk` on
Debian/Ubuntu) and a working display server.

## Sending a PR

1. Fork → branch off `main` (`git checkout -b feat/my-feature`).
2. Keep commits small. The repo uses Conventional Commits:
   - `feat(<area>): add ...`
   - `fix(<area>): handle ...`
   - `refactor(<area>): ...`
   - `docs:`, `test:`, `ci:`, `chore:`
3. Run `make compile && make test && make lint` before pushing.
4. Open a PR against `main`. The PR template will ask for:
   - what the change does
   - how to test it
   - whether it touches sensitive paths (flashing, root, AI keys)
5. The CI workflow runs pytest on Linux/macOS/Windows + ruff lint.
   Both must pass before review.

## Adding a new tab mixin

There's a recipe in `PHASE_2B_TODO.md` ("Extraction recipe"). The short
version:

```python
# src/megaadb/tabs/my_tab.py
from __future__ import annotations
from typing import TYPE_CHECKING

from megaadb.tabs._base import TabMixinBase
from megaadb.config import BG, GREEN, FONT

if TYPE_CHECKING:  # pragma: no cover
    pass


class MyTabMixin(TabMixinBase):
    def _tab_mytab(self, parent):
        ...
```

Then in `MegaADB_V7_ULTRA_PRO.py`:

```python
# 1. import (inside the existing try block)
from megaadb.tabs.my_tab import MyTabMixin

# 2. fallback stub (inside the except ImportError block)
class MyTabMixin: pass

# 3. add to bases tuple of MegaADB class
class MegaADB(..., MyTabMixin, ...):
    ...
```

And in `MegaADB.__init__._build_ui()`:

```python
self._add_lazy_tab("🆕 My Tab", self._tab_mytab)
```

## Reporting security issues

Don't open a public issue for a security vulnerability — see
[`SECURITY.md`](SECURITY.md) for the disclosure flow.

## Code of conduct

By participating you agree to the [Code of Conduct](CODE_OF_CONDUCT.md).
Short version: be kind, no harassment, no political flame wars in
issues/PRs.

## License

By contributing you agree that your code will be released under the
[MIT License](LICENSE) that covers the rest of MegaADB.
