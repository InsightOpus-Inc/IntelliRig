"""H-21, decision 2 (D-H-20-12): this repository's suite starts without IntelliRig's own variables, whoever started it.

The root conftest removes every `RIG_` variable but `RIG_SHARD` when a session starts. The probe holds that in every
run of the suite; A3 starts the suite on the probe with the variables set, as a shell or `rig gates --ci` would."""
import os
import subprocess
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
MODE = ("RIG_CI", "RIG_FULL", "RIG_JUDGED_AUTHOR", "RIG_JUDGE_COMMITTED")


def test_no_rig_variable_but_the_shard_reaches_a_test():
    assert [k for k in os.environ if k.startswith("RIG_") and k != "RIG_SHARD"] == []


def test_a3_the_suite_clears_the_variables_a_shell_or_a_judgment_set():
    env = {**os.environ, "RIG_CI": "1", "RIG_FULL": "1", "RIG_JUDGED_AUTHOR": "a@example.com",
           "RIG_JUDGE_COMMITTED": "1", "RIG_SHARD": "1/1", "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}
    probe = "tests/test_suite_environment.py::test_no_rig_variable_but_the_shard_reaches_a_test"
    r = subprocess.run([sys.executable, "-m", "pytest", probe, "-q", "-p", "no:cacheprovider"], cwd=SOURCE,
                       capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL)
    assert r.returncode == 0 and "1 passed" in r.stdout, r.stdout + r.stderr
