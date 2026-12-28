# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from intellirig import config, gates, verify

CORE = Path(__file__).resolve().parents[1]


def manifest(repo, *lines):
    (repo / ".githooks" / "fast-gates.txt").write_text("\n".join(lines) + "\n")


def run(repo):
    root, cfg = config.load(repo)
    return gates.Runner(root, cfg).main()


def log(repo):
    path = repo / "rig" / "reports" / "checks.jsonl"
    return [json.loads(ln) for ln in path.read_text().splitlines()] if path.exists() else []


def test_manifest_comments_and_python_word(repo):
    manifest(repo, "# a comment", "", "python -c pass  # trailing", "echo hi")
    got = gates.read_manifest(repo / ".githooks" / "fast-gates.txt")
    assert [label for label, _ in got] == ["python -c pass", "echo hi"]
    assert got[0][1][0] == sys.executable


def test_level1_passes_and_records_where_it_ran(repo):
    manifest(repo, "python -c pass")
    assert run(repo) == 0
    (rec,) = log(repo)
    assert rec["status"] == "pass" and rec["environment"] == "host"
    assert rec["runtime"].startswith("host: py")


def test_every_gate_runs_even_after_a_failure(repo, capsys):
    manifest(repo, 'python -c "import sys; print(\'reason: broken\'); sys.exit(3)"', "python -c pass")
    assert run(repo) == 1
    recs = log(repo)
    assert [r["status"] for r in recs] == ["fail", "pass"]
    assert recs[0]["detail"] == "exit 3: reason: broken"
    assert "commit blocked" in capsys.readouterr().out


def test_a_missing_binary_is_a_named_failure(repo):
    manifest(repo, "no-such-binary-xyz --check")
    assert run(repo) == 1
    detail = log(repo)[0]["detail"]
    assert detail.startswith("could not start") and "exit" not in detail.split(":", 1)[0]


def test_h39_a2_a_manifest_line_whose_program_is_gone_says_where_it_is_and_what_to_do(repo, capsys):
    """H-39 A2, decision 2: the failure names the program, the manifest and the line, and says that the committed
    manifest judges the commit that takes the line out too. No traceback."""
    manifest(repo, "no-such-program-h39 --staged", "python -c pass")
    assert run(repo) == 1
    failed, passed = log(repo)
    assert failed["detail"].startswith("could not start `no-such-program-h39`: "), failed["detail"]
    assert passed["status"] == "pass"                                  # the other gates still run
    out = capsys.readouterr().out
    assert "`no-such-program-h39 --staged` is a line of .githooks/fast-gates.txt" in out, out
    assert "judges every commit, the one that takes the line out included: install the program" in out, out
    assert "Traceback" not in out


def test_h39_a2_a_gate_that_ran_and_failed_gets_no_hint_about_a_missing_program(repo, capsys):
    manifest(repo, 'python -c "raise SystemExit(3)"')
    assert run(repo) == 1
    assert "cannot be started on this machine" not in capsys.readouterr().out


def test_a3_a_failing_gate_names_how_its_process_ended(repo, capsys):
    """H-22, decision 3 (D-H-22-1): a gate whose only line reads like a pass, and which exits 3, is recorded and
    printed with its exit code; a passing gate shows none."""
    manifest(repo, 'python -c "print(\'all current\'); raise SystemExit(3)"', 'python -c "print(\'fine\')"')
    assert run(repo) == 1
    failed, passed = log(repo)
    assert failed["status"] == "fail" and failed["detail"] == "exit 3: all current"
    assert passed["status"] == "pass" and passed["detail"] == "fine"
    out = capsys.readouterr().out
    lines = [ln.strip() for ln in out.splitlines()]
    assert lines[lines.index("all current") + 1] == "exit 3"
    assert out.count("exit ") == 1


LEVEL2 = {"label": "suite", "cmd": ["python", "-c", "print('3 passed')"],
          "environment": "container", "runtime_cmd": ["python", "-c", "print('sha256:abc')"]}


def test_level2_only_on_a_release(repo):
    manifest(repo, "python -c pass")
    repo.configure(release={"trigger_paths": ["CHANGELOG.md"], "level2": [LEVEL2]})
    assert run(repo) == 0
    assert [r["check"] for r in log(repo)] == ["python -c pass"]

    (repo / "CHANGELOG.md").write_text("entry")
    repo.git("add", "CHANGELOG.md")
    assert run(repo) == 0
    last = log(repo)[-1]
    assert last["check"] == "suite" and last["environment"] == "container"
    assert last["runtime"] == "container: sha256:abc"


def test_force_env_runs_level2(repo, monkeypatch):
    repo.configure(release={"level2": [LEVEL2]})
    monkeypatch.setenv("RIG_FULL", "1")
    assert run(repo) == 0
    assert log(repo)[-1]["check"] == "suite"


def test_a_missing_requirement_fails_with_no_fallback(repo, monkeypatch, capsys):
    blocked = dict(LEVEL2, requires=[{"check": ["python", "-c", "import sys; sys.exit(1)"],
                                      "unavailable": "Start the container engine, then re-commit."}])
    repo.configure(release={"level2": [blocked]})
    monkeypatch.setenv("RIG_FULL", "1")
    assert run(repo) == 1
    rec = log(repo)[-1]
    assert rec["status"] == "fail" and rec["runtime"] == "unavailable"
    assert rec["detail"] == "Start the container engine, then re-commit."
    assert "no fallback" in capsys.readouterr().out


def test_a_broken_config_blocks_the_commit(repo, monkeypatch, capsys):
    (repo / "rig.config.json").write_text("{broken")
    monkeypatch.chdir(repo)
    monkeypatch.setenv("RIG_JUDGE_COMMITTED", "0")       # registered, so the runner's setting is undone after the test
    assert gates.main() == 1
    assert "repair rig.config.json" in capsys.readouterr().out


# ---------------------------------------------------- end to end, through git


PACKAGE_ENV = dict(os.environ, PYTHONPATH=str(CORE))      # the package importable, as installing it makes it


def install(repo):
    """What `rig init` and `rig join` leave: the manifest in the tree, git's own hooks naming the package."""
    from intellirig import githooks
    shutil.copy(CORE / "hooks" / "fast-gates.txt", repo / ".githooks" / "fast-gates.txt")
    githooks.write(repo)
    (repo / ".gitignore").write_text("rig/reports/\n__pycache__/\n")
    shutil.copy(CORE / "surface.example.json", repo / "rig" / "surface.json")
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Change log\n\n- **2026-01-01** Harness bootstrapped\n"
                   "  **Trigger:** [cause:planned] installed; the surface is declared in `rig/surface.json`\n")
    from intellirig import config, memory               # `rig regen`, which `rig join` runs, writes the index
    memory.write_index(*config.load(repo))


def regenerate(repo):
    """The commit workflow: stage, rebuild the generated stores, stage them."""
    for module in ("intellirig.causal_graph", "intellirig.registry"):
        subprocess.run([sys.executable, "-m", module, "--write"], cwd=repo, env=PACKAGE_ENV, check=True, capture_output=True)
    repo.git("add", "-A")


def commit(repo, msg):
    return subprocess.run(["git", "commit", "-q", "-m", msg], cwd=repo, capture_output=True, text=True, env=PACKAGE_ENV)


RULE = """---
name: r
description: "d"
transfer: practice
origin: induced
enforcement: {kind: prose, ref: "seeded"}
occurrences: [%s]
---
body
"""


def test_the_hook_blocks_a_commit_and_then_lets_the_fix_through(repo):
    install(repo)
    repo.configure(compiler={"promotion_adopted": "2026-06-01"})
    (repo / "rig" / "rules" / "r.md").write_text(RULE % '"2026-01-01"')
    repo.git("add", "-A")
    stale = commit(repo, "bootstrap")
    assert stale.returncode != 0 and "causal graph is missing" in stale.stdout + stale.stderr
    regenerate(repo)
    first = commit(repo, "bootstrap")
    assert first.returncode == 0, first.stdout + first.stderr

    # A second strike after adoption, on a rule that is still prose with no decision.
    (repo / "rig" / "rules" / "r.md").write_text(RULE % '"2026-01-01", "2026-07-01"')
    regenerate(repo)
    blocked = commit(repo, "second strike")
    assert blocked.returncode != 0
    assert "2 strikes and still prose" in blocked.stdout + blocked.stderr

    text = (repo / "rig" / "rules" / "r.md").read_text().replace(
        'ref: "seeded"', 'ref: "judgement call at review", decided: "owner, 2026-07-02"')
    (repo / "rig" / "rules" / "r.md").write_text(text)
    regenerate(repo)
    fixed = commit(repo, "record the decision")
    assert fixed.returncode == 0, fixed.stdout + fixed.stderr


def test_verify_reports_a_fresh_install(repo):
    install(repo)
    root, cfg = config.load(repo)
    rows = verify.checks(root, cfg)
    assert [r for r in rows if r[0] == "MISSING"] == []
    assert {r[1] for r in rows if r[0] == "advisory"} >= {"causal grammar adopted", "git remote configured"}


def test_verify_names_what_is_missing(repo):
    root, cfg = config.load(repo)
    missing = {r[1] for r in verify.checks(root, cfg) if r[0] == "MISSING"}
    assert {"the git hooks rig join writes are present", "gates manifest present"} <= missing


def test_a_level2_run_does_not_inherit_the_commit_in_progress(repo, monkeypatch):
    """A test suite run from the hook must not see the index of the commit being made."""
    show = ("import os; print('index=' + os.environ.get('GIT_INDEX_FILE', 'none') + ' cfg=' + "
            "os.environ.get('GIT_CONFIG_PARAMETERS', 'none') + ' who=' + os.environ.get('GIT_AUTHOR_NAME', 'none'))")
    manifest(repo, f'python -c "{show}"')
    repo.configure(release={"level2": [{"label": "suite", "cmd": ["python", "-c", show]}]})
    # A HEAD that holds the config, so level 1 runs in the snapshot (H-35 Amendment 2, point 1).
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True, env=PACKAGE_ENV)
    subprocess.run(["git", "commit", "-q", "--no-verify", "-m", "H-1: the base"], cwd=repo, check=True, env=PACKAGE_ENV)
    monkeypatch.setenv("GIT_INDEX_FILE", str(repo / ".git" / "index"))
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'user.name=someone'")       # what `git -c user.name=...` exports
    monkeypatch.setenv("GIT_AUTHOR_NAME", "someone")
    monkeypatch.setenv("RIG_FULL", "1")
    assert run(repo) == 0
    level1, level2 = log(repo)
    # Level 1 runs in the snapshot (H-35 Amendment 2): it sees no index of the checkout's, and still sees who commits.
    assert "index=none" in level1["detail"] and "who=someone" in level1["detail"]
    assert level2["check"] == "suite" and level2["detail"] == "index=none cfg=none who=none"


def test_a_level_2_run_can_fix_variables_for_its_command_and_its_requirement(tmp_path, monkeypatch):
    """So a plugin or setting from some other project on the machine cannot fail this one's suite."""
    monkeypatch.delenv("RIG_TEST_MARK", raising=False)
    probe = "import os,sys; sys.exit(0 if os.environ.get('RIG_TEST_MARK') == 'on' else 1)"
    runner = gates.Runner(tmp_path, {"paths": {"run_log": "rig/reports/run.jsonl"}})
    plain = {"label": "plain", "cmd": [sys.executable, "-c", probe]}
    fixed = {**plain, "label": "fixed", "set": {"RIG_TEST_MARK": "on"}, "requires": [{"check": [sys.executable, "-c", probe]}]}
    assert runner.level2(plain) is False and runner.level2(fixed) is True


def test_a_sharded_run_is_started_once_per_shard_and_each_is_recorded(tmp_path):
    runner = gates.Runner(tmp_path, {"paths": {"run_log": "rig/reports/run.jsonl"}})
    probe = "import os,sys; i,n=os.environ['RIG_SHARD'].split('/'); sys.exit(0 if (i,n) != ('2','3') else 1)"
    runs = gates.expand([{"label": "suite", "cmd": [sys.executable, "-c", probe], "shards": 3, "set": {"KEEP": "1"}},
                         {"label": "other", "cmd": [sys.executable, "-c", "pass"]}])
    assert [r["label"] for r in runs] == ["suite [1/3]", "suite [2/3]", "suite [3/3]", "other"]
    assert runs[1]["set"] == {"KEEP": "1", "RIG_SHARD": "2/3"} and "set" not in runs[3]
    assert [runner.level2(r) for r in runs] == [True, False, True, True]
    log = [json.loads(ln) for ln in (tmp_path / "rig/reports/run.jsonl").read_text().splitlines()]
    assert [(r["check"], r["status"]) for r in log] == [("suite [1/3]", "pass"), ("suite [2/3]", "fail"),
                                                        ("suite [3/3]", "pass"), ("other", "pass")]


def test_level_2_runs_go_at_once_and_one_failure_does_not_cancel_the_others(repo, capsys, monkeypatch):
    """Three runs that each wait: together they take about as long as one, and all three are reported."""
    wait = [sys.executable, "-c", "import time; time.sleep(1.2)"]
    repo.configure(release={"force_env": "RIG_FULL", "parallel": 3, "level2": [
        {"label": "a", "cmd": wait}, {"label": "b", "cmd": [sys.executable, "-c", "import sys; sys.exit(3)"]},
        {"label": "c", "cmd": wait, "shards": 2}]})
    (repo / ".githooks/fast-gates.txt").write_text("")
    root, cfg = gates.rig_config.load(repo)
    import time
    t0 = time.time()
    monkeypatch.setenv("RIG_FULL", "1")
    code = gates.Runner(root, cfg).main()
    took = time.time() - t0
    out = capsys.readouterr().out
    assert code == 1 and took < 3.0, took                                # four runs of 1.2s in series would be over 3.6s
    assert all(f"ok   {x}" in out for x in ("a", "c [1/2]", "c [2/2]")) and "FAIL b" in out


# ------------------------------------- a commit is judged by the committed config

PROBE = "python -c \"from intellirig import config; print('seen', config.load()[1]['separation']['enforce'])\""


def judge(repo, monkeypatch, *lines):
    """Run the commit runner as the hook does, from the repository, with the core importable."""
    manifest(repo, *lines)
    monkeypatch.chdir(repo)
    monkeypatch.setenv("PYTHONPATH", str(CORE))
    monkeypatch.setenv("RIG_JUDGE_COMMITTED", "0")       # registered, so the runner's setting is undone after the test
    return gates.main()


def settle(repo, **cfg):
    """Commit `cfg` as the config in force; nothing else is judged here."""
    repo.configure(**cfg)
    (repo / ".gitignore").write_text("rig/reports/\n__pycache__/\n")
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "config in force")


def detail(repo, check):
    return [r for r in log(repo) if r["check"] == check][-1]


def test_every_gate_reads_the_committed_config_not_the_working_copy(repo, monkeypatch, capsys):
    settle(repo, separation={"enforce": True})
    repo.configure(separation={"enforce": False})                        # an edit, not even staged
    assert judge(repo, monkeypatch, PROBE) == 0
    assert detail(repo, PROBE.replace('\\"', '"'))["detail"] == "seen True"
    assert "judged by the committed config; rig.config.json changes with this commit" in capsys.readouterr().out


def test_a_commit_that_turns_separation_off_is_judged_by_separation(repo, monkeypatch, capsys):
    settle(repo, separation={"enforce": True})
    repo.configure(separation={"enforce": False})
    (repo / "src").mkdir()
    (repo / "src" / "a.py").write_text("x = 1\n")
    repo.git("add", "-A")
    assert judge(repo, monkeypatch, "python -m intellirig.separation") == 1
    assert "and the product (src/a.py)" in capsys.readouterr().out


def test_a_commit_may_turn_separation_on_by_itself(repo, monkeypatch):
    settle(repo, separation={"enforce": False})
    repo.configure(separation={"enforce": True})
    (repo / "src").mkdir()
    (repo / "src" / "a.py").write_text("x = 1\n")
    repo.git("add", "-A")
    assert judge(repo, monkeypatch, "python -m intellirig.separation") == 0
    assert "not enforced" in detail(repo, "python -m intellirig.separation")["detail"]


def test_librarian_and_memory_are_judged_by_the_committed_switch(repo, monkeypatch):
    settle(repo, librarian={"enforce": True}, memory={"enforce": True})
    (repo / "rig" / "rules" / "r.md").write_text(RULE % "")              # a rule the manifest does not hold
    repo.configure(librarian={"enforce": False}, memory={"enforce": False})
    repo.git("add", "-A")
    assert judge(repo, monkeypatch, "python -m intellirig.librarian --check", "python -m intellirig.memory --check") == 1
    assert detail(repo, "python -m intellirig.librarian --check")["status"] == "fail"
    assert detail(repo, "python -m intellirig.memory --check")["status"] == "fail"
    monkeypatch.delenv("RIG_JUDGE_COMMITTED", raising=False)                     # by hand: the working copy, switched off
    from intellirig import librarian, memory
    root, cfg = config.load(repo)
    assert librarian.check(root, cfg)[0] == 0 and memory.check(root, cfg)[0] == 0


def test_widening_not_code_does_not_take_a_commit_out_of_the_plan_gate(repo, monkeypatch):
    settle(repo, plan={"enforce": True})
    (repo / "src").mkdir()
    (repo / "src" / "a.py").write_text("x = 1\n")
    repo.git("add", "src/a.py")
    repo.configure(plan={"enforce": True}, code={"not_code": ["src/**"]})   # unstaged: the commit stages code only
    assert judge(repo, monkeypatch, "python -m intellirig.plan_gate") == 1
    assert "no open plan" in detail(repo, "python -m intellirig.plan_gate")["detail"]


def test_a_broken_committed_config_is_judged_with_every_switch_on(repo, monkeypatch, capsys):
    (repo / "rig.config.json").write_text("{broken")
    repo.git("add", "-A")
    repo.git("commit", "-q", "-m", "broken")
    repo.configure(separation={"enforce": False})                        # the repair
    assert judge(repo, monkeypatch, PROBE) == 0
    assert detail(repo, PROBE.replace('\\"', '"'))["detail"] == "seen True"
    assert "judged by the working copy, every switch on: the committed config cannot be read" in capsys.readouterr().out


def test_with_no_committed_config_the_working_copy_decides(repo, monkeypatch, capsys):
    repo.configure(separation={"enforce": False})
    assert judge(repo, monkeypatch, PROBE) == 0
    assert detail(repo, PROBE.replace('\\"', '"'))["detail"] == "seen False"
    assert "judged by" not in capsys.readouterr().out


def test_a_level2_run_does_not_read_the_committed_config(repo, monkeypatch):
    show = "import os; print('judge=' + os.environ.get('RIG_JUDGE_COMMITTED', 'none'))"
    settle(repo, release={"level2": [{"label": "suite", "cmd": ["python", "-c", show]}]})
    monkeypatch.setenv("RIG_FULL", "1")
    assert judge(repo, monkeypatch, f'python -c "{show}"') == 0
    assert detail(repo, f'python -c "{show}"')["detail"] == "judge=1"         # a gate judges the commit
    assert detail(repo, "suite")["detail"] == "judge=none"                    # the suite builds its own repositories


def test_a_commit_that_removes_a_gate_is_still_judged_by_it(repo, capsys):
    """H-17, A9 (D-H-5-1): the manifest is read from the commit's parent, and changing it needs a log entry."""
    manifest(repo, "python -c pass", 'python -c "import sys; print(\'reason: still here\'); sys.exit(1)"')
    repo.git("add", "-A")
    repo.git("-c", "core.hooksPath=no-hooks", "commit", "-qm", "H-1: the gates")
    manifest(repo, "python -c pass")                                   # the failing gate's line removed
    repo.git("add", "-A")
    capsys.readouterr()
    assert run(repo) == 1
    out = capsys.readouterr().out
    assert "judged by the committed manifest" in out and "reason: still here" in out
    assert "FAIL manifest change" in out and "no log entry it stages names it" in out
    log_path = repo / "docs" / "history" / "harness-log.md"
    log_path.parent.mkdir(parents=True)
    log_path.write_text("# Harness log\n\n- **2026-12-09** H-2: drop a gate from `.githooks/fast-gates.txt`\n")
    repo.git("add", "-A")
    assert run(repo) == 1                                              # the entry is there; the gate still judges
    out = capsys.readouterr().out
    assert "FAIL manifest change" not in out and "reason: still here" in out
    repo.git("-c", "core.hooksPath=no-hooks", "commit", "-qm", "H-2: drop the gate")
    assert run(repo) == 0                                              # the next commit is judged without it


def test_a_harness_change_runs_the_harness_level(repo, monkeypatch, capsys):
    """H-17, A6: a commit staging the harness log, with an MCP server that does not answer."""
    monkeypatch.setenv("PYTHONPATH", str(CORE))
    monkeypatch.delenv("RIG_ALLOW_MCP_DOWN", raising=False)
    monkeypatch.delenv("RIG_FULL", raising=False)
    manifest(repo, "python -c pass")
    repo.configure(mcp_servers={"broken-one": {"command": "no-such-binary-xyz"}},
                   release={"harness_runs": [{"label": "mcp health", "cmd": "python -m intellirig.mcp_health",
                                              "waiver": "RIG_ALLOW_MCP_DOWN"}]})
    assert run(repo) == 0                                              # no harness change: level 1 only
    assert "mcp health" not in [r["check"] for r in log(repo)]
    log_path = repo / "docs" / "history" / "harness-log.md"
    log_path.parent.mkdir(parents=True)
    log_path.write_text("# Harness log\n\n- **2026-12-09** H-2: a harness change\n")
    repo.git("add", "-A")
    capsys.readouterr()
    assert run(repo) == 1
    out = capsys.readouterr().out
    assert "level 1 (fast), with the harness level" in out
    assert "FAIL mcp health" in out and "broken-one is DOWN" in out
    assert "waived only by the owner: RIG_ALLOW_MCP_DOWN=1" in out


def test_a1_a_suite_starts_without_the_mode_variables_and_an_intellirig_tool_keeps_them(tmp_path, monkeypatch):
    """H-21, A1 (D-H-20-12): a detached run that is not an IntelliRig tool loses RIG_CI, RIG_JUDGED_AUTHOR and the
    force variable; an IntelliRig tool keeps them; RIG_JUDGE_COMMITTED reaches neither; a run's own `set:` wins."""
    seen = {}

    def capture(cmd, **kw):
        seen[cmd[-1]] = kw.get("env") or {}
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(gates.subprocess, "run", capture)
    for name, value in (("RIG_CI", "1"), ("RIG_JUDGED_AUTHOR", "a@example.com"), ("RIG_FULL", "1"),
                        ("RIG_JUDGE_COMMITTED", "1")):
        monkeypatch.setenv(name, value)
    mode = ("RIG_CI", "RIG_JUDGED_AUTHOR", "RIG_FULL")
    gates._run([sys.executable, "-c", "suite"], tmp_path, detached=True, mode=mode)
    gates._run([sys.executable, "-m", "intellirig.mcp_health", "tool"], tmp_path, detached=True, mode=mode)
    gates._run([sys.executable, "-c", "set"], tmp_path, detached=True, extra={"RIG_CI": "yes"}, mode=mode)
    gates._run([sys.executable, "-c", "level1"], tmp_path, detached=False, mode=mode)
    suite, tool, own = seen["suite"], seen["tool"], seen["set"]
    assert not any(k in suite for k in (*mode, "RIG_JUDGE_COMMITTED"))
    assert all(k in tool for k in mode) and "RIG_JUDGE_COMMITTED" not in tool
    assert own["RIG_CI"] == "yes" and "RIG_FULL" not in own
    assert seen["level1"] == {}                                   # a level-1 gate inherits the hook's environment
    assert gates.is_rig_tool(["rig", "verify"]) and gates.is_rig_tool([sys.executable, "-m", "intellirig"])
    assert not gates.is_rig_tool([sys.executable, "-m", "pytest"])


def test_a1_a_release_suite_judged_for_ci_sees_no_mode_variable(repo, monkeypatch):
    """H-21, A1: end to end through the runner, with RIG_CI and RIG_FULL set as `rig gates --ci` and a shell set them."""
    show = "import os; print('ci=' + os.environ.get('RIG_CI', 'none') + ' full=' + os.environ.get('RIG_FULL', 'none'))"
    settle(repo, release={"level2": [{"label": "suite", "cmd": ["python", "-c", show]}]})
    monkeypatch.setenv("RIG_FULL", "1")
    monkeypatch.setenv("RIG_CI", "1")
    assert judge(repo, monkeypatch, "python -c pass") == 0
    assert detail(repo, "suite")["detail"] == "ci=none full=none"


# ---------------------------------------------------------------- H-28, decision 35: the run stops before its runs

CATALOG_GATE = "python -m intellirig.librarian --check"
TWO_RUNS = [LEVEL2, {**LEVEL2, "label": "suite 2"}]


def _release(repo, monkeypatch, *lines, **cfg):
    """A release run through the runner, as the hook starts it, judged by the committed `cfg`."""
    settle(repo, **cfg)
    monkeypatch.setenv("RIG_FULL", "1")
    return judge(repo, monkeypatch, *lines)


def test_h28_a18_a_failing_catalogue_gate_stops_a_release_run_before_its_runs(repo, monkeypatch, capsys):
    (repo / "README.md").write_text("# Project\n")                       # a document, and no catalogue of it
    code = _release(repo, monkeypatch, CATALOG_GATE, "python -c pass",
                    librarian={"enforce": True}, release={"level2": TWO_RUNS})
    out = capsys.readouterr().out
    recs = log(repo)
    assert code == 1
    assert [(r["check"], r["status"]) for r in recs] == [(CATALOG_GATE, "fail"), ("python -c pass", "pass"),
                                                         ("suite", "fail"), ("suite 2", "fail")]
    for r in recs[2:]:                                                   # recorded as not started, never as a run
        assert r["detail"] == f"not started: `{CATALOG_GATE}` failed" and r["runtime"] == "not started"
        assert r["seconds"] == 0
    assert f"the release run stops before its 2 run(s): `{CATALOG_GATE}` failed" in out
    assert "3 passed" not in out and "sha256:abc" not in out             # no run's command or runtime probe ran
    line = json.loads((repo / "rig" / "records" / "test-runs.jsonl").read_text().splitlines()[-1])
    assert line["status"] == "failed" and line["checks"]["suite"]["status"] == "fail"


def test_h28_a18_any_other_failing_gate_leaves_the_runs_to_start(repo, monkeypatch, capsys):
    """At L1 the plan gate fails by design and the tests must still run."""
    broken = 'python -c "import sys; sys.exit(3)"'
    code = _release(repo, monkeypatch, broken, CATALOG_GATE, release={"level2": TWO_RUNS})
    assert code == 1
    assert detail(repo, CATALOG_GATE)["status"] == "pass"
    assert [detail(repo, label)["detail"] for label in ("suite", "suite 2")] == ["3 passed", "3 passed"]
    assert "stops before" not in capsys.readouterr().out


def test_h28_a18_ci_judges_a_pushed_commit_with_its_runs_as_before(repo, monkeypatch, capsys):
    """Decision 36: `rig gates --ci` has no working tree to be stale, so its runs start whatever the gate says."""
    (repo / "README.md").write_text("# Project\n")
    monkeypatch.setenv("RIG_CI", "1")
    code = _release(repo, monkeypatch, CATALOG_GATE, librarian={"enforce": True}, release={"level2": TWO_RUNS})
    assert code == 1 and detail(repo, CATALOG_GATE)["status"] == "fail"
    assert [detail(repo, label)["detail"] for label in ("suite", "suite 2")] == ["3 passed", "3 passed"]
    assert "stops before" not in capsys.readouterr().out


def test_h28_a18_a_librarian_that_only_reports_never_stops_a_run(repo, monkeypatch, capsys):
    (repo / "README.md").write_text("# Project\n")
    code = _release(repo, monkeypatch, CATALOG_GATE, librarian={"enforce": False}, release={"level2": TWO_RUNS})
    assert code == 0 and detail(repo, CATALOG_GATE)["status"] == "pass"
    assert detail(repo, "suite 2")["detail"] == "3 passed"
    assert "stops before" not in capsys.readouterr().out


def test_h28_a18_the_stop_is_only_in_a_release_run_and_only_for_the_gates_named(repo, monkeypatch, capsys):
    (repo / "README.md").write_text("# Project\n")
    settle(repo, librarian={"enforce": True}, release={"level2": TWO_RUNS, "stop_before_runs": []})
    monkeypatch.setenv("RIG_FULL", "1")
    assert judge(repo, monkeypatch, CATALOG_GATE) == 1                    # no gate named: the runs start as before
    assert detail(repo, "suite")["detail"] == "3 passed"
    monkeypatch.delenv("RIG_FULL")
    settle(repo, librarian={"enforce": True}, release={"level2": TWO_RUNS})
    before = len(log(repo))
    assert judge(repo, monkeypatch, CATALOG_GATE) == 1                    # an ordinary commit has no runs to stop
    assert [r["check"] for r in log(repo)[before:]] == [CATALOG_GATE]
    assert "stops before" not in capsys.readouterr().out


def test_h28_the_stop_list_is_a_list_of_manifest_lines(repo):
    import pytest
    assert config.DEFAULTS["release"]["stop_before_runs"] == [CATALOG_GATE]
    for bad in ("python -m intellirig.librarian --check", [""], [1]):
        repo.configure(release={"stop_before_runs": bad})
        with pytest.raises(config.ConfigError, match="release.stop_before_runs is a list of manifest lines"):
            config.load(repo)
