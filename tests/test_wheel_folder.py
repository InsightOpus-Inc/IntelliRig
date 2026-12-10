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


def test_a16_a_line_naming_another_folder_is_the_project_s_own_and_kept(tmp_path):
    mine = '[project]\nname = "p"\n\n[tool.uv]\nfind-links = ["/srv/wheels"]\n'
    (tmp_path / "pyproject.toml").write_text(mine, encoding="utf-8")
    assert init.without_shared_wheel_folder(tmp_path, "C:/temp/wheels") == []
    assert init.without_shared_wheel_folder(tmp_path, None) == []


def test_a16_requirements_dev_loses_only_the_recorded_folder(tmp_path):
    (tmp_path / "requirements-dev.txt").write_text(f"--find-links C:/temp/wheels\n--find-links /srv/w\n{REQ}\n")
    [(rel, text)] = init.without_shared_wheel_folder(tmp_path, "C:/temp/wheels")
    assert text == f"--find-links /srv/w\n{REQ}\n"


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
