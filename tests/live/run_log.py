# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The test-run log (H-13 Amendment 7): one committed line per test run.

rig/records/test-runs.jsonl keeps a line for every run of tier 1, 2 or 3 and
for every manual acceptance result, so a run can be traced later. A run's
line holds:
- its id, its tier, the commit, and whether the tree was clean;
- when it started, how long it took, and its status;
- each scenario's or job's result;
- the cost, the models and the agent's version, where the tier reports them;
- where the full record is: the report's path or artifact with its sha256,
  the run's URL, and for tier 3 the Claude Code session ids. Transcripts stay
  on the machine that ran them (Amendment 3).

A manual line holds the plan, the row, the person (name and login, as git
records them), their own words, the time of their message, and the commit
they tested. It is recorded only from the person's own message.

A line is never rewritten, and a run id is never recorded twice. The format
is the one the product will use for every project (D-H-13-4).

    python tests/live/run_log.py tier3 rig/reports/tier3-<commit>-<time>.json
    python tests/live/run_log.py tier2 <GitHub run id>   # the run and its report artifact, through gh
    python tests/live/run_log.py tier1 <GitHub run id>   # the run and its jobs, through gh
    python tests/live/run_log.py manual <plan> <row> --message "<their words>" --at <UTC time of the message>
    python tests/live/run_log.py show [<commit>]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[2]
LOG = Path("rig") / "records" / "test-runs.jsonl"
UTC = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(root: Path | None = None) -> list[dict]:
    path = (root or SOURCE) / LOG
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def append(line: dict, root: Path | None = None) -> dict:
    root = root or SOURCE
    if any(r["run"] == line["run"] for r in read(root)):
        raise ValueError(f"run {line['run']} is already in {LOG.as_posix()}; a line is never recorded twice")
    path = root / LOG
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(line, sort_keys=True) + "\n")
    return line


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def stamp(iso: str) -> str:
    """2026-12-07T20:27:05+00:00 -> 20261207T202705Z"""
    digits = re.sub(r"[^0-9T]", "", iso)
    return digits[:15] + "Z"


def tier3_report_name(commit: str, started: str) -> str:
    return f"tier3-{commit[:12]}-{stamp(started)}.json"


def from_tier3(report_path: Path, root: Path | None = None) -> dict:
    root = root or SOURCE
    rep = json.loads(report_path.read_text(encoding="utf-8"))
    sessions = [s for sc in rep["scenarios"] for s in sc.get("sessions", [])]
    try:
        where = report_path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        where = report_path.name
    return {
        "run": f"tier3-{rep['commit'][:12]}-{stamp(rep['started'])}", "tier": 3, "commit": rep["commit"],
        "clean": rep.get("dirty") is False, "started": rep["started"], "seconds": rep.get("seconds"),
        "status": rep["status"], "scenarios": {sc["scenario"]: sc["status"] for sc in rep["scenarios"]},
        "cost_usd": rep.get("cost_usd"), "models": rep.get("models", []), "agent": rep.get("claude_code"),
        "credentials_in_environment": rep.get("credentials_in_environment", []),
        "report": {"path": where, "sha256": sha256(report_path)},
        "sessions": [s["session_id"] for s in sessions if s.get("session_id")],
    }


def _conclusion(run: dict) -> str:
    return "passed" if run.get("conclusion") == "success" else (run.get("conclusion") or run.get("status") or "unknown")


def from_tier2(run: dict, report_path: Path | None) -> dict:
    rep = json.loads(report_path.read_text(encoding="utf-8")) if report_path else {}
    return {
        "run": f"tier2-{run['id']}", "tier": 2, "commit": run["head_sha"], "clean": True,
        "started": run.get("run_started_at") or run.get("created_at"), "seconds": rep.get("seconds"),
        "status": _conclusion(run), "scenarios": {e["scenario"]: e["status"] for e in rep.get("scenarios", [])},
        "report": ({"artifact": f"live-report-{run['head_sha']}", "sha256": sha256(report_path)} if report_path
                   else {"artifact": None, "sha256": None}),
        "url": run.get("html_url"),
    }


def from_tier1(run: dict, jobs: list[dict]) -> dict:
    return {
        "run": f"tier1-{run['id']}", "tier": 1, "commit": run["head_sha"], "clean": True,
        "started": run.get("run_started_at") or run.get("created_at"), "seconds": None,
        "status": _conclusion(run), "scenarios": {j["name"]: j.get("conclusion") or j.get("status") for j in jobs},
        "report": {"artifact": None, "sha256": None}, "url": run.get("html_url"),
    }


def manual(root: Path, plan: str, row: str, message: str, at: str) -> dict:
    """A manual result, from the person's own message. The person is who git says is working in this clone."""
    if not message.strip():
        raise ValueError("a manual result needs the person's own words (--message); it is never recorded for them")
    if not UTC.match(at or ""):
        raise ValueError("--at is the UTC time of the person's message, YYYY-MM-DDTHH:MM:SSZ, as for rig approve")
    if not (root / plan).is_file():
        raise ValueError(f"no plan at {plan}")
    rows = re.findall(r"^\| ([A-Z]\d+) \| ([a-z-]+) \|", (root / plan).read_text(encoding="utf-8"), re.M)
    kinds = dict(rows)
    if row not in kinds:
        raise ValueError(f"{plan} has no acceptance row {row}")
    if not kinds[row].startswith("manual"):
        raise ValueError(f"{row} is a {kinds[row]} row; only a manual row is settled by a person's words")
    return {
        "run": f"manual-{Path(plan).stem}-{row}-{stamp(at)}", "tier": "manual", "plan": plan, "row": row,
        "commit": git(root, "rev-parse", "HEAD"), "clean": not git(root, "status", "--porcelain"),
        "started": at, "status": "recorded",
        "by": {"name": git(root, "config", "user.name"), "email": git(root, "config", "user.email")},
        "words": message,
    }


def gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], cwd=SOURCE, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"gh {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


def describe(r: dict) -> str:
    if r["tier"] == "manual":
        return f"{r['run']}: {r['row']} of {r['plan']}, by {r['by']['name']} at {r['started']} on {r['commit'][:12]}: \"{r['words']}\""
    # Tier 3 says `passed`; GitHub, for tier 1's jobs and tier 2's run, says `success` (H-14 Amendment 1).
    passed = sum(v in ("passed", "success") for v in r["scenarios"].values())
    return (f"{r['run']}: {r['status']} on {r['commit'][:12]}{'' if r['clean'] else ' (tree not clean)'}, "
            f"{passed} of {len(r['scenarios'])} passed")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="run_log.py", description="Record or show test runs (H-13 Amendment 7).")
    sub = ap.add_subparsers(dest="kind", required=True)
    sub.add_parser("tier3").add_argument("report")
    sub.add_parser("tier2").add_argument("run_id")
    sub.add_parser("tier1").add_argument("run_id")
    m = sub.add_parser("manual")
    m.add_argument("plan")
    m.add_argument("row")
    m.add_argument("--message", required=True, help="the person's own words, verbatim")
    m.add_argument("--at", required=True, help="the UTC time of their message, YYYY-MM-DDTHH:MM:SSZ")
    sub.add_parser("show").add_argument("commit", nargs="?")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)

    if a.kind == "show":
        for r in read():
            if not a.commit or r["commit"].startswith(a.commit):
                print(describe(r))
        return 0
    try:
        if a.kind == "tier3":
            line = from_tier3(Path(a.report))
        elif a.kind == "manual":
            line = manual(SOURCE, a.plan, a.row, a.message, a.at)
        else:
            run = json.loads(gh("api", f"repos/{{owner}}/{{repo}}/actions/runs/{a.run_id}"))
            if a.kind == "tier1":
                jobs = json.loads(gh("api", f"repos/{{owner}}/{{repo}}/actions/runs/{a.run_id}/jobs?per_page=100"))["jobs"]
                line = from_tier1(run, jobs)
            else:
                with tempfile.TemporaryDirectory() as tmp:
                    gh("run", "download", a.run_id, "-n", f"live-report-{run['head_sha']}", "-D", tmp)
                    found = list(Path(tmp).rglob("live-report.json"))
                    line = from_tier2(run, found[0] if found else None)
        append(line)
    except ValueError as e:
        print(f"run log: {e}")
        return 1
    print(f"recorded in {LOG.as_posix()}: {describe(line)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
