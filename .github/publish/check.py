# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The check publish.yml runs before anything is built (H-31, decision 13).

For a tag it refuses unless:

  * the tag is `v` and three numbers, `vMAJOR.MINOR.PATCH`, in full;
  * that version is `intellirig.__version__`, the version in seeds/seed.json and
    the one rig.config.example.json requires;
  * the newest entry of the change log that names a version, `(MAJOR.MINOR.PATCH)`
    at the end of its title line, names that one. The line is read whole, and an
    entry above it with no version, for a change that ships nothing new, is
    passed over (H-37);
  * the tagged commit is on main;
  * the newest run of tests.yml for that commit, started by its push, finished
    and succeeded.

For a run started by hand it skips the tag and checks the rest against the
commit it was started on, with the version `__version__` gives.

A run still going, a failed one, none, and a `gh` call that failed are
different refusals, each naming what to do; none is read as a pass.

Standard library only, beside the change log's one reader
(core/intellirig/changelog.py). Run in the workflow as
`python .github/publish/check.py`; it reads GITHUB_EVENT_NAME, GITHUB_REF,
GITHUB_SHA and GITHUB_REPOSITORY.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SOURCE / "core"))

from intellirig import changelog  # noqa: E402  (the one reader of the change log)

WORKFLOW = "tests.yml"
MAIN = "origin/main"
TAG = re.compile(r"refs/tags/v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
VERSION_LINE = re.compile(r'^__version__ = "([^"]+)"$', re.M)
REQUIREMENT = "intellirig=="
NAMES_A_VERSION = re.compile(r"\(\d+\.\d+\.\d+\)$")


class Refused(Exception):
    """One reason not to publish, worded for the person who reads the run's log."""


def tag_version(ref: str) -> str:
    """The version a tag names. Only the whole form `refs/tags/vMAJOR.MINOR.PATCH` is read; a tag that merely
    starts that way is refused as malformed, never read as its prefix."""
    m = TAG.fullmatch(ref)
    if not m:
        raise Refused(f"the tag {ref.removeprefix('refs/tags/')!r} is not v and three numbers (vMAJOR.MINOR.PATCH, "
                      f"no leading zeros, nothing after); delete it and push the tag the change log names")
    return ".".join(m.groups())


def versions(root: Path) -> dict:
    """{file: the version it states} for the three files a release sets."""
    init = (root / "core/intellirig/__init__.py").read_text(encoding="utf-8")
    m = VERSION_LINE.search(init)
    found = {"core/intellirig/__init__.py": m.group(1) if m else None}
    found["seeds/seed.json"] = json.loads((root / "seeds/seed.json").read_text(encoding="utf-8")).get("version")
    requires = json.loads((root / "rig.config.example.json").read_text(encoding="utf-8")).get("requires") or []
    pins = [r[len(REQUIREMENT):] for r in requires if isinstance(r, str) and r.startswith(REQUIREMENT)]
    found["rig.config.example.json"] = pins[0] if len(pins) == 1 else None
    return found


def version_problems(root: Path, version: str) -> list:
    return [f"{path} says {stated!r}, not {version!r}; the tag and every version file must agree"
            for path, stated in versions(root).items() if stated != version]


def changelog_problem(root: Path, version: str):
    entries = changelog.read(root / "docs/history/change-log.md")
    if not entries:
        return "docs/history/change-log.md has no entry; a version is published only after its release commit"
    for entry in entries:
        line = entry["text"].split("\n", 1)[0].strip()      # whole: the reader's `title` stops at 160 characters
        if NAMES_A_VERSION.search(line):
            if line.endswith(f"({version})"):
                return None
            return (f"the change log's newest entry that names a version, {line[-60:]!r}, does not name "
                    f"{version} in its title; tag the commit of that version's release")
    return ("no entry of docs/history/change-log.md names a version at the end of its title; a version is "
            "published only after its release commit")


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, stdin=subprocess.DEVNULL)


def on_main_problem(root: Path, sha: str, main: str = MAIN):
    r = git(root, "merge-base", "--is-ancestor", sha, main)
    if r.returncode == 0:
        return None
    if r.returncode == 1:
        return f"the commit {sha[:12]} is not on main; tag a commit that a merged pull request put on main"
    raise Refused(f"could not tell whether {sha[:12]} is on main: {(r.stderr or r.stdout).strip()[:300]}")


def gh_runs(root: Path, repository: str, sha: str) -> list:
    """tests.yml's runs for one commit started by a push, through gh with the workflow's own token."""
    r = subprocess.run(["gh", "api", f"repos/{repository}/actions/workflows/{WORKFLOW}/runs"
                        f"?head_sha={sha}&event=push&per_page=20"],
                       cwd=root, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    if r.returncode:
        raise LookupError(f"could not read {WORKFLOW}'s runs through gh: {(r.stderr or r.stdout).strip()[:300]}")
    return json.loads(r.stdout).get("workflow_runs") or []


def tier_1_problem(runs: list, sha: str):
    pushed = [run for run in runs if run.get("event") == "push" and run.get("head_sha") == sha]
    if not pushed:
        return (f"no {WORKFLOW} run started by the push of {sha[:12]} to main; "
                f"tier 1 must pass on main before a version is published")
    run = max(pushed, key=lambda x: x.get("created_at") or "")
    name = f"{WORKFLOW} run {run.get('id')}" + (f" ({run['html_url']})" if run.get("html_url") else "")
    if run.get("status") != "completed":
        return f"tier 1 has not finished for {sha[:12]}: {name} is {run.get('status')}; start this again when it has"
    if run.get("conclusion") != "success":
        return f"tier 1 did not pass for {sha[:12]}: {name} concluded {run.get('conclusion')}"
    return None


def check(root: Path, event: str, ref: str, sha: str, repository: str, runs_for=gh_runs, main: str = MAIN) -> list:
    """Every reason not to publish this commit, or none."""
    problems = []
    try:
        if event == "push":
            version = tag_version(ref)
        elif event == "workflow_dispatch":
            version = versions(root)["core/intellirig/__init__.py"] or ""
        else:
            return [f"publish.yml runs for a tag push or by hand, not for {event!r}"]
    except Refused as e:
        return [str(e)]
    problems += version_problems(root, version)
    problem = changelog_problem(root, version)
    if problem:
        problems.append(problem)
    try:
        problem = on_main_problem(root, sha, main)
    except Refused as e:
        problem = str(e)
    if problem:
        problems.append(problem)
    try:
        problem = tier_1_problem(runs_for(root, repository, sha), sha)
    except LookupError as e:
        problem = f"{e}; nothing was read as a pass, so run this job again"
    if problem:
        problems.append(problem)
    return problems


def main() -> int:
    env = os.environ
    problems = check(SOURCE, env.get("GITHUB_EVENT_NAME", ""), env.get("GITHUB_REF", ""), env.get("GITHUB_SHA", ""),
                     env.get("GITHUB_REPOSITORY", ""))
    for problem in problems:
        print(f"publish check: refused: {problem}")
    if not problems:
        print(f"publish check: {env.get('GITHUB_REF')} at {env.get('GITHUB_SHA', '')[:12]} may be published")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
