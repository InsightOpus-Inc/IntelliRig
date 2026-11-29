"""The bootstrap as an agent runs it: preflight, a dry run, the install, and
the first commit through the real hook."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com"}


def run(*args, cwd=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True, env=ENV)


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=ENV)


def install(target, answers=None, *flags):
    args = [SOURCE / "install.py", "--target", target, *flags]
    if answers is not None:
        path = target.parent / "answers.json"
        path.write_text(json.dumps(answers))
        args += ["--answers", path]
    return run(*args)


@pytest.fixture
def target(tmp_path):
    t = tmp_path / "project"
    (t / "src").mkdir(parents=True)
    (t / "src" / "app.py").write_text("x = 1\n")
    return t


def tool(target, name, *args):
    """By path, with nothing set: the form the installed instructions give."""
    return subprocess.run([sys.executable, "rig/tools/rig", name.removeprefix("rig."), *args], cwd=target,
                          capture_output=True, text=True, env={k: v for k, v in ENV.items() if k != "PYTHONPATH"})


def test_preflight_reports_each_prerequisite_and_the_python_command(target):
    r = run(SOURCE / "preflight.py", "--json", "--target", target)
    res = json.loads(r.stdout)
    assert r.returncode == 0 and res["ready"] and res["python_command"] in ("python", "python3", "py")
    names = [c["name"] for c in res["checks"]]
    assert names[:3] == ["git", "python", "PyYAML"] and "not a git repository yet" in res["checks"][-1]["detail"]
    text = run(SOURCE / "preflight.py").stdout
    assert "ready to bootstrap" in text and "python command:" in text
    (target / "rig.config.json").write_text("{}")
    again = json.loads(run(SOURCE / "preflight.py", "--json", "--target", target).stdout)
    assert not again["ready"] and "already installed" in again["checks"][-1]["detail"]


def test_every_prerequisite_names_how_to_install_it():
    doc = json.loads((SOURCE / "prerequisites.json").read_text())
    for item in doc["required"] + doc["optional"]:
        assert item["why"] and item["check"]
        assert "any" in item["install"] or {"windows", "macos", "linux"} <= set(item["install"])
    sys.path.insert(0, str(SOURCE))
    import preflight
    line = preflight.install_line(preflight.hints()["PyYAML"], "py")
    assert line.startswith("py -m pip install -r ") and line.endswith("requirements.txt") and "<" not in line


def test_a_dry_run_prints_the_plan_and_writes_nothing(target):
    r = install(target, {"agents": ["claude-code"], "stack": ["python"]}, "--dry-run")
    assert r.returncode == 0 and "Dry run: nothing was written." in r.stdout
    assert "python .claude/hooks/guard_lint.py" in r.stdout and "CLAUDE.md" in r.stdout
    assert sorted(p.name for p in target.iterdir()) == ["src"]


def test_the_default_install_verifies_and_the_first_commit_passes_every_gate(target):
    r = install(target)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ran git init" in r.stdout and "0 missing" in r.stdout
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["owner_role"] == "owner" and cfg["grammar"]["adopted"] == cfg["compiler"]["promotion_adopted"]
    assert "Harness" in (target / "AGENTS.md").read_text() and not (target / ".claude").exists()
    assert (target / "rig/rules/local/.gitkeep").exists() and (target / "docs/records/plans/.gitkeep").exists()
    assert "rig/reports/" in (target / ".gitignore").read_text().splitlines()
    assert ".githooks/pre-commit text eol=lf" in (target / ".gitattributes").read_text().splitlines()
    assert "rig/tools/rig causal_graph --write" in (target / "AGENTS.md").read_text()
    assert "usage: python rig/tools/rig <tool>" in tool(target, "nope").stdout and tool(target, "verify").returncode == 0
    record = (target / "rig/BOOTSTRAP-RECORD.md").read_text()
    assert "## Answers" in record and "0 missing" in record
    git(target, "add", "-A")
    c = git(target, "commit", "-m", "Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    assert c.stderr.count("  ok   ") == 9 and "FAIL" not in c.stderr
    assert git(target, "ls-files", "--eol", ".githooks/pre-commit").stdout.split()[:2] == ["i/lf", "w/lf"]

    # The harness is live: a commit that breaks a rule of the record is refused.
    log = target / "docs/history/change-log.md"
    log.write_text(log.read_text().replace("# Change log\n", "# Change log\n\n- **2099-01-01** Unannotated\n  nothing here\n", 1))
    git(target, "add", "-A")
    refused = git(target, "commit", "-m", "no annotation")
    assert refused.returncode != 0 and "FAIL" in refused.stderr


def test_rules_are_selected_by_stack_and_can_be_named(target, tmp_path):
    plain = install(target, {"stack": []}, "--dry-run").stdout
    python = install(target, {"stack": ["Python"]}, "--dry-run").stdout
    count = lambda text: int(text.split("rules: ")[1].split(" ")[0])                     # noqa: E731
    assert count(plain) < count(python) < count(install(target, {"rules": "all"}, "--dry-run").stdout) == 68
    assert "rules: 1 (1 practice, 0 craft)" in install(target, {"rules": ["never-bypass-a-gate"]}, "--dry-run").stdout
    assert "no such rule: nope" in install(target, {"rules": ["nope"]}, "--dry-run").stdout


def test_both_adapters_and_the_pack_install_together_and_commit(target):
    answers = {"owner_role": "maintainer", "agents": ["claude-code", "codex"], "packs": ["supply-chain"],
               "stack": ["python"], "python": "py", "gates": ["git diff --cached --check"],
               "config": {"plan": {"blocking_kinds": ["manual", "owner"]}}}
    r = install(target, answers)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "recorded hook enforcement in 7 rule(s)" in r.stdout and "codex mcp add rig-graph -- py " in r.stdout
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["plan"]["blocking_kinds"] == ["manual", "owner"] and cfg["mcp_servers"]["rig-graph"]["command"] == "py"
    mcp = json.loads((target / ".mcp.json").read_text())["mcpServers"]["rig-graph"]
    assert mcp["command"] == "py" and mcp["args"] == [f"{target.resolve().as_posix()}/rig/tools/rig/graph_server.py"]
    rule = (target / "rig/rules/practice/never-bypass-a-gate.md").read_text()
    assert 'enforcement:\n  kind: hook\n  ref: "guard:gate_bypass"\ntrigger:' in rule
    manifest = (target / ".githooks/fast-gates.txt").read_text()
    assert "# off: python -m rig_supply_chain.pins --check  # scanners not pinned yet" in manifest
    assert manifest.rstrip().endswith("git diff --cached --check")
    assert "maintainer in words" in (target / "CLAUDE.md").read_text() and "## Harness" in (target / "AGENTS.md").read_text()
    assert tool(target, "rig.surface").returncode == 0                  # every hook, setting and server is declared
    assert tool(target, "rig.memory", "--check").returncode == 0
    git(target, "add", "-A")
    c = git(target, "commit", "-m", "Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    assert git(target, "ls-files", "-s", ".githooks/pre-commit").stdout.startswith("100755")
    assert git(target, "status", "--short").stdout.strip() == ""        # .mcp.json is machine-specific and ignored

    # The guard, as installed, refuses a gate bypass from either agent.
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git commit --no-verify -m x"}, "session_id": "s"})
    for hook in (".claude/hooks/rig_guard.py", ".codex/hooks/codex_guard.py"):
        out = subprocess.run([sys.executable, str(target / hook)], input=payload, capture_output=True, text=True,
                             cwd=target, env={k: v for k, v in ENV.items() if k != "CLAUDE_PROJECT_DIR"})
        assert json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny", out.stdout + out.stderr


def test_existing_files_are_added_to_and_never_replaced(target):
    (target / ".claude").mkdir()
    (target / ".claude/settings.json").write_text(json.dumps({"model": "x", "hooks": {"PreToolUse": [
        {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}]}}))
    (target / "CLAUDE.md").write_text("# My project\n\nExisting instructions.\n")
    (target / ".gitignore").write_text("node_modules/\n")
    (target / "docs/history").mkdir(parents=True)
    (target / "docs/history/change-log.md").write_text("# Change log\n\n- **2026-01-01** Earlier release\n  shipped\n")
    r = install(target, {"agents": ["claude-code"], "adopted": "2026-06-01"})
    assert r.returncode == 0, r.stdout + r.stderr
    settings = json.loads((target / ".claude/settings.json").read_text())
    assert settings["model"] == "x" and len(settings["hooks"]["PreToolUse"]) == 3
    assert settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"] == "echo mine"
    claude = (target / "CLAUDE.md").read_text()
    assert claude.startswith("# My project\n\nExisting instructions.\n\n<!-- intellirig") and claude.count("## Harness") == 1
    assert (target / ".gitignore").read_text().splitlines()[:2] == ["node_modules/", "rig/reports/"]
    log = (target / "docs/history/change-log.md").read_text()
    assert log.index("2026-06-01** Harness bootstrapped") < log.index("2026-01-01** Earlier release")
    # The person's own hook is not on the declared surface, and the harness says so rather than hiding it.
    assert "hook command not on the surface: 'echo mine'" in tool(target, "rig.surface").stdout


@pytest.mark.parametrize("prepare, needle", [
    (lambda t: (t / "rig.config.json").write_text("{}"), "a harness is already installed"),
    (lambda t: (t / ".husky").mkdir(), "a hook manager is present (.husky)"),
    (lambda t: ((t / ".githooks").mkdir(), (t / ".githooks/pre-commit").write_text("#!/bin/sh\n")), ".githooks/pre-commit already exists"),
    (lambda t: (git(t, "init", "-q"), (t / ".git/hooks/pre-push").write_text("#!/bin/sh\n")), "would stop running: .git/hooks/pre-push"),
    (lambda t: (git(t, "init", "-q"), git(t, "config", "core.hooksPath", "hooks")), "core.hooksPath is already set to hooks"),
])
def test_anything_in_the_way_stops_the_install_before_it_writes(target, prepare, needle):
    prepare(target)
    before = sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if ".git/" not in p.as_posix() + "/")
    r = install(target, {"agents": ["claude-code"]})
    assert r.returncode in (1, 2) and needle in r.stdout, r.stdout
    assert sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if ".git/" not in p.as_posix() + "/") == before


@pytest.mark.parametrize("answers, needle", [
    ({"owner": "me"}, "unknown answer 'owner'"),
    ({"agents": ["cursor"]}, "unknown agent 'cursor'"),
    ({"packs": ["sbom"]}, "unknown pack 'sbom'"),
    ({"adopted": "today"}, "adopted must be a YYYY-MM-DD date"),
    ({"config": {"paths": {"nope": "x"}}}, "the configuration is not valid"),
])
def test_answers_that_do_not_fit_are_refused(target, answers, needle):
    r = install(target, answers)
    assert r.returncode == 1 and needle in r.stdout and sorted(p.name for p in target.iterdir()) == ["src"]


def test_the_source_itself_is_never_a_target():
    r = run(SOURCE / "install.py", "--target", SOURCE / "core", "--dry-run")
    assert r.returncode == 1 and "the target is the intellirig source itself" in r.stdout
