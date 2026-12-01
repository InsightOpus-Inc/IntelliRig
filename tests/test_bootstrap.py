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
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
       "RIG_COMMAND_DIR": "-"}        # no test writes a command into the home folder of whoever runs the suite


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
    assert "rig/tools/rig regen" in (target / "AGENTS.md").read_text()
    assert "Harness bootstrapped" in (target / "docs/history/harness-log.md").read_text()
    assert "Harness bootstrapped" not in (target / "docs/history/change-log.md").read_text()
    assert "rig: no tool named nope" in tool(target, "nope").stdout and tool(target, "verify").returncode == 0
    record = (target / "rig/BOOTSTRAP-RECORD.md").read_text()
    assert "## Answers" in record and "0 missing" in record
    git(target, "add", "-A")
    c = git(target, "commit", "-m", "Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    assert c.stderr.count("  ok   ") == 12 and "FAIL" not in c.stderr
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
    assert count(plain) < count(python) < count(install(target, {"rules": "all"}, "--dry-run").stdout) == 73
    assert "rules: 1 (1 practice, 0 craft)" in install(target, {"rules": ["never-bypass-a-gate"]}, "--dry-run").stdout
    assert "no such rule: nope" in install(target, {"rules": ["nope"]}, "--dry-run").stdout


def test_both_adapters_and_the_pack_install_together_and_commit(target):
    answers = {"owner_role": "maintainer", "agents": ["claude-code", "codex", "cursor"], "packs": ["supply-chain"],
               "plan_enforce": True, "classify_documents": True,
               "stack": ["python"], "python": "py", "gates": ["git diff --cached --check"],
               "config": {"plan": {"blocking_kinds": ["manual", "owner"]}}}
    r = install(target, answers)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "recorded hook enforcement in 9 rule(s)" in r.stdout and "codex mcp add rig-graph -- py " in r.stdout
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
    env = {k: v for k, v in ENV.items() if k != "CLAUDE_PROJECT_DIR"}
    for hook in (".claude/hooks/rig_guard.py", ".codex/hooks/codex_guard.py"):
        out = subprocess.run([sys.executable, str(target / hook)], input=payload, capture_output=True, text=True,
                             cwd=target, env=env)
        assert json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny", out.stdout + out.stderr
    cursor = subprocess.run([sys.executable, str(target / ".cursor/hooks/cursor_guard.py")], capture_output=True, text=True,
                            cwd=target, env=env,
                            input=json.dumps({"hook_event_name": "beforeShellExecution", "command": "git commit --no-verify"}))
    assert json.loads(cursor.stdout)["permission"] == "deny", cursor.stdout + cursor.stderr
    assert json.loads((target / ".cursor/mcp.json").read_text())["mcpServers"]["rig-docs"]["command"] == "py"
    assert "it is already on (plan.enforce)" in r.stdout and "librarian --classify" in r.stdout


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
    assert (target / "docs/history/change-log.md").read_text().startswith("# Change log\n\n- **2026-01-01** Earlier release")
    assert "2026-06-01** H-1: Harness bootstrapped" in (target / "docs/history/harness-log.md").read_text()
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
    ({"agents": ["copilot"]}, "unknown agent 'copilot'"),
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


# ------------------------------------------------------------------- inspect

def inspect(target):
    r = run(SOURCE / "install.py", "--target", target, "--inspect")
    assert r.returncode == 0, r.stdout + r.stderr
    return json.loads(r.stdout)


def test_inspect_reports_facts_and_the_questions_to_ask_and_writes_nothing(target):
    (target / "requirements.txt").write_text("pandas==2.2.0\nfastapi==0.110\n")
    (target / "tests").mkdir()
    (target / "tests/test_app.py").write_text("def test_x(): pass\n")
    (target / "web").mkdir()
    (target / "web/package.json").write_text(json.dumps({"dependencies": {"react": "18.0.0"}}))
    (target / "web/node_modules/left-pad").mkdir(parents=True)
    (target / "web/node_modules/left-pad/index.js").write_text("x")
    (target / "Dockerfile").write_text("FROM python:3.12\n")
    (target / "CLAUDE.md").write_text("# Notes\n")
    (target / ".cursor").mkdir()
    before = sorted(p.as_posix() for p in target.rglob("*"))
    res = inspect(target)
    assert sorted(p.as_posix() for p in target.rglob("*")) == before
    f = res["facts"]
    assert f["kind"] == "new" and f["git_repository"] is False and f["source_files_by_language"] == {"python": 2}
    assert f["dockerfiles"] == ["Dockerfile"] and f["dependency_manifests"] == ["requirements.txt", "web/package.json"]
    assert f["agent_files"] == [".cursor", "CLAUDE.md"] and f["python_command"]
    s = res["suggested_answers"]
    assert s["agents"] == ["claude-code", "cursor"] and s["packs"] == ["supply-chain"]
    assert s["stack"] == ["api", "async", "pandas", "python", "react", "testing", "web"]
    assert [q["key"] for q in res["questions"]] == ["owner_role", "work_unit", "agents", "stack", "packs",
                                                    "plan_enforce", "classify_documents", "dependency_scan"]
    assert all(q["ask"].endswith(("?", ".")) and "default" in q for q in res["questions"]) and res["blockers"] == []
    assert inspect(target) == res                                         # the same project, the same answer


def test_the_suggested_answers_are_a_valid_answers_file(target):
    (target / "CLAUDE.md").write_text("# Notes\n")
    res = inspect(target)
    r = install(target, res["suggested_answers"])
    assert r.returncode == 0, r.stdout + r.stderr
    after = inspect(target)
    assert after["blockers"][0].startswith("rig.config.json exists") and after["facts"]["git_repository"] is True


def test_inspect_names_what_blocks_the_scripted_install(target):
    git(target, "init", "-q")
    (target / ".git/hooks/pre-push").write_text("#!/bin/sh\n")
    (target / ".pre-commit-config.yaml").write_text("repos: []\n")
    blockers = inspect(target)["blockers"]
    assert "a hook manager is present (.pre-commit-config.yaml)" in blockers
    assert "an existing git hook would stop running: .git/hooks/pre-push" in blockers


def test_an_established_project_is_recognised(target):
    git(target, "init", "-q")
    for i in range(20):
        (target / "src" / "app.py").write_text(f"x = {i}\n")
        git(target, "add", "-A")
        git(target, "commit", "-q", "-m", f"c{i}")
    f = inspect(target)["facts"]
    assert f["commits"] == 20 and f["kind"] == "established"


# --------------------------------------------------------------------- skill

def test_the_skill_is_valid_for_every_agent_that_reads_the_format():
    text = (SOURCE / "skills/intellirig-bootstrap/SKILL.md").read_text()
    front = text.split("---")[1]
    assert "name: intellirig-bootstrap\n" in front and "description: " in front        # name matches its folder
    body = text.split("---", 2)[2]
    for needle in ("preflight.py --target .", "--inspect", "--dry-run", "wait for the person", "--no-verify",
                   "start a new session", "Applying by hand"):
        assert needle in body, needle
    assert body.index("preflight.py") < body.index("--inspect") < body.index("--dry-run") < body.index("6. **Install**")


def test_the_skill_installs_where_each_agent_looks_with_the_source_written_in(tmp_path):
    sys.path.insert(0, str(SOURCE))
    import install as installer
    said = []
    assert installer.install_skill(tmp_path, said.append) == 0
    for rel in (".claude/skills", ".agents/skills"):
        text = (tmp_path / rel / "intellirig-bootstrap/SKILL.md").read_text()
        assert "{SOURCE}" not in text and f"python {SOURCE.as_posix()}/preflight.py --target ." in text
    other = tmp_path / ".claude/skills/intellirig-bootstrap/SKILL.md"
    other.write_text("---\nname: x\n---\nsomeone else's skill\n")
    installer.install_skill(tmp_path, said.append)
    assert other.read_text().endswith("someone else's skill\n") and any("left alone" in line for line in said)


# -------------------------------------------------- teams: join, regen, apart

def test_a_harness_change_and_a_product_change_cannot_share_a_commit(target):
    assert install(target).returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "Bootstrap the harness").returncode == 0
    gate = target / "rig/tools/rig/compiler.py"
    gate.write_text(gate.read_text() + "\n# weakened\n")
    (target / "src/app.py").write_text("x = 2\n")
    tool(target, "regen")
    git(target, "add", "-A")
    mixed = git(target, "commit", "-m", "feature and a quiet change to a gate")
    assert mixed.returncode != 0 and "changes the harness (rig/tools/rig/compiler.py) and the product (src/app.py)" in mixed.stderr
    assert "with no new entry in docs/history/harness-log.md" in mixed.stderr

    git(target, "reset", "-q")
    git(target, "add", "src/app.py")
    assert git(target, "commit", "-m", "the feature alone").returncode == 0
    log = target / "docs/history/harness-log.md"
    log.write_text(log.read_text().replace("\n- **", "\n- **2099-01-01** Gate comment\n  **Trigger:** [cause:owner files:rig/tools/rig/compiler.py] a note\n\n- **", 1))
    tool(target, "regen")
    git(target, "add", "-A")
    alone = git(target, "commit", "-m", "the harness change, recorded")
    assert alone.returncode == 0, alone.stderr


def test_a_fresh_clone_joins_with_one_command(target, tmp_path):
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "Bootstrap the harness").returncode == 0
    clone = tmp_path / "teammate"
    assert git(tmp_path, "clone", "-q", str(target), str(clone)).returncode == 0
    assert git(clone, "config", "--get", "core.hooksPath").stdout.strip() == ""       # a clone carries no hooks setting
    assert not (clone / ".mcp.json").exists()                                         # nor machine-specific files
    r = tool(clone, "join")
    assert r.returncode == 0 and "git now runs the hooks in .githooks" in r.stdout and "wrote .mcp.json" in r.stdout, r.stdout + r.stderr
    assert git(clone, "config", "--get", "core.hooksPath").stdout.strip() == ".githooks"
    server = json.loads((clone / ".mcp.json").read_text())["mcpServers"]["rig-graph"]
    assert server["args"] == [f"{clone.resolve().as_posix()}/rig/tools/rig/graph_server.py"]
    # A rule the teammate adds is shared the ordinary way: it is a file, and the gates check it on commit.
    rule = clone / "rig/rules/local/first-local-rule.md"
    rule.write_text("---\ndescription: a rule a teammate compiled\ntransfer: craft\norigin: induced\n"
                    "enforcement: {kind: prose, ref: judgment}\noccurrences: []\n---\nbody\n")
    git(clone, "add", "-A")
    stale = git(clone, "commit", "-m", "a rule")
    assert stale.returncode != 0 and "causal graph is stale" in stale.stderr
    assert "rule manifest: 1 new version(s)" in tool(clone, "regen").stdout
    git(clone, "add", "-A")
    assert git(clone, "commit", "-m", "a rule").returncode == 0


def test_a_project_with_history_bootstraps_in_one_commit(target):
    """The common case: the repository already has commits when the harness arrives."""
    git(target, "init", "-q")
    git(target, "add", "-A")
    assert git(target, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", "the product so far").returncode == 0
    assert install(target, {"agents": ["claude-code", "codex", "cursor"]}).returncode == 0
    git(target, "add", "-A")
    c = git(target, "commit", "-m", "Bootstrap the harness")
    assert c.returncode == 0 and "FAIL" not in c.stderr, c.stderr


def test_bootstrap_stops_the_agent_from_deleting_its_session_records(target):
    """Claude Code deletes transcripts after 30 days by default; a plan's approval is proven from them."""
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    assert json.loads((target / ".claude/settings.json").read_text())["cleanupPeriodDays"] == 36500
    health = tool(target, "memory", "--health")
    assert "[PASS] 6 outside the repository" in health.stdout and "kept 36500 days" in health.stdout, health.stdout


def test_bootstrap_keeps_a_retention_the_owner_already_set(target):
    (target / ".claude").mkdir()
    (target / ".claude/settings.json").write_text(json.dumps({"cleanupPeriodDays": 90}))
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    assert json.loads((target / ".claude/settings.json").read_text())["cleanupPeriodDays"] == 90
    health = tool(target, "memory", "--health")
    assert health.returncode == 1 and "sets cleanupPeriodDays to 90" in health.stdout


# ------------------------------------------------------------ the rig command

def test_the_rig_command_runs_the_project_you_are_standing_in(target, tmp_path):
    """Installed once per person; finds the nearest harness upward, from any folder inside it."""
    assert install(target).returncode == 0
    bin_dir = tmp_path / "bin"
    env = {**ENV, "RIG_COMMAND_DIR": str(bin_dir), "PATH": f"{bin_dir}{os.pathsep}{ENV['PATH']}"}
    joined = subprocess.run([sys.executable, "rig/tools/rig", "join"], cwd=target, capture_output=True, text=True, env=env)
    assert f"installed the rig command in {bin_dir}" in joined.stdout and "rig status, rig join, rig regen" in joined.stdout
    rig = "rig.cmd" if os.name == "nt" else "rig"
    assert (bin_dir / rig).is_file() and (bin_dir / "rig-launcher.py").is_file()

    def cmd(*args, cwd):
        return subprocess.run([str(bin_dir / rig), *args], cwd=cwd, capture_output=True, text=True, env=env)
    deep = target / "src"
    r = cmd("status", "--no-open", cwd=deep)                            # from a subfolder
    assert r.returncode == 0 and r.stdout.startswith("rig status: ") and "  gates       " in r.stdout, r.stdout + r.stderr
    assert (target / "rig/reports/status.html").is_file()
    assert "rebuilt" in cmd("regen", cwd=deep).stdout
    helped = cmd("help", cwd=target)
    assert helped.returncode == 0 and "Run by hand:" in helped.stdout and "  status  " in helped.stdout
    assert cmd("verify", cwd=target).returncode == 0
    nowhere = cmd("status", cwd=tmp_path)
    assert nowhere.returncode == 2 and "no harness here" in nowhere.stderr
    assert cmd("nonsense", cwd=target).returncode == 2


def test_leave_undoes_join_and_touches_nothing_committed(target, tmp_path):
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "Bootstrap the harness").returncode == 0
    mcp = target / ".mcp.json"
    doc = json.loads(mcp.read_text())
    doc["mcpServers"]["mine"] = {"command": "x"}                        # a server of the person's own
    mcp.write_text(json.dumps(doc))
    bin_dir = tmp_path / "bin"
    env = {**ENV, "RIG_COMMAND_DIR": str(bin_dir)}
    rig = lambda *a: subprocess.run([sys.executable, "rig/tools/rig", *a], cwd=target, capture_output=True, text=True, env=env)   # noqa: E731
    assert rig("join").returncode == 0 and (bin_dir / "rig").is_file()

    left = rig("leave")
    assert left.returncode == 0, left.stdout + left.stderr
    assert "git no longer runs the hooks in .githooks" in left.stdout
    assert "removed rig-docs, rig-graph from .mcp.json; what else it holds was kept" in left.stdout.replace("rig-graph, rig-docs", "rig-docs, rig-graph")
    assert "the rig command was kept" in left.stdout and (bin_dir / "rig").is_file()
    assert git(target, "config", "--get", "core.hooksPath").stdout.strip() == ""
    assert list(json.loads(mcp.read_text())["mcpServers"]) == ["mine"]
    assert git(target, "status", "--porcelain").stdout.strip() == ""    # nothing committed was touched
    assert "git was not running this project's hooks" in rig("leave").stdout          # safe to repeat

    assert rig("join").returncode == 0
    assert git(target, "config", "--get", "core.hooksPath").stdout.strip() == ".githooks"
    gone = rig("leave", "--command")
    assert "removed" in gone.stdout and not (bin_dir / "rig").exists() and "python rig/tools/rig join" in gone.stdout


def test_leave_does_not_unset_a_hooks_setting_join_did_not_make(target):
    assert install(target).returncode == 0
    git(target, "config", "core.hooksPath", "elsewhere")
    out = tool(target, "leave").stdout
    assert "points at elsewhere, which join did not set: left alone" in out
    assert git(target, "config", "--get", "core.hooksPath").stdout.strip() == "elsewhere"


def test_policy_choices_are_put_to_the_person_one_at_a_time_with_what_each_means(target):
    """Not left to be discovered on a status page after the install."""
    out = json.loads(subprocess.run([sys.executable, str(SOURCE / "install.py"), "--target", str(target), "--inspect"],
                                    capture_output=True, text=True, env=ENV).stdout)
    choices = {q["key"]: q for q in out["questions"] if q.get("kind") == "choice"}
    assert set(choices) == {"plan_enforce", "classify_documents"}          # no dependencies here: no scan question
    for q in choices.values():
        assert [o["value"] for o in q["options"]] == [True, False]
        assert all(o["label"] and len(o["means"]) > 60 for o in q["options"])
        assert "later" in q["options"][1]["means"]                       # the off option says how to change your mind
    assert any("ON ITS OWN" in line and "does not answer a choice" in line for line in out["for_the_agent"])
    done = install(target)
    assert "Left off by the person's choice: plans are not required" in done.stdout
    assert "Left off by the person's choice: documents are not classified" in done.stdout
    assert "name the few rules that must never be lost" in done.stdout


def test_a_guard_file_that_git_ignores_is_reported_because_a_clone_would_not_get_it(target):
    """Works on this machine, silently absent everywhere else: the worst kind of partial install."""
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    assert "ok        the harness's shared files are not gitignored" in tool(target, "verify").stdout
    with (target / ".gitignore").open("a") as f:
        f.write(".claude/settings.json\n.claude/hooks/\n")
    out = tool(target, "verify")
    assert out.returncode == 1 and "MISSING   the harness's shared files are not gitignored" in out.stdout
    assert ".claude/hooks/guard_lint.py is ignored by `.claude/hooks/` (.gitignore line" in out.stdout
    assert "a clone would not get it" in out.stdout
    assert any("shared files are not gitignored" in f for f in
               json.loads(tool(target, "status", "--json").stdout)["failing"])


def test_a_policy_choice_is_applied_by_the_install_and_not_left_for_an_agent_to_remember(target):
    git(target, "init", "-q")
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "the product so far").returncode == 0
    done = install(target, {"plan_enforce": True, "classify_documents": True})
    assert done.returncode == 0, done.stdout + done.stderr
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["plan"]["enforce"] is True and cfg["librarian"]["adopt_requested"] is True
    assert "it is already on (plan.enforce)" in done.stdout

    git(target, "add", "-A")
    first = git(target, "commit", "-m", "Bootstrap the harness")
    assert first.returncode == 0, first.stderr                           # the install itself needs no plan

    (target / "src/app.py").write_text("x = 2\n")
    git(target, "add", "-A")
    refused = git(target, "commit", "-m", "a change with no plan")
    assert refused.returncode != 0 and "plan" in refused.stderr.lower()   # and from the next commit, it does

    st = json.loads(tool(target, "status", "--json").stdout)
    assert any("chosen at bootstrap and not on yet: classifying documents" in a for a in st["attention"])
    assert not any("librarian.enforce" in o for o in st["optional"])


# ------------------------------------------------------------ dependency sweep

def with_dependencies(target):
    (target / "package.json").write_text('{"name": "p", "dependencies": {"lodash": "4.17.20"}}')
    (target / "package-lock.json").write_text(json.dumps(
        {"lockfileVersion": 3, "packages": {"": {"name": "p"}, "node_modules/lodash": {"version": "4.17.20"}}}))


def test_the_scan_method_is_the_persons_choice_and_each_option_says_what_leaves_the_machine(target):
    with_dependencies(target)
    res = inspect(target)
    assert res["facts"]["lockfiles"] == ["package-lock.json"]
    assert set(res["facts"]["scan_methods_on_this_machine"]) == {"osv-api", "trivy", "osv-scanner"}
    q = next(q for q in res["questions"] if q["key"] == "dependency_scan")
    assert q["kind"] == "choice" and q["default"] == "off" and res["suggested_answers"]["dependency_scan"] == "off"
    assert [o["value"] for o in q["options"]] == ["osv-api", "trivy", "osv-scanner", "off"]
    for o in q["options"][:3]:
        assert "Leaves the machine:" in o["means"] and "every member who joins sweeps this way" in o["means"]
    assert "nothing leaves the machine" in q["options"][3]["means"]
    assert "goes to OSV.dev" in q["options"][0]["means"] and "nothing about the project" in q["options"][1]["means"]


def test_an_unknown_scan_method_is_refused(target):
    r = install(target, {"dependency_scan": "grype"})
    assert r.returncode != 0 and "unknown dependency_scan 'grype'" in r.stdout + r.stderr


def test_the_pack_without_a_chosen_method_lists_the_sweep_gate_as_off(target):
    assert install(target, {"packs": ["supply-chain"]}).returncode == 0
    manifest = (target / ".githooks" / "fast-gates.txt").read_text()
    assert "# off: python -m rig_supply_chain.sweep --check  # no sweep method chosen (sweep.method)" in manifest
    assert json.loads((target / "rig" / "supply-chain.json").read_text())["sweep"]["method"] == "off"
    assert "requires" not in json.loads((target / "rig.config.json").read_text())


@pytest.mark.skipif(bool(__import__("shutil").which("osv-scanner")), reason="this machine has the scanner")
def test_the_chosen_method_binds_every_member_and_a_machine_without_it_is_told_at_joining(target):
    with_dependencies(target)
    git(target, "init", "-q")
    r = install(target, {"agents": ["claude-code"], "dependency_scan": "osv-scanner"})
    assert r.returncode == 1 and "verify reports something missing" in r.stdout      # the installing machine is told too
    settings = json.loads((target / "rig" / "supply-chain.json").read_text())
    assert settings["sweep"]["method"] == "osv-scanner" and settings["images"] == {}
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["requires"][0]["check"] == "python -m rig_supply_chain.sweep --ready"
    assert "rig/supply-chain.json" in cfg["separation"]["harness"]         # the method changes as the harness does
    assert "\npython -m rig_supply_chain.sweep --check\n" in (target / ".githooks" / "fast-gates.txt").read_text()
    assert "Never sweep another way" in (target / "CLAUDE.md").read_text()

    joined = tool(target, "join")
    assert joined.returncode == 1
    assert "MISSING   this machine has what the project requires: the dependency sweep's method (OSV-Scanner)" in joined.stdout
    assert "which is not installed here" in joined.stdout and "google.github.io/osv-scanner" in joined.stdout

    swept = tool(target, "sweep")                                           # no quiet fallback to another method
    assert swept.returncode == 3 and "NOT SWEPT" in swept.stdout
    assert not (target / "docs" / "records" / "supply-chain").exists()

    git(target, "add", "-A")
    first = git(target, "commit", "-qm", "H-1: Bootstrap the harness")      # the install commit owes no sweep yet
    assert first.returncode == 0, first.stdout + first.stderr
    (target / "src" / "app.py").write_text("x = 2\n")
    git(target, "add", "-A")
    blocked = git(target, "commit", "-qm", "change")
    assert blocked.returncode != 0 and "no dependency sweep is on record" in blocked.stdout + blocked.stderr


def test_pack_tools_answer_to_the_rig_command(target):
    assert install(target, {"packs": ["supply-chain"]}).returncode == 0
    assert "ready: no dependency sweep is configured" in tool(target, "sweep", "--ready").stdout
    assert "From installed packs:" in tool(target, "help").stdout


def test_the_license_travels_with_the_files_the_installer_copies(target):
    out = install(target, {"agents": ["claude-code"], "stack": ["python"]})
    assert out.returncode == 0, out.stdout + out.stderr
    for name in ("LICENSE", "NOTICE"):
        assert (target / "rig/tools" / name).read_text(encoding="utf-8") == (SOURCE / name).read_text(encoding="utf-8")
    assert "SPDX-License-Identifier: Apache-2.0" in (target / "rig/tools/rig/gates.py").read_text(encoding="utf-8")
    # A template becomes the project's own document: it never carries IntelliRig's license.
    for doc in [target / "rig/constitution.md", *(target / "docs/templates").glob("*.md")]:
        text = doc.read_text(encoding="utf-8")
        assert "SPDX" not in text and "IntelliRig Authors" not in text, doc


def test_the_commit_msg_hook_is_installed_and_off_until_the_project_chooses(target):
    out = install(target, {"agents": ["claude-code"], "stack": ["python"]})
    assert out.returncode == 0, out.stdout + out.stderr
    assert git(target, "ls-files", "-s", ".githooks/commit-msg").stdout.startswith("100755")
    assert git(target, "add", "-A").returncode == 0
    r = git(target, "commit", "-q", "-m", "Bootstrap the harness")                  # no sign-off: the project has not chosen one
    assert r.returncode == 0, r.stdout + r.stderr
    assert '"check": "commit-msg", "status": "pass"' in (target / "rig/reports/checks.jsonl").read_text(encoding="utf-8")
