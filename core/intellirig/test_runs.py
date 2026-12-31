# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The test-run log: one line per test run, so every run is traced (H-20, decisions 17 to 19).

`rig/records/test-runs.jsonl` (config `paths.test_runs`) is committed in project mode. A line is never rewritten,
and a run id is never recorded twice. Its lines are of four kinds:

- **release**: written by `rig gates` for each release run, and staged into the commit it tests (in a commit hook,
  in project mode), so the record is committed with the change and the working tree is left clean. The commit does
  not exist yet while its hooks run, and its tree will hold the line itself, so the line is keyed by the parent and
  a hash of the staged change with this log left out (`change`); `verdict` reads a commit the same way. A run
  started by `git commit --amend` starts on the commit being replaced, and no hook is told so, so the line also
  names its `content`, a hash of every staged file with this log left out, which does not depend on the parent;
  `verdict` finds a commit by that too (H-40, D-H-24-1). The line also
  holds whether the working tree was clean, each check's result and duration and a hash of its output, and whether
  a check passed only on a retry (`flaky`). `rig/reports/checks.jsonl` stays the per-check detail.
- **ci**: a `rig gates --ci` run on GitHub, read back with `rig test-runs read <run id>` (through `gh api`): its
  commit, each job's result and the run's URL.
- **manual**: an acceptance row settled by the person, never for them: `rig acceptance_table <plan> --settle <row>
  --message "<their words>" --at <time>` proves the words against the session transcript, as `rig rule` does,
  and records who, when, their words and the commit tested. A message queued while the agent was working is not
  the person's turn in the transcript and cannot be proven; the tool says so.
- the tiers this repository runs (1, 2 and 3), written by `tests/live/run_log.py` through this module.

A commit made without a passing release run is a checkpoint: the commit-msg hook writes `Rig-Tested: no
(checkpoint)` in its message, and `rig gates --ci --landing` refuses one that would reach the shared branch
unsquashed (Article: every commit that reaches the shared branch is a tested commit).

A test listed in `rig/records/quarantine.json` (config `paths.quarantine`), with the reason, who decided and the
ruling that holds their words, is shown under quarantine on the status page, never as a plain pass.

    rig test-runs show [<commit>]
    rig test-runs verdict <commit>
    rig test-runs read <GitHub run id>
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "self-eval", "role": "tool", "fires": ["commit-l2", "on-demand"],
    "reads": ["test-runs", "transcripts"], "writes": ["test-runs"],
    "summary": "the test-run log: one line per release, CI and manual run, each commit's verdict by its hash",
}

UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
CHECKPOINT = "Rig-Tested: no (checkpoint)"
PASSED = ("passed", "success")


def _git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                       stdin=subprocess.DEVNULL)
    return r.stdout.strip() if r.returncode == 0 else ""


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8", errors="replace")).hexdigest()


def stamp(iso: str) -> str:
    """2026-12-07T20:27:05+00:00 -> 20261207T202705Z"""
    return re.sub(r"[^0-9T]", "", iso)[:15] + "Z"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ the log

def log_path(root: Path, cfg: dict) -> Path:
    return root / cfg["paths"]["test_runs"]


def read_file(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            out.append(json.loads(line))
    return out


def append_file(path: Path, line: dict, shown: str | None = None) -> dict:
    """Add a line; refuse a run id already recorded, because a line is never recorded twice."""
    if any(r.get("run") == line["run"] for r in read_file(path)):
        raise ValueError(f"run {line['run']} is already in {shown or path.as_posix()}; a line is never recorded twice")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(line, sort_keys=True) + "\n")
    return line


def read(root: Path, cfg: dict) -> list[dict]:
    return read_file(log_path(root, cfg))


def append(root: Path, cfg: dict, line: dict) -> dict:
    return append_file(log_path(root, cfg), line, cfg["paths"]["test_runs"])


# ------------------------------------------------------------------ release runs

EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
# The same diff, byte for byte, whether read from the index before the commit or from the commit after it.
DIFF = ("diff", "--binary", "--full-index", "--no-renames", "--no-ext-diff", "--no-textconv", "--no-color")


def staged_tree(root: Path) -> str:
    return _git(root, "write-tree")


def _change(root: Path, cfg: dict, base: str, *against: str) -> str:
    """A hash of a change with the test-run log left out. The release run stages its own line into the commit it
    tests, so the commit's tree holds the line; the change it tested is everything else."""
    out = subprocess.run(["git", "-C", str(root), *DIFF, *against, base or EMPTY_TREE, "--", ".",
                          f":(exclude){cfg['paths']['test_runs']}"],
                         capture_output=True, stdin=subprocess.DEVNULL)
    return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else ""


def staged_change(root: Path, cfg: dict) -> tuple[str, str]:
    """(parent, change) of what is staged: the key of a release run over it."""
    parent = _git(root, "rev-parse", "--verify", "--quiet", "HEAD")
    return parent, _change(root, cfg, parent, "--cached")


def commit_change(root: Path, cfg: dict, commit: str) -> tuple[str, str]:
    """(parent, change) of a commit, read the way `staged_change` read it before the commit was made."""
    parent = _git(root, "rev-parse", "--verify", "--quiet", f"{commit}^")
    return parent, _change_between(root, cfg, parent or EMPTY_TREE, commit)


def _change_between(root: Path, cfg: dict, base: str, commit: str) -> str:
    out = subprocess.run(["git", "-C", str(root), *DIFF, base, commit, "--", ".",
                          f":(exclude){cfg['paths']['test_runs']}"], capture_output=True, stdin=subprocess.DEVNULL)
    return hashlib.sha256(out.stdout).hexdigest() if out.returncode == 0 else ""


def _content(root: Path, cfg: dict, *listing: str) -> str:
    """A hash of what a tree holds with the test-run log left out: each file's mode, object and path (H-40,
    Amendment 2). `listing` is the git command that lists it: `ls-files -s` for what is staged, `ls-tree -r
    <commit>` for a commit. It does not depend on the parent, so it is the same for the run that tested a commit
    and for the commit, whichever commit the run started on."""
    out = subprocess.run(["git", "-C", str(root), *listing], capture_output=True, stdin=subprocess.DEVNULL)
    if out.returncode != 0:
        return ""
    log = str(cfg["paths"]["test_runs"]).replace("\\", "/").encode("utf-8")
    staged = listing[0] == "ls-files"                # `<mode> <object> <stage>`; a commit's is `<mode> <type> <object>`
    rows = []
    for entry in out.stdout.split(b"\0"):
        meta, tab, path = entry.partition(b"\t")
        fields = meta.split()
        if tab and len(fields) == 3 and path != log:
            rows.append(fields[0] + b" " + fields[1 if staged else 2] + b"\t" + path)
    return hashlib.sha256(b"\0".join(sorted(rows))).hexdigest()


def staged_content(root: Path, cfg: dict) -> str:
    """The content of what is staged: what a release run over it tested."""
    return _content(root, cfg, "ls-files", "-s", "-z")


def commit_content(root: Path, cfg: dict, commit: str) -> str:
    """The content of a commit, read the way `staged_content` read it before the commit was made."""
    return _content(root, cfg, "ls-tree", "-r", "-z", commit)


def release_line(root: Path, cfg: dict, checks: list[dict], started: str, seconds: float) -> dict:
    """The line for a release run over the staged change. `checks`: {check, status, seconds, output} each.
    `parent` and `change` are what the run saw: the commit it started on and what was staged over it. For `git
    commit --amend` that commit is the one being replaced, and no hook is told so, so the line also names its
    `content`, by which the commit that is made finds it (H-40, Amendment 2, D-H-24-1)."""
    parent, change = staged_change(root, cfg)
    unstaged = _git(root, "status", "--porcelain", "--untracked-files=no")
    clean = not any(ln[1:2] not in (" ", "") for ln in unstaged.splitlines())     # nothing changed but not staged
    failed = [c for c in checks if c["status"] == "fail"]
    return {
        "run": f"release-{change[:12]}-{stamp(started)}", "tier": "release", "commit": None,
        "change": change, "parent": parent or None, "content": staged_content(root, cfg) or None,
        "clean": clean, "started": started,
        "seconds": round(seconds, 1), "status": "failed" if failed else "passed",
        "checks": {c["check"]: {"status": c["status"], "seconds": round(c["seconds"], 2),
                                "output_sha256": sha256_text(c.get("output", ""))} for c in checks},
    }


def in_commit_hook() -> bool:
    """Git binds a hook to the commit in progress with GIT_INDEX_FILE; a run started by hand has none."""
    return bool(os.environ.get("GIT_INDEX_FILE"))


def stage(root: Path, cfg: dict) -> bool:
    """Put the log into the commit being made, so the record of its test run is committed with it and the
    working tree is left clean. Only in a commit hook, and only in project mode: in personal mode the log is
    the member's own and git does not see it."""
    if not in_commit_hook() or rig_config.personal(cfg):
        return False
    r = subprocess.run(["git", "-C", str(root), "add", "--", cfg["paths"]["test_runs"]],
                       capture_output=True, stdin=subprocess.DEVNULL)
    return r.returncode == 0


def verdict(root: Path, cfg: dict, commit: str) -> dict | None:
    """The newest line that tested this commit: one keyed by its hash, a release run over its change and parent,
    or a release run over its content, which is how a commit made again with `git commit --amend` finds the run
    that started on the commit it replaced (H-40, Amendment 2). A line written before 0.25.7 names no content."""
    full = _git(root, "rev-parse", "--verify", "--quiet", f"{commit}^{{commit}}") or commit
    parent, change = commit_change(root, cfg, full)
    content = commit_content(root, cfg, full)
    found = None
    for r in read(root, cfg):
        release = r.get("tier") == "release"
        if (r.get("commit") == full
                or (release and change and r.get("change") == change and (r.get("parent") or "") == parent)
                or (release and content and r.get("content") == content)):
            found = r
    return found


def staged_change_tested(root: Path, cfg: dict) -> bool:
    """Did a release run pass over exactly what is staged, on this parent? (The commit-msg hook asks.)"""
    parent, change = staged_change(root, cfg)
    for r in reversed(read(root, cfg)):
        if r.get("tier") == "release" and change and r.get("change") == change and (r.get("parent") or "") == parent:
            return r.get("status") == "passed"
    return False


# ------------------------------------------------------------------ CI runs, read back from GitHub

def _conclusion(run: dict) -> str:
    return "passed" if run.get("conclusion") == "success" else (run.get("conclusion") or run.get("status") or "unknown")


def from_ci(run: dict, jobs: list[dict]) -> dict:
    return {
        "run": f"ci-{run['id']}", "tier": "ci", "commit": run["head_sha"], "clean": True,
        "started": run.get("run_started_at") or run.get("created_at"), "seconds": None, "status": _conclusion(run),
        "scenarios": {j["name"]: j.get("conclusion") or j.get("status") for j in jobs}, "url": run.get("html_url"),
    }


def gh_json(root: Path, path: str) -> dict:
    try:
        r = subprocess.run(["gh", "api", path], cwd=root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    except OSError as e:
        raise ValueError(f"gh could not be started ({e}): install the GitHub CLI and sign in with `gh auth login`")
    if r.returncode:
        raise ValueError(f"gh api {path} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return json.loads(r.stdout)


def read_github(root: Path, run_id: str, response: Path | None = None) -> dict:
    """A CI run as a line. `response` is a recorded API response ({"run": ..., "jobs": [...]}), for tests."""
    if response is not None:
        doc = json.loads(response.read_text(encoding="utf-8"))
        return from_ci(doc["run"], doc["jobs"])
    run = gh_json(root, f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}")
    jobs = gh_json(root, f"repos/{{owner}}/{{repo}}/actions/runs/{run_id}/jobs?per_page=100")["jobs"]
    return from_ci(run, jobs)


# ------------------------------------------------------------------ manual rows, settled by the person

def manual_line(root: Path, plan: str, row: str, words: str, at: str, proof: str | None = None) -> dict:
    """A manual result from the person's own message. The person is who git says is working in this clone."""
    if not words.strip():
        raise ValueError("a manual result needs the person's own words (--message); it is never recorded for them")
    if not UTC.match(at or ""):
        raise ValueError("--at is the UTC time of the person's message, YYYY-MM-DDTHH:MM:SSZ, as for rig approve")
    if not (root / plan).is_file():
        raise ValueError(f"no plan at {plan}")
    kinds = dict(re.findall(r"^\| ([A-Z]\d+) \| ([a-z-]+) \|", (root / plan).read_text(encoding="utf-8"), re.M))
    if row not in kinds:
        raise ValueError(f"{plan} has no acceptance row {row}")
    if not kinds[row].startswith("manual"):
        raise ValueError(f"{row} is a {kinds[row]} row; only a manual row is settled by a person's words")
    line = {
        "run": f"manual-{Path(plan).stem}-{row}-{stamp(at)}", "tier": "manual", "plan": plan, "row": row,
        "commit": _git(root, "rev-parse", "HEAD"), "clean": not _git(root, "status", "--porcelain"),
        "started": at, "status": "recorded",
        "by": {"name": _git(root, "config", "user.name"), "email": _git(root, "config", "user.email")},
        "words": words,
    }
    if proof is not None:
        line["proof"] = proof
    return line


def prove(root: Path, words: str, at: str) -> str:
    """Where the words were found, or 'unproven: <why>' when this machine keeps no transcripts. Raises when
    transcripts exist and the words are not in a user turn at `at`, naming a queued message when it was one."""
    from . import rulings
    try:
        # The transcript reader names a queued message itself (H-39, decision 10): one sentence, here, for
        # `rig rule` and for the guard's check of an approval.
        how, where = rulings.prove(root, words, at, what="the person's words")
    except rulings.RulingError as e:
        raise ValueError(str(e)) from e
    return where if how == "transcript" else f"unproven: {where}"


def settle(root: Path, cfg: dict, plan: str, row: str, words: str, at: str) -> dict:
    """Prove the person's words, record the line, and return it; the caller writes the row's evidence."""
    proof = prove(root, words, at)
    return append(root, cfg, manual_line(root, plan, row, words, at, proof))


# ------------------------------------------------------------------ quarantine

def quarantine(root: Path, cfg: dict) -> list[dict]:
    """The quarantined tests, each with `decided`: whether its ruling is in the rulings store."""
    path = root / cfg["paths"]["quarantine"]
    if not path.is_file():
        return []
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        return [{"test": "?", "reason": f"{cfg['paths']['quarantine']} cannot be read: {e}", "by": "", "ruling": "",
                 "decided": False}]
    from . import rulings
    known = rulings.ids(rulings.load(root, cfg))
    out = []
    for e in doc.get("tests") or []:
        if isinstance(e, dict) and e.get("test"):
            out.append({"test": str(e["test"]), "reason": str(e.get("reason") or ""), "by": str(e.get("by") or ""),
                        "ruling": str(e.get("ruling") or ""), "decided": bool(e.get("ruling")) and e.get("ruling") in known})
    return out


# ------------------------------------------------------------------ the tool

def describe(r: dict) -> str:
    if r.get("tier") == "manual":
        return (f"{r['run']}: {r['row']} of {r['plan']}, by {r['by']['name']} at {r['started']} on "
                f"{(r.get('commit') or '')[:12]}: \"{r['words']}\"")
    if r.get("tier") == "release":
        flaky = [k for k, v in r["checks"].items() if v["status"] == "flaky"]
        failed = [k for k, v in r["checks"].items() if v["status"] == "fail"]
        return (f"{r['run']}: release run {r['status']} over change {(r.get('change') or r.get('tree') or '')[:12]} on {(r.get('parent') or 'no parent')[:12]}"
                f"{', content ' + r['content'][:12] if r.get('content') else ''}"
                f"{'' if r['clean'] else ' (tree not clean)'}, {len(r['checks'])} checks"
                + (f"; failed: {', '.join(failed)}" if failed else "") + (f"; flaky: {', '.join(flaky)}" if flaky else ""))
    scen = r.get("scenarios") or {}
    passed = sum(v in PASSED for v in scen.values())
    return (f"{r['run']}: {r['status']} on {(r.get('commit') or '')[:12]}{'' if r.get('clean', True) else ' (tree not clean)'}, "
            f"{passed} of {len(scen)} passed")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="rig test-runs", description="Show the test-run log or record a CI run in it.")
    sub = ap.add_subparsers(dest="kind", required=True)
    sub.add_parser("show").add_argument("commit", nargs="?")
    sub.add_parser("verdict").add_argument("commit")
    r = sub.add_parser("read")
    r.add_argument("run_id")
    r.add_argument("--response", type=Path, help="a recorded GitHub API response, {\"run\": ..., \"jobs\": [...]}")
    a = ap.parse_args(argv)
    try:
        root, cfg = rig_config.load()
    except (OSError, rig_config.ConfigError) as e:
        print(f"rig test-runs: {e}")
        return 2
    if a.kind == "show":
        full = _git(root, "rev-parse", "--verify", "--quiet", a.commit) if a.commit else ""
        for line in read(root, cfg):
            if not a.commit or (line.get("commit") or "").startswith(a.commit) or (full and verdict(root, cfg, full) == line):
                print(describe(line))
        return 0
    if a.kind == "verdict":
        v = verdict(root, cfg, a.commit)
        if not v:
            print(f"{a.commit}: no test run is recorded for it (a checkpoint, or tested on another machine)")
            return 1
        print(describe(v))
        return 0 if v.get("status") in PASSED else 1
    try:
        line = append(root, cfg, read_github(root, a.run_id, a.response))
    except ValueError as e:
        print(f"rig test-runs: {e}")
        return 1
    print(f"recorded in {cfg['paths']['test_runs']}: {describe(line)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
