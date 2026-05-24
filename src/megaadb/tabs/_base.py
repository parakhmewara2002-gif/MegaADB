"""Base class for tab mixins.

All tab modules under megaadb.tabs.* define a mixin class inheriting from
TabMixinBase. The mixins are added to the MegaADB class's bases tuple so
all extracted tab methods become methods of MegaADB at class-construction
time.

Why mixins? The tab methods reference dozens of `self._adb`, `self._btn`,
`self._log_widget`, `self.nb` etc. defined on the MegaADB class. Mixins
let us split the code across files without breaking that — Python's MRO
resolves attribute lookups normally.

Type hints:
    To keep IDEs happy when mixin methods reference MegaADB attributes,
    each mixin file uses:

        from typing import TYPE_CHECKING
        if TYPE_CHECKING:
            from MegaADB_V7_ULTRA_PRO import MegaADB

    This avoids runtime circular imports.
"""

from __future__ import annotations


class TabMixinBase:
    """Marker base class for all tab mixins.

    Provides no functionality; just lets `isinstance(x, TabMixinBase)`
    work and gives IDEs a known ancestor.
    """

    pass
