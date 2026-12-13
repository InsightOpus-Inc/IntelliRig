# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The Windows crash diagnosis (H-24, decision 4): started by hand only, on the tier-1 runner, every loop present."""
import importlib.util
import re
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1]
WORKFLOW = SOURCE / ".github" / "workflows" / "diagnose-windows.yml"
SCRIPT = SOURCE / ".github" / "diagnose" / "windows_crash.py"


def test_a7_the_diagnosis_runs_only_by_hand_on_windows_with_every_loop():
    text = WORKFLOW.read_text(encoding="utf-8")
    on = re.search(r"^on:\n((?:[ \t]+.*\n)+)", text, re.M).group(1)
    assert [ln.strip() for ln in on.splitlines() if ln.strip()] == ["workflow_dispatch:"], on
    assert re.search(r"^\s+runs-on: windows-latest$", text, re.M)
    assert 'python-version: "3.10"' in text and "requirements-harness.txt" in text
    assert "python .github/diagnose/windows_crash.py" in text
    script = SCRIPT.read_text(encoding="utf-8")
    for name in ("A plain", "B import ssl", "C import urllib.request", "D sweep --check", "E the failing test alone",
                 "F shard 2/4"):
        assert f'"{name}' in script, name
    assert "exit codes" in script and "lowest free" in script and "memory before" in script
    tier1 = (SOURCE / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    for pin in re.findall(r"uses: (\S+)", text):                     # the same pinned actions as tier 1
        assert pin in tier1, pin


def test_a7_the_failing_test_it_names_exists():
    spec = importlib.util.spec_from_file_location("windows_crash", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    path, _, name = mod.FAILING_TEST.partition("::")
    assert f"def {name}(" in (SOURCE / path).read_text(encoding="utf-8")
    assert isinstance(mod.memory(), dict)
