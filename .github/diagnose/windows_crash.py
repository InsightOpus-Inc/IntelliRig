# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Measure, on GitHub's Windows runner, the crash of D-H-22-1 (H-24, decision 4).

The dependency sweep gate's process twice ended with exit 3221225477 (0xC0000005, an access violation) after
printing its passing line, on `windows-latest` only. Two causes fit: a native library crashing as the process
shuts down, and memory starvation on the runner. Each loop below runs a process many times and prints how many
runs ended with each exit code, so the log tells them apart. Nothing here retries or hides a failure; the script
itself always exits 0, because its output is the evidence, not a verdict.

Run by `.github/workflows/diagnose-windows.yml`, started by hand only.
"""
from __future__ import annotations

import collections
import ctypes
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Every process this script starts finds IntelliRig in this checkout by an absolute path, from any folder.
ENV = {**os.environ, "PYTHONPATH": os.pathsep.join([str(ROOT / "core")] + [p for p in
                                                   os.environ.get("PYTHONPATH", "").split(os.pathsep)
                                                   if p and Path(p).is_absolute()])}
FAILING_TEST = ("tests/test_bootstrap.py::"
                "test_the_chosen_method_binds_every_member_and_a_machine_without_it_is_told_at_joining")


class _Status(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def memory() -> dict:
    """Physical memory and commit (page file) in MiB, from the operating system; empty off Windows."""
    if os.name != "nt":
        return {}
    s = _Status()
    s.dwLength = ctypes.sizeof(_Status)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
    mib = 1024 * 1024
    return {"total_mib": s.ullTotalPhys // mib, "free_mib": s.ullAvailPhys // mib,
            "commit_total_mib": s.ullTotalPageFile // mib, "commit_free_mib": s.ullAvailPageFile // mib}


def say(*parts) -> None:
    print(*parts, flush=True)


def loop(name: str, argv: list[str], runs: int, cwd: Path = ROOT, env: dict = ENV) -> None:
    """Run argv `runs` times; print the count of each exit code and the free memory before and after."""
    before = memory()
    codes: collections.Counter = collections.Counter()
    first_bad = None
    for i in range(runs):
        r = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
        codes[r.returncode] += 1
        if r.returncode != 0 and first_bad is None:
            first_bad = (i + 1, r.returncode, (r.stdout + r.stderr)[-600:])
    say(f"LOOP {name}: {runs} runs, exit codes {dict(sorted(codes.items()))}, non-zero {runs - codes[0]}")
    say(f"  memory before {json.dumps(before)} after {json.dumps(memory())}")
    if first_bad:
        say(f"  first non-zero: run {first_bad[0]}, exit {first_bad[1]}; its last output:\n{first_bad[2]}")


def sampled(name: str, argv: list[str], cwd: Path = ROOT, env: dict = ENV) -> None:
    """Run argv once while sampling free memory every 2 seconds; print its exit code and the lowest free memory."""
    low: dict = {}
    done = threading.Event()

    def watch():
        while not done.is_set():
            m = memory()
            if m and (not low or m["free_mib"] < low["free_mib"]):
                low.update(m, at=time.strftime("%H:%M:%S"))
            done.wait(2)

    t = threading.Thread(target=watch, daemon=True)
    t.start()
    r = subprocess.run(argv, cwd=cwd, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    done.set()
    t.join()
    crashes = (r.stdout + r.stderr).count("3221225477")
    say(f"LOOP {name}: exit {r.returncode}, lines naming exit 3221225477: {crashes}, lowest free {json.dumps(low)}")
    say("  its last output:\n" + (r.stdout + r.stderr)[-1500:])


def sweep_project() -> Path:
    """A project set up as the failing test sets one up (method osv-scanner), its install staged, not committed:
    the state in which the gate prints that the install owes its first sweep and returns 0."""
    where = Path(tempfile.mkdtemp(prefix="rig-diagnose-"))
    for args in (["init", "-q", "-b", "main"], ["config", "user.name", "diagnose"],
                 ["config", "user.email", "diagnose@example.com"]):
        subprocess.run(["git", *args], cwd=where, check=True, capture_output=True)
    (where / "app.py").write_text("print(1)\n")
    (where / "requirements.txt").write_text("requests==2.0\n")
    answers = where.parent / f"{where.name}-answers.json"
    answers.write_text(json.dumps({"agents": ["claude-code"], "dependency_scan": "osv-scanner"}))
    r = subprocess.run([sys.executable, "-m", "intellirig", "init", "--target", str(where), "--answers", str(answers)],
                       capture_output=True, text=True, stdin=subprocess.DEVNULL, env=ENV)
    # init exits 1 here, as in the failing test: the runner has no OSV-Scanner, which verify names. Its files are
    # written all the same, and the gate reads them.
    say(f"set up the sweep project: init exit {r.returncode}")
    subprocess.run(["git", "add", "-A"], cwd=where, check=True, capture_output=True)
    return where


def main() -> int:
    say(f"python {sys.version.split()[0]} on {sys.platform}, {os.cpu_count()} processor(s)")
    say(f"memory at start {json.dumps(memory())}")
    py = sys.executable
    loop("A plain", [py, "-c", "pass"], 500)
    loop("B import ssl", [py, "-c", "import ssl"], 500)
    loop("C import urllib.request", [py, "-c", "import urllib.request"], 500)
    project = sweep_project()
    gate = [py, "-m", "intellirig.packs.supply_chain.sweep", "--check"]
    loop("D sweep --check, this commit's code", gate, 300, cwd=project)
    loop("D2 sweep --check, network loaded first (the code before H-24)",
         [py, "-c", "import sys, urllib.request; from intellirig.packs.supply_chain import sweep; "
                    "sys.exit(sweep.main(['--check']))"], 300, cwd=project)
    tests = [py, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    loop("E the failing test alone", tests + [FAILING_TEST], 20)
    env = {**ENV, "RIG_SHARD": "2/4"}
    sampled("F shard 2/4", tests + ["core", "adapters", "packs", "tests"], env=env)
    say(f"memory at end {json.dumps(memory())}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
