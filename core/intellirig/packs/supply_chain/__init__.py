# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The supply-chain pack: pinned scanners, a release scan that gates, and a
dependency report that never does."""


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
