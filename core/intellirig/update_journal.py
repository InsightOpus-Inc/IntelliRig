# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""An update is one transaction (H-30, section B).

Before its first write, `rig update` writes a journal in the clone's git directory, never in the tree: the two
versions, the commit HEAD names, the time, the stash that holds the person's work if they set it aside, and, when
the work stays in place, each uncommitted path's state with a copy of its content. After the update it records
`written`: every path whose state differs from the start, read from the tree before and after, because the update
writes through many functions and only the tree sees them all.

    rig update --stage            stage exactly what the update wrote
    rig update --undo             put back the tree the update found, and the work set aside
    rig update --restore          after the update's commit, bring back the work set aside
    rig update --restore --done   after settling a conflict by hand, drop the stash and the journal
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "library",
    "summary": "an update as one transaction: its journal in the git directory, stage, undo and restore",
}

NAME = "rig-update.json"
COPIES = "rig-update-files"
DELETED = "deleted"


class JournalError(Exception):
    """git refused, or the journal cannot be read."""


def _git(target: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    r = subprocess.run(["git", "-C", str(target), *args], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", stdin=subprocess.DEVNULL)
    if check and r.returncode:
        raise JournalError(f"git {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r


def where(target: Path, name: str = NAME) -> Path:
    """A path in the clone's git directory: the journal is the clone's, never the project's."""
    rel = _git(target, "rev-parse", "--git-path", name).stdout.strip()
    p = Path(rel)
    return p if p.is_absolute() else (target / p)


def load(target: Path) -> dict | None:
    path = where(target)
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise JournalError(f"{path} cannot be read ({e}); move it aside to update again") from None


def _save(target: Path, doc: dict) -> None:
    where(target).write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")


def head(target: Path) -> str:
    return _git(target, "rev-parse", "--verify", "-q", "HEAD", check=False).stdout.strip()


def uncommitted(target: Path) -> list[str]:
    """Every path git sees as changed, staged or untracked, in the whole tree: read in git's -z form, so a staged
    rename gives both of its paths and a name is never quoted or escaped."""
    out = _git(target, "status", "--porcelain=v1", "-z", "--untracked-files=all").stdout
    fields = out.split("\0")
    paths: list[str] = []
    i = 0
    while i < len(fields):
        entry = fields[i]
        i += 1
        if len(entry) < 4:
            continue
        paths.append(entry[3:])
        if entry[0] in "RC" and i < len(fields):           # the path it was renamed or copied from follows
            paths.append(fields[i])
            i += 1
    return sorted(set(paths))


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else DELETED


def _in_head(target: Path, rel: str) -> bool:
    return _git(target, "cat-file", "-e", f"HEAD:{rel}", check=False).returncode == 0


def _inside(target: Path, rel: str) -> Path | None:
    """The path, resolved, when it lies inside the project's root; None otherwise."""
    root = target.resolve()
    p = (target / rel).resolve()
    try:
        p.relative_to(root)
    except ValueError:
        return None
    return p if p != root else None


# --- before the first write ----------------------------------------------------------------------------------------

def begin(target: Path, old: str | None, new: str, set_aside: bool) -> dict:
    """Write the journal; with `set_aside`, stash the work first (new files included), held by its commit id. If git
    refuses, nothing is written. This is the last step before the update's first write."""
    doc = {"from": old, "to": new, "head": head(target),
           "at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "stash": None, "before": {},
           "written": None}
    copies = where(target, COPIES)
    if copies.exists():
        shutil.rmtree(copies)
    if set_aside:
        message = f"rig update {old or '?'} to {new}, {doc['at']}: work set aside until the update is committed"
        _git(target, "stash", "push", "--include-untracked", "-m", message)
        doc["stash"] = _git(target, "rev-parse", "--verify", "-q", "refs/stash").stdout.strip()
    else:
        for i, rel in enumerate(uncommitted(target)):
            path = target / rel
            digest = _hash(path)
            entry = {"hash": digest, "in_head": _in_head(target, rel)}
            if digest != DELETED:
                copies.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, copies / str(i))
                entry["copy"] = str(i)
            doc["before"][rel] = entry
    _save(target, doc)
    return doc


# --- after the update ----------------------------------------------------------------------------------------------

def finish(target: Path) -> dict | None:
    """Record every path whose state differs from the start, as created, changed or deleted, with its hash now."""
    doc = load(target)
    if doc is None:
        return None
    written = {}
    for rel in sorted(set(uncommitted(target)) | set(doc["before"])):
        was = doc["before"].get(rel)
        now = _hash(target / rel)
        if was is not None and was["hash"] == now:
            continue                                        # the person's change, untouched by the update
        existed = (was["hash"] != DELETED) if was else _in_head(target, rel)
        kind = "deleted" if now == DELETED else ("changed" if existed else "created")
        written[rel] = {"kind": kind, "hash": now, "held_work": was is not None}
    doc["written"] = written
    _save(target, doc)
    return doc


def _drop(target: Path) -> None:
    for p in (where(target), where(target, COPIES)):
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()


def settle_if_done(target: Path) -> bool:
    """A journal whose update was committed with no work set aside has nothing left to do: remove it."""
    doc = load(target)
    if doc is not None and doc["head"] != head(target) and not doc.get("stash"):
        _drop(target)
        return True
    return False


def pending_step(doc: dict, target: Path) -> str:
    """Which command applies while a journal exists (decision 12)."""
    if doc.get("undone"):
        return ("settle the conflicts the work set aside came back with, then rig update --restore --done "
                "(the update itself is undone)")
    if doc["head"] != head(target):
        return ("rig update --restore: the update is committed and the work set aside waits to come back"
                if doc.get("stash") else "nothing: the update is committed")
    return ("rig update --stage, then commit the update (or rig update --undo to put back the tree it found"
            + (", and the work set aside" if doc.get("stash") else "") + ")")


# --- the commands --------------------------------------------------------------------------------------------------

def stage(target: Path, say=print) -> int:
    doc = load(target)
    if doc is None or doc.get("written") is None:
        say("update --stage: no update is recorded here: nothing was staged")
        return 1
    plain = sorted(rel for rel, w in doc["written"].items() if not w["held_work"])
    held = sorted(rel for rel, w in doc["written"].items() if w["held_work"])
    if plain:
        _git(target, "add", "-A", "--", *plain)
    say("update --stage: staged what the update wrote:" + "".join(f"\n  {p}" for p in plain))
    if held:
        say("not staged, because they held your own changes before the update: stage the update's lines with "
            "git add -p <path>:" + "".join(f"\n  {p}" for p in held))
    return 0


def _stash_ref(target: Path, commit: str) -> str | None:
    """The stash entry's current name for a stash commit: its position moves when another stash is pushed."""
    listing = _git(target, "stash", "list", "--format=%H").stdout.splitlines()
    for i, h in enumerate(listing):
        if h.strip() == commit:
            return f"stash@{{{i}}}"
    return None


def _bring_back(target: Path, commit: str, stores: set[str], say=print) -> int:
    ref = _stash_ref(target, commit)
    if ref is None:
        say(f"the work set aside (stash {commit[:12]}) is no longer in the stash list; nothing was brought back")
        return 1
    def unmerged() -> list[str]:
        return [p for p in _git(target, "diff", "--name-only", "--diff-filter=U").stdout.splitlines() if p.strip()]

    applied = _git(target, "stash", "apply", "--index", commit, check=False)
    if applied.returncode and not unmerged():
        # git refused before touching the tree (the staged state cannot be put back as it was): apply without it
        applied = _git(target, "stash", "apply", commit, check=False)
    conflicts = unmerged()
    took = [p for p in conflicts if p in stores]
    for p in took:
        _git(target, "checkout", "HEAD", "--", p)
    left = [p for p in conflicts if p not in stores]
    if took:
        say("generated stores in conflict took the committed copy; run  rig regen:" + "".join(f"\n  {p}" for p in took))
    if left or (applied.returncode and not conflicts):
        say("the work came back with conflicts git left for you to settle; the stash and the journal are kept "
            "until you run  rig update --restore --done:" + "".join(f"\n  {p}" for p in left)
            + ("" if left else f"\n  {(applied.stderr or applied.stdout).strip()[:300]}"))
        return 1
    ref = _stash_ref(target, commit)
    if ref:
        _git(target, "stash", "drop", ref)
    return 0


def undo(target: Path, stores: set[str], ask=None, say=print) -> int:
    doc = load(target)
    if doc is None or doc.get("written") is None:
        say("update --undo: no update is recorded here: nothing was changed")
        return 1
    if doc["head"] != head(target):
        say("update --undo: the update is committed; a committed update is taken back with git (git revert). "
            "Nothing was changed")
        return 1
    moved, outside = [], []
    for rel, w in doc["written"].items():
        if _hash(target / rel) != w["hash"]:
            moved.append(rel)
        if _inside(target, rel) is None:
            outside.append(rel)
    if moved or outside:
        say("update --undo: nothing was changed, because "
            + ("these no longer hold what the update wrote:" + "".join(f"\n  {p}" for p in moved) if moved else "")
            + ("\n" if moved and outside else "")
            + ("these lie outside the project:" + "".join(f"\n  {p}" for p in outside) if outside else ""))
        return 1
    restore = sorted(rel for rel, w in doc["written"].items() if w["kind"] != "created" or w["held_work"])
    delete = sorted(rel for rel, w in doc["written"].items() if w["kind"] == "created" and not w["held_work"])
    say("update --undo will put back the tree the update found:"
        + "".join(f"\n  restore {p}" for p in restore) + "".join(f"\n  delete  {p}" for p in delete)
        + (f"\n  and bring back the work set aside (stash {doc['stash'][:12]})" if doc.get("stash") else ""))
    if ask is None:
        say("No terminal to answer: nothing was changed. Run  rig update --undo  in a terminal")
        return 1
    try:
        answer = ask("Put it back? [y/N] ")
    except EOFError:
        answer = ""
    if answer.strip().lower() not in ("y", "yes"):
        say("Nothing was changed")
        return 1
    copies = where(target, COPIES)
    for rel, w in doc["written"].items():
        path = _inside(target, rel)
        was = doc["before"].get(rel)
        if was is not None:                                 # the person's own state, as it was
            if was["hash"] == DELETED:
                path.unlink(missing_ok=True)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(copies / was["copy"], path)
        elif w["kind"] == "created":
            path.unlink(missing_ok=True)                    # recorded as created, inside the root, unchanged since
        else:
            _git(target, "checkout", "HEAD", "--", rel)
    if doc.get("stash"):
        doc["undone"] = True                                # the tree is back; only the stash may still wait
        _save(target, doc)
        code = _bring_back(target, doc["stash"], stores, say)
        if code:
            return code
    _drop(target)
    say("update --undo: the tree is as the update found it")
    return 0


def restore(target: Path, stores: set[str], done: bool = False, say=print) -> int:
    doc = load(target)
    if doc is None:
        say("update --restore: no update is recorded here: nothing to bring back")
        return 1
    if doc["head"] == head(target) and not doc.get("undone"):
        say("update --restore: the update is neither committed nor undone. Commit it (rig update --stage, then "
            "git commit), or take it back with  rig update --undo")
        return 1
    if done:
        ref = _stash_ref(target, doc["stash"]) if doc.get("stash") else None
        if ref:
            _git(target, "stash", "drop", ref)
        _drop(target)
        say("update --restore --done: the stash and the journal are gone")
        return 0
    if doc.get("stash"):
        code = _bring_back(target, doc["stash"], stores, say)
        if code:
            return code
        say("update --restore: your work is back")
    _drop(target)
    return 0
