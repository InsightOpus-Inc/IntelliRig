# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""H-17, decision 12: checks on the package and the suite itself. A14."""
import ast
import os
import subprocess
import sys
from pathlib import Path

from intellirig import config, ratchet

CORE = Path(__file__).resolve().parents[1]
SOURCE = CORE.parent
CALLS = ("run", "Popen", "check_output", "check_call", "call")


def unguarded_calls(folder: Path) -> list[str]:
    """subprocess calls that neither pass stdin nor input (rule child-process-does-not-inherit-stdin)."""
    out = []
    for p in sorted(folder.rglob("*.py")):
        for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            if not isinstance(n, ast.Call) or not isinstance(n.func, ast.Attribute):
                continue
            if not (isinstance(n.func.value, ast.Name) and n.func.value.id == "subprocess" and n.func.attr in CALLS):
                continue
            kws = {k.arg for k in n.keywords}
            if None not in kws and not kws & {"stdin", "input"}:              # **kwargs may carry it
                out.append(f"{p.relative_to(folder).as_posix()}:{n.lineno}")
    return out


def test_every_subprocess_in_the_package_sets_stdin():
    """A14: a child that inherits stdin holds a stdio protocol's pipe and hangs every request."""
    assert unguarded_calls(CORE / "intellirig") == []


def test_the_check_finds_a_call_that_sets_none(tmp_path):
    (tmp_path / "m.py").write_text("import subprocess\nsubprocess.run(['git'])\n"
                                   "subprocess.run(['git'], stdin=subprocess.DEVNULL)\n"
                                   "subprocess.check_output(['git'], input='')\n")
    found = unguarded_calls(tmp_path)
    assert len(found) == 1 and found[0].endswith("m.py:2")


def git(root, *args):
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True, stdin=subprocess.DEVNULL)


def test_a_test_that_writes_a_committed_store_fails_the_session(tmp_path):
    """A14: the store guard, run as the suite runs it, pointed at a scratch repository."""
    store_repo = tmp_path / "repo"
    (store_repo / "rig" / "records").mkdir(parents=True)
    store = store_repo / "rig" / "records" / "causal-graph.json"
    store.write_text("{}\n")
    git(store_repo, "init", "-q")
    git(store_repo, "-c", "user.email=t@example.com", "-c", "user.name=t", "add", "-A")
    git(store_repo, "-c", "user.email=t@example.com", "-c", "user.name=t", "commit", "-qm", "H-1: store")
    tests = tmp_path / "suite"
    tests.mkdir()
    (tests / "test_writes.py").write_text(f"def test_writes():\n    open({str(store)!r}, 'w').write('changed')\n")
    (tests / "test_reads.py").write_text(f"def test_reads():\n    assert open({str(store)!r}).read()\n")
    env = {**os.environ, "RIG_STORE_GUARD_ROOT": str(store_repo), "PYTHONPATH": str(SOURCE),
           "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}

    def suite(name):
        return subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-p", "rig_store_guard",
                               "--rootdir", str(tests), str(tests / name)], cwd=tests, capture_output=True, text=True,
                              env=env, stdin=subprocess.DEVNULL)

    r = suite("test_reads.py")
    assert r.returncode == 0, r.stdout + r.stderr
    r = suite("test_writes.py")
    assert r.returncode != 0
    assert "a test changed a committed store: rig/records/causal-graph.json" in r.stdout


def test_the_instruction_file_grows_only_with_an_entry_naming_it(repo):
    """A14: the line ratchet."""
    (repo / "CLAUDE.md").write_text("one\ntwo\n")
    repo.git("add", "-A")
    repo.git("-c", "core.hooksPath=no-hooks", "commit", "-qm", "H-1: the file")
    root, cfg = config.load(repo)
    (repo / "CLAUDE.md").write_text("one\n")
    repo.git("add", "-A")
    assert ratchet.problems(root, cfg) == []                                    # shrinking is free
    (repo / "CLAUDE.md").write_text("one\ntwo\nthree\n")
    repo.git("add", "-A")
    (found,) = ratchet.problems(root, cfg)
    assert "CLAUDE.md grows from 2 to 3 lines" in found and "name `CLAUDE.md`" in found
    log = repo / "docs" / "history" / "change-log.md"
    log.parent.mkdir(parents=True)
    log.write_text("# Change log\n\n- **2026-12-09** H-2: `CLAUDE.md` says to present every plan\n")
    repo.git("add", "-A")
    assert ratchet.problems(root, cfg) == []
