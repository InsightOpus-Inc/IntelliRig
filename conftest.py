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
test that needs one sets it itself. `GITHUB_TOKEN`, `GH_TOKEN` and
`GITHUB_REPOSITORY` are removed too (H-25), so no test reaches GitHub.
`RIG_COMMAND_DIR` is then set to `-` (H-30), so no test starts or retires a
copy of `rig` that this machine holds.

Every session also runs git with a neutral global configuration (H-22,
decision 2): `GIT_CONFIG_GLOBAL` names a file in a temporary folder holding
only the person's git name and email (a neutral pair when they have none) and
empty ignore and attributes files, so the rest of the person's own
`~/.gitconfig` and their `~/.config/git/ignore` never change what a test sees,
as they do not on CI. The system configuration is left alone. A test that
needs its own global configuration sets `GIT_CONFIG_GLOBAL` itself.

Every session also has the folder of the Python that runs it first on PATH
(H-40, decision 10), so the suite may be started from an environment that is
not activated. A hook under test finds Python by PATH, as in production, and
with the environment's folder first it finds the Python that has what the
suite installed. An outside run started that way found the machine's own
Python, which lacked PyYAML. Where that folder holds no `python3` (Windows), a
working `python3` elsewhere on PATH is still what such a hook tries first.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

pytest_plugins = ["rig_store_guard"]

KEEP = ("RIG_SHARD",)
GITHUB_VARS = ("GITHUB_TOKEN", "GH_TOKEN", "GITHUB_REPOSITORY")
GIT_GLOBAL = {"name": "intellirig-test", "email": "test@users.noreply.github.com"}
_neutral: list[Path] = []


def _own_identity() -> dict:
    """The person's git name and email, when their global configuration has them. An identity hides no
    failure, and `rig gates --ci` judges with the person's own configuration (it drops `GIT_CONFIG_*`), so
    the suite and a judgment inside it must agree on who approved a plan."""
    out = {}
    for key in ("name", "email"):
        r = subprocess.run(["git", "config", "--global", f"user.{key}"], capture_output=True, text=True,
                           stdin=subprocess.DEVNULL)
        if r.returncode == 0 and r.stdout.strip():
            out[key] = r.stdout.strip()
    return out if len(out) == 2 else dict(GIT_GLOBAL)


def neutral_git_config() -> Path:
    """A global git configuration with nothing of the person's in it but their name and email: empty ignore
    and attributes files in place of git's defaults under ~/.config/git, and no other setting."""
    who = _own_identity()
    home = Path(tempfile.mkdtemp(prefix="rig-git-"))
    (home / "ignore").write_text("", encoding="utf-8")
    (home / "attributes").write_text("", encoding="utf-8")
    cfg = home / "gitconfig"
    cfg.write_text("[user]\n"
                   f"\tname = {who['name']}\n"
                   f"\temail = {who['email']}\n"
                   "[core]\n"
                   f"\texcludesFile = {(home / 'ignore').as_posix()}\n"
                   f"\tattributesFile = {(home / 'attributes').as_posix()}\n", encoding="utf-8")
    return cfg


def pytest_configure(config):
    for name in [k for k in os.environ if k.startswith("RIG_") and k not in KEEP]:
        del os.environ[name]
    # H-30: nor the copies of `rig` this machine holds. An update run in-process asks every `rig` on PATH its version
    # (decision 2), and a join retires an old launcher there; the suite looks in no folder, and a test of the
    # lookup passes its own environment.
    os.environ["RIG_COMMAND_DIR"] = "-"
    # H-25: nor a GitHub token or repository from the shell or the CI job, so no test reaches GitHub; a test of
    # `rig roles` injects its fetch.
    for name in GITHUB_VARS:
        os.environ.pop(name, None)
    # H-40, decision 10: the Python that runs the suite is the first one a test's child process finds on PATH.
    here = str(Path(sys.executable).parent)
    os.environ["PATH"] = os.pathsep.join([here] + [p for p in os.environ.get("PATH", "").split(os.pathsep)
                                                   if p and p != here])
    cfg = neutral_git_config()
    _neutral.append(cfg.parent)
    os.environ["GIT_CONFIG_GLOBAL"] = str(cfg)


def pytest_unconfigure(config):
    for folder in _neutral:
        shutil.rmtree(folder, ignore_errors=True)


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
