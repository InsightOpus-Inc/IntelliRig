"""H-17, decisions 1 and 3: `rig init` turns on the unit check and the default release runs; `rig update` offers
each one a project lacks, yes or no, and adds nothing it was not told to. A3 and A4."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path.insert(0, CORE)

from intellirig import init, update                                            # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-", "PYTHONPATH": CORE}
ANSWERS = {"agents": ["claude-code"], "stack": ["python"]}


def git(target, *args):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=ENV)


def level2(cfg):
    return {r["label"]: r for r in cfg["release"]["level2"]}


def test_init_turns_on_the_unit_check_and_the_default_release_runs(tmp_path):
    """A3, with an MCP server declared (every agent set-up declares the rig's own two)."""
    cfg = init.build_config(init.load_answers_dict(dict(ANSWERS)), tmp_path)
    assert cfg["commit_msg"]["unit"] is True
    runs = level2(cfg)
    assert set(runs) == {"mcp health", "oracles due"}                 # release_artifacts is a project's choice
    assert runs["mcp health"]["cmd"] == "python -m intellirig.mcp_health" and runs["mcp health"]["waiver"] == "RIG_ALLOW_MCP_DOWN"
    assert runs["oracles due"]["cmd"] == "python -m intellirig.oracles --due"
    assert runs["oracles due"]["waiver"] == "RIG_ALLOW_STALE_ORACLES"
    assert [r["label"] for r in cfg["release"]["harness_runs"]] == ["rig verify", "mcp health"]     # decision 8


def test_with_no_mcp_server_there_is_nothing_to_probe(tmp_path):
    """A3, without one."""
    assert [r["label"] for r in init.default_release_runs({"mcp_servers": {}})] == ["oracles due"]
    assert [r["label"] for r in init.default_harness_runs({"mcp_servers": {}})] == ["rig verify"]


def test_a_project_s_own_level2_runs_are_kept_and_not_doubled(tmp_path):
    answers = init.load_answers_dict({**ANSWERS, "config": {"release": {"level2": [
        {"label": "tests", "cmd": "python -m pytest -q"}, {"label": "oracles due", "cmd": "python -m intellirig.oracles --due"}]}}})
    cfg = init.build_config(answers, tmp_path)
    assert [r["label"] for r in cfg["release"]["level2"]] == ["tests", "oracles due", "mcp health"]


@pytest.fixture
def project(tmp_path):
    """A project as 0.13.0 left it: set up by this version, then without the unit check or the default runs."""
    target = tmp_path / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps(ANSWERS))
    r = subprocess.run([sys.executable, "-m", "intellirig", "init", "--target", str(target), "--answers", str(answers)],
                       cwd=tmp_path, capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stdout + r.stderr
    cfg = json.loads((target / "rig.config.json").read_text())
    cfg.pop("commit_msg", None)
    cfg["release"]["level2"] = [x for x in cfg["release"]["level2"] if x["label"] not in ("mcp health", "oracles due", "release artifacts")]
    cfg["release"].pop("harness_runs", None)
    (target / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    shutil.rmtree(target / ".git", onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
    git(target, "init", "-q")
    git(target, "add", "-A")
    assert git(target, "commit", "-qm", "H-1: as 0.13.0 left it").returncode == 0
    return target


def enforce_values(cfg):
    return {k: v.get("enforce") for k, v in cfg.items() if isinstance(v, dict) and "enforce" in v}


def test_update_adds_only_what_the_person_answered_yes_to(project, capsys):
    """A4: yes to the unit check and to the mcp health release run, no to the rest."""
    before = json.loads((project / "rig.config.json").read_text())
    asked = []

    def ask(question):
        asked.append(question)
        return "y" if "commit_msg.unit" in question or "release run 'mcp health'" in question else "n"

    assert update.main(["--target", str(project)], say=print, ask=ask) == 0, capsys.readouterr().out
    assert len(asked) == 7          # the unit check, classification, the script gate (H-27), two level-2 runs, two harness-level runs
    assert sum("script gate" in q for q in asked) == 1
    after = json.loads((project / "rig.config.json").read_text())
    assert after["commit_msg"]["unit"] is True
    assert [r["label"] for r in after["release"]["level2"]] == ["mcp health"]
    assert after["release"].get("harness_runs", []) == []
    assert enforce_values(after) == enforce_values(before)                     # nothing switched on silently


def test_update_with_no_terminal_adds_nothing_and_prints_the_offers(project, capsys):
    """A4, with no one to answer."""
    before = json.loads((project / "rig.config.json").read_text())
    assert update.main(["--target", str(project)], say=print, ask=None) == 0, capsys.readouterr().out
    out = capsys.readouterr().out
    assert "offered, not added (no terminal" in out
    assert "commit_msg.unit" in out and "'mcp health'" in out and "'oracles due'" in out and "'rig verify'" in out
    after = json.loads((project / "rig.config.json").read_text())
    assert "unit" not in after.get("commit_msg", {}) and after["release"]["level2"] == before["release"]["level2"]
    assert enforce_values(after) == enforce_values(before)


def test_the_dry_run_lists_the_offers(project, capsys):
    assert update.main(["--target", str(project), "--dry-run"], say=print) == 0
    out = capsys.readouterr().out
    assert "offered, each asked yes or no (7):" in out


def test_the_instruction_section_says_to_present_every_plan_and_stop():
    """H-17, A12 (decision 10): not only an amendment."""
    from intellirig import config
    text = " ".join(init.instruction_section(config._merge(config.DEFAULTS, {"owner_role": "owner"})).split())
    assert "Every plan, and every amendment, is presented to the owner and then you stop" in text
    assert "no code until they approve it in words" in text


# ------------------------------------------------------- H-18, decision 14: the lookup and the resolver (A17)

def test_init_sets_the_lookup_from_the_install_date_and_resolves_refs(tmp_path):
    cfg = init.build_config(init.load_answers_dict({**ANSWERS, "adopted": "2026-01-01"}), tmp_path)
    assert cfg["grammar"]["lookup_from"] == init.utc_today()               # the install date, not the adoption date
    assert cfg["compiler"]["resolve_refs"] is True


@pytest.fixture
def older(project):
    """A project as 0.14.0 left it: neither switch."""
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg["grammar"].pop("lookup_from", None)
    cfg["compiler"].pop("resolve_refs", None)
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    git(project, "add", "-A")
    assert git(project, "commit", "-qm", "H-1: as 0.14.0 left it").returncode == 0
    return project


def test_update_adds_the_switch_answered_yes_and_not_the_other(older, capsys):
    def ask(question):
        return "y" if "grammar.lookup_from" in question else "n"

    assert update.main(["--target", str(older)], say=print, ask=ask) == 0, capsys.readouterr().out
    after = json.loads((older / "rig.config.json").read_text())
    assert after["grammar"]["lookup_from"] == init.utc_today()
    assert "resolve_refs" not in after["compiler"]


def test_update_with_no_terminal_adds_neither_switch_and_prints_both(older, capsys):
    assert update.main(["--target", str(older)], say=print, ask=None) == 0, capsys.readouterr().out
    out = capsys.readouterr().out
    assert "grammar.lookup_from" in out and "compiler.resolve_refs" in out
    after = json.loads((older / "rig.config.json").read_text())
    assert "lookup_from" not in after["grammar"] and "resolve_refs" not in after["compiler"]
