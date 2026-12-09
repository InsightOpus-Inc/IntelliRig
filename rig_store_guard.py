# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""A pytest plugin: a test session never changes a committed store (H-17, decision 12).

A test runs against a scratch repository, never this one. So a session that
leaves a committed file under rig/records/ or rig/memory.md changed has written
to the real record, and the session fails naming the store. The root conftest
loads this plugin; `RIG_STORE_GUARD_ROOT` points it at another repository (its
own test does).
"""
import hashlib
import os
import subprocess
from pathlib import Path

STORES = ("rig/records", "rig/memory.md")


def committed_stores(root: Path) -> dict:
    """{path: sha256} of each file git tracks under the stores."""
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *STORES], capture_output=True,
                       stdin=subprocess.DEVNULL)
    out = {}
    for rel in (p for p in r.stdout.decode("utf-8", "replace").split("\0") if p):
        path = root / rel
        out[rel] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    return out


def _guard_root() -> Path:
    return Path(os.environ.get("RIG_STORE_GUARD_ROOT") or Path(__file__).resolve().parent)


def pytest_sessionstart(session):
    session.config._rig_stores = committed_stores(_guard_root())


def pytest_sessionfinish(session, exitstatus):
    before = getattr(session.config, "_rig_stores", None)
    if before is None:
        return
    after = committed_stores(_guard_root())
    changed = sorted(p for p in set(before) | set(after) if before.get(p) != after.get(p))
    if changed:
        session.config._rig_changed = changed
        session.exitstatus = 1


def pytest_terminal_summary(terminalreporter):
    changed = getattr(terminalreporter.config, "_rig_changed", None)
    if changed:
        terminalreporter.write_line(
            f"FAILED: a test changed a committed store: {', '.join(changed)}. Tests run against a scratch "
            "repository; restore the file (git checkout -- <path>) and find the test that wrote it", red=True)
