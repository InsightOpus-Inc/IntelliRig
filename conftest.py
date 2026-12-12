"""Shards for this repository's own suite.

A release commit runs the whole suite inside the hook. The gate runner starts
it several times at once, each with `RIG_SHARD=i/N`, and this hook gives each
start its share: a test belongs to the shard its id hashes to, so every test
is in exactly one shard and a new test needs no bookkeeping. With the
variable unset, everything runs.

Every session also runs the store guard (`rig_store_guard.py`, H-17, decision
12): a session that changes a committed store fails, naming it.

Every session starts without IntelliRig's own variables (H-21, decision 2):
each `RIG_` variable but `RIG_SHARD` is removed from the environment before a
test runs, so one set in a person's shell or by the process that started the
suite (`RIG_FULL`, `RIG_CI`) never reaches the projects the tests build. A
test that needs one sets it itself.
"""
import os
import zlib

pytest_plugins = ["rig_store_guard"]

KEEP = ("RIG_SHARD",)


def pytest_configure(config):
    for name in [k for k in os.environ if k.startswith("RIG_") and k not in KEEP]:
        del os.environ[name]


def shard_of(nodeid: str, n: int) -> int:
    """1-based, stable across machines and Python versions."""
    return zlib.crc32(nodeid.replace("\\", "/").encode("utf-8")) % n + 1


def pytest_collection_modifyitems(config, items):
    spec = os.environ.get("RIG_SHARD", "")
    if "/" not in spec:
        return
    i, n = (int(x) for x in spec.split("/", 1))
    keep, drop = [], []
    for item in items:
        (keep if shard_of(item.nodeid, n) == i else drop).append(item)
    if drop:
        config.hook.pytest_deselected(items=drop)
        items[:] = keep
