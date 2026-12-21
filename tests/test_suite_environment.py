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
