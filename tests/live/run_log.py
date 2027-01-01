# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The test-run log (H-13 Amendment 7): one committed line per test run.

rig/records/test-runs.jsonl keeps a line for every run of tier 1, 2 or 3 and
for every manual acceptance result, so a run can be traced later. A run's
line holds:
- its id, its tier, the commit, and whether the tree was clean;
- when it started, how long it took, and its status;
- each scenario's or job's result;
- for tier 1, each job's seconds, the jobs that ran past two thirds of their
  `timeout-minutes`, and the jobs that could not be compared with a limit
  (H-38; rule a-ci-job-keeps-a-margin-under-its-limit). Recording such a run
  prints each of those jobs, and still records it;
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


def _product():
    """The product's test-run module (H-20, decision 17): this tool writes its lines through it."""
    core = str(SOURCE / "core")
    if core not in sys.path:
        sys.path.insert(0, core)
    from intellirig import test_runs
    return test_runs


def read(root: Path | None = None) -> list[dict]:
    return _product().read_file((root or SOURCE) / LOG)


def append(line: dict, root: Path | None = None) -> dict:
    return _product().append_file((root or SOURCE) / LOG, line, LOG.as_posix())


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def stamp(iso: str) -> str:
    """2026-12-07T20:27:05+00:00 -> 20261207T202705Z"""
    digits = re.sub(r"[^0-9T]", "", iso)
    return digits[:15] + "Z"


CLAUDE_CODE = "claude-code"


def agent_of(line: dict) -> str:
    """The agent a tier-3 line or report is about. One that names none is Claude Code's, as every one written before
    H-41 is."""
    return line.get("agent_name") or CLAUDE_CODE


def tier3_run(commit: str, started: str, agent: str = CLAUDE_CODE) -> str:
    """A tier-3 run's id. Another agent's holds its name (H-41, decision 9), so that no reader looking for Claude
    Code's runs of a commit finds it."""
    return f"tier3-{'' if agent == CLAUDE_CODE else agent + '-'}{commit[:12]}-{stamp(started)}"


def tier3_report_name(commit: str, started: str, agent: str = CLAUDE_CODE) -> str:
    return tier3_run(commit, started, agent) + ".json"


def from_tier3(report_path: Path, root: Path | None = None) -> dict:
    root = root or SOURCE
    rep = json.loads(report_path.read_text(encoding="utf-8"))
    sessions = [s for sc in rep["scenarios"] for s in sc.get("sessions", [])]
    try:
        where = report_path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        where = report_path.name
    scenarios: dict[str, str] = {}
    for sc in rep["scenarios"]:           # played more than once (H-26, decision 13): passed only if every play was
        if scenarios.get(sc["scenario"], "passed") == "passed":
            scenarios[sc["scenario"]] = sc["status"]
    line = {
        "run": tier3_run(rep["commit"], rep["started"], agent_of(rep)), "tier": 3, "commit": rep["commit"],
        "clean": rep.get("dirty") is False, "started": rep["started"], "seconds": rep.get("seconds"),
        "status": rep["status"], "scenarios": scenarios,
        "cost_usd": rep.get("cost_usd"), "models": rep.get("models", []), "agent": rep.get("agent_version") or rep.get("claude_code"),
        "credentials_in_environment": rep.get("credentials_in_environment", []),
        "report": {"path": where, "sha256": sha256(report_path)},
        "sessions": [s["session_id"] for s in sessions if s.get("session_id")],
    }
    if rep.get("agent_name"):             # which agent ran (H-41, decision 9); a line without it is Claude Code's
        line["agent_name"] = rep["agent_name"]
    if rep.get("matrix"):                 # each scenario's passes out of its runs per model, and what each reported
        line["matrix"] = rep["matrix"]
    if rep.get("proxy"):                  # the declared proxy the sessions went through: its name and version
        line["proxy"] = rep["proxy"]
    return line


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


RULE = "a-ci-job-keeps-a-margin-under-its-limit"
EXPRESSION = re.compile(r"\$\{\{.*?\}\}")


def job_limits(workflow: str) -> list[tuple[re.Pattern, int | None]]:
    """Each job of a workflow file: the name GitHub gives it, as a pattern, and its `timeout-minutes` (None when
    the job sets none). The name is the job's `name` line, or its key when it has none, as the workflow's writer
    gave it; each `${{ ... }}` expression in it stands for whatever a run filled in."""
    import yaml
    doc = yaml.safe_load(workflow)
    jobs = doc.get("jobs") if isinstance(doc, dict) else None
    out = []
    for key, job in (jobs or {}).items():
        if not isinstance(job, dict):
            continue
        name = str(job.get("name") or key)
        pattern = ".+?".join(re.escape(part) for part in EXPRESSION.split(name))
        limit = job.get("timeout-minutes")
        out.append((re.compile(pattern), limit if type(limit) is int else None))
    return out


def _seconds(job: dict) -> int | None:
    """The seconds between a job's start and its end, as GitHub recorded them; None when either is missing."""
    from datetime import datetime
    try:
        start, end = (datetime.fromisoformat(job[k].replace("Z", "+00:00")) for k in ("started_at", "completed_at"))
    except (KeyError, AttributeError, ValueError):
        return None
    return round((end - start).total_seconds())


def margins(jobs: list[dict], limits: list[tuple[re.Pattern, int | None]] | None, why_none: str = "") -> dict:
    """What a run's jobs took against two thirds of their limits (H-38, decision 9; D-H-35-4): `job_seconds`, each
    job's seconds; `past_margin`, the jobs past two thirds of their `timeout-minutes`; `not_judged`, each job that
    could not be compared, with why. A job is never passed in silence: one with no end time, one whose name no job
    of the workflow has, one whose name jobs with different limits have, and one whose job sets no limit are all
    under `not_judged`."""
    seconds, past, not_judged = {}, [], {}
    for job in jobs:
        name, took = job["name"], _seconds(job)
        if took is not None:
            seconds[name] = took
        found = {limit for pattern, limit in limits or [] if pattern.fullmatch(name)}
        if took is None:
            not_judged[name] = "GitHub gives it no start or no end time"
        elif limits is None:
            not_judged[name] = why_none or "the workflow file was not read"
        elif not found:
            not_judged[name] = "no job of the workflow has this name"
        elif len(found) > 1:
            not_judged[name] = "jobs of the workflow with different limits have this name"
        elif None in found:
            not_judged[name] = "its job sets no timeout-minutes"
        elif took * 3 > min(found) * 60 * 2:
            past.append(name)
    return {"job_seconds": seconds, "past_margin": past, "not_judged": not_judged}


def from_tier1(run: dict, jobs: list[dict], limits: list[tuple[re.Pattern, int | None]] | None = None,
               judged: bool = False, why_none: str = "") -> dict:
    """A tier-1 run's line. With `judged`, it also holds what `margins` found; `limits` is `job_limits` of the
    workflow file at the run's commit, or None when that file could not be read (`why_none`)."""
    line = {
        "run": f"tier1-{run['id']}", "tier": 1, "commit": run["head_sha"], "clean": True,
        "started": run.get("run_started_at") or run.get("created_at"), "seconds": None,
        "status": _conclusion(run), "scenarios": {j["name"]: j.get("conclusion") or j.get("status") for j in jobs},
        "report": {"artifact": None, "sha256": None}, "url": run.get("html_url"),
    }
    if judged or limits is not None:
        line.update(margins(jobs, limits, why_none))
    return line


def clock(seconds: int) -> str:
    return f"{seconds // 60}m{seconds % 60:02d}s"


def margin_lines(line: dict, limits: list[tuple[re.Pattern, int | None]] | None) -> list[str]:
    """What recording a tier-1 run says about its jobs' margins: a line for each job past the mark, with its time,
    the mark and the rule, and a line for each job not judged."""
    out = []
    for name in line.get("past_margin") or []:
        limit = min(lim for pattern, lim in limits or [] if lim is not None and pattern.fullmatch(name))
        out.append(f"past two thirds of its limit: {name} took {clock(line['job_seconds'][name])}, and the mark is "
                   f"{clock(limit * 60 * 2 // 3)} of {limit} minutes (rule {RULE})")
    out += [f"not judged against a limit: {name}: {why}" for name, why in (line.get("not_judged") or {}).items()]
    return out


def manual(root: Path, plan: str, row: str, message: str, at: str) -> dict:
    """A manual result, from the person's own message, built by the product (H-20, decision 17). The person is who
    git says is working in this clone."""
    return _product().manual_line(root, plan, row, message, at)


def gh(*args: str) -> str:
    r = subprocess.run(["gh", *args], cwd=SOURCE, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"gh {' '.join(args[:2])} failed: {(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout


def workflow_at(run: dict) -> tuple[str | None, str]:
    """The text of the workflow file a run names (`path`), at the run's commit, through gh; or None and why."""
    path, sha = run.get("path"), run.get("head_sha")
    if not path or not sha:
        return None, "the run's record names no workflow file or no commit"
    r = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github.raw",
                        f"repos/{{owner}}/{{repo}}/contents/{path}?ref={sha}"], cwd=SOURCE, capture_output=True,
                       text=True, encoding="utf-8", stdin=subprocess.DEVNULL)
    if r.returncode or not r.stdout.strip():
        return None, f"{path} could not be read at {sha[:12]} through gh"
    return r.stdout, ""


def describe(r: dict) -> str:
    if r["tier"] == "manual":
        return f"{r['run']}: {r['row']} of {r['plan']}, by {r['by']['name']} at {r['started']} on {r['commit'][:12]}: \"{r['words']}\""
    # Tier 3 says `passed`; GitHub, for tier 1's jobs and tier 2's run, says `success` (H-14 Amendment 1).
    passed = sum(v in ("passed", "success") for v in r["scenarios"].values())
    # H-38: a tier-1 line recorded with its jobs' times says how many ran past two thirds of their limit, and how
    # many could not be compared; a line recorded before then holds neither and reads as it did.
    margin = "".join(f"; {len(r[key])} job(s) {said}" for key, said in
                     (("past_margin", "past two thirds of their limit"), ("not_judged", "not judged against a limit"))
                     if r.get(key))
    by = f", by {agent_of(r)}" if r["tier"] == 3 and agent_of(r) != CLAUDE_CODE else ""
    return (f"{r['run']}: {r['status']} on {r['commit'][:12]}{'' if r['clean'] else ' (tree not clean)'}{by}, "
            f"{passed} of {len(r['scenarios'])} passed{margin}")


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
    said: list[str] = []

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
                workflow, why = workflow_at(run)
                limits = job_limits(workflow) if workflow is not None else None
                line = from_tier1(run, jobs, limits, judged=True, why_none=why)
                said = margin_lines(line, limits)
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
    for text in said:                     # the run is recorded either way: exit 1 here means nothing was recorded
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
