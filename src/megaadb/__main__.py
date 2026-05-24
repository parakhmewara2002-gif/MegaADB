"""Entry point for `python -m megaadb`.

Currently a thin shim that imports and runs the legacy entry-point script.
Phase 2B will move the MegaADB class itself into this package.
"""

from __future__ import annotations

import os
import sys


def main() -> None:
    """Launch MegaADB Tk application."""
    # Find the legacy main script. It sits next to the src/ directory.
    # Layout:
    #   <project>/
    #     MegaADB_V7_ULTRA_PRO.py   ← legacy
    #     src/megaadb/__main__.py   ← this file
    here = os.path.dirname(os.path.abspath(__file__))   # .../src/megaadb
    project_root = os.path.dirname(os.path.dirname(here))  # .../<project>
    legacy = os.path.join(project_root, "MegaADB_V7_ULTRA_PRO.py")

    if not os.path.isfile(legacy):
        sys.stderr.write(
            "❌ MegaADB_V7_ULTRA_PRO.py not found.\n"
            f"   Expected at: {legacy}\n"
            "   Phase 2B will move the app into the package; for now the\n"
            "   legacy script must be present alongside src/.\n"
        )
        sys.exit(1)

    # Make sure the script's directory is on path so `from megaadb import ...`
    # works inside it.
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

    # Run the legacy script under its own __name__ == "__main__" semantics.
    import runpy
    runpy.run_path(legacy, run_name="__main__")


if __name__ == "__main__":
    main()
