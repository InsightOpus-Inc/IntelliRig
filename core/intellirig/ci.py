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
  commit made by anyone else, or pushed directly, is judged like any other.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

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


def judge(root: Path, commit: str, say=print) -> bool:
    """Judge one commit as its hooks would have when it was made: pre-commit's gates, then commit-msg's."""
    parents = _field(root, commit, "%P").split()
    short = commit[:12]
    subject = _field(root, commit, "%s")
    if not parents:
        say(f"commit {short} {subject}\n  the repository's first commit: nothing was committed to judge it by")
        return True
    parent = parents[0]
    env = _clean_env()
    tmp = Path(tempfile.mkdtemp(prefix="rig-ci-"))
    work = tmp / "w"
    try:
        r = _git(root, "worktree", "add", "--detach", "--quiet", str(work), parent, env=env)
        if r.returncode:
            say(f"commit {short} {subject}\n  FAIL could not make a worktree at its parent: {r.stderr.strip()}")
            return False
        r = _git(work, "read-tree", "-m", "-u", parent, commit, env=env)
        if r.returncode:
            say(f"commit {short} {subject}\n  FAIL could not lay the commit over its parent: {r.stderr.strip()}")
            return False
        who = {"GIT_AUTHOR_NAME": _field(root, commit, "%an"), "GIT_AUTHOR_EMAIL": _field(root, commit, "%ae"),
               "GIT_COMMITTER_NAME": _field(root, commit, "%cn"), "GIT_COMMITTER_EMAIL": _field(root, commit, "%ce")}
        run_env = {**env, **who, CI_ENV: "1", JUDGED_AUTHOR_ENV: who["GIT_AUTHOR_EMAIL"]}
        core = str(Path(__file__).resolve().parents[1])
        if (Path(core) / "intellirig").is_dir():          # run from source: the gates import this same package
            run_env["PYTHONPATH"] = os.pathsep.join(x for x in (core, run_env.get("PYTHONPATH", "")) if x)
        gates = subprocess.run([sys.executable, "-m", "intellirig.gates"], cwd=work, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", env=run_env, stdin=subprocess.DEVNULL)
        message = tmp / "MESSAGE"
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
    finally:
        _git(root, "worktree", "remove", "--force", str(work), env=env)
        shutil.rmtree(tmp, ignore_errors=True)
        _git(root, "worktree", "prune", env=env)


def checkpoint(root: Path, commit: str) -> bool:
    """Does the commit say it was made without a passing release run (H-20, decision 18)?"""
    from .test_runs import CHECKPOINT
    return CHECKPOINT in _field(root, commit, "%B")


def judge_range(root: Path, spec: str, say=print, landing: bool = False) -> int:
    """`landing`: the commits are reaching the shared branch (a push to it, or a merge queue), where every commit is
    a tested commit; a checkpoint there was not squashed into one, and is refused."""
    found, why = commits(root, spec)
    if why:
        say(f"rig gates --ci: {why}")
        return 1
    say(f"rig gates --ci: {len(found)} commit(s) in {spec}, each judged as its commit hook would have judged it"
        + (", landing on the shared branch" if landing else ""))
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
        ok = judge(root, c, say) and ok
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
