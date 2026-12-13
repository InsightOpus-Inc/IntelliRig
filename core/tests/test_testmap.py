# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-23 (D-H-13-6): an ordinary commit runs the tests that cover the code it changes, a changed code file no test
covers is refused, and the commit hook reads a personal setup without grep."""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from intellirig import config, gates, githooks, testmap

SOURCE = Path(__file__).resolve().parents[2]

PYTEST = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]


def selection_block(**over):
    t = {"select": True, "cmd": PYTEST, "set": {"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}, "shards": 1,
         "code": ["src/**/*.py"], "paths": ["tests/**/test_*.py"],
         "map": {"src/pkg/delta.py": ["tests/extra"]},
         "exempt": {"src/pkg/eps.py": "generated from the schema; checked by the schema's own tool"}}
    t.update(over)
    return t


def project(repo, **over):
    files = {
        "src/pkg/__init__.py": "",
        "src/pkg/alpha.py": "A = 1\n",
        "src/pkg/beta.py": "B = 2\n",
        "src/pkg/gamma.py": "G = 3\n",
        "src/pkg/delta.py": "D = 4\n",
        "src/pkg/eps.py": "E = 5\n",
        "src/pkg/zeta.py": "Z = 6\n",
        "docs/readme.md": "about\n",
        # Names in the text are what the map reads; the tests import nothing, so they run anywhere.
        "tests/test_alpha.py": "MODULE = 'pkg.alpha'\n\ndef test_alpha():\n    assert True\n",
        "tests/test_beta.py": "# loads beta.py by path\n\ndef test_beta():\n    assert True\n",
        "tests/test_gamma.py": "'''\nfrom pkg import (\n    alpha,\n    gamma,\n)\n'''\n\ndef test_gamma():\n"
                               "    assert True\n",
        "tests/test_other.py": "# notbeta.py and pkg.alphabet are other names\n\ndef test_other():\n"
                               "    raise AssertionError('this test must not run')\n",
        "tests/extra/test_delta.py": "def test_delta():\n    assert True\n",
    }
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding="utf-8")
    repo.configure(tests=selection_block(**over))
    repo.git("add", "-A")
    repo.git("commit", "-qm", "start")
    return repo


def runner(repo):
    root, cfg = config.load(repo)
    return gates.Runner(root, cfg)


def change(repo, *rels):
    for rel in rels:
        p = repo / rel
        p.write_text(p.read_text(encoding="utf-8") + "# changed\n", encoding="utf-8")
    repo.git("add", *rels)


def log(repo):
    path = repo / "rig" / "reports" / "checks.jsonl"
    return [json.loads(ln) for ln in path.read_text().splitlines()] if path.exists() else []


def test_a1_each_file_maps_to_exactly_its_tests(repo):
    """A1: dotted name, file name and `from pkg import`, the declared map, an exemption, a test file, a document."""
    project(repo)
    _, cfg = config.load(repo)
    m = testmap.Map(Path(repo), cfg)
    assert m.cover("src/pkg/alpha.py").tests == {"tests/test_alpha.py": "names the module",
                                                 "tests/test_gamma.py": "names the module"}
    assert m.cover("src/pkg/beta.py").tests == {"tests/test_beta.py": "names the module"}
    assert m.cover("src/pkg/gamma.py").tests == {"tests/test_gamma.py": "names the module"}
    assert m.cover("src/pkg/delta.py").tests == {"tests/extra/test_delta.py": "tests.map: src/pkg/delta.py"}
    eps = m.cover("src/pkg/eps.py")
    assert eps.tests == {} and eps.covered and "generated from the schema" in eps.exempt
    assert m.cover("tests/test_other.py").tests == {"tests/test_other.py": "the test file itself"}
    assert not testmap.is_code("docs/readme.md", cfg["tests"])
    assert m.uncovered(["src/pkg/zeta.py", "src/pkg/eps.py", "docs/readme.md", "src/pkg/alpha.py"]) \
        == ["src/pkg/zeta.py"]


def test_a1_a_person_can_ask_the_map(repo, capsys, monkeypatch):
    """Decision 4: `rig testmap <path>` and `--check`."""
    project(repo)
    monkeypatch.chdir(repo)
    assert testmap.main(["src/pkg/delta.py", "src/pkg/zeta.py"]) == 0
    out = capsys.readouterr().out
    assert "tests/extra/test_delta.py  (tests.map: src/pkg/delta.py)" in out
    assert "src/pkg/zeta.py (code)\n  no test covers it; a commit changing it is refused" in out
    assert testmap.main(["--check"]) == 1
    out = capsys.readouterr().out
    assert "no test: src/pkg/zeta.py" in out and "1 with no test and no exemption" in out


def test_a2_an_ordinary_commit_runs_only_the_tests_covering_its_change(repo, capsys):
    """A2: a mapped module's tests run and pass, while another test in the project would fail if it ran."""
    project(repo)
    change(repo, "src/pkg/beta.py")
    assert runner(repo).main() == 0
    out = capsys.readouterr().out
    assert "tests (selected): 1 test file(s) cover this change: tests/test_beta.py" in out
    rec = [r for r in log(repo) if r["check"] == "tests (selected)"]
    assert [r["status"] for r in rec] == ["pass"] and "1 passed" in rec[0]["detail"]


def test_a2_a_failing_selected_test_blocks_the_commit(repo, capsys):
    project(repo)
    (repo / "tests/test_beta.py").write_text("def test_beta():\n    assert False\n", encoding="utf-8")
    change(repo, "src/pkg/beta.py")
    repo.git("add", "tests/test_beta.py")
    assert runner(repo).main() == 1
    assert "commit blocked" in capsys.readouterr().out


def test_a2_an_uncovered_code_file_is_refused_by_name(repo, capsys):
    project(repo)
    change(repo, "src/pkg/zeta.py")
    assert runner(repo).main() == 1
    out = capsys.readouterr().out
    assert "FAIL tests (selected)" in out and "no test covers src/pkg/zeta.py" in out
    assert "tests.map" in out and "tests.exempt" in out
    assert log(repo)[-1]["detail"].startswith("no test covers src/pkg/zeta.py")


def test_a2_a_document_only_change_runs_no_tests(repo, capsys):
    project(repo)
    change(repo, "docs/readme.md")
    assert runner(repo).main() == 0
    assert "tests (selected)" not in capsys.readouterr().out
    assert not [r for r in log(repo) if r["check"].startswith("tests (selected)")]


def test_a2_a_deleted_code_file_is_not_refused(repo):
    project(repo)
    repo.git("rm", "-q", "src/pkg/zeta.py")
    assert runner(repo).main() == 0


def test_a2_shards_take_whole_files_and_none_is_empty():
    assert testmap.split(["a", "b", "c"], 4) == [["a"], ["b"], ["c"]]
    assert testmap.split(["a", "b", "c", "d", "e"], 2) == [["a", "c", "e"], ["b", "d"]]
    assert testmap.split(["a"], 1) == [["a"]]


def test_a2_sharded_runs_together_run_every_selected_file(repo, capsys):
    project(repo, shards=2)
    change(repo, "src/pkg/alpha.py")
    assert runner(repo).main() == 0
    checks = sorted(r["check"] for r in log(repo) if r["check"].startswith("tests (selected)"))
    assert checks == ["tests (selected) [1/2]", "tests (selected) [2/2]"]


def test_a3_with_selection_off_an_ordinary_commit_runs_no_tests(repo, capsys):
    project(repo, select=False)
    change(repo, "src/pkg/zeta.py")
    assert runner(repo).main() == 0
    assert "tests (selected)" not in capsys.readouterr().out


def test_a3_a_release_runs_no_selection_and_still_refuses_an_uncovered_file(repo, capsys):
    project(repo)
    cfg = json.loads((repo / "rig.config.json").read_text())
    cfg["release"] = {"trigger_paths": ["CHANGELOG.md"]}
    (repo / "rig.config.json").write_text(json.dumps(cfg))
    repo.git("add", "rig.config.json")
    repo.git("commit", "-qm", "release config")
    (repo / "CHANGELOG.md").write_text("entry\n")
    change(repo, "src/pkg/beta.py")
    repo.git("add", "CHANGELOG.md")
    assert runner(repo).main() == 0
    assert "test file(s) cover this change" not in capsys.readouterr().out
    change(repo, "src/pkg/zeta.py")
    assert runner(repo).main() == 1
    assert "no test covers src/pkg/zeta.py" in capsys.readouterr().out


def test_a4_the_selected_run_sees_no_mode_variable_and_no_commit_binding(repo, monkeypatch):
    """A4: what `rig gates --ci` and a hook set does not reach the tests a commit runs."""
    project(repo)
    (repo / "tests/test_beta.py").write_text(
        "# loads beta.py by path\nimport os\n\ndef test_beta():\n"
        "    seen =[k for k in ('RIG_CI', 'RIG_JUDGED_AUTHOR', 'GIT_INDEX_FILE') if k in os.environ]\n"
        "    assert not seen, seen\n", encoding="utf-8")
    change(repo, "src/pkg/beta.py")
    repo.git("add", "tests/test_beta.py")
    monkeypatch.setenv("RIG_CI", "1")
    monkeypatch.setenv("RIG_JUDGED_AUTHOR", "someone <s@example.com>")
    monkeypatch.setenv("GIT_INDEX_FILE", str(Path(repo) / ".git" / "index"))
    assert runner(repo).main() == 0
    assert [r["status"] for r in log(repo) if r["check"] == "tests (selected)"] == ["pass"]


@pytest.mark.parametrize("over, problem", [
    ({"select": "yes"}, "tests.select is true or false"),
    ({"cmd": ""}, "tests.cmd: selection is on and no command runs the tests"),
    ({"code": "src/*.py"}, "tests.code: a list of globs"),
    ({"paths": [""]}, "tests.paths: a list of globs"),
    ({"map": {"src/a.py": "tests/test_a.py"}}, "tests.map maps a code glob"),
    ({"exempt": {"src/a.py": " "}}, "tests.exempt maps a code glob to the reason"),
    ({"shards": 0}, "tests.shards: a whole number, 1 or more"),
    ({"set": []}, "tests.set: an object"),
    ({"references": "on"}, "tests.references is true or false"),
])
def test_a5_a_malformed_tests_block_is_named(over, problem):
    t = {**config.DEFAULTS["tests"], "select": True, "cmd": "python -m pytest", **over}
    got = config.tests_problems(t)
    assert any(p.startswith(problem) for p in got), got
    assert config.tests_problems({**config.DEFAULTS["tests"]}) == []


def test_a6_every_code_file_here_has_a_test_or_an_exemption():
    """A6: this repository's map covers its code."""
    env = {**os.environ, "PYTHONPATH": str(SOURCE / "core")}
    r = subprocess.run([sys.executable, "-m", "intellirig.testmap", "--check"], cwd=SOURCE, capture_output=True,
                       text=True, env=env, stdin=subprocess.DEVNULL)
    assert r.returncode == 0, r.stdout + r.stderr


# A program a hook would start: one of these words where a command begins.
EXTERNAL = re.compile(r"(?:^|[;|&(!]|\b(?:if|while|until|then|do|else|elif)\b|\$\()\s*"
                      r"(grep|sed|awk|cat|cut|tr|head|tail|find|xargs|sort|wc)\b")


@pytest.mark.parametrize("name", sorted(githooks.HOOKS))
def test_a7_a_hook_starts_no_program_but_git_and_intellirig(name):
    text = githooks.render(name, python="/no/python")
    code = [ln.split("#", 1)[0] if not ln.lstrip().startswith("echo") else ln for ln in text.splitlines()
            if not ln.lstrip().startswith("#")]
    found = [ln for ln in code if EXTERNAL.search(ln) and not ln.lstrip().startswith("echo")]
    assert found == [], found


def _bare_path() -> str:
    dirs = {str(Path(shutil.which("git")).parent)}
    sh = shutil.which("sh")
    if sh:
        dirs.add(str(Path(sh).parent))
    return os.pathsep.join(sorted(dirs))


@pytest.mark.parametrize("text, personal", [
    ('{\n  "mode": "personal"\n}\n', True),
    ('{"mode":"personal"}', True),
    ('{\n  "mode": "project"\n}\n', False),
])
def test_a7_the_hook_reads_a_personal_setup_with_the_shell_alone(repo, text, personal):
    sh = shutil.which("sh")
    if not sh:
        pytest.skip("no POSIX shell to run a git hook with")
    (repo / "rig.config.json").write_text(text, encoding="utf-8", newline="\n")
    hook = repo / "pre-commit-under-test"
    hook.write_text(githooks.render("pre-commit", python=str(repo / "no-python-here")), newline="\n")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH",)}
    env["PATH"] = _bare_path()
    r = subprocess.run([sh, str(hook)], cwd=repo, capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
    assert r.returncode == 1, r.stderr
    assert ("this is your personal setup" in r.stderr) is personal, r.stderr
    assert ("then run: rig join" in r.stderr) is (not personal), r.stderr
