"""H-19, Amendment 1, decisions 5 to 7: one machine's wheel folder is never written into a file the project
commits, and IntelliRig is declared in a dependency group of its own. A15 and A16."""
import json
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SOURCE / "core"))

from intellirig import __version__, config, init, update                       # noqa: E402

REQ = f"intellirig=={__version__}"
WROTE = f'[project]\nname = "p"\n\n[dependency-groups]\ndev = ["{REQ}", "pytest"]\n\n[tool.uv]\nfind-links = ["C:/temp/wheels"]\n'


def test_a15_no_manifest_names_the_folder_and_the_requirement_is_in_harness(tmp_path):
    py = init._with_pyproject('[project]\nname = "p"\n', REQ, "C:/temp/wheels")
    assert "find-links" not in py and f'harness = ["{REQ}"]' in py and "dev =" not in py
    rd = init._with_requirements("flask\n", REQ, "C:/temp/wheels")
    assert rd == f"flask\n{REQ}\n"
    block = init.setup_block("pyproject", "C:/temp/wheels")
    assert "uv sync --group harness" in block
    assert 'find-links = ["C:/temp/wheels"]' in block and "%APPDATA%\\uv\\uv.toml" in block
    assert "never written into a file this project commits" in block
    assert "uv.toml" not in init.setup_block("pyproject", None)                 # nothing to say with no folder


def test_a16_the_line_the_install_wrote_is_taken_out_and_the_requirement_moved(tmp_path):
    (tmp_path / "pyproject.toml").write_text(WROTE, encoding="utf-8")
    [(rel, text)] = init.without_shared_wheel_folder(tmp_path, "C:/temp/wheels")
    assert rel == "pyproject.toml"
    assert "find-links" not in text and "[tool.uv]" not in text
    assert 'dev = ["pytest"]' in text and f'harness = ["{REQ}"]' in text


OLD = "intellirig==0.15.0"
LAYOUTS = {                                     # H-30, decision 13: the requirement on a line of its own
    "first": f'dev = [\n    "{OLD}",\n    "pytest>=8",\n    "ruff",\n]\n',
    "middle": f'dev = [\n    "pytest>=8",\n    "{OLD}",\n    "ruff",\n]\n',
    "last, with a trailing comma": f'dev = [\n    "pytest>=8",\n    "ruff",\n    "{OLD}",\n]\n',
    "last, without one": f'dev = [\n    "pytest>=8",\n    "ruff",\n    "{OLD}"\n]\n',
    "with a comment": f'dev = [\n    "pytest>=8",\n    "{OLD}",  # the harness\n    "ruff",\n]\n',
}


def test_h30_a15_the_manifest_edit_changes_its_own_line_and_no_other(tmp_path):
    import difflib
    from intellirig import separation
    for name, dev in LAYOUTS.items():
        text = f'[project]\nname = "p"\n\n\n\n[dependency-groups]\n{dev}\n[tool.ruff]\nline-length = 120\n'
        (tmp_path / "pyproject.toml").write_text(text, encoding="utf-8")
        [(rel, new)] = init.without_shared_wheel_folder(tmp_path, None)
        diff = "".join(difflib.unified_diff(text.splitlines(True), new.splitlines(True), n=0))
        assert separation.requirement_only(diff), (name, diff)
        kept = [ln for ln in text.splitlines() if OLD not in ln]
        assert [ln for ln in new.splitlines() if "intellirig" not in ln] == kept, (name, new)
        assert f'harness = ["{OLD}"]' in new, (name, new)


ONE_LINE = {                                    # H-30, Amendment 1: the list on one line
    "first": (f'dev = ["{OLD}", "pytest>=8"]', 'dev = ["pytest>=8"]'),
    "middle": (f'dev = ["pytest>=8", "{OLD}", "ruff"]', 'dev = ["pytest>=8", "ruff"]'),
    "last": (f'dev = ["pytest>=8", "{OLD}"]', 'dev = ["pytest>=8"]'),
    "alone": (f'dev = ["{OLD}"]', "dev = []"),
}


def test_h30_a27_a_dev_list_on_one_line_loses_the_requirement_and_passes_the_separation_gate(tmp_path):
    import difflib
    from intellirig import separation
    for name, (dev, left) in ONE_LINE.items():
        text = f'[project]\nname = "p"\n\n[dependency-groups]\n{dev}\n'
        (tmp_path / "pyproject.toml").write_text(text, encoding="utf-8")
        [(rel, new)] = init.without_shared_wheel_folder(tmp_path, None)
        assert left in new.splitlines(), (name, new)
        diff = "".join(difflib.unified_diff(text.splitlines(True), new.splitlines(True), n=0))
        assert separation.requirement_only(diff), (name, diff)
    for name, diff in (
            ("another item changed too", f'-dev = ["pytest>=8", "{OLD}"]\n+dev = ["pytest>=9"]\n'),
            ("its spacing changed", f'-dev = ["pytest>=8", "{OLD}"]\n+dev = [ "pytest>=8" ]\n'),
            ("an unrelated line", '-name = "p"\n+name = "q"\n'),
            ("one removed line paired twice", f'-dev = ["a", "{OLD}"]\n+dev = ["a"]\n+dev = ["a"]\n')):
        assert not separation.requirement_only(diff), name


def test_a16_a_line_naming_another_folder_is_the_project_s_own_and_kept(tmp_path):
    mine = '[project]\nname = "p"\n\n[tool.uv]\nfind-links = ["/srv/wheels"]\n'
    (tmp_path / "pyproject.toml").write_text(mine, encoding="utf-8")
    assert init.without_shared_wheel_folder(tmp_path, "C:/temp/wheels") == []
    assert init.without_shared_wheel_folder(tmp_path, None) == []


def test_a16_requirements_dev_loses_only_the_recorded_folder(tmp_path):
    (tmp_path / "requirements-dev.txt").write_text(f"--find-links C:/temp/wheels\n--find-links /srv/w\n{REQ}\n")
    [(rel, text)] = init.without_shared_wheel_folder(tmp_path, "C:/temp/wheels")
    assert text == f"--find-links /srv/w\n{REQ}\n"


def test_h30_a19_a_tracked_lock_is_named_stale_when_the_update_changed_the_manifest(tmp_path):
    import os
    import subprocess
    env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_AUTHOR_NAME": "t",
           "GIT_AUTHOR_EMAIL": "t@example.invalid", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}

    def git(root, *args):
        assert subprocess.run(["git", "-C", str(root), *args], capture_output=True, env=env,
                              stdin=subprocess.DEVNULL).returncode == 0, args

    for name, lock in (("locked", True), ("unlocked", False)):
        root = tmp_path / name
        root.mkdir()
        git(root, "init", "-q")
        (root / "pyproject.toml").write_text(WROTE, encoding="utf-8")
        if lock:
            (root / "uv.lock").write_text("version = 1\n", encoding="utf-8")
        git(root, "add", "-A")
        git(root, "commit", "-qm", "the project")
        assert update.stale_lock(root) is False, name                         # nothing changed yet
        [(rel, text)] = init.without_shared_wheel_folder(root, "C:/temp/wheels")
        (root / rel).write_text(text, encoding="utf-8")
        assert update.stale_lock(root) is lock, name


def test_a16_update_offers_it_yes_applies_and_no_terminal_prints(tmp_path, capsys):
    (tmp_path / "pyproject.toml").write_text(WROTE, encoding="utf-8")
    cfg = config._merge(config.DEFAULTS, {})
    offered = [o for o in update.offers(cfg, tmp_path, {"find_links": "C:/temp/wheels"})
               if o["id"] == "shared_wheel_folder"]
    assert len(offered) == 1 and "only works on one machine" in offered[0]["question"]
    assert update.ask_offers({"offers": offered}, None, print) == []           # no terminal: nothing accepted
    assert "only works on one machine" in capsys.readouterr().out
    assert (tmp_path / "pyproject.toml").read_text(encoding="utf-8") == WROTE
    assert not [o for o in update.offers(cfg, tmp_path, {"find_links": "/srv/elsewhere"})
                if o["id"] == "shared_wheel_folder" and "find-links" in json.dumps(o["edits"])
                and "[tool.uv]" not in o["edits"][0][1]]
