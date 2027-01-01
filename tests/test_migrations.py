"""Migrations (H-12, Amendment 5): `rig update` runs, in version order, every migration between the project's version
and the running one, planned all together before anything is written. A28 and A29; the 0.12.0 migration itself is
A24, in tests/test_update.py."""
import json
import os
import shutil
import subprocess
import sys
import types
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
CORE = str(SOURCE / "core")
sys.path.insert(0, CORE)

from intellirig import __version__, migrations, update                         # noqa: E402

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com", "GIT_COMMITTER_NAME": "t",
       "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-", "PYTHONPATH": CORE}


def git(target, *args):
    return subprocess.run(["git", *args], cwd=target, capture_output=True, text=True, env=ENV)


@pytest.fixture
def project(tmp_path):
    target = tmp_path / "project"
    (target / "src").mkdir(parents=True)
    (target / "src/app.py").write_text("x = 1\n")
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "stack": ["python"]}))
    r = subprocess.run([sys.executable, "-m", "intellirig", "init", "--target", str(target), "--answers", str(answers)],
                       cwd=tmp_path, capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stdout + r.stderr
    return target                                     # committed by at(), with the version the test names


def stand_in(mid, target, fn):
    m = types.ModuleType(mid)
    m.ID, m.TARGET, m.SUMMARY, m.plan = mid, target, f"the stand-in {mid} ran", fn
    return m


def first(tree, ctx):
    tree.write("docs/migrated.txt", "one\n")
    return ["the first one's note"]


def second(tree, ctx):
    assert tree.read_text("docs/migrated.txt") == "one\n"          # it reads what the first planned
    tree.write("docs/migrated.txt", "one\ntwo\n")
    tree.remove("src/app.py")
    return []


def broken(tree, ctx):
    raise migrations.MigrationError("the stand-in cannot move this project")


def at(project, version):
    """The project, as if set up by `version`: its pinned requirement names it."""
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg["requires"] = [r if not str(r).startswith("intellirig") else f"intellirig=={version}" for r in cfg["requires"]]
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    shutil.rmtree(project / ".git", onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))   # before this version's hooks
    git(project, "init", "-q")
    git(project, "add", "-A")
    assert git(project, "commit", "-qm", f"as {version} left it").returncode == 0


def snapshot(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file() and ".git" not in p.parts}


def test_migrations_run_in_order_planned_together_and_a_failing_one_writes_nothing(project, monkeypatch, capsys):
    """A28."""
    one, two = stand_in("to-0.1", "0.1", first), stand_in("to-0.2", "0.2", second)
    monkeypatch.setattr(migrations, "REGISTRY", (two, one))         # listed out of order: run in version order
    at(project, "0.0.9")
    before = snapshot(project)

    assert update.main(["--target", str(project), "--dry-run"], say=print) == 0
    dry = capsys.readouterr().out
    assert dry.index("to-0.1 (to 0.1)") < dry.index("to-0.2 (to 0.2)")
    assert "add docs/migrated.txt" in dry and "remove src/app.py" in dry and "note: the first one's note" in dry
    assert "Dry run: nothing was written." in dry and snapshot(project) == before

    assert update.main(["--target", str(project)], say=print) == 0, capsys.readouterr().out
    capsys.readouterr()
    assert (project / "docs/migrated.txt").read_text() == "one\ntwo\n" and not (project / "src/app.py").exists()
    log = (project / "docs/history/harness-log.md").read_text()
    assert "the stand-in to-0.1 ran; the stand-in to-0.2 ran" in log
    assert "migrations run: to-0.1 (to 0.1), to-0.2 (to 0.2)" in log
    assert "migrations: to-0.1, to-0.2" in (project / "rig/BOOTSTRAP-RECORD.md").read_text()


def test_a_project_already_past_a_migration_runs_only_the_later_ones(project, monkeypatch):
    """A28: a project at 0.1 runs the second alone."""
    one, two = stand_in("to-0.1", "0.1", first), stand_in("to-0.2", "0.2", second)
    monkeypatch.setattr(migrations, "REGISTRY", (one, two))
    assert [m.ID for m in migrations.pending("0.1", "0.2", migrations.REGISTRY)] == ["to-0.2"]
    assert [m.ID for m in migrations.pending("0.0.9", "0.2", migrations.REGISTRY)] == ["to-0.1", "to-0.2"]
    assert [m.ID for m in migrations.pending("0.0.9", "0.1", migrations.REGISTRY)] == ["to-0.1"]   # none above the running
    assert migrations.pending("0.2", "0.2.0", migrations.REGISTRY) == []                           # 0.2 is 0.2.0


def test_a_failing_migration_stops_the_update_and_writes_nothing_of_the_ones_before_it(project, monkeypatch, capsys):
    """A28: the second fails; the first's changes are not written either."""
    one, bad = stand_in("to-0.1", "0.1", first), stand_in("to-0.2", "0.2", broken)
    monkeypatch.setattr(migrations, "REGISTRY", (one, bad))
    at(project, "0.0.9")
    before = snapshot(project)
    assert update.main(["--target", str(project)], say=print) == 1
    out = capsys.readouterr().out
    assert "the migration to-0.2 (to 0.2) cannot run: the stand-in cannot move this project" in out
    assert snapshot(project) == before and git(project, "status", "--porcelain").stdout == ""


def test_the_registry_holds_every_migration_in_order_with_a_summary_and_a_test():
    """A29."""
    here = Path(migrations.__file__).parent
    modules = sorted(p.stem for p in here.glob("m*.py"))
    assert sorted(migrations.REGISTRY) == modules, "every migration module is listed in REGISTRY, and only those"
    loaded = migrations.load()
    ids = [m.ID for m in loaded]
    targets = [m.TARGET for m in loaded]
    assert len(set(ids)) == len(ids) and len(set(map(migrations.key, targets))) == len(targets)
    assert [migrations.key(t) for t in targets] == sorted(migrations.key(t) for t in targets), "REGISTRY is in version order"
    for m in loaded:
        assert m.SUMMARY.strip() and "\n" not in m.SUMMARY, m.ID
        assert migrations.key(m.TARGET) <= migrations.key(__version__), f"{m.ID} targets a version above the package"
        assert callable(m.plan)
    # Each migration is run by a test on a project as the version before it left one.
    tests = "\n".join(p.read_text(encoding="utf-8") for p in (SOURCE / "tests").glob("test_*.py"))
    for m in loaded:
        assert f"MIGRATION_TESTED = {m.ID!r}" in tests, f"no test runs the migration {m.ID}"


MIGRATION_TESTED = '0.13.0-recall'


@pytest.mark.parametrize("enforce", [False, True])
def test_the_0_13_0_update_adds_the_store_index_and_hook_and_switches_nothing_on(project, capsys, enforce):
    """H-16 A18: a project set up by 0.12.2, plans off and on."""
    cfg = json.loads((project / "rig.config.json").read_text())
    cfg.setdefault("plan", {})["enforce"] = enforce
    cfg.setdefault("librarian", {})["enforce"] = False
    (project / "rig.config.json").write_text(json.dumps(cfg, indent=2))
    (project / "rig/records/rulings.json").unlink(missing_ok=True)
    ours = project / "rig/rules/local/ours.md"                      # Amendment 1 (A24): filed; an overlay is not
    ours.parent.mkdir(parents=True, exist_ok=True)
    ours.write_text("---\ndescription: our own rule\ntransfer: craft\norigin: induced\n"
                    "enforcement: {kind: prose, ref: judgment}\noccurrences: []\n---\nbody\n")
    overlay = project / "rig/rules/never-truncate-a-gate.md"
    overlay.write_text(f"---\nextends: intellirig/never-truncate-a-gate@{__version__}\noccurrences: ['2026-12-01']\n"
                       "---\nWe pipe to a file.\n")
    overlay_before = overlay.read_bytes()
    at(project, "0.12.2")
    before = json.loads((project / "rig.config.json").read_text())
    assert update.main(["--target", str(project)], say=print) == 0, capsys.readouterr().out
    after = json.loads((project / "rig.config.json").read_text())
    for block in ("memory", "librarian", "plan"):
        assert (after.get(block) or {}).get("enforce") == (before.get(block) or {}).get("enforce"), block
    dated = [(after.get("memory") or {}).get("refresh_from"), (after.get("plan") or {}).get("standing_from")]
    assert all(dated) if enforce else dated == [None, None]
    assert json.loads((project / "rig/records/rulings.json").read_text())["rulings"] == []
    assert (project / "rig/memory.md").is_file()
    assert "\n@rig/memory.md\n" in (project / "CLAUDE.md").read_text()
    assert "Stop" in json.loads((project / ".claude/settings.json").read_text())["hooks"]
    assert "python -m intellirig.privacy --check" in (project / ".githooks/fast-gates.txt").read_text()
    assert "index: {section: \"This project's rules\", order: 1}\n---\nbody\n" in ours.read_text()
    assert overlay.read_bytes() == overlay_before


MIGRATION_TESTED = '0.17.0-ci'


def test_the_0_17_0_update_adds_the_test_run_log_and_offers_the_workflow_and_the_article(project, capsys):
    """H-20 decision 10 and A21's update part: a project set up by 0.16.0 gets the empty test-run log, and is offered,
    never given unasked, the CI workflow and the tested-commit article."""
    (project / "rig/records/test-runs.jsonl").unlink(missing_ok=True)
    (project / ".github/workflows/intellirig.yml").unlink(missing_ok=True)
    at(project, "0.16.0")
    assert update.main(["--target", str(project)], say=print) == 0
    out = capsys.readouterr().out
    assert (project / "rig/records/test-runs.jsonl").read_text() == ""
    assert "rig join" in out and "pre-push" in out
    assert "offered, not added" in out and "Write the CI workflow .github/workflows/intellirig.yml" in out
    assert not (project / ".github/workflows/intellirig.yml").exists()


MIGRATION_TESTED = '0.25.8-codex-windows'


@pytest.mark.parametrize("codex", [True, False])
def test_the_0_25_8_update_brings_codex_its_windows_line_and_says_the_guard_did_not_run(tmp_path, capsys, codex):
    """H-41 A9: a project of 0.25.7 with Codex gets the line and its surface entry, and is told of /hooks; a project
    without Codex is told nothing of it."""
    target = tmp_path / "project"
    target.mkdir()
    answers = tmp_path / "answers.json"
    answers.write_text(json.dumps({"agents": ["codex" if codex else "claude-code"]}))
    r = subprocess.run([sys.executable, "-m", "intellirig", "init", "--target", str(target), "--answers", str(answers)],
                       cwd=tmp_path, capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stdout + r.stderr
    hooks, surface = target / ".codex/hooks.json", target / "rig/surface.json"
    if codex:                                             # as 0.25.7 left it: no line for Windows, in neither file
        doc = json.loads(hooks.read_text(encoding="utf-8"))
        line = doc["hooks"]["PreToolUse"][0]["hooks"][0].pop("commandWindows")
        hooks.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        held = json.loads(surface.read_text(encoding="utf-8"))
        held["settings_files"][".codex/hooks.json"]["allowed_commands"].remove(line)
        surface.write_text(json.dumps(held, indent=2), encoding="utf-8")
    at(target, "0.25.7")
    assert update.main(["--target", str(target)], say=print) == 0
    out = capsys.readouterr().out
    assert ("did not run in Codex on Windows" in out) == ("with /hooks in Codex" in out) == codex
    assert hooks.exists() == codex
    if codex:
        assert json.loads(hooks.read_text(encoding="utf-8"))["hooks"]["PreToolUse"][0]["hooks"][0]["commandWindows"] == line
        assert line in json.loads(surface.read_text(encoding="utf-8"))["settings_files"][".codex/hooks.json"]["allowed_commands"]
    r = subprocess.run([sys.executable, "-m", "intellirig", "surface"], cwd=target, capture_output=True, text=True, env=ENV)
    assert r.returncode == 0, r.stdout + r.stderr


def test_the_tree_reads_what_was_planned_and_writes_only_when_asked(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "a/x.txt").write_text("x")
    tree = migrations.Tree(tmp_path)
    tree.by = "t"
    tree.write("a/y.txt", "y")
    tree.remove("a/x.txt")
    assert tree.files("a") == ["a/y.txt"] and tree.read_text("a/x.txt") is None
    assert tree.changes() == [("remove", "a/x.txt"), ("add", "a/y.txt")]
    assert (tmp_path / "a/x.txt").exists() and not (tmp_path / "a/y.txt").exists()
    tree.write_out()
    assert not (tmp_path / "a/x.txt").exists() and (tmp_path / "a/y.txt").read_text() == "y"
