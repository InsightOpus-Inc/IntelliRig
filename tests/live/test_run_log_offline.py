# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The test-run log (H-13 Amendment 7, row A18): every run traceable, manual results by their person."""
import json
import subprocess
import sys

import pytest

import run_log
from test_release_check_offline import git, repo, tier3_report  # noqa: F401

PLAN = "docs/records/plans/X-1-plan.md"


def test_a_tier_3_line_holds_what_traces_the_run_and_a_run_is_never_recorded_twice(repo):  # noqa: F811
    head = git(repo, "rev-parse", "HEAD")
    path = tier3_report(repo, head)
    line = run_log.append(run_log.from_tier3(path, repo), repo)
    assert line == {
        "run": f"tier3-{head[:12]}-20261207T202705Z", "tier": 3, "commit": head, "clean": True,
        "started": "2026-12-07T20:27:05+00:00", "seconds": 10, "status": "passed",
        "scenarios": {"a01-x": "passed", "a02-y": "passed"}, "cost_usd": 0.1, "models": ["m"],
        "agent": "2.1.284 (Claude Code)", "credentials_in_environment": [],
        "report": {"path": path.relative_to(repo).as_posix(), "sha256": run_log.sha256(path)}, "sessions": ["s1"]}
    before = (repo / run_log.LOG).read_bytes()
    with pytest.raises(ValueError, match="already in rig/records/test-runs.jsonl"):
        run_log.append(run_log.from_tier3(path, repo), repo)
    assert (repo / run_log.LOG).read_bytes() == before


def test_two_runs_on_one_commit_keep_two_reports_and_two_lines(repo):  # noqa: F811
    head = git(repo, "rev-parse", "HEAD")
    a = tier3_report(repo, head, status="failed")
    b = tier3_report(repo, head, started="2026-12-07T21:03:00+00:00")
    assert a != b and a.is_file() and b.is_file()
    for p in (a, b):
        run_log.append(run_log.from_tier3(p, repo), repo)
    assert [r["status"] for r in run_log.read(repo)] == ["failed", "passed"]


def test_tier_1_and_tier_2_lines_come_from_the_github_run(repo, tmp_path):  # noqa: F811
    run = {"id": 7, "head_sha": "a" * 40, "conclusion": "success", "run_started_at": "2026-12-08T05:41:00Z",
           "html_url": "https://github.invalid/runs/7"}
    report = tmp_path / "live-report.json"
    report.write_text(json.dumps({"seconds": 300, "scenarios": [{"scenario": "g01", "status": "passed"},
                                                               {"scenario": "g09", "status": "waiting"}]}))
    t2 = run_log.from_tier2(run, report)
    assert t2["run"] == "tier2-7" and t2["status"] == "passed" and t2["scenarios"] == {"g01": "passed", "g09": "waiting"}
    assert t2["report"] == {"artifact": f"live-report-{'a' * 40}", "sha256": run_log.sha256(report)}
    assert t2["url"] == "https://github.invalid/runs/7"
    t1 = run_log.from_tier1({**run, "id": 8, "conclusion": "failure"},
                            [{"name": "ubuntu-latest py3.10 shard 1/4", "conclusion": "success"},
                             {"name": "windows-latest py3.10 shard 2/4", "conclusion": "failure"}])
    assert t1["run"] == "tier1-8" and t1["status"] == "failure"
    assert t1["scenarios"] == {"ubuntu-latest py3.10 shard 1/4": "success", "windows-latest py3.10 shard 2/4": "failure"}


def test_a_summary_counts_githubs_success_as_a_pass():
    """H-14 Amendment 1, A3: tier 1's first run had three jobs pass and was shown as 0 of 8."""
    jobs = [{"name": f"{os} shard {n}/4", "conclusion": "success" if os == "ubuntu" and n != 3 else "failure"}
            for os in ("ubuntu", "windows") for n in range(1, 5)]
    t1 = run_log.from_tier1({"id": 9, "head_sha": "b" * 40, "conclusion": "failure",
                             "run_started_at": "2026-12-08T00:57:46Z", "html_url": "https://github.invalid/runs/9"}, jobs)
    assert run_log.describe(t1) == f"tier1-9: failure on {'b' * 12}, 3 of 8 passed"
    t3 = {"run": "tier3-x", "tier": 3, "commit": "c" * 40, "clean": False, "status": "passed",
          "scenarios": {"a01": "passed", "a02": "failed"}}
    assert run_log.describe(t3) == f"tier3-x: passed on {'c' * 12} (tree not clean), 1 of 2 passed"


@pytest.fixture
def planned(repo):  # noqa: F811
    p = repo / PLAN
    p.parent.mkdir(parents=True)
    p.write_text("| id | kind | status | workspace | steps | expected | evidence |\n|---|---|---|---|---|---|---|\n"
                 "| A1 | auto | OPEN | n/a | x | y | |\n| M1 | manual-post-release | OPEN | owner | x | y | |\n")
    return repo


def test_a_manual_result_records_the_person_their_words_the_time_and_the_commit(planned):
    head = git(planned, "rev-parse", "HEAD")
    line = run_log.manual(planned, PLAN, "M1", "M1 done: the organization, the secrets and the App are in place",
                          "2026-12-08T09:15:02Z")
    assert line == {"run": "manual-X-1-plan-M1-20261208T091502Z", "tier": "manual", "plan": PLAN, "row": "M1",
                    "commit": head, "clean": False, "started": "2026-12-08T09:15:02Z", "status": "recorded",
                    "by": {"name": "t", "email": "t@example.invalid"},
                    "words": "M1 done: the organization, the secrets and the App are in place"}


@pytest.mark.parametrize("row, words, at, why", [
    ("M1", "  ", "2026-12-08T09:15:02Z", "needs the person's own words"),
    ("M1", "done", "now", "UTC time of the person's message"),
    ("A1", "done", "2026-12-08T09:15:02Z", "only a manual row is settled by a person's words"),
    ("M9", "done", "2026-12-08T09:15:02Z", "has no acceptance row M9"),
])
def test_a_manual_result_without_the_persons_message_or_for_a_row_that_is_not_manual_is_refused(planned, row, words, at, why):
    with pytest.raises(ValueError, match=why):
        run_log.manual(planned, PLAN, row, words, at)


def test_show_lists_a_run_and_a_manual_result(planned, capsys, monkeypatch):
    head = git(planned, "rev-parse", "HEAD")
    run_log.append(run_log.from_tier3(tier3_report(planned, head), planned), planned)
    run_log.append(run_log.manual(planned, PLAN, "M1", "looks right", "2026-12-08T09:15:02Z"), planned)
    monkeypatch.setattr(run_log, "SOURCE", planned)
    assert run_log.main(["show"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0] == f"tier3-{head[:12]}-20261207T202705Z: passed on {head[:12]}, 2 of 2 passed"
    assert out[1].startswith(f"manual-X-1-plan-M1-20261208T091502Z: M1 of {PLAN}, by t at 2026-12-08T09:15:02Z")


def test_this_repository_logs_the_run_that_counts_for_a14():
    """The log's first line is the tier-3 run of 2026-12-07T20:27:05Z, recorded from the report kept from H-13."""
    lines = run_log.read()
    first = lines[0]
    assert first["tier"] == 3 and first["started"] == "2026-12-07T20:27:05+00:00" and first["status"] == "passed"
    assert len(first["scenarios"]) == 6 and set(first["scenarios"].values()) == {"passed"}
    assert first["credentials_in_environment"] == [] and len(first["sessions"]) == 7


def test_the_tools_parse_and_print_their_usage():
    r = subprocess.run([sys.executable, "tests/live/run_log.py", "--help"], cwd=run_log.SOURCE, capture_output=True, text=True)
    assert r.returncode == 0 and "tier3" in r.stdout and "manual" in r.stdout


def test_h41_a5_a_line_names_its_agent_and_one_without_a_name_is_claude_codes(repo):  # noqa: F811
    head = git(repo, "rev-parse", "HEAD")
    old = run_log.from_tier3(tier3_report(repo, head), repo)
    mine = run_log.from_tier3(tier3_report(repo, head, agent="codex"), repo)
    assert "agent_name" not in old and run_log.agent_of(old) == "claude-code"
    assert (mine["agent_name"], mine["run"]) == ("codex", f"tier3-codex-{head[:12]}-20261207T202705Z")
    assert mine["run"] != old["run"]                           # one second, one commit, two agents: two runs
    assert run_log.describe(old) == f"tier3-{head[:12]}-20261207T202705Z: passed on {head[:12]}, 2 of 2 passed"
    assert run_log.describe(mine).endswith(f"passed on {head[:12]}, by codex, 2 of 2 passed")
