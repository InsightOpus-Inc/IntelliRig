"""H-21, decision 2 (D-H-20-12): this repository's suite starts without IntelliRig's own variables, whoever started it.

The root conftest removes every `RIG_` variable but `RIG_SHARD` when a session starts, then sets `RIG_COMMAND_DIR` to
`-` (H-30), so no test finds a copy of `rig` this machine holds. The probe holds that in every
run of the suite; A3 starts the suite on the probe with the variables set, as a shell or `rig gates --ci` would."""
import os
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
MODE = ("RIG_CI", "RIG_FULL", "RIG_JUDGED_AUTHOR", "RIG_JUDGE_COMMITTED")


def test_no_rig_variable_but_the_shard_reaches_a_test():
    assert [k for k in os.environ if k.startswith("RIG_") and k not in ("RIG_SHARD", "RIG_COMMAND_DIR")] == []
    # H-30: the root conftest sets this one itself, after the removal, so that no test finds a copy of `rig` this
    # machine holds; nothing of the machine's reaches a test through it
    assert os.environ.get("RIG_COMMAND_DIR") == "-"


def test_a3_the_suite_clears_the_variables_a_shell_or_a_judgment_set():
    env = {**os.environ, "RIG_CI": "1", "RIG_FULL": "1", "RIG_JUDGED_AUTHOR": "a@example.com",
           "RIG_JUDGE_COMMITTED": "1", "RIG_SHARD": "1/1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    probe = "tests/test_suite_environment.py::test_no_rig_variable_but_the_shard_reaches_a_test"
    r = subprocess.run([sys.executable, "-m", "pytest", probe, "-q", "-p", "no:cacheprovider"], cwd=SOURCE,
                       capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
    assert r.returncode == 0 and "1 passed" in r.stdout, r.stdout + r.stderr


# ---------------------------------------------------- H-40, decision 10: the suite runs the Python that started it

PYTHONS = ("python3", "python", "py")                     # the names the commit hook tries, in its order


def first_python_folder(path: str) -> Path | None:
    """The first folder of a PATH that holds a Python under a name the hook tries."""
    import shutil
    for folder in path.split(os.pathsep):
        if folder and any(shutil.which(name, path=folder) for name in PYTHONS):
            return Path(folder)
    return None


def test_the_first_python_on_path_is_the_one_running_the_suite():
    """The probe A9 starts. The interpreter's own path is not resolved: in a virtual environment it is a link to
    the machine's Python, and the folder is what tells the two apart."""
    first = first_python_folder(os.environ.get("PATH", ""))
    assert first is not None and os.path.samefile(first, Path(sys.executable).parent), (first, sys.executable)


def test_h40_a9_the_suite_puts_its_own_python_first_whatever_path_it_was_started_with(tmp_path):
    """H-40 A9. An outside run started the suite with an environment's `pytest` and the environment not activated:
    the commit hook under test took the first `python3` on PATH, the machine's own, which had no PyYAML. Here the
    first Python on the starting PATH is one that cannot import it."""
    import shutil
    other = tmp_path / "another-python"
    other.mkdir()
    if os.name == "nt":
        fake = other / "python3.cmd"
        fake.write_text(f'@"{sys.executable}" -I -S %*\r\n', encoding="utf-8")
    else:
        fake = other / "python3"
        fake.write_text(f'#!/bin/sh\nexec "{sys.executable}" -I -S "$@"\n', encoding="utf-8")
        fake.chmod(0o755)
    found = shutil.which("python3", path=str(other))
    assert found and Path(found).parent == other
    works = subprocess.run([found, "-c", "import sys"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    lacks = subprocess.run([found, "-c", "import yaml"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert works.returncode == 0 and lacks.returncode != 0 and "yaml" in lacks.stderr, works.stderr + lacks.stderr
    started_with = os.pathsep.join([str(other), os.environ.get("PATH", "")])
    assert first_python_folder(started_with) == other                          # what the suite is started with
    env = {**os.environ, "PATH": started_with, "RIG_SHARD": "1/1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    probe = "tests/test_suite_environment.py::test_the_first_python_on_path_is_the_one_running_the_suite"
    r = subprocess.run([sys.executable, "-m", "pytest", probe, "-q", "-p", "no:cacheprovider"], cwd=SOURCE,
                       capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
    assert r.returncode == 0 and "1 passed" in r.stdout, r.stdout + r.stderr


# ---------------------------------------------------- H-22, decision 2: a neutral global git configuration

def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL)


def test_a_test_sees_git_without_the_persons_own_configuration(tmp_path):
    """The probe A2 starts: a file the person's own ignore file lists is untracked in a fresh repository, and
    the global configuration holds only the neutral keys."""
    repo = tmp_path / "r"
    repo.mkdir()
    assert git(repo, "init", "-q").returncode == 0
    (repo / "hidden-by-me.txt").write_text("x\n", encoding="utf-8")
    assert git(repo, "status", "--porcelain").stdout.strip() == "?? hidden-by-me.txt"
    keys = {ln.split("=", 1)[0] for ln in git(repo, "config", "--global", "--list").stdout.splitlines()}
    assert keys == {"user.name", "user.email", "core.excludesfile", "core.attributesfile"}, keys


def test_a2_the_suite_runs_git_without_the_persons_global_configuration(tmp_path):
    home = tmp_path / "home"
    (home / ".config" / "git").mkdir(parents=True)
    (home / ".config" / "git" / "ignore").write_text("hidden-by-me.txt\n", encoding="utf-8")
    own = tmp_path / "own.gitconfig"
    own.write_text("[core]\n\texcludesFile = " + (home / ".config/git/ignore").as_posix() + "\n"
                   "[alias]\n\tmine = status\n", encoding="utf-8")
    env = {**os.environ, "GIT_CONFIG_GLOBAL": str(own), "HOME": str(home), "USERPROFILE": str(home),
           "XDG_CONFIG_HOME": str(home / ".config"), "RIG_SHARD": "1/1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    probe = "tests/test_suite_environment.py::test_a_test_sees_git_without_the_persons_own_configuration"
    r = subprocess.run([sys.executable, "-m", "pytest", probe, "-q", "-p", "no:cacheprovider"], cwd=SOURCE,
                       capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
    assert r.returncode == 0 and "1 passed" in r.stdout, r.stdout + r.stderr
