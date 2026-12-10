"""H-19, Amendment 1, decisions 1 to 4: the memory an agent keeps outside the repository is moved into it with the
person deciding each step, and removed only once it has landed. A11 to A14."""
import json
import sys
from pathlib import Path

import pytest

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "core"))

from intellirig import config, harvest, memory                                  # noqa: E402


@pytest.fixture
def setup(tmp_path):
    """A project, a home folder with two memory files for it and one for another project."""
    root, home = tmp_path / "project", tmp_path / "home"
    (root / "rig/rules").mkdir(parents=True)
    (root / ".claude").mkdir()                                                 # the project uses Claude Code
    (root / ".claude/settings.json").write_text(json.dumps({"cleanupPeriodDays": 36500}), encoding="utf-8")
    mem = harvest.folder(root, home)
    mem.mkdir(parents=True)
    (mem / "MEMORY.md").write_text("- [tabs](tabs.md): the owner prefers tabs\n", encoding="utf-8")
    (mem / "tabs.md").write_text("The owner said: always indent with tabs.\n", encoding="utf-8")
    other = harvest.folder(tmp_path / "elsewhere", home)
    other.mkdir(parents=True)
    (other / "MEMORY.md").write_text("not this project\n", encoding="utf-8")
    (root / "rig/rules/indent-with-tabs.md").write_text("---\nname: indent-with-tabs\n---\n", encoding="utf-8")
    return root, home, mem


def test_a11_lists_this_project_s_memory_with_text_and_hash_not_landed(setup):
    root, home, _ = setup
    found = harvest.status(root, home)
    assert [f["file"] for f in found] == ["MEMORY.md", "tabs.md"]
    assert all(f["landed"] is None and len(f["sha256"]) == 64 for f in found)
    assert "always indent with tabs" in found[1]["text"]


def test_a12_landing_records_the_hash_and_path_and_refuses_a_missing_path(setup):
    root, home, mem = setup
    said = harvest.land(root, "tabs.md", ["rig/rules/indent-with-tabs.md"], False, home, now="2026-12-10T00:00:00Z")
    assert "recorded tabs.md: rig/rules/indent-with-tabs.md" in said
    rows = harvest.record(root)
    assert rows == [{"file": "tabs.md", "sha256": harvest.digest(mem / "tabs.md"),
                     "into": ["rig/rules/indent-with-tabs.md"], "dropped": False, "at": "2026-12-10T00:00:00Z"}]
    with pytest.raises(ValueError, match="rig/rules/nowhere.md does not exist in the repository"):
        harvest.land(root, "MEMORY.md", ["rig/rules/nowhere.md"], False, home)
    assert len(harvest.record(root)) == 1                                      # nothing recorded for the refusal
    harvest.land(root, "MEMORY.md", [], True, home)
    assert harvest.record(root)[-1]["dropped"] is True
    with pytest.raises(ValueError, match="--into <path>"):
        harvest.land(root, "MEMORY.md", [], False, home)


def test_a13_delete_removes_only_what_landed_unchanged_and_only_on_yes(setup):
    root, home, mem = setup
    (mem / "never.md").write_text("never landed\n", encoding="utf-8")
    (mem / "changed.md").write_text("first\n", encoding="utf-8")
    harvest.land(root, "tabs.md", ["rig/rules/indent-with-tabs.md"], False, home)
    harvest.land(root, "MEMORY.md", [], True, home)
    harvest.land(root, "changed.md", ["rig/rules/indent-with-tabs.md"], False, home)
    (mem / "changed.md").write_text("edited after it landed\n", encoding="utf-8")
    said = []
    assert harvest.delete(root, None, home, said.append) == 0                 # no terminal: nothing deleted
    assert {p.name for p in mem.iterdir()} == {"MEMORY.md", "tabs.md", "never.md", "changed.md"}
    assert sum(s.startswith("would delete") for s in said) == 2
    said = []
    assert harvest.delete(root, lambda q: "y", home, said.append) == 2
    assert {p.name for p in mem.iterdir()} == {"never.md", "changed.md"}
    assert "kept never.md: nothing of it has landed in the repository" in said
    assert "kept changed.md: it changed after it was landed; land it again" in said


def test_a13_a_no_keeps_the_file(setup):
    root, home, mem = setup
    harvest.land(root, "tabs.md", ["rig/rules/indent-with-tabs.md"], False, home)
    assert harvest.delete(root, lambda q: "n", home, lambda s: None) == 0
    assert (mem / "tabs.md").is_file()


def test_a14_setup_and_health_name_rig_harvest(setup):
    root, home, _ = setup
    note = harvest.setup_note(root, home)
    assert note.startswith("The agent keeps 2 memory file(s) for this project outside the repository")
    assert "rig harvest lists them" in note and "rig harvest --delete" in note and "rig rule" in note
    cfg = config._merge(config.DEFAULTS, {})
    r = memory.outside_the_repository(root, cfg, home)
    assert any("rig harvest lists them" in line for line in r.lines)
    assert harvest.setup_note(root / "nothing-here", home) is None


def test_a14_init_and_update_print_the_note(setup, monkeypatch):
    """Both call harvest.setup_note with the project; its text is what they print."""
    from intellirig import init, update
    import inspect
    assert "harvest.setup_note(t)" in inspect.getsource(init.next_steps)
    assert "harvest.setup_note(target)" in inspect.getsource(update.apply)
