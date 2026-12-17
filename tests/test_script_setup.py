"""H-27, row A20: the script check as a project meets it. The entries and rules arrive with the seeds, the gate is
asked about and never added silently, and a machine without the tool is told.

No test here writes a script: each sets up a fixture project and reads what the tools wrote.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path[:0] = [CORE, str(SOURCE)]

from intellirig import config, guard, join as rig_join, registry, rules, script_check, update      # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-", "PYTHONPATH": CORE}
RULE = "a-script-is-checked-before-it-runs"
RULES = (RULE, "a-deleted-path-is-proven-non-empty", "a-script-fails-closed",
         "a-delete-is-confined-to-a-root-the-script-made", "a-script-handed-over-names-what-it-deletes")


def git(target, *args):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=ENV,
                          stdin=subprocess.DEVNULL)


def rig(cwd, *args):
    return subprocess.run([sys.executable, "-m", "intellirig", *args], cwd=cwd, capture_output=True, text=True,
                          env=ENV, stdin=subprocess.DEVNULL)


def install(tmp_path: Path, **extra) -> Path:
    target = tmp_path / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"], **extra}))
    r = rig(tmp_path, "init", "--target", str(target), "--answers", str(answers))
    assert r.returncode == 0, r.stdout + r.stderr
    return target


def cfg_of(target: Path) -> dict:
    return config._merge(config.DEFAULTS, json.loads((target / "rig.config.json").read_text(encoding="utf-8")))


def manifest(target: Path) -> str:
    return (target / cfg_of(target)["paths"]["gates_manifest"]).read_text(encoding="utf-8")


def commit_all(target: Path) -> None:
    shutil.rmtree(target / ".git", onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    git(target, "init", "-q")
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "H-1: set up").returncode == 0


@pytest.fixture
def older(tmp_path):
    """A project set up without the script gate, committed."""
    target = install(tmp_path)
    commit_all(target)
    return target


def test_a20_the_guard_lint_passes_here_and_the_registry_lists_the_tool_and_the_gate():
    r = subprocess.run([sys.executable, "-m", "intellirig.guard", "lint"], cwd=SOURCE, capture_output=True, text=True,
                       env=ENV, stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stdout + r.stderr
    built, problems = registry.build(SOURCE, config.load(SOURCE, check_requires=False)[1])
    assert problems == [], problems
    tool = next(d for rel, d in built["tools"].items() if rel.endswith("script_check.py"))
    assert tool["role"] == "gate" and {"commit-l1", "tool-call", "on-demand"} <= set(tool["fires"])
    assert any(g["command"] == script_check.GATE and "off" not in g for g in built["level1"])
    assert built["level1_not_taken"] == []
    assert {k for k, e in built["session_rules"].items() if e["rule"] == RULE} == {"shell_script", "powershell_script"}


def test_a20_the_entries_and_the_five_rules_arrive_with_the_seeds(tmp_path):
    target = install(tmp_path, seeds="none")
    assert not any(e.get("kind") == "script_check" for e in guard.entries(target).values())
    r = rig(target, "seeds", "import", "--include", "rules/practice,rules/craft,guard", "--stack", "python")
    assert r.returncode == 0, r.stdout + r.stderr
    entries = guard.entries(target)
    assert {k: (e["language"], e["decision"]) for k, e in entries.items() if e.get("kind") == "script_check"} == {
        "shell_script": ("shell", "deny"), "powershell_script": ("powershell", "deny")}
    got = rules.load(config.rule_folders(target, cfg_of(target)))
    assert set(RULES) <= set(got), sorted(set(RULES) - set(got))
    for tool in (("seeds", "--check"), ("guard", "lint")):
        r = rig(target, *tool)
        assert r.returncode == 0, r.stdout + r.stderr


def test_a20_init_asks_and_the_manifest_holds_the_gate_only_on_yes(tmp_path):
    no, yes = install(tmp_path / "no"), install(tmp_path / "yes", script_gate=True)
    assert not update.has_gate(manifest(no), script_check.GATE) and update.has_gate(manifest(yes), script_check.GATE)
    assert "is linted" in manifest(yes) and "is linted" not in manifest(no)       # the comment travels with the line
    for target in (no, yes):
        assert "scripts" not in json.loads((target / "rig.config.json").read_text(encoding="utf-8"))
        assert cfg_of(target)["scripts"]["enforce"] is False                      # the project's to set
        assert rig(target, "registry", "--check").returncode == 0                # a gate not taken is not a fault
    reg = json.loads((no / "rig/records/registry.json").read_text(encoding="utf-8"))
    assert reg["level1_not_taken"] == [script_check.GATE]
    assert json.loads((yes / "rig/records/registry.json").read_text(encoding="utf-8"))["level1_not_taken"] == []
    (tmp_path / "new").mkdir()
    out = rig(tmp_path, "init", "--target", str(tmp_path / "new"), "--inspect").stdout
    asked = {q["key"]: q for q in json.loads(out)["questions"]}
    assert [o["value"] for o in asked["script_gate"]["options"]] == [True, False] and asked["script_gate"]["default"] is False
    assert "ShellCheck" in asked["script_gate"]["options"][0]["means"]
    assert "later" in asked["script_gate"]["options"][1]["means"]                 # the off option says how to take it


def test_a20_update_adds_the_gate_on_yes_and_leaves_enforce_to_the_project(older, capsys):
    asked = []

    def ask(question):
        asked.append(question)
        return "y" if "script gate" in question else "n"

    assert update.main(["--target", str(older)], say=print, ask=ask) == 0, capsys.readouterr().out
    out = capsys.readouterr().out
    assert sum("script gate" in q for q in asked) == 1
    assert update.has_gate(manifest(older), script_check.GATE)
    assert cfg_of(older)["scripts"]["enforce"] is False
    assert "joined" in out                                   # update prints what rig join said, its advisories included
    assert rig(older, "registry", "--check").returncode == 0


def test_a20_update_answered_no_adds_no_gate_and_still_completes(older, capsys):
    # A project from before either offered gate: neither line is in its manifest.
    path = older / cfg_of(older)["paths"]["gates_manifest"]
    path.write_text(update.without_gate(manifest(older), update.SKILLS_GATE), encoding="utf-8")
    assert rig(older, "registry", "--write").returncode == 0
    git(older, "add", "-A")
    assert git(older, "commit", "-qm", "H-2: before the offered gates").returncode == 0
    asked = []

    def ask(question):
        asked.append(question)
        return "n"

    assert update.main(["--target", str(older)], say=print, ask=ask) == 0, capsys.readouterr().out
    assert any("script gate" in q for q in asked) and any("role-skills gate" in q for q in asked)
    text = manifest(older)
    assert not update.has_gate(text, script_check.GATE) and not update.has_gate(text, update.SKILLS_GATE)
    reg = json.loads((older / "rig/records/registry.json").read_text(encoding="utf-8"))
    assert sorted(reg["level1_not_taken"]) == sorted(config.OFFERED_GATES.values())


def test_a20_update_with_no_terminal_prints_the_offer_and_adds_nothing(older, capsys):
    assert update.main(["--target", str(older)], say=print, ask=None) == 0
    out = capsys.readouterr().out
    assert "offered, not added (no terminal" in out and "script gate" in out
    assert not update.has_gate(manifest(older), script_check.GATE)


def test_a20_join_tells_a_machine_without_the_tools_and_does_not_fail(older, monkeypatch):
    monkeypatch.setenv("RIG_COMMAND_DIR", "-")
    monkeypatch.delenv("CLAUDE_PROJECT_DIR", raising=False)
    cfg = cfg_of(older)
    assert script_check.machine_advisories(older, cfg) == []                     # this machine has both tools
    monkeypatch.setattr(script_check, "find_shellcheck", lambda: None)
    monkeypatch.setattr(script_check, "find_powershells", lambda: [])
    told = script_check.machine_advisories(older, cfg)
    assert len(told) == 2 and "ShellCheck" in told[0] and 'intellirig[shellcheck]' in told[0]
    assert "PowerShell" in told[1] and "commit gate" not in told[0]              # the gate is not taken here
    lines = []
    assert rig_join.join(older, cfg, say=lines.append) == 0
    advisories = [ln for ln in lines if ln.startswith("advisory")]
    assert any("ShellCheck was not found" in ln and "pip install" in ln for ln in advisories), lines
    assert any(ln.startswith("joined") for ln in lines)
    # With the gate taken and enforced, the advisory says what the gate does too.
    path = older / cfg["paths"]["gates_manifest"]
    path.write_text(manifest(older) + script_check.GATE + "\n", encoding="utf-8")
    raw = json.loads((older / "rig.config.json").read_text(encoding="utf-8"))
    (older / "rig.config.json").write_text(json.dumps({**raw, "scripts": {"enforce": True}}), encoding="utf-8")
    assert "the commit gate fails on a staged script" in script_check.machine_advisories(older, cfg_of(older))[0]
    # No entry in force and no gate: nothing is needed, so nothing is said.
    assert script_check.advisories(set(), False) == []


def test_a20_preflight_names_shellcheck_and_how_to_install_it(monkeypatch):
    import preflight
    found = next(c for c in preflight.check()["checks"] if c["name"] == "ShellCheck")
    assert found["ok"] and not found["required"] and "shellcheck" in found["detail"].lower() and found["install"] == ""
    monkeypatch.setattr(preflight, "_SHELLCHECK", "import sys; sys.exit(1)")
    res = preflight.check()
    absent = next(c for c in res["checks"] if c["name"] == "ShellCheck")
    assert not absent["ok"] and not absent["required"] and res["ready"]           # optional: bootstrapping goes on
    assert 'intellirig[shellcheck]' in absent["install"] and "refuses a script run" in absent["detail"]


def overlay_of(target: Path) -> Path:
    return target / cfg_of(target)["paths"]["rules"] / f"{RULE}.md"


def test_a27_the_seed_rule_is_prose_and_a_projects_overlay_records_the_hook(tmp_path):
    """Amendment 1. A seed rule never claims a hook: a project without the entry it names could not pass its guard
    lint. The claim is the project's, written at `rig init` where the entry is in force."""
    seed = SOURCE / "seeds/rules/practice" / f"{RULE}.md"
    meta, _ = rules.parse(seed.read_text(encoding="utf-8"), seed.name)
    assert meta["enforcement"]["kind"] == "prose"
    assert "shell_script" in meta["enforcement"]["ref"] and "powershell_script" in meta["enforcement"]["ref"]
    # Every seed: the overlay names the first entry that holds the rule, and the lint agrees.
    whole = install(tmp_path / "whole")
    text = overlay_of(whole).read_text(encoding="utf-8")
    assert f"extends: intellirig/{RULE}@" in text and "kind: hook" in text and 'ref: "guard:shell_script"' in text
    in_force = rules.load(config.rule_folders(whole, cfg_of(whole)))[RULE]["meta"]["enforcement"]
    assert in_force["kind"] == "hook" and in_force["ref"] == "guard:shell_script"
    r = rig(whole, "guard", "lint")
    assert r.returncode == 0, r.stdout + r.stderr
    # The rules without the guard entries, and the rule not picked: no claim, and the lint passes.
    # (tests/test_seeds.py commits each of these two through the gates.)
    bare = install(tmp_path / "bare", seeds={"include": ["rules/practice", "templates"]})
    picky = install(tmp_path / "picky", seeds={"include": ["rules/practice", "templates", "guard"],
                                               "pick": ["never-bypass-a-gate"]})
    for target in (bare, picky):
        assert not overlay_of(target).exists()
        r = rig(target, "guard", "lint")
        assert r.returncode == 0, r.stdout + r.stderr
    assert RULE in rules.load(config.rule_folders(bare, cfg_of(bare)))
    assert RULE not in rules.load(config.rule_folders(picky, cfg_of(picky)))
