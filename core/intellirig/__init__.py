# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""intellirig core: the small set of harness tools every bootstrapped project gets.

Each module declares itself in a RIG dict (scope, block, role, summary) so a
registry can be generated from the code rather than written by hand.
"""

__version__ = "0.18.1"


def _utf8_streams() -> None:
    """Print UTF-8 on every platform. A Windows console defaults to a legacy
    code page, where printing one character outside it raises, and a gate
    that raises while reporting reads as a gate that failed."""
    import sys
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


_utf8_streams()
