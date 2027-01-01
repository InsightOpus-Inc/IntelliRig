# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The release check of H-13 section E (Amendment 4, point 4).

A release here is two commits: the work commit, then the release commit that
stages the change log. Before the release commit is made, HEAD is the work
commit, and this check asks three things of it:

  1. a tier-3 run for HEAD in the test-run log (rig/records/test-runs.jsonl)
     that passed and was made from a clean tree, whose report is on this
     machine with the sha256 the log holds;
  2. a tier-2 run of live.yml for HEAD whose latest attempt succeeded, read
     through the GitHub API with the owner's own `gh` login, and recorded in
     the test-run log;
  3. that the staged change touches only docs/**, rig/records/** and the
     change log.

Each refusal names the report, the run or the file. It runs as
`python tests/live/release_check.py`, and joins this repository's level 2 in
the commit after the first passing tier-2 and tier-3 runs (Rollout).
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import run_log

SOURCE = Path(__file__).resolve().parents[2]
WORKFLOW = "live.yml"
ALLOWED = ("docs/", "rig/records/")
CHANGE_LOG = "docs/history/change-log.md"


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def gh_runs(root: Path, sha: str) -> list[dict]:
    """live.yml's runs for one commit, through the owner's `gh` login."""
    r = subprocess.run(["gh", "api", f"repos/{{owner}}/{{repo}}/actions/workflows/{WORKFLOW}/runs?head_sha={sha}&per_page=20"],
                       cwd=root, capture_output=True, text=True)
    if r.returncode:
        raise LookupError(f"could not read {WORKFLOW}'s runs through gh: {(r.stderr or r.stdout).strip()[:300]}")
    return json.loads(r.stdout).get("workflow_runs") or []


def tier3_problem(root: Path, head: str) -> str | None:
    """The newest tier-3 run of Claude Code for HEAD in the test-run log, and its report as logged. Another agent's
    runs are passed over (H-41, decision 9): they are run on demand, and one never stands for Claude Code's."""
    tier3 = [r for r in run_log.read(root) if r.get("tier") == 3 and run_log.agent_of(r) == run_log.CLAUDE_CODE]
    lines = [r for r in tier3 if r.get("commit") == head]
    reports = root / "rig" / "reports"
    if not lines:
        here = sorted(reports.glob(f"tier3-{head[:12]}*.json"))
        if here:
            rel = here[-1].relative_to(root).as_posix()
            return (f"{rel} is not in the test-run log ({run_log.LOG.as_posix()}). "
                    f"Record it: `python tests/live/run_log.py tier3 {rel}`")
        hint = f"; the latest logged is {tier3[-1]['run']}, for another commit" if tier3 else ""
        return (f"no tier-3 run for {head[:12]} in the test-run log{hint}. "
                f"Run `python tests/live/agent.py` on a clean checkout of this commit")
    line = max(lines, key=lambda r: r.get("started") or "")
    run, rel = line["run"], line["report"]["path"]
    path = root / rel
    if not path.is_file():
        return f"{run}: its report {rel} is not on this machine, so it cannot be checked against the log"
    if run_log.sha256(path) != line["report"]["sha256"]:
        return f"{run}: its report {rel} has changed since it was logged (sha256 differs)"
    if not line.get("clean"):
        return f"{run} was made from a tree that was not clean; run tier 3 again on a clean checkout of {head[:12]}"
    if line.get("status") != "passed":
        failed = [k for k, v in (line.get("scenarios") or {}).items() if v != "passed"]
        extra = f" (not passed: {', '.join(failed)})" if failed else ""
        creds = line.get("credentials_in_environment")
        extra += f" (credentials in the environment: {', '.join(creds)})" if creds else ""
        return f"{run} says {line.get('status')}{extra}"
    return None


def tier2_problem(runs: list[dict], head: str, logged: set[str] = frozenset()) -> str | None:
    if not runs:
        return (f"no {WORKFLOW} run for {head[:12]}. Push the commit and run "
                f"`gh workflow run {WORKFLOW} --ref <branch>`")
    run = max(runs, key=lambda x: x.get("created_at") or "")
    name = f"{WORKFLOW} run {run.get('id')}" + (f" ({run['html_url']})" if run.get("html_url") else "")
    if run.get("status") != "completed":
        return f"the latest {name} for {head[:12]} has not finished: {run.get('status')}"
    if run.get("conclusion") != "success":
        return f"the latest {name} for {head[:12]} concluded {run.get('conclusion')}"
    if f"tier2-{run.get('id')}" not in logged:
        return (f"the latest {name} for {head[:12]} passed but is not in the test-run log. "
                f"Record it: `python tests/live/run_log.py tier2 {run.get('id')}`")
    return None


def staged_problems(staged: list[str]) -> list[str]:
    return [f"the release commit stages {f}, outside docs/**, rig/records/** and the change log; "
            f"commit it with the work first" for f in staged
            if not (f == CHANGE_LOG or f.startswith(ALLOWED))]


def check(root: Path, runs_for=gh_runs) -> list[str]:
    head = git(root, "rev-parse", "HEAD")
    problems = []
    p = tier3_problem(root, head)
    if p:
        problems.append(f"tier 3: {p}")
    try:
        logged = {r["run"] for r in run_log.read(root) if r.get("tier") == 2}
        p = tier2_problem(runs_for(root, head), head, logged)
    except LookupError as e:
        p = str(e)
    if p:
        problems.append(f"tier 2: {p}")
    staged = [f for f in git(root, "diff", "--cached", "--name-only").splitlines() if f]
    problems += staged_problems(staged)
    return problems


def main(argv=None) -> int:
    problems = check(SOURCE)
    for p in problems:
        print(f"release check: {p}")
    if not problems:
        print("release check: tier 2 and tier 3 passed for HEAD, and the release stages only records")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
