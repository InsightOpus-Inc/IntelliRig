"""The bootstrap as an agent runs it: preflight, a dry run, `rig init`, and the first commit through the
hooks `rig join` writes. The package runs from this clone's source (PYTHONPATH), the way it runs installed;
tests/test_package.py runs the same path from a built wheel."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com",
       "RIG_COMMAND_DIR": "-",        # no test writes a command into the home folder of whoever runs the suite
       # The package, importable by the interpreter the hooks name: the same as installing it.
       "PYTHONPATH": os.pathsep.join(x for x in (CORE, os.environ.get("PYTHONPATH", "")) if x)}
SUFFIXES = (".py", ".pyc", ".sh", ".ps1", ".cmd", ".bat", ".exe")


def run(*args, cwd=None):
    return subprocess.run([sys.executable, *map(str, args)], cwd=cwd, capture_output=True, text=True, env=ENV)


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, env=ENV)


def install(target, answers=None, *flags):
    args = ["-m", "intellirig", "init", "--target", target, *flags]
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
    """`rig <tool>`: the package's command."""
    return run("-m", "intellirig", name.removeprefix("intellirig."), *args, cwd=target)


def executables(target, before=()):
    """Every file in the tree, apart from `before`, that is code: by suffix, shebang or the executable bit."""
    out = []
    for p in target.rglob("*"):
        rel = p.relative_to(target).as_posix()
        if not p.is_file() or rel.startswith(".git/") or rel in before:
            continue
        head = p.read_bytes()[:2]
        if p.suffix in SUFFIXES or head == b"#!" or (os.name != "nt" and os.access(p, os.X_OK)):
            out.append(rel)
    return sorted(out)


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
    assert "python -m intellirig.guard lint" in r.stdout and "CLAUDE.md" in r.stdout
    assert "data only: no script, hook or module" in r.stdout and "rig join, which writes .git/hooks/pre-commit" in r.stdout
    assert sorted(p.name for p in target.iterdir()) == ["src"]


def test_the_default_install_verifies_and_the_first_commit_passes_every_gate(target):
    r = install(target)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "ran git init" in r.stdout and "0 missing" in r.stdout
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["owner_role"] == "owner" and cfg["grammar"]["adopted"] == cfg["compiler"]["promotion_adopted"]
    from intellirig import __version__
    assert cfg["requires"] == [f"intellirig=={__version__}"]
    assert "Harness" in (target / "AGENTS.md").read_text() and not (target / ".claude").exists()
    assert (target / "rig/rules/local/.gitkeep").exists() and (target / "docs/records/plans/.gitkeep").exists()
    assert "rig/reports/" in (target / ".gitignore").read_text().splitlines()
    assert ".githooks/fast-gates.txt text eol=lf" in (target / ".gitattributes").read_text().splitlines()
    agents = (target / "AGENTS.md").read_text()
    assert "run `rig regen`" in agents and "rig/tools" not in agents and "## Development setup" in agents
    assert "Harness bootstrapped" in (target / "docs/history/harness-log.md").read_text()
    assert "Harness bootstrapped" not in (target / "docs/history/change-log.md").read_text()
    assert "rig: no tool named nope" in tool(target, "nope").stdout and tool(target, "verify").returncode == 0
    record = (target / "rig/BOOTSTRAP-RECORD.md").read_text()
    assert "## Answers" in record and "0 missing" in record and f"- source: intellirig {__version__}" in record
    assert git(target, "config", "--get", "core.hooksPath").stdout.strip() == ""
    assert "intellirig-hook: written by rig join" in (target / ".git/hooks/pre-commit").read_text()
    assert executables(target) == ["src/app.py"]                          # only the project's own code
    git(target, "add", "-A")
    c = git(target, "commit", "-m", "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    assert c.stderr.count("  ok   ") >= 12 and "FAIL" not in c.stderr
    assert git(target, "ls-files", "--eol", ".githooks/fast-gates.txt").stdout.split()[:2] == ["i/lf", "w/lf"]

    # The harness is live: a commit that breaks a rule of the record is refused.
    log = target / "docs/history/change-log.md"
    log.write_text(log.read_text().replace("# Change log\n", "# Change log\n\n- **2099-01-01** Unannotated\n  nothing here\n", 1))
    git(target, "add", "-A")
    refused = git(target, "commit", "-m", "no annotation")
    assert refused.returncode != 0 and "FAIL" in refused.stderr


def test_seed_rules_are_selected_by_group_and_stack(target, tmp_path):
    """H-12: the seeds question. Craft rules come by the stack; a group left out stays out."""
    count = lambda text: int(text.split("seeds: intellirig ")[1].split(": ")[1].split(" ")[0])   # noqa: E731
    plain = install(target, {"stack": []}, "--dry-run").stdout
    python = install(target, {"stack": ["Python"]}, "--dry-run").stdout
    assert 0 < count(plain) < count(python)
    practice = install(target, {"seeds": {"include": ["rules/practice", "templates"]}}, "--dry-run").stdout
    assert "rules/practice, templates:" in practice and " practice, 0 craft)" in practice and "in force" in practice
    assert "seeds: none (the gates, plans, memory and the guard work with no seeds)" in \
        install(target, {}, "--dry-run", "--seeds", "none").stdout
    picked = install(target, {"seeds": {"include": ["rules/practice"], "pick": ["never-bypass-a-gate"]}}, "--dry-run")
    assert "1 picked, the rest declined" in picked.stdout
    assert "no seed rule named nope" in install(target, {"seeds": {"pick": ["nope"]}}, "--dry-run").stdout
    assert "no seed group 'rules'" in install(target, {"seeds": {"include": ["rules"]}}, "--dry-run").stdout


def test_every_agent_and_the_pack_install_together_and_commit(target):
    answers = {"owner_role": "maintainer", "agents": ["claude-code", "codex", "cursor"], "packs": ["supply-chain"],
               "plan_enforce": True, "classify_documents": True,
               "stack": ["python"], "python": "py", "gates": ["git diff --cached --check"],
               "config": {"plan": {"blocking_kinds": ["manual", "owner"]}}}
    r = install(target, answers)
    assert r.returncode == 0, r.stdout + r.stderr
    py = Path(sys.executable).as_posix()
    assert "recorded hook enforcement for 15 seed rule(s), each in its overlay in rig/rules/" in r.stdout and f"codex mcp add rig-graph -- {py} -m intellirig" in r.stdout
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["plan"]["blocking_kinds"] == ["manual", "owner"] and cfg["mcp_servers"]["rig-graph"]["command"] == "{PYTHON}"
    assert cfg["packs"] == ["supply-chain"]
    mcp = json.loads((target / ".mcp.json").read_text())["mcpServers"]["rig-graph"]
    assert mcp["command"] == py and mcp["args"] == ["-m", "intellirig.graph_server", target.resolve().as_posix()]
    # The seed is kept as published; how this project enforces it is in the project's overlay (H-12).
    overlay = (target / "rig/rules/never-bypass-a-gate.md").read_text()
    assert overlay.startswith("---\nextends: intellirig/never-bypass-a-gate@")
    assert 'enforcement:\n  kind: hook\n  ref: "guard:gate_bypass"\n' in overlay
    manifest = (target / ".githooks/fast-gates.txt").read_text()
    assert "# off: python -m intellirig.packs.supply_chain.pins --check  # scanners not pinned yet" in manifest
    assert manifest.rstrip().endswith("git diff --cached --check") and "\npython -m intellirig.guard lint\n" in manifest
    assert "maintainer in words" in (target / "CLAUDE.md").read_text() and "## Harness" in (target / "AGENTS.md").read_text()
    settings = json.loads((target / ".claude/settings.json").read_text())["hooks"]["PreToolUse"]
    assert all(h["command"].startswith("rig guard claude-code || ") and h["onFailure"] == "block"
               for g in settings for h in g["hooks"])
    assert json.loads((target / ".codex/hooks.json").read_text())["hooks"]["PreToolUse"][0]["hooks"][0]["command"] \
        .startswith("rig guard codex || ")
    assert tool(target, "intellirig.surface").returncode == 0                  # every hook, setting and server is declared
    assert tool(target, "intellirig.memory", "--check").returncode == 0
    assert executables(target) == ["src/app.py"]
    git(target, "add", "-A")
    c = git(target, "commit", "-m", "H-1: Bootstrap the harness")
    assert c.returncode == 0, c.stdout + c.stderr
    assert git(target, "status", "--short").stdout.strip() == ""        # .mcp.json is machine-specific and ignored

    # The guard, run from the package as the settings run it, refuses a gate bypass from every agent.
    payload = json.dumps({"tool_name": "Bash", "tool_input": {"command": "git commit --no-verify -m x"}, "session_id": "s"})
    env = {k: v for k, v in ENV.items() if k != "CLAUDE_PROJECT_DIR"}
    for agent in ("claude-code", "codex"):
        out = subprocess.run([sys.executable, "-m", "intellirig", "guard", agent], input=payload, capture_output=True,
                             text=True, cwd=target, env=env)
        assert json.loads(out.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny", out.stdout + out.stderr
    cursor = subprocess.run([sys.executable, "-m", "intellirig", "guard", "cursor"], capture_output=True, text=True,
                            cwd=target, env=env,
                            input=json.dumps({"hook_event_name": "beforeShellExecution", "command": "git commit --no-verify"}))
    assert json.loads(cursor.stdout)["permission"] == "deny", cursor.stdout + cursor.stderr
    assert json.loads((target / ".cursor/mcp.json").read_text())["mcpServers"]["rig-docs"]["command"] == py
    assert "it is already on (plan.enforce)" in r.stdout and "librarian --classify" in r.stdout
    assert not (target / "rig" / "reports" / "guard.trace").exists()     # the trace is opt-in, and never in the package


def test_existing_files_are_added_to_and_never_replaced(target):
    (target / ".claude").mkdir()
    (target / ".claude/settings.json").write_text(json.dumps({"model": "x", "hooks": {"PreToolUse": [
        {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}]}}))
    (target / "CLAUDE.md").write_text("# My project\n\nExisting instructions.\n")
    (target / ".gitignore").write_text("node_modules/\n")
    (target / "docs/history").mkdir(parents=True)
    (target / "docs/history/change-log.md").write_text("# Change log\n\n- **2026-01-01** Earlier release\n  shipped\n")
    (target / "pyproject.toml").write_text('[project]\nname = "p"\n\n[dependency-groups]\ndev = ["pytest"]\n')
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
    from intellirig import __version__
    py = (target / "pyproject.toml").read_text()                         # H-19 Amendment 1, decision 6
    assert f'harness = ["intellirig=={__version__}"]' in py and 'dev = ["pytest"]' in py
    # The person's own hook is not on the declared surface, and the harness says so rather than hiding it.
    assert "hook command not on the surface: 'echo mine'" in tool(target, "intellirig.surface").stdout


@pytest.mark.parametrize("prepare, needle", [
    (lambda t: (t / "rig.config.json").write_text("{}"), "a harness is already set up here"),
    (lambda t: (t / ".husky").mkdir(), "a hook manager is present (.husky)"),
    (lambda t: ((t / ".githooks").mkdir(), (t / ".githooks/fast-gates.txt").write_text("x\n")), ".githooks/fast-gates.txt already exists"),
    (lambda t: (git(t, "init", "-q"), (t / ".git/hooks/pre-push").write_text("#!/bin/sh\n")), "would be replaced: .git/hooks/pre-push"),
    (lambda t: (git(t, "init", "-q"), git(t, "config", "core.hooksPath", "hooks")), "core.hooksPath is set to hooks"),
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
    ({"requirement": "npm"}, "unknown requirement 'npm'"),
    ({"config": {"paths": {"nope": "x"}}}, "the configuration is not valid"),
    ({"rules": "all"}, "unknown answer 'rules'"),                       # the answer of the layout before seeds
    ({"seeds": "some"}, 'seeds is "all", "none", or'),
])
def test_answers_that_do_not_fit_are_refused(target, answers, needle):
    r = install(target, answers)
    assert r.returncode == 1 and needle in r.stdout and sorted(p.name for p in target.iterdir()) == ["src"]


def test_the_source_itself_is_never_a_target():
    r = run("-m", "intellirig", "init", "--target", SOURCE / "core", "--dry-run")
    assert r.returncode == 1 and "the target is the intellirig source itself" in r.stdout


# ------------------------------------------------------------ the requirement

@pytest.mark.parametrize("files, how, where, needle", [
    ({"pyproject.toml": '[project]\nname = "p"\n'}, "auto", "pyproject.toml", 'harness = ["intellirig=='),
    ({"requirements.txt": "flask\n"}, "auto", "requirements-dev.txt", "intellirig=="),
    ({"mise.toml": '[tools]\nnode = "22"\n'}, "auto", "mise.toml", '[tools]\n"pypi:intellirig" = "'),
    ({"go.mod": "module x\n"}, "auto", "README.md", "uv tool install intellirig=="),
    ({"pyproject.toml": '[project]\nname = "p"\n'}, "none", None, None),
])
def test_the_requirement_is_declared_where_the_project_keeps_its_dev_tools(tmp_path, files, how, where, needle):
    t = tmp_path / "p"
    t.mkdir()
    for name, text in files.items():
        (t / name).write_text(text)
    before = {n: (t / n).read_text() for n in files}
    r = install(t, {"requirement": how, "find_links": "../wheels"})
    assert r.returncode == 0, r.stdout + r.stderr
    if where is None:
        assert {n: (t / n).read_text() for n in files} == before
        return
    text = (t / where).read_text()
    assert needle in text and f"declared intellirig==" in r.stdout
    for name, original in before.items():                                 # nothing else of a manifest is changed
        if name == where:
            assert all(line in text for line in original.splitlines())
    # H-19 Amendment 1, decision 5 (A15): one machine's wheel folder is never written into a manifest the project
    # commits; the setup prose names it, with the line each machine puts in its own uv settings.
    if where in ("pyproject.toml", "requirements-dev.txt"):
        assert "find-links" not in text and "../wheels" not in text
    if where == "pyproject.toml":
        git(t, "add", "-A")                                               # a harness change, though in a product file
        c = git(t, "commit", "-m", "H-1: Bootstrap the harness")
        assert c.returncode == 0 and "FAIL" not in c.stderr, c.stderr


@pytest.mark.parametrize("files, how", [
    ({"pyproject.toml": '[project]\nname = "p"\n'}, "auto"),
    ({"requirements.txt": "flask\n"}, "auto"),
    ({"mise.toml": '[tools]\nnode = "22"\n'}, "auto"),
    ({"go.mod": "module x\n"}, "auto"),
    ({"pyproject.toml": '[project]\nname = "p"\n'}, "none"),
])
def test_every_member_is_told_to_install_rig_for_their_user_whatever_pins_it(tmp_path, files, how):
    """A19: a copy only in the project's environment is not seen by an agent started from an editor."""
    t = tmp_path / "p"
    t.mkdir()
    for name, text in files.items():
        (t / name).write_text(text)
    r = install(t, {"requirement": how, "find_links": "../wheels", "agents": ["claude-code"]})
    assert r.returncode == 0, r.stdout + r.stderr
    from intellirig import __version__
    line = f"uv tool install intellirig=={__version__} --find-links ../wheels"
    harness = (t / "CLAUDE.md").read_text()
    assert f"(`{line}`, as the Development setup section says)" in harness
    setup = harness if "## Development setup" in harness else (t / "README.md").read_text()
    assert f"1. Once per machine, install `rig` for yourself" in setup and f"`{line}`" in setup
    settings = (t / ".claude/settings.json").read_text()
    assert "uv tool install intellirig==<version>" in settings and "dev requirements" not in settings


def test_the_skill_and_the_quick_start_lead_with_the_install_for_the_user():
    skill = (SOURCE / "skills/intellirig-bootstrap/SKILL.md").read_text(encoding="utf-8")
    step1 = skill[skill.index("1. **Check the machine.**"):skill.index("2. **Inspect.**")]
    assert "uv tool install intellirig" in step1 and "uv add --dev" not in step1
    readme = (SOURCE / "README.md").read_text(encoding="utf-8")
    quick = readme[readme.index("## Quick start"):]
    assert quick.index("uv tool install intellirig") < quick.index("rig init --install-skill") < quick.index("/intellirig-bootstrap")


# ------------------------------------------------------------------- inspect

def inspect(target):
    r = run("-m", "intellirig", "init", "--target", target, "--inspect")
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
    assert f["agent_files"] == [".cursor", "CLAUDE.md"] and f["requirement_goes_in"] == "requirements-dev"
    s = res["suggested_answers"]
    assert s["agents"] == ["claude-code", "cursor"] and s["packs"] == ["supply-chain"]
    assert s["stack"] == ["api", "async", "pandas", "python", "react", "testing", "web"]
    assert [q["key"] for q in res["questions"]] == ["mode", "retention_days",                     # H-20
                                                    "owner_role", "work_unit", "agents", "stack", "seeds", "packs", "requirement",
                                                    "find_links", "plan_enforce", "classify_documents", "classify_data",
                                                    "script_gate",                                # H-27
                                                    "dependency_scan"]
    assert all(q["ask"].endswith(("?", ".")) and "default" in q for q in res["questions"]) and res["blockers"] == []
    asked = {q["key"]: q for q in res["questions"]}                       # A17, from the source: nothing to offer
    assert "note" not in asked["requirement"] and asked["find_links"]["ask_when"] == "requirement is not none"
    assert asked["find_links"]["default"] is None and s["find_links"] is None
    assert asked["find_links"]["found"] == "this IntelliRig runs from its source"
    assert inspect(target) == res                                         # the same project, the same answer


@pytest.mark.parametrize("direct_url, expected", [
    (None, ("index", None)),                                                    # pip writes none for an index
    ('{"url": "file:///C:/temp/wheels/intellirig-0.11.0-py3-none-any.whl", "archive_info": {}}',
     ("wheel", "C:/temp/wheels/intellirig-0.11.0-py3-none-any.whl")),
    ('{"url": "file:///home/a/IntelliRig", "dir_info": {"editable": true}}', ("source", None)),
    ('{"url": "https://example.org/intellirig-0.11.0-py3-none-any.whl"}', ("index", None)),
])
def test_init_knows_where_the_running_package_was_installed_from(monkeypatch, direct_url, expected):
    from importlib import metadata
    from intellirig import init as installer, shipped as shipped_mod

    class Dist:
        def read_text(self, name):
            return direct_url if name == "direct_url.json" else None

    monkeypatch.setattr(shipped_mod, "from_clone", lambda: False)
    monkeypatch.setattr(metadata, "distribution", lambda name: Dist())
    how, where = installer.installed_from()
    assert (how, where and Path(where).as_posix().lstrip("/")) == (expected[0], expected[1] and expected[1].lstrip("/"))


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
    assert "an existing git hook would be replaced: .git/hooks/pre-push" in blockers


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
    for needle in ("rig init --inspect", "--dry-run", "wait for the person", "--no-verify",
                   "start a new session", "Applying by hand", "rig update --to <version> --dry-run"):  # H-30, d. 19
        assert needle in body, needle
    assert body.index("--inspect") < body.index("--dry-run") < body.index("6. **Install**")


def test_the_skill_installs_where_each_agent_looks(tmp_path):
    from intellirig import init as installer
    said = []
    assert installer.install_skill(tmp_path, said.append) == 0
    for rel in (".claude/skills", ".agents/skills"):
        text = (tmp_path / rel / "intellirig-bootstrap/SKILL.md").read_text()
        assert "{SOURCE}" not in text and "rig init --inspect" in text
    other = tmp_path / ".claude/skills/intellirig-bootstrap/SKILL.md"
    other.write_text("---\nname: x\n---\nsomeone else's skill\n")
    installer.install_skill(tmp_path, said.append)
    assert other.read_text().endswith("someone else's skill\n") and any("left alone" in line for line in said)


# -------------------------------------------------- teams: join, regen, apart

def test_a_harness_change_and_a_product_change_cannot_share_a_commit(target):
    assert install(target).returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    manifest = target / ".githooks/fast-gates.txt"
    manifest.write_text(manifest.read_text() + "git diff --cached --check\n")
    (target / "src/app.py").write_text("x = 2\n")
    tool(target, "regen")
    git(target, "add", "-A")
    mixed = git(target, "commit", "-m", "feature and a quiet change to a gate")
    assert mixed.returncode != 0 and "changes the harness (.githooks/fast-gates.txt) and the product (src/app.py)" in mixed.stderr
    assert "with no new entry in docs/history/harness-log.md" in mixed.stderr

    git(target, "reset", "-q")
    weakened = manifest.read_text()
    git(target, "checkout", "--", ".githooks/fast-gates.txt", "rig/records")
    git(target, "add", "src/app.py")
    alone = git(target, "commit", "-m", "Phase 1.0: the feature alone")
    assert alone.returncode == 0, alone.stderr
    manifest.write_text(weakened)
    log = target / "docs/history/harness-log.md"
    log.write_text(log.read_text().replace("\n- **", "\n- **2099-01-01** Gate off\n  **Trigger:** [cause:owner files:.githooks/fast-gates.txt] a note\n\n- **", 1))
    tool(target, "regen")
    git(target, "add", "-A")
    alone = git(target, "commit", "-m", "H-2: the harness change, recorded")
    assert alone.returncode == 0, alone.stderr


def test_a_fresh_clone_joins_with_one_command(target, tmp_path):
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    clone = tmp_path / "teammate"
    assert git(tmp_path, "clone", "-q", str(target), str(clone)).returncode == 0
    assert not (clone / ".git/hooks/pre-commit").exists()                             # a clone carries no hooks
    assert not (clone / ".mcp.json").exists()                                         # nor machine-specific files
    r = tool(clone, "join")
    assert r.returncode == 0 and "wrote .git/hooks/pre-commit, commit-msg and pre-push for this clone" in r.stdout and "wrote .mcp.json" in r.stdout, r.stdout + r.stderr
    assert git(clone, "config", "--get", "core.hooksPath").stdout.strip() == ""
    hook = (clone / ".git/hooks/pre-commit").read_text()
    assert f"INSTALL_PYTHON='{Path(sys.executable).as_posix()}'" in hook and "exec rig gates" in hook
    server = json.loads((clone / ".mcp.json").read_text())["mcpServers"]["rig-graph"]
    assert server["args"] == ["-m", "intellirig.graph_server", clone.resolve().as_posix()]
    # A rule the teammate adds is shared the ordinary way: it is a file, and the gates check it on commit.
    rule = clone / "rig/rules/local/first-local-rule.md"
    rule.write_text("---\ndescription: a rule a teammate compiled\ntransfer: craft\norigin: induced\n"
                    "enforcement: {kind: prose, ref: judgment}\noccurrences: []\n---\nbody\n\n**How to apply.** As it says.\n")
    git(clone, "add", "-A")
    stale = git(clone, "commit", "-m", "H-2: a rule")
    assert stale.returncode != 0 and "causal graph is stale" in stale.stderr
    assert "rule manifest: 1 new version(s)" in tool(clone, "regen").stdout
    git(clone, "add", "-A")
    assert git(clone, "commit", "-m", "H-2: a rule").returncode == 0


def test_join_will_not_replace_a_hook_it_did_not_write(target):
    assert install(target).returncode == 0
    (target / ".git/hooks/pre-commit").write_text("#!/bin/sh\necho mine\n")
    r = tool(target, "join")
    assert r.returncode == 1 and "hooks rig join did not write are in the way: .git/hooks/pre-commit" in r.stdout
    assert (target / ".git/hooks/pre-commit").read_text() == "#!/bin/sh\necho mine\n"
    (target / ".git/hooks/pre-commit").unlink()
    git(target, "config", "core.hooksPath", "elsewhere")
    r = tool(target, "join")
    assert r.returncode == 1 and "which rig did not set" in r.stdout
    assert git(target, "config", "--get", "core.hooksPath").stdout.strip() == "elsewhere"


def test_a_project_with_history_bootstraps_in_one_commit(target):
    """The common case: the repository already has commits when the harness arrives."""
    (target / "pyproject.toml").write_text('[project]\nname = "p"\nversion = "1"\n')
    git(target, "init", "-q")
    git(target, "add", "-A")
    assert git(target, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-m", "the product so far").returncode == 0
    assert install(target, {"agents": ["claude-code", "codex", "cursor"]}).returncode == 0
    git(target, "add", "-A")
    c = git(target, "commit", "-m", "H-1: Bootstrap the harness")
    assert c.returncode == 0 and "FAIL" not in c.stderr, c.stderr


def test_bootstrap_stops_the_agent_from_deleting_its_session_records(target):
    """Claude Code deletes transcripts after 30 days by default; a plan's approval is proven from them."""
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    assert json.loads((target / ".claude/settings.json").read_text())["cleanupPeriodDays"] == 3650   # H-20: asked, 3650 offered
    health = tool(target, "memory", "--health")
    assert "[PASS] 6 outside the repository" in health.stdout and "kept 3650 days" in health.stdout, health.stdout


def test_bootstrap_keeps_a_retention_the_owner_already_set(target):
    (target / ".claude").mkdir()
    (target / ".claude/settings.json").write_text(json.dumps({"cleanupPeriodDays": 90}))
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    assert json.loads((target / ".claude/settings.json").read_text())["cleanupPeriodDays"] == 90
    health = tool(target, "memory", "--health")
    assert health.returncode == 1 and "sets cleanupPeriodDays to 90" in health.stdout


# ------------------------------------------------------------ the rig command

def test_the_rig_command_runs_the_project_you_are_standing_in(target, tmp_path):
    """From any folder inside the project; the package finds the nearest harness upward."""
    assert install(target).returncode == 0
    deep = target / "src"
    r = tool(deep, "status", "--no-open")
    assert r.returncode == 0 and r.stdout.startswith("rig status: ") and "  gates       " in r.stdout, r.stdout + r.stderr
    assert (target / "rig/reports/status.html").is_file()
    assert "rebuilt" in tool(deep, "regen").stdout
    helped = tool(target, "help")
    assert helped.returncode == 0 and "Run by hand:" in helped.stdout and "  status  " in helped.stdout
    assert tool(target, "verify").returncode == 0
    assert tool(tmp_path, "status").returncode != 0
    assert tool(target, "nonsense").returncode == 2


def test_leave_undoes_join_and_touches_nothing_committed(target):
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    git(target, "add", "-A")
    assert git(target, "commit", "-m", "H-1: Bootstrap the harness").returncode == 0
    mcp = target / ".mcp.json"
    doc = json.loads(mcp.read_text())
    doc["mcpServers"]["mine"] = {"command": "x"}                        # a server of the person's own
    mcp.write_text(json.dumps(doc))

    left = tool(target, "leave")
    assert left.returncode == 0, left.stdout + left.stderr
    assert "removed .git/hooks/pre-commit and commit-msg" in left.stdout
    assert "removed rig-docs, rig-graph from .mcp.json; what else it holds was kept" in left.stdout.replace("rig-graph, rig-docs", "rig-docs, rig-graph")
    assert not (target / ".git/hooks/pre-commit").exists()
    assert list(json.loads(mcp.read_text())["mcpServers"]) == ["mine"]
    assert git(target, "status", "--porcelain").stdout.strip() == ""    # nothing committed was touched
    assert "git was not running this project's hooks" in tool(target, "leave").stdout          # safe to repeat
    assert tool(target, "join").returncode == 0 and (target / ".git/hooks/pre-commit").is_file()


def test_leave_does_not_unset_a_hooks_setting_join_did_not_make(target):
    assert install(target).returncode == 0
    git(target, "config", "core.hooksPath", "elsewhere")
    out = tool(target, "leave").stdout
    assert "points at elsewhere, which join did not set: left alone" in out
    assert git(target, "config", "--get", "core.hooksPath").stdout.strip() == "elsewhere"


def test_policy_choices_are_put_to_the_person_one_at_a_time_with_what_each_means(target):
    """Not left to be discovered on a status page after the install."""
    out = inspect(target)
    choices = {q["key"]: q for q in out["questions"] if q.get("kind") == "choice"}
    assert set(choices) == {"mode", "requirement", "plan_enforce", "classify_documents", "classify_data",
                            "script_gate",                 # H-27
                            "seeds"}                       # no dependencies: no scan question; the mode (H-20)
    for key in ("plan_enforce", "classify_documents", "classify_data", "script_gate"):
        q = choices[key]
        assert [o["value"] for o in q["options"]] == [True, False]
        assert all(o["label"] and len(o["means"]) > 60 for o in q["options"])
        assert "later" in q["options"][1]["means"]                       # the off option says how to change your mind
    assert [o["value"] for o in choices["requirement"]["options"]] == ["requirements-dev", "readme", "none"]
    assert any("ON ITS OWN" in line and "does not answer a choice" in line for line in out["for_the_agent"])
    done = install(target)
    assert "Left off by the person's choice: plans are not required" in done.stdout
    assert "Left off by the person's choice: documents are not classified" in done.stdout
    assert "Left off by the person's choice: stored data is not classified" in done.stdout
    assert "name the few rules that must never be lost" in done.stdout


def test_a_shared_file_that_git_ignores_is_reported_because_a_clone_would_not_get_it(target):
    """Works on this machine, silently absent everywhere else: the worst kind of partial install."""
    assert install(target, {"agents": ["claude-code"]}).returncode == 0
    assert "ok        the harness's shared files are not gitignored" in tool(target, "verify").stdout
    with (target / ".gitignore").open("a") as f:
        f.write(".claude/settings.json\nrig/guard-rules.json\n")
    out = tool(target, "verify")
    assert out.returncode == 1 and "MISSING   the harness's shared files are not gitignored" in out.stdout
    assert "rig/guard-rules.json is ignored by `rig/guard-rules.json` (.gitignore line" in out.stdout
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
    first = git(target, "commit", "-m", "H-1: Bootstrap the harness")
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
    assert "# off: python -m intellirig.packs.supply_chain.sweep --check  # no sweep method chosen (sweep.method)" in manifest
    assert json.loads((target / "rig" / "supply-chain.json").read_text())["sweep"]["method"] == "off"
    from intellirig import __version__
    assert json.loads((target / "rig.config.json").read_text())["requires"] == [f"intellirig=={__version__}"]


@pytest.mark.skipif(bool(__import__("shutil").which("osv-scanner")), reason="this machine has the scanner")
def test_the_chosen_method_binds_every_member_and_a_machine_without_it_is_told_at_joining(target):
    with_dependencies(target)
    git(target, "init", "-q")
    r = install(target, {"agents": ["claude-code"], "dependency_scan": "osv-scanner"})
    assert r.returncode == 1 and "verify reports something missing" in r.stdout      # the installing machine is told too
    settings = json.loads((target / "rig" / "supply-chain.json").read_text())
    assert settings["sweep"]["method"] == "osv-scanner" and settings["images"] == {}
    cfg = json.loads((target / "rig.config.json").read_text())
    assert cfg["requires"][1]["check"] == "python -m intellirig.packs.supply_chain.sweep --ready"
    assert "rig/supply-chain.json" in cfg["separation"]["harness"]         # the method changes as the harness does
    assert "\npython -m intellirig.packs.supply_chain.sweep --check\n" in (target / ".githooks" / "fast-gates.txt").read_text()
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


def test_nothing_the_install_writes_is_code_and_a_template_carries_no_license(target):
    """Decision 3 of H-11: the tree gets data only. The license is the package's, not the project's documents'."""
    out = install(target, {"agents": ["claude-code", "codex", "cursor"], "packs": ["supply-chain"], "stack": ["python"]})
    assert out.returncode == 0, out.stdout + out.stderr
    assert executables(target) == ["src/app.py"]
    written = sorted(p.relative_to(target).as_posix() for p in target.rglob("*")
                     if p.is_file() and not p.relative_to(target).as_posix().startswith(".git/"))
    allowed = ("rig.config.json", "rig/", "docs/", ".githooks/fast-gates.txt", ".gitignore", ".gitattributes",
               ".claude/settings.json", ".codex/hooks.json", ".cursor/hooks.json", ".mcp.json", ".cursor/mcp.json",
               "CLAUDE.md", "AGENTS.md", "requirements-dev.txt", "src/app.py",
               ".github/workflows/intellirig.yml")     # H-20, decision 12: the CI check, configuration and not code
    assert [p for p in written if not p.startswith(allowed)] == []
    assert not (target / "rig/tools").exists() and not (target / ".claude/hooks").exists()
    templates = sorted((target / "rig/seeds/intellirig/templates").glob("*.md"))
    assert templates                                                    # the seeds' templates: CC0, no Apache header
    for doc in [target / "rig/constitution.md", *templates]:
        text = doc.read_text(encoding="utf-8")
        assert "SPDX" not in text and "IntelliRig Authors" not in text, doc


def test_the_commit_msg_hook_is_written_by_join_and_off_until_the_project_chooses(target):
    out = install(target, {"agents": ["claude-code"], "stack": ["python"]})
    assert out.returncode == 0, out.stdout + out.stderr
    assert "intellirig.commit_msg" in (target / ".git/hooks/commit-msg").read_text()
    assert git(target, "add", "-A").returncode == 0
    r = git(target, "commit", "-q", "-m", "H-1: Bootstrap the harness")                  # no sign-off: the project has not chosen one
    assert r.returncode == 0, r.stdout + r.stderr
    assert '"check": "commit-msg", "status": "pass"' in (target / "rig/reports/checks.jsonl").read_text(encoding="utf-8")


def test_the_install_stops_before_the_first_commit_and_never_stages_everything(target):
    """A8 (H-20 decision 3): the skill, BOOTSTRAP.md and rig init's closing steps never say `git add -A`; the
    project-mode steps show the person what was added, wait for their word and name `H-1: Bootstrap the harness`."""
    skill = (SOURCE / "skills/intellirig-bootstrap/SKILL.md").read_text(encoding="utf-8")
    guide = (SOURCE / "BOOTSTRAP.md").read_text(encoding="utf-8")
    out = install(target, {"agents": ["claude-code"], "stack": ["python"]})
    assert out.returncode == 0, out.stdout + out.stderr
    steps = out.stdout
    for name, text in (("SKILL.md", skill), ("BOOTSTRAP.md", guide), ("rig init", steps)):
        flat = " ".join(text.split())
        assert "git add -A" not in flat.replace("never with `git add -A`", "").replace("never with git add -A", ""), name
    for name, text in (("SKILL.md", skill), ("rig init", steps)):
        flat = " ".join(text.split())
        assert "H-1: Bootstrap the harness" in flat, name
        assert "git status" in flat and "ask" in flat, name
        assert "word" in flat, name                                       # commits only on the person's word
    assert "asks before it commits" in " ".join(guide.split())


def test_h28_a12_the_plan_and_the_next_steps_say_what_the_install_does(target):
    """H-28, row A12: the plan names the dependency group the install writes and every hook `rig join` writes, and
    the line printed for Codex registers every server with the arguments `mcp_servers()` declares."""
    sys.path.insert(0, str(SOURCE / "core"))
    try:
        from intellirig import githooks, init as rig_init
    finally:
        sys.path.pop(0)
    (target / "pyproject.toml").write_text('[project]\nname = "p"\n')
    answers = {"agents": ["claude-code", "codex"], "stack": ["python"], "requirement": "pyproject"}
    plan = install(target, answers, "--dry-run")
    assert plan.returncode == 0, plan.stdout + plan.stderr
    flat = " ".join(plan.stdout.split())
    assert f"in pyproject.toml's `{rig_init.GROUP}` dependency group" in flat and "dev dependency group" not in flat
    assert rig_init.GROUP == "harness" and sorted(githooks.HOOKS) == ["commit-msg", "pre-commit", "pre-push"]
    assert "writes .git/hooks/pre-commit, commit-msg and pre-push for this clone" in flat
    done = install(target, answers)
    assert done.returncode == 0, done.stdout + done.stderr
    out = " ".join(done.stdout.split())
    py, repo = Path(sys.executable).as_posix(), target.resolve().as_posix()
    for name, srv in rig_init.mcp_servers().items():
        argv = [py if x == "{PYTHON}" else repo if x == "{REPO}" else x for x in [srv["command"], *srv["args"]]]
        line = f"codex mcp add {name} -- " + " ".join(f'"{x}"' if " " in x else x for x in argv)
        assert line in out, line
    assert sorted(rig_init.mcp_servers()) == ["rig-docs", "rig-graph"]
    assert "wrote .git/hooks/pre-commit, commit-msg and pre-push for this clone" in out
