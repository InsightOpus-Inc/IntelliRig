import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from rig import config, gates, verify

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
    assert recs[0]["detail"] == "reason: broken"
    assert "commit blocked" in capsys.readouterr().out


def test_a_missing_binary_is_a_named_failure(repo):
    manifest(repo, "no-such-binary-xyz --check")
    assert run(repo) == 1
    assert "could not start" in log(repo)[0]["detail"]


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
    assert gates.main() == 1
    assert "repair rig.config.json" in capsys.readouterr().out


# ---------------------------------------------------- end to end, through git


def install(repo):
    """What bootstrap does: copy the core, the hook and the manifest."""
    shutil.copytree(CORE / "rig", repo / "rig" / "tools" / "rig")
    for name in ("pre-commit", "fast-gates.txt"):
        shutil.copy(CORE / "hooks" / name, repo / ".githooks" / name)
    os.chmod(repo / ".githooks" / "pre-commit", 0o755)
    repo.git("config", "core.hooksPath", ".githooks")
    (repo / ".gitignore").write_text("rig/reports/\n__pycache__/\n")
    shutil.copy(CORE / "surface.example.json", repo / "rig" / "surface.json")
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Change log\n\n- **2026-01-01** Harness bootstrapped\n"
                   "  **Trigger:** [cause:planned] installed; the surface is declared in `rig/surface.json`\n")


def regenerate(repo):
    """The commit workflow: stage, rebuild the generated stores, stage them."""
    env = dict(os.environ, PYTHONPATH=str(repo / "rig" / "tools"))
    for module in ("rig.causal_graph", "rig.registry"):
        subprocess.run([sys.executable, "-m", module, "--write"], cwd=repo, env=env, check=True, capture_output=True)
    repo.git("add", "-A")


def commit(repo, msg):
    return subprocess.run(["git", "commit", "-q", "-m", msg], cwd=repo, capture_output=True, text=True)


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
    assert {"core.hooksPath points at the hooks directory", "pre-commit hook present",
            "gates manifest present"} <= missing


def test_a_level2_run_does_not_inherit_the_commit_in_progress(repo, monkeypatch):
    """A test suite run from the hook must not see the index of the commit being made."""
    show = ("import os; print('index=' + os.environ.get('GIT_INDEX_FILE', 'none') + ' cfg=' + "
            "os.environ.get('GIT_CONFIG_PARAMETERS', 'none') + ' who=' + os.environ.get('GIT_AUTHOR_NAME', 'none'))")
    manifest(repo, f'python -c "{show}"')
    repo.configure(release={"level2": [{"label": "suite", "cmd": ["python", "-c", show]}]})
    monkeypatch.setenv("GIT_INDEX_FILE", str(repo / ".git" / "index"))
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'user.name=someone'")       # what `git -c user.name=...` exports
    monkeypatch.setenv("GIT_AUTHOR_NAME", "someone")
    monkeypatch.setenv("RIG_FULL", "1")
    assert run(repo) == 0
    level1, level2 = log(repo)
    assert "index=none" not in level1["detail"] and "who=someone" in level1["detail"]   # a gate inspects the commit
    assert level2["check"] == "suite" and level2["detail"] == "index=none cfg=none who=none"


def test_a_level_2_run_can_fix_variables_for_its_command_and_its_requirement(tmp_path, monkeypatch):
    """So a plugin or setting from some other project on the machine cannot fail this one's suite."""
    monkeypatch.delenv("RIG_TEST_MARK", raising=False)
    probe = "import os,sys; sys.exit(0 if os.environ.get('RIG_TEST_MARK') == 'on' else 1)"
    runner = gates.Runner(tmp_path, {"paths": {"run_log": "rig/reports/run.jsonl"}})
    plain = {"label": "plain", "cmd": [sys.executable, "-c", probe]}
    fixed = {**plain, "label": "fixed", "set": {"RIG_TEST_MARK": "on"}, "requires": [{"check": [sys.executable, "-c", probe]}]}
    assert runner.level2(plain) is False and runner.level2(fixed) is True
