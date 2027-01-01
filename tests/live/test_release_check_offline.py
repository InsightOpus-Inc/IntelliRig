# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The release check of section E, with GitHub replaced by a list of runs (rows A8 and A18)."""
import json
import subprocess
from pathlib import Path

import pytest

import release_check
import run_log


def git(root, *args):
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "t@example.invalid")
    git(tmp_path, "config", "user.name", "t")
    (tmp_path / ".gitignore").write_text("rig/reports/\n")
    (tmp_path / "src.py").write_text("x = 1\n")
    git(tmp_path, "add", "-A")
    git(tmp_path, "commit", "-qm", "work")
    return tmp_path


def tier3_report(root, commit, status="passed", dirty=False, started="2026-12-07T20:27:05+00:00", agent=None):
    """A tier-3 report in the shape tests/live/agent.py writes. With no `agent`, as one written before H-41."""
    path = root / "rig/reports" / run_log.tier3_report_name(commit, started, agent or "claude-code")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "tier": 3, "commit": commit, "dirty": dirty, "started": started, "status": status,
        **({"agent_name": agent} if agent else {}),
        "claude_code": "2.1.284 (Claude Code)", "credentials_in_environment": [], "models": ["m"], "cost_usd": 0.1,
        "seconds": 10, "scenarios": [{"scenario": "a01-x", "status": status, "sessions": [{"session_id": "s1"}]},
                                     {"scenario": "a02-y", "status": "passed", "sessions": []}]}))
    return path


def tier3(root, commit, **kw):
    """A tier-3 run, reported and logged, as agent.py does."""
    path = tier3_report(root, commit, **kw)
    run_log.append(run_log.from_tier3(path, root), root)
    return path


def runs(*conclusions):
    """live.yml runs, oldest first, as GitHub's API gives them."""
    return lambda root, sha: [{"id": 100 + i, "status": "completed", "conclusion": c, "head_sha": sha,
                               "created_at": f"2026-12-07T10:0{i}:00Z", "html_url": f"https://github.invalid/r/{100 + i}"}
                              for i, c in enumerate(conclusions)]


def log_tier2(root, run_id, sha):
    run_log.append(run_log.from_tier2({"id": run_id, "head_sha": sha, "conclusion": "success",
                                       "created_at": "2026-12-07T10:00:00Z"}, None), root)


def stage_release(root):
    log = root / "docs/history/change-log.md"
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text("# Change log\n")
    (root / "rig/records").mkdir(parents=True, exist_ok=True)
    (root / "rig/records/x.json").write_text("{}")
    git(root, "add", "docs", "rig/records")


def test_tier_2_refuses_a_failed_run_then_a_missing_one_then_an_unlogged_one_then_passes(repo):
    head = git(repo, "rev-parse", "HEAD")
    tier3(repo, head)
    stage_release(repo)
    failed = release_check.check(repo, runs("success", "failure"))
    assert failed == [f"tier 2: the latest live.yml run 101 (https://github.invalid/r/101) for {head[:12]} concluded failure"]
    missing = release_check.check(repo, runs())
    assert len(missing) == 1 and missing[0].startswith(f"tier 2: no live.yml run for {head[:12]}")
    unlogged = release_check.check(repo, runs("failure", "success"))
    assert unlogged == [f"tier 2: the latest live.yml run 101 (https://github.invalid/r/101) for {head[:12]} passed but is "
                        "not in the test-run log. Record it: `python tests/live/run_log.py tier2 101`"]
    log_tier2(repo, 101, head)
    assert release_check.check(repo, runs("failure", "success")) == []


def test_tier_3_refuses_missing_earlier_unlogged_changed_unclean_and_failed_runs_then_passes(repo):
    earlier = git(repo, "rev-parse", "HEAD")
    tier3(repo, earlier)
    (repo / "src.py").write_text("x = 2\n")
    git(repo, "commit", "-qam", "more work")
    head = git(repo, "rev-parse", "HEAD")
    log_tier2(repo, 100, head)
    ok = runs("success")

    missing = release_check.check(repo, ok)
    assert len(missing) == 1 and f"no tier-3 run for {head[:12]} in the test-run log" in missing[0]
    assert f"the latest logged is tier3-{earlier[:12]}-20261207T202705Z, for another commit" in missing[0]

    unlogged = tier3_report(repo, head, started="2026-12-07T21:00:00+00:00")
    rel = unlogged.relative_to(repo).as_posix()
    assert release_check.check(repo, ok) == [
        f"tier 3: {rel} is not in the test-run log (rig/records/test-runs.jsonl). "
        f"Record it: `python tests/live/run_log.py tier3 {rel}`"]

    run_log.append(run_log.from_tier3(unlogged, repo), repo)
    unlogged.write_text(unlogged.read_text().replace('"m"', '"other"'))
    assert release_check.check(repo, ok) == [
        f"tier 3: tier3-{head[:12]}-20261207T210000Z: its report {rel} has changed since it was logged (sha256 differs)"]

    tier3(repo, head, dirty=True, started="2026-12-07T21:10:00+00:00")
    unclean = release_check.check(repo, ok)
    assert len(unclean) == 1 and "was made from a tree that was not clean" in unclean[0]

    tier3(repo, head, status="failed", started="2026-12-07T21:20:00+00:00")
    assert release_check.check(repo, ok) == [
        f"tier 3: tier3-{head[:12]}-20261207T212000Z says failed (not passed: a01-x)"]

    tier3(repo, head, started="2026-12-07T21:30:00+00:00")
    stage_release(repo)
    assert release_check.check(repo, ok) == []


def test_a_release_that_stages_code_is_refused_naming_the_file(repo):
    head = git(repo, "rev-parse", "HEAD")
    tier3(repo, head)
    log_tier2(repo, 100, head)
    stage_release(repo)
    (repo / "src.py").write_text("x = 3\n")
    git(repo, "add", "src.py")
    assert release_check.check(repo, runs("success")) == [
        "the release commit stages src.py, outside docs/**, rig/records/** and the change log; "
        "commit it with the work first"]


def test_gh_failing_is_a_refusal_that_says_why(repo):
    head = git(repo, "rev-parse", "HEAD")
    tier3(repo, head)

    def broken(root, sha):
        raise LookupError("could not read live.yml's runs through gh: not logged in")
    assert release_check.check(repo, broken) == ["tier 2: could not read live.yml's runs through gh: not logged in"]


# ---------------------------------------------------------------- H-38, D-H-35-4: each tier-1 job against its limit

# Tier-1 run 51827901903 (the pull request of 2026-12-25, on f2ced82) as GitHub's API gave it: the run's record cut
# to what a line reads, and every job's name, conclusion, start and end. Its URL is replaced.
RUN = {"id": 51827901903, "head_sha": "f2ced82a40c7bb325af81d08375b322a43f5f540", "conclusion": "success",
       "run_started_at": "2026-12-25T18:17:15Z", "html_url": "https://github.invalid/runs/51827901903",
       "path": ".github/workflows/tests.yml"}
JOBS = [{"name": name, "conclusion": conclusion, "started_at": start, "completed_at": end}
        for name, conclusion, start, end in (
    ("macos-latest py3.x shard 1/4", "success", "2026-12-25T18:17:19Z", "2026-12-25T18:35:13Z"),
    ("macos-latest py3.x shard 2/4", "success", "2026-12-25T18:17:19Z", "2026-12-25T18:32:34Z"),
    ("macos-latest py3.x shard 3/4", "success", "2026-12-25T18:17:19Z", "2026-12-25T18:34:04Z"),
    ("macos-latest py3.x shard 4/4", "success", "2026-12-25T18:17:18Z", "2026-12-25T18:31:46Z"),
    ("tier 1", "success", "2026-12-25T18:37:45Z", "2026-12-25T18:37:48Z"),
    ("ubuntu-latest py3.10 shard 1/4", "success", "2026-12-25T18:17:21Z", "2026-12-25T18:29:02Z"),
    ("ubuntu-latest py3.10 shard 2/4", "success", "2026-12-25T18:17:23Z", "2026-12-25T18:33:14Z"),
    ("ubuntu-latest py3.10 shard 3/4", "success", "2026-12-25T18:17:22Z", "2026-12-25T18:32:15Z"),
    ("ubuntu-latest py3.10 shard 4/4", "success", "2026-12-25T18:17:22Z", "2026-12-25T18:30:59Z"),
    ("ubuntu-latest py3.x shard 1/4", "success", "2026-12-25T18:17:24Z", "2026-12-25T18:35:26Z"),
    ("ubuntu-latest py3.x shard 2/4", "success", "2026-12-25T18:17:37Z", "2026-12-25T18:27:15Z"),
    ("ubuntu-latest py3.x shard 3/4", "success", "2026-12-25T18:17:29Z", "2026-12-25T18:29:17Z"),
    ("ubuntu-latest py3.x shard 4/4", "success", "2026-12-25T18:17:23Z", "2026-12-25T18:32:31Z"),
    ("windows-latest py3.10 shard 1/8", "success", "2026-12-25T18:17:18Z", "2026-12-25T18:29:59Z"),
    ("windows-latest py3.10 shard 2/8", "success", "2026-12-25T18:17:19Z", "2026-12-25T18:28:51Z"),
    ("windows-latest py3.10 shard 3/8", "success", "2026-12-25T18:17:18Z", "2026-12-25T18:32:26Z"),
    ("windows-latest py3.10 shard 4/8", "success", "2026-12-25T18:17:20Z", "2026-12-25T18:29:23Z"),
    ("windows-latest py3.10 shard 5/8", "success", "2026-12-25T18:17:18Z", "2026-12-25T18:35:07Z"),
    ("windows-latest py3.10 shard 6/8", "success", "2026-12-25T18:17:18Z", "2026-12-25T18:33:54Z"),
    ("windows-latest py3.10 shard 7/8", "success", "2026-12-25T18:17:18Z", "2026-12-25T18:37:29Z"),
    ("windows-latest py3.10 shard 8/8", "success", "2026-12-25T18:17:18Z", "2026-12-25T18:31:14Z"))]
# tests.yml as that commit held it, cut to what names each job and limits it: Windows ran in eight shards then.
WORKFLOW_THEN = """\
name: tests
on:
  pull_request:
    branches: [main]
jobs:
  suite:
    name: ${{ matrix.config.os }} py${{ matrix.config.python }} shard ${{ matrix.shard }}/4
    runs-on: ${{ matrix.config.os }}
    timeout-minutes: 30
  suite-windows:
    name: windows-latest py3.10 shard ${{ matrix.shard }}/8
    runs-on: windows-latest
    timeout-minutes: 30
  tier-1:
    name: tier 1
    needs: [suite, suite-windows]
    timeout-minutes: 5
"""
SLOW = "windows-latest py3.10 shard 7/8"
PAST = (f"past two thirds of its limit: {SLOW} took 20m11s, and the mark is 20m00s of 30 minutes "
        "(rule a-ci-job-keeps-a-margin-under-its-limit)")


def job(name, seconds, **more):
    """A job that started on the minute and ran `seconds`, as the jobs API gives one."""
    return {"name": name, "conclusion": "success", "started_at": "2026-12-25T18:00:00Z",
            "completed_at": f"2026-12-25T18:{seconds // 60:02d}:{seconds % 60:02d}Z", **more}


def test_h38_a_tier_1_line_holds_each_jobs_seconds_and_names_the_jobs_past_two_thirds_of_their_limit():
    """H-38, decision 9 (D-H-35-4), on the jobs of a real run and the workflow its commit held."""
    limits = run_log.job_limits(WORKFLOW_THEN)
    line = run_log.from_tier1(RUN, JOBS, limits, judged=True)
    assert len(line["job_seconds"]) == len(JOBS) == 21 and line["job_seconds"][SLOW] == 20 * 60 + 11
    assert line["job_seconds"]["tier 1"] == 3 and line["job_seconds"]["ubuntu-latest py3.x shard 1/4"] == 1082
    assert line["past_margin"] == [SLOW] and line["not_judged"] == {}
    assert line["scenarios"][SLOW] == "success" and line["status"] == "passed"      # the rest of the line is as before
    assert run_log.describe(line) == ("tier1-51827901903: passed on f2ced82a40c7, 21 of 21 passed; "
                                      "1 job(s) past two thirds of their limit")
    assert run_log.margin_lines(line, limits) == [PAST]
    # two thirds of 30 minutes is 20m00s: a job that took exactly that is not past it, and one second more is
    edge = run_log.margins([job("windows-latest py3.10 shard 1/8", 1200), job("windows-latest py3.10 shard 2/8", 1201),
                            job("tier 1", 200), job("tier 1", 201)], limits)
    assert edge["past_margin"] == ["windows-latest py3.10 shard 2/8", "tier 1"] and edge["not_judged"] == {}


def test_h38_a_job_that_cannot_be_compared_with_a_limit_is_named_never_passed_in_silence():
    limits = run_log.job_limits(WORKFLOW_THEN + "  docs:\n    runs-on: ubuntu-latest\n")
    running = {"name": "windows-latest py3.10 shard 3/8", "conclusion": None, "status": "in_progress",
               "started_at": "2026-12-25T18:17:18Z", "completed_at": None}
    got = run_log.margins([running, job("windows-latest py3.10 shard 9/16", 1500), job("docs", 30),
                           job("ubuntu-latest py3.10 shard 2/4", 900)], limits)
    assert got["past_margin"] == [] and got["job_seconds"] == {
        "windows-latest py3.10 shard 9/16": 1500, "docs": 30, "ubuntu-latest py3.10 shard 2/4": 900}
    assert got["not_judged"] == {
        "windows-latest py3.10 shard 3/8": "GitHub gives it no start or no end time",
        "windows-latest py3.10 shard 9/16": "no job of the workflow has this name",
        "docs": "its job sets no timeout-minutes"}
    # two jobs of one workflow that a name fits: judged when their limits agree, named when they differ
    same = run_log.job_limits("jobs:\n  a:\n    name: build ${{ matrix.x }}\n    timeout-minutes: 30\n"
                              "  b:\n    name: build ${{ matrix.y }}\n    timeout-minutes: 30\n")
    assert run_log.margins([job("build 1", 1300)], same) == {
        "job_seconds": {"build 1": 1300}, "past_margin": ["build 1"], "not_judged": {}}
    differ = run_log.job_limits("jobs:\n  a:\n    name: build ${{ matrix.x }}\n    timeout-minutes: 30\n"
                                "  b:\n    name: build ${{ matrix.y }}\n    timeout-minutes: 60\n")
    assert run_log.margins([job("build 1", 1300)], differ)["not_judged"] == {
        "build 1": "jobs of the workflow with different limits have this name"}
    # the workflow file could not be read: every job is named, with why
    unread = run_log.from_tier1(RUN, JOBS, None, judged=True, why_none="tests.yml could not be read at f2ced82a40c7")
    assert unread["past_margin"] == [] and len(unread["job_seconds"]) == 21
    assert set(unread["not_judged"].values()) == {"tests.yml could not be read at f2ced82a40c7"}
    assert len(unread["not_judged"]) == 21 and run_log.describe(unread).endswith(
        "21 of 21 passed; 21 job(s) not judged against a limit")
    assert run_log.margin_lines(unread, None)[0] == (
        "not judged against a limit: macos-latest py3.x shard 1/4: tests.yml could not be read at f2ced82a40c7")


def test_h38_the_workflow_as_it_stands_gives_every_job_of_tier_1_a_limit():
    """The names tests.yml gives its jobs today are ones the check can find a limit for: nothing it runs is
    `not_judged` for want of a `timeout-minutes`."""
    import re
    text = (run_log.SOURCE / ".github/workflows/tests.yml").read_text(encoding="utf-8")
    limits = run_log.job_limits(text)
    assert sorted(limit for _, limit in limits) == [5, 30, 30, 30]

    def shards_of(name: str) -> int:
        return int(re.search(r"name: " + name + r" shard \$\{\{ matrix\.shard \}\}/(\d+)", text).group(1))

    windows, macos = shards_of(r"windows-latest py3\.10"), shards_of(r"macos-latest py3\.x")
    linux = shards_of(r"\$\{\{ matrix\.config\.os \}\} py\$\{\{ matrix\.config\.python \}\}")
    names = ([f"windows-latest py3.10 shard {n}/{windows}" for n in range(1, windows + 1)]
             + [f"macos-latest py3.x shard {n}/{macos}" for n in range(1, macos + 1)]
             + [f"{system} shard {n}/{linux}" for system in ("ubuntu-latest py3.10", "ubuntu-latest py3.x")
                for n in range(1, linux + 1)] + ["tier 1"])
    got = run_log.margins([job(name, 100) for name in names], limits)
    assert got["not_judged"] == {} and got["past_margin"] == []
    assert len(got["job_seconds"]) == windows + macos + 2 * linux + 1
    assert run_log.margins([job("tier 1", 201)], limits)["past_margin"] == ["tier 1"]


def test_h38_recording_a_tier_1_run_prints_each_job_past_the_mark_and_still_records_it(tmp_path, monkeypatch, capsys):
    """Decision 9: exit 0, because in this tool exit 1 means nothing was recorded. A line recorded before this unit
    holds no times and prints as it did."""
    monkeypatch.setattr(run_log, "SOURCE", tmp_path)
    monkeypatch.setattr(run_log, "gh", lambda *args: json.dumps({"jobs": JOBS} if "/jobs?" in args[-1] else RUN))
    monkeypatch.setattr(run_log, "workflow_at", lambda run: (WORKFLOW_THEN, ""))
    assert run_log.main(["tier1", "51827901903"]) == 0
    out = capsys.readouterr().out.splitlines()
    assert out == ["recorded in rig/records/test-runs.jsonl: tier1-51827901903: passed on f2ced82a40c7, 21 of 21 "
                   "passed; 1 job(s) past two thirds of their limit", PAST]
    (line,) = run_log.read(tmp_path)
    assert line["past_margin"] == [SLOW] and line["job_seconds"][SLOW] == 1211 and line["not_judged"] == {}
    before = run_log.from_tier1({**RUN, "id": 7}, JOBS)                    # as every caller before H-38 made one
    assert not {"job_seconds", "past_margin", "not_judged"} & set(before)
    assert run_log.describe(before) == "tier1-7: passed on f2ced82a40c7, 21 of 21 passed"
    assert run_log.main(["show"]) == 0 and capsys.readouterr().out.splitlines() == [out[0].split(": ", 1)[1]]
    # this repository's own tier-1 lines, recorded before this unit, still print
    own = [r for r in run_log.read(Path(__file__).resolve().parents[2]) if r["tier"] == 1]
    assert own and all("job(s)" not in run_log.describe(r) for r in own if "job_seconds" not in r)


def test_h41_a5_a_codex_run_never_stands_for_claude_codes(repo):
    """A5 (H-41): a newer passing Codex run does not hide Claude Code's failed one, and a Codex run alone is no run."""
    head = git(repo, "rev-parse", "HEAD")
    log_tier2(repo, 100, head)
    ok = runs("success")

    codex = tier3(repo, head, started="2026-12-07T22:00:00+00:00", agent="codex")
    alone = release_check.check(repo, ok)
    assert len(alone) == 1 and f"no tier-3 run for {head[:12]} in the test-run log. Run" in alone[0], alone
    assert codex.name not in alone[0]                          # it is logged, and it is not the run that is missing

    tier3(repo, head, status="failed", started="2026-12-07T21:00:00+00:00")
    assert release_check.check(repo, ok) == [
        f"tier 3: tier3-{head[:12]}-20261207T210000Z says failed (not passed: a01-x)"]

    tier3(repo, head, started="2026-12-07T21:30:00+00:00")                    # a line that names no agent
    tier3(repo, head, status="failed", started="2026-12-07T23:00:00+00:00", agent="codex")
    stage_release(repo)
    assert release_check.check(repo, ok) == []
