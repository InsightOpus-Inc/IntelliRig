# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""`rig gates --ci <base>..<head>`: judge each commit of a range as its commit hook would have (H-20, decisions 12, 15).

A member can skip the local layers (not run `rig join`, switch hooks off, commit with `--no-verify`), so the binding
layer is the server: the workflow runs this on every pull request, review of one, merge group and push to the default
branch, and
`rig join`'s pre-push hook runs it over the commits being pushed.

Each commit is judged in a temporary worktree whose HEAD is the commit's parent and whose index and working tree hold
the commit. Every check then reads what it reads at a commit: the staged diff (`git diff --cached`) is the commit's
own, the config and the gates manifest are the parent's, and the commit message is the commit's. No check needs a
second way of being run, and none passes vacuously because there is nothing staged.

What is not judged commit by commit:
- a merge whose combined diff is empty brings only commits of its parents, which are judged in their own right;
- a commit GitHub made on the default branch from a pull request (a squash or merge, committed by GitHub, its
  subject ending in `(#N)`) is the result of a pull request whose check passed, and is accepted as it is. The same
  commit made by anyone else, or pushed directly, is judged like any other;
- a commit made before IntelliRig was adopted (its parent holds no `rig.config.json` and it adds none) has no
  config to be judged by, and is reported as such, as the first commit is (H-35, decision 8);
- a commit at or before the starting point `ci.judged_after` names, set by a ruling for history made before a first
  push, is listed as not judged, naming the ruling (H-35, decision 9). A checkpoint landing on the shared branch is
  still refused.

The commit hook judges the same way: its level-1 gates run in a worktree of the staged snapshot, made by the same
`snapshot` (H-35, decision 5).
"""
from __future__ import annotations

import contextlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Iterator

RIG = {
    "scope": "harness", "block": "gates", "role": "library",
    "summary": "rig gates --ci: judges each commit of a range in a worktree at its parent, as its hook would have",
}

ZERO = "0" * 40
CI_ENV = "RIG_CI"                      # set for the gates a range is judged by: the local-only checks stand aside
JUDGED_AUTHOR_ENV = "RIG_JUDGED_AUTHOR"
GITHUB_COMMITTER = "noreply@github.com"
PULL_REQUEST_SUBJECT = re.compile(r"\(#\d+\)\s*$")


def _git(root: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", stdin=subprocess.DEVNULL, env=env)


def _clean_env() -> dict:
    """The environment for the git and gates a range is judged with: none of a hook's bindings to a commit."""
    from .gates import COMMIT_BINDINGS, COMMIT_PREFIXES
    from . import config as rig_config
    return {k: v for k, v in os.environ.items()
            if k not in COMMIT_BINDINGS and not k.startswith(COMMIT_PREFIXES) and k != rig_config.JUDGE_ENV}


def commits(root: Path, spec: str) -> tuple[list[str], str | None]:
    """(the commits of `base..head`, oldest first; why the range cannot be read)."""
    base, sep, head = spec.partition("..")
    if not sep or not head:
        return [], f"'{spec}' is not a range: give <base>..<head>"
    if _git(root, "rev-parse", "--verify", "--quiet", f"{head}^{{commit}}").returncode != 0:
        return [], f"{head} is not a commit in this clone (is the history fetched in full?)"
    if not base or base == ZERO or _git(root, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}").returncode:
        # A new branch, or a base this clone does not have: the commits not on any remote branch.
        r = _git(root, "rev-list", "--reverse", "--topo-order", head, "--not", "--remotes")
        found = [c for c in r.stdout.split() if c]
        return (found or [_git(root, "rev-parse", head).stdout.strip()]), None
    r = _git(root, "rev-list", "--reverse", "--topo-order", f"{base}..{head}")
    if r.returncode:
        return [], r.stderr.strip()
    return [c for c in r.stdout.split() if c], None


def _field(root: Path, commit: str, fmt: str) -> str:
    return _git(root, "log", "-1", f"--format={fmt}", commit).stdout.strip()


def verdict_without_judging(root: Path, commit: str) -> str | None:
    """Why this commit is not judged on its own, or None."""
    parents = _field(root, commit, "%P").split()
    if len(parents) > 1 and not _git(root, "diff-tree", "--cc", "--no-commit-id", "-r", commit).stdout.strip():
        return "a merge that brings only its parents' commits: nothing of its own to judge"
    if (_field(root, commit, "%ce").lower() == GITHUB_COMMITTER
            and PULL_REQUEST_SUBJECT.search(_field(root, commit, "%s"))):
        return "made by GitHub from a pull request, whose check judged it: accepted as it is"
    return None


class SnapshotError(Exception):
    """A worktree for a snapshot could not be made. `stage`: "worktree" (at the base) or "lay" (the tree over it)."""

    def __init__(self, stage: str, detail: str):
        super().__init__(detail)
        self.stage, self.detail = stage, detail


@contextlib.contextmanager
def snapshot(root: Path, base: str, tree: str, env: dict, prefix: str = "rig-ci-") -> Iterator[Path]:
    """A temporary worktree whose HEAD is `base` and whose index and working tree hold `tree` (H-35, decision 5):
    what a commit holds, and nothing else from the checkout. `rig gates --ci` lays a commit over its parent; the
    commit hook lays the index's tree over HEAD. The worktree is removed on every way out, inside the folder made
    for it here."""
    tmp = Path(tempfile.mkdtemp(prefix=prefix))
    work = tmp / "w"
    try:
        r = _git(root, "worktree", "add", "--detach", "--quiet", str(work), base, env=env)
        if r.returncode:
            raise SnapshotError("worktree", r.stderr.strip())
        r = _git(work, "read-tree", "-m", "-u", base, tree, env=env)
        if r.returncode:
            raise SnapshotError("lay", r.stderr.strip())
        yield work
    finally:
        _git(root, "worktree", "remove", "--force", str(work), env=env)
        shutil.rmtree(tmp, ignore_errors=True)
        _git(root, "worktree", "prune", env=env)


def before_adoption(root: Path, commit: str, parent: str) -> bool:
    """H-35, decision 8: made before IntelliRig was adopted. Its parent holds no `rig.config.json` and it adds none,
    so no config was committed to judge it by. Not in personal mode, where the config is never committed: what that
    mode does here is left as it was."""
    from . import config as rig_config
    held = lambda c: _git(root, "cat-file", "-e", f"{c}:{rig_config.CONFIG_NAME}").returncode == 0   # noqa: E731
    if held(parent) or held(commit):
        return False
    try:
        return not rig_config.personal(rig_config.working(root))
    except (OSError, rig_config.ConfigError):
        return True


def judge(root: Path, commit: str, say=print, base: str = "") -> bool:
    """Judge one commit as its hooks would have when it was made: pre-commit's gates, then commit-msg's. `base`: the
    range's base, for the check that needs what the remote already had (`start_problems`)."""
    parents = _field(root, commit, "%P").split()
    short = commit[:12]
    subject = _field(root, commit, "%s")
    if not parents:
        say(f"commit {short} {subject}\n  the repository's first commit: nothing was committed to judge it by")
        return True
    parent = parents[0]
    if before_adoption(root, commit, parent):
        say(f"commit {short} {subject}\n  made before IntelliRig was adopted: nothing was committed to judge it by")
        return True
    env = _clean_env()
    try:
        with snapshot(root, parent, commit, env) as work:
            return _judge_in(root, work, commit, short, subject, {**env, BASE_ENV: base}, say)
    except SnapshotError as e:
        what = "make a worktree at its parent" if e.stage == "worktree" else "lay the commit over its parent"
        say(f"commit {short} {subject}\n  FAIL could not {what}: {e.detail}")
        return False


def _judge_in(root: Path, work: Path, commit: str, short: str, subject: str, env: dict, say) -> bool:
    """The gates and the message check of `commit`, in the worktree that holds it."""
    who = {"GIT_AUTHOR_NAME": _field(root, commit, "%an"), "GIT_AUTHOR_EMAIL": _field(root, commit, "%ae"),
           "GIT_COMMITTER_NAME": _field(root, commit, "%cn"), "GIT_COMMITTER_EMAIL": _field(root, commit, "%ce")}
    run_env = {**env, **who, CI_ENV: "1", JUDGED_AUTHOR_ENV: who["GIT_AUTHOR_EMAIL"]}
    core = str(Path(__file__).resolve().parents[1])
    if (Path(core) / "intellirig").is_dir():          # run from source: the gates import this same package
        run_env["PYTHONPATH"] = os.pathsep.join(x for x in (core, run_env.get("PYTHONPATH", "")) if x)
    gates = subprocess.run([sys.executable, "-m", "intellirig.gates"], cwd=work, capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=run_env, stdin=subprocess.DEVNULL)
    message = work.parent / "MESSAGE"                 # beside the worktree, in the folder `snapshot` removes
    message.write_text(_git(root, "log", "-1", "--format=%B", commit).stdout, encoding="utf-8")
    msg = subprocess.run([sys.executable, "-m", "intellirig.commit_msg", str(message)], cwd=work,
                         capture_output=True, text=True, encoding="utf-8", errors="replace", env=run_env,
                         stdin=subprocess.DEVNULL)
    ok = gates.returncode == 0 and msg.returncode == 0
    say(f"commit {short} {subject}: {'passes' if ok else 'REFUSED'}")
    for out, code in ((gates.stdout + gates.stderr, gates.returncode), (msg.stdout + msg.stderr, msg.returncode)):
        if code:
            say("\n".join("  " + ln for ln in out.strip().splitlines()))
    return ok


def checkpoint(root: Path, commit: str) -> bool:
    """Does the commit say it was made without a passing release run (H-20, decision 18)?"""
    from .test_runs import CHECKPOINT
    return CHECKPOINT in _field(root, commit, "%B")


def starting_point(root: Path, head: str) -> tuple[str, str] | None:
    """(the commit judging starts after, the ruling that set it), from `ci.judged_after` in the config at the head
    of the range (H-35, decision 9): the commits it lets pass were made before the key existed, so their parents'
    configs never hold it. None when the key is not set or names no commit here."""
    from . import config as rig_config
    r = _git(root, "show", f"{head}:{rig_config.CONFIG_NAME}")
    if r.returncode:
        return None
    try:
        value = ((json.loads(r.stdout) or {}).get("ci") or {}).get("judged_after")
    except (ValueError, AttributeError):
        return None
    if not isinstance(value, dict) or not value.get("commit") or not value.get("ruled"):
        return None
    sha = _git(root, "rev-parse", "--verify", "--quiet", f"{value['commit']}^{{commit}}").stdout.strip()
    return (sha, str(value["ruled"])) if sha else None


BASE_ENV = "RIG_CI_BASE"              # the base of the range a commit is judged in, when there is one (H-35)


def _staged_json(root: Path, rev: str, rel: str):
    r = _git(root, "show", f"{rev}:{rel}")
    if r.returncode:
        return None
    try:
        return json.loads(r.stdout)
    except ValueError:
        return None


def _start_of(doc):
    return ((doc or {}).get("ci") or {}).get("judged_after") if isinstance(doc, dict) else None


def start_staged(root: Path) -> tuple[dict, object] | None:
    """The staged config and HEAD's, when what is staged sets, moves or takes out `ci.judged_after`; None when
    it leaves the key as it is. One comparison, for the check and for what `personal --check` prints (H-39)."""
    from . import config as rig_config
    name = rig_config.CONFIG_NAME
    new, old = _staged_json(root, "", name), _staged_json(root, "HEAD", name)
    if not isinstance(new, dict) or _start_of(new) == _start_of(old):
        return None
    return new, old


def start_problems(root: Path, cfg: dict) -> list[str]:
    """What is wrong with a commit that sets or moves `ci.judged_after` (H-35, decision 10), read from what it
    stages. Empty when the key does not change, or changes as it may: in a commit of its own with its harness-log
    entry, under a ruling the staged store holds, naming an ancestor of HEAD that no remote has."""
    from . import config as rig_config, rulings as rig_rulings
    from .gates import staged_files, staged_log_names
    name = rig_config.CONFIG_NAME
    change = start_staged(root)
    if change is None:
        return []
    new, old = change
    value = _start_of(new)
    out = []
    def rest(doc) -> dict:
        """The config without the key: a `ci` section left empty is the same as none."""
        out = dict(doc or {})
        section = {a: b for a, b in (out.pop("ci", None) or {}).items() if a != "judged_after"}
        return {**out, **({"ci": section} if section else {})}
    log = cfg["paths"].get("harness_log")
    # Amendment 1: the entry changes the two stores built from the harness log, so the commit holds them too.
    rebuilt = {cfg["paths"].get("causal_graph"), cfg["paths"].get("doc_catalog")}
    # H-39, decision 4: the pre-commit hook writes the sessions ledger and the test-run log and stages them into
    # whatever commit is being made (`gates.log_sessions`, `log_release`), so the commit a person staged with
    # four files reaches the replay with the ledger in it. What the hook adds is not something else changed.
    hook_writes = {cfg["paths"].get("sessions"), cfg["paths"].get("test_runs")}
    others = [p for p in staged_files(root) if p not in {name, log, *rebuilt, *hook_writes}]
    if others or rest(new) != rest(old if isinstance(old, dict) else {}):
        out.append("the commit that sets ci.judged_after holds the key, its harness-log entry, the stores rebuilt "
                   "from the entry, and the sessions ledger and test-run log its hook writes, and nothing else; it "
                   "also changes " + ", ".join(others or ["other keys of " + name]))
    if not staged_log_names(root, cfg, "ci.judged_after"):
        out.append(f"no harness-log entry this commit stages names ci.judged_after: setting it is a harness change "
                   f"(name `ci.judged_after` in the entry in {log})")
    if value is None:
        return out                                     # taking the key out needs only the commit of its own
    problems = rig_config.judged_after_problems(value)
    if problems:
        return out + problems
    store = _staged_json(root, "", cfg["paths"]["rulings"])
    doc = {"rulings": store} if isinstance(store, list) else (store or {})
    doc.setdefault("rulings", [])
    if value["ruled"] not in {str(r.get("id")) for r in rig_rulings.in_force(doc)}:
        out.append(f"ci.judged_after names the ruling {value['ruled']}, which the rulings store this commit holds "
                   f"does not hold in force: record it with rig rule first")
    commit = value["commit"]
    if _git(root, "merge-base", "--is-ancestor", commit, "HEAD").returncode != 0:
        out.append(f"ci.judged_after names {commit[:12]}, which is not an ancestor of this commit")
    elif os.environ.get(CI_ENV) == "1":
        base = os.environ.get(BASE_ENV, "")
        if base and base != ZERO and _git(root, "merge-base", "--is-ancestor", commit, base).returncode == 0:
            out.append(f"ci.judged_after names {commit[:12]}, which {base[:12]}, the base of the range judged, already "
                       "holds: a starting point over pushed history is never needed. For a range given by hand, the "
                       "base is the remote's tip")
    elif _git(root, "branch", "-r", "--contains", commit).stdout.strip():
        out.append(f"ci.judged_after names {commit[:12]}, which a remote-tracking branch holds: a starting point "
                   "over pushed history is never needed")
    return out


def judge_range(root: Path, spec: str, say=print, landing: bool = False) -> int:
    """`landing`: the commits are reaching the shared branch (a push to it, or a merge queue), where every commit is
    a tested commit; a checkpoint there was not squashed into one, and is refused."""
    found, why = commits(root, spec)
    if why:
        say(f"rig gates --ci: {why}")
        return 1
    say(f"rig gates --ci: {len(found)} commit(s) in {spec}, each judged as its commit hook would have judged it"
        + (", landing on the shared branch" if landing else ""))
    start = starting_point(root, spec.partition("..")[2])
    ok = True
    for c in found:
        skip = verdict_without_judging(root, c)
        if skip:
            say(f"commit {c[:12]} {_field(root, c, '%s')}: {skip}")
            continue
        if landing and checkpoint(root, c):
            say(f"commit {c[:12]} {_field(root, c, '%s')}: REFUSED\n  it is a checkpoint (`Rig-Tested: no "
                "(checkpoint)`): it was made without a passing release run, and every commit that reaches the shared "
                "branch is a tested commit. Squash it into a commit the release run passed, then push again")
            ok = False
            continue
        if start and _git(root, "merge-base", "--is-ancestor", c, start[0]).returncode == 0:
            # H-35, decision 9: listed one by one, never passed in silence. Landing is not opened (O5 c).
            say(f"commit {c[:12]} {_field(root, c, '%s')}: not judged: before the starting point set by ruling "
                f"{start[1]}")
            continue
        ok = judge(root, c, say, base=spec.partition("..")[0]) and ok
    say("rig gates --ci: " + ("every commit passes" if ok else "refused: fix the commits named above"))
    return 0 if ok else 1


def pre_push(root: Path, lines: list[str], say=print) -> int:
    """git's pre-push hook: the commits being pushed, from the lines git gives on stdin (decision 15.5). A push to
    the default branch is landing there, so a checkpoint in it is refused as the server would (H-24, decision 5)."""
    from .workflow import default_branch
    shared = f"refs/heads/{default_branch(root)}"
    ok = True
    for line in lines:
        parts = line.split()
        if len(parts) != 4:
            continue
        local_ref, local_sha, remote_ref, remote_sha = parts
        if local_sha == ZERO:                              # a deletion pushes no commit
            continue
        code = judge_range(root, f"{remote_sha}..{local_sha}", say, landing=remote_ref == shared)
        ok = ok and code == 0
    if not ok:
        say("push blocked: the commits named above would be refused by the check on the server")
    return 0 if ok else 1
