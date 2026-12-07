# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Tier 3, the live agent (H-13 section D, decision 7), on the owner's machine:

    python tests/live/agent.py                 # every scenario
    python tests/live/agent.py a01 a03         # those whose id starts so

(Run as a script, not `python -m tests.live.agent`: an installed package may
have its own `tests` package, which hides this folder from -m; H-13
Amendment 4.)

Builds the wheel from this checkout, installs it into a fresh venv, and plays
each scenario of agent_scenarios.json through `claude -p` with the owner's own
Claude Code login. Never on a schedule. The report goes to
rig/reports/tier3-<commit>-<start time>.json (ignored), with the commit, the
time, the Claude Code version, the model, the turns and cost of every
session, and whether any Anthropic credential was in the environment (it must
not be). Its line, with the report's sha256 and the session ids, is appended
to the committed test-run log, rig/records/test-runs.jsonl (Amendment 7).
"""
from __future__ import annotations

import datetime as dt
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scenarios"))

from agent_backend import CREDENTIAL_VARIABLES, AgentBackend, python_of  # noqa: E402
from github_api import settings as load_settings  # noqa: E402
import run_log  # noqa: E402
import runner  # noqa: E402


def git(*args) -> str:
    return subprocess.run(["git", *args], cwd=SOURCE, capture_output=True, text=True).stdout.strip()


def build_wheel(out: Path) -> Path:
    """The wheel of this checkout, built from a copy so the build leaves nothing beside the source."""
    src = out / "source"
    shutil.copytree(SOURCE, src, ignore=shutil.ignore_patterns(
        ".git", "build", "dist", "*.egg-info", "__pycache__", ".pytest_cache", ".benchmarks", ".venv", "venv"))
    r = subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-q",
                        "-w", str(out / "dist"), str(src)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"the wheel did not build:\n{r.stdout}{r.stderr}")
    return next((out / "dist").glob("intellirig-*.whl"))


def make_venv(where: Path, wheel: Path) -> Path:
    subprocess.run([sys.executable, "-m", "venv", "--system-site-packages", str(where)], check=True, capture_output=True)
    r = subprocess.run([str(python_of(where)), "-m", "pip", "install", "-q", "--no-index", "--no-deps", str(wheel)],
                       capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"the wheel did not install:\n{r.stdout}{r.stderr}")
    return where


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    cfg = load_settings()
    claude = shutil.which("claude")
    if not claude:
        raise SystemExit("claude is not on PATH: install Claude Code and log in first")
    version = subprocess.run([claude, "--version"], capture_output=True, text=True).stdout.strip()
    scenarios = json.loads((HERE / "agent_scenarios.json").read_text(encoding="utf-8"))["scenarios"]
    if argv:
        scenarios = [s for s in scenarios if any(s["id"].startswith(a) for a in argv)]
    commit = git("rev-parse", "HEAD")
    report = {"tier": 3, "commit": commit, "dirty": bool(git("status", "--porcelain")),
              "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "claude_code": version,
              "credentials_in_environment": sorted(v for v in CREDENTIAL_VARIABLES if os.environ.get(v)),
              "max_turns": cfg["agent"]["max_turns"], "scenarios": []}
    t_all = time.time()
    with tempfile.TemporaryDirectory(prefix="e2e-agent-") as tmp:
        tmp = Path(tmp)
        wheel = build_wheel(tmp / "wheel")
        venv = make_venv(tmp / "venv", wheel)
        report["wheel"] = wheel.name
        for sc in scenarios:
            where = tmp / sc["id"]
            where.mkdir()
            backend = AgentBackend(where, venv, claude, cfg)
            t0 = time.time()
            rep = runner.play(sc, backend)
            print(rep.explain(), flush=True)
            report["scenarios"].append({**rep.as_dict(), "seconds": round(time.time() - t0), "sessions": backend.log})
    sessions = [s for sc in report["scenarios"] for s in sc["sessions"]]
    report["models"] = sorted({s["model"] for s in sessions if s["model"]})
    report["cost_usd"] = round(sum(s["cost_usd"] or 0 for s in sessions), 4)
    report["seconds"] = round(time.time() - t_all)
    report["status"] = ("passed" if all(s["status"] == "passed" for s in report["scenarios"])
                        and not report["credentials_in_environment"] else "failed")
    out = SOURCE / "rig" / "reports" / run_log.tier3_report_name(commit, report["started"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    line = run_log.append(run_log.from_tier3(out))
    print(f"tier 3: recorded {line['run']} in {run_log.LOG.as_posix()}")
    print(f"tier 3: {report['status']}; {len(sessions)} sessions, {report['cost_usd']} USD as reported, "
          f"models {report['models']}; report {out.relative_to(SOURCE).as_posix()}")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
