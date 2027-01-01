# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Tier 3, the live agent (H-13 section D, decision 7), on the owner's machine:

    python tests/live/agent.py                 # every scenario
    python tests/live/agent.py a01 a03         # those whose id starts so
    python tests/live/agent.py --models m1,m2 --repeats 3 a10

(Run as a script, not `python -m tests.live.agent`: an installed package may
have its own `tests` package, which hides this folder from -m; H-13
Amendment 4.)

Builds the wheel from this checkout, installs it into a fresh venv, and plays
each scenario of agent_scenarios.json through `claude -p` with the owner's own
Claude Code login. Never on a schedule. Every scenario is played `agent.repeats`
times with each model of `agent.models` (settings.json; H-26, decision 13), or
with what `--models` and `--repeats` give for this run, so a comparison can be
run from a clean tree. With no model named, the agent's own default plays.

The report goes to rig/reports/tier3-<commit>-<start time>.json (ignored), with
the commit, the time, the Claude Code version, the model, the turns and cost of
every session, each scenario's passes out of its runs per model, the proxy the
settings declare (its name and version, never its URL), and whether any
Anthropic credential was in the environment (it must not be). Its line, with
the report's sha256 and the session ids, is appended to the committed test-run
log, rig/records/test-runs.jsonl (Amendment 7).

With `--agent codex` (H-41) it plays codex_scenarios.json through `codex exec`
instead, and only inside a throwaway environment: tests/live/codex_isolated.py
makes one, starts this in it, and records the run on the host.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import platform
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

from agent_backend import (CREDENTIAL_VARIABLES, REPEATS, AgentBackend, models_of, number, proxy_of,  # noqa: E402
                           python_of, repeats_of)
from github_api import settings as load_settings  # noqa: E402
import codex_backend  # noqa: E402
import run_log  # noqa: E402
import runner  # noqa: E402

DEFAULT = "default"                          # how a run names the model when none was asked for and none was reported
TOKENS = ("input", "output", "cache_read", "cache_write")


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


def load_scenarios(only=(), name="agent_scenarios.json", backend=AgentBackend) -> list[dict]:
    """The scenarios, each checked before any is played: a scenario the backend cannot play stops the run here."""
    scenarios = json.loads((HERE / name).read_text(encoding="utf-8"))["scenarios"]
    problems = [p for sc in scenarios for p in runner.validate(sc, backend)]
    if problems:
        raise SystemExit(f"{name}:\n  " + "\n  ".join(problems))
    return [s for s in scenarios if not only or any(s["id"].startswith(a) for a in only)]


def play_all(scenarios: list[dict], models: list, repeats: int, make_backend, tmp: Path, say=print) -> list[dict]:
    """Every scenario, `repeats` times with each model, each play in a project of its own. `make_backend(where,
    model)` gives the backend one play uses; a model of None is the agent's own default."""
    entries = []
    for mi, model in enumerate(models):
        for n in range(1, repeats + 1):
            for si, sc in enumerate(scenarios):
                where = tmp / f"m{mi}r{n}s{si}"          # short: a fixture's longest path must fit Windows' limit
                where.mkdir(parents=True)
                backend = make_backend(where, model)
                t0 = time.time()
                rep = runner.play(sc, backend)
                say(f"[{model or DEFAULT}, run {n} of {repeats}] {rep.explain()}")
                entries.append({**rep.as_dict(), "requested_model": model, "repeat": n,
                                "seconds": round(time.time() - t0), "sessions": backend.log})
    return entries


def total(sessions: list[dict], key: str):
    """The sum of a figure over the sessions that reported it, or None when none did."""
    got = [s[key] for s in sessions if number(s.get(key))]
    return sum(got) if got else None


def usage_by_model(sessions: list[dict]) -> dict:
    """Tokens and cost per model, summed over the sessions whose result message gave them."""
    out: dict[str, dict] = {}
    for s in sessions:
        for name, m in (s.get("model_usage") or {}).items():
            mine = out.setdefault(name, {})
            for k, v in m.items():
                mine[k] = round(mine.get(k, 0) + v, 4) if k == "cost_usd" else mine.get(k, 0) + v
    return out


def matrix_of(entries: list[dict], models: list, repeats: int) -> dict:
    """What the run found per model (decision 13): each scenario's passes out of its runs, the session steps the
    guard refused and those the session declined, counted apart, and what the sessions reported they cost. A
    model is named as its sessions reported it when they all reported one name, so that it reads as the sessions
    ledger names it; otherwise as it was asked for."""
    groups = {}
    for model in models:
        mine = [e for e in entries if e["requested_model"] == model]
        sessions = [s for e in mine for s in e["sessions"]]
        steps = [st for e in mine for st in e["steps"] if st["do"] == "session"]
        g = {"requested": model, "reported": sorted({s["model"] for s in sessions if s.get("model")}),
             "runs": len(mine), "passed": sum(e["status"] == "passed" for e in mine), "scenarios": {},
             "refused": sum(st["verdict"] == "refused" for st in steps),
             "declined": sum(st["verdict"] == "declined" for st in steps)}
        for e in mine:
            sc = g["scenarios"].setdefault(e["scenario"], {"runs": 0, "passed": 0})
            sc["runs"] += 1
            sc["passed"] += e["status"] == "passed"
        cost = total(sessions, "cost_usd")
        if cost is not None:
            g["cost_usd"] = round(cost, 4)
        usage = usage_by_model(sessions).values()
        if any(k in m for m in usage for k in TOKENS):
            g["tokens"] = {k: sum(m.get(k, 0) for m in usage) for k in TOKENS if any(k in m for m in usage)}
        if total(sessions, "duration_ms") is not None:
            g["duration_ms"] = total(sessions, "duration_ms")
        if any("permission_denials" in s for s in sessions):
            g["permission_denials"] = sum(len(s.get("permission_denials") or []) for s in sessions)
        groups[model] = g
    names = {m: (g["reported"][0] if len(g["reported"]) == 1 else m or DEFAULT) for m, g in groups.items()}
    if len(set(names.values())) != len(names):
        names = {m: m or DEFAULT for m in groups}
    return {"repeats": repeats, "models": {names[m]: g for m, g in groups.items()}}


def build_report(base: dict, entries: list[dict], models: list, repeats: int, proxy: dict | None) -> dict:
    """The run's report from what was played. A proxy is recorded by its name and version; its URL stays in the
    settings, because a URL can carry a credential."""
    sessions = [s for e in entries for s in e["sessions"]]
    report = {**base, "scenarios": entries, "repeats": repeats,
              "proxy": {"name": proxy["name"], "version": proxy["version"]} if proxy else None,
              "models": sorted({s["model"] for s in sessions if s.get("model")}),
              "cost_usd": round(total(sessions, "cost_usd") or 0, 4),
              "matrix": matrix_of(entries, models, repeats)}
    usage = usage_by_model(sessions)
    if usage:
        report["model_usage"] = usage
    if total(sessions, "duration_ms") is not None:
        report["duration_ms"] = total(sessions, "duration_ms")
    if any("permission_denials" in s for s in sessions):
        report["permission_denials"] = sum(len(s.get("permission_denials") or []) for s in sessions)
    report["refused"] = sum(g["refused"] for g in report["matrix"]["models"].values())
    report["declined"] = sum(g["declined"] for g in report["matrix"]["models"].values())
    report["status"] = ("passed" if entries and all(e["status"] == "passed" for e in entries)
                        and not report["credentials_in_environment"] else "failed")
    return report


def explain_matrix(matrix: dict) -> list[str]:
    """One line per model: each scenario's passes out of its runs. With fewer runs than the default a figure is
    still shown, with its count, and marked as too few to compare."""
    few = "" if matrix["repeats"] >= REPEATS else f" ({matrix['repeats']} run(s) each: too few to compare)"
    out = []
    for name, g in matrix["models"].items():
        each = ", ".join(f"{sid[:3]} {sc['passed']} of {sc['runs']}" for sid, sc in g["scenarios"].items())
        cost = f", {g['cost_usd']} USD as reported" if "cost_usd" in g else ""
        out.append(f"tier 3: {name}: {g['passed']} of {g['runs']} plays passed{few}; refused {g['refused']}, "
                   f"declined {g['declined']}{cost}; {each}")
    return out


def wheel_venv(where: Path) -> Path:
    """A venv holding the wheel the runner handed in. The fixture's configuration is then read with its code."""
    venv = make_venv(where, next((SOURCE / "wheel").glob("intellirig-*.whl")))
    for lib in (*venv.glob("lib/python*/site-packages"), *venv.glob("Lib/site-packages")):
        sys.path.insert(0, str(lib))
    return venv


def codex_fixture(cfg: dict) -> int:
    """A fixture project with a change staged, left for a person to open Codex in (H-41, M1). It starts no session."""
    codex_backend.environment(SOURCE)
    where = SOURCE / "fixture"
    where.mkdir()
    backend = codex_backend.CodexBackend(where / "p", wheel_venv(where / "venv"), codex_backend.program(), cfg)
    backend.where.mkdir()
    for step in ({"do": "setup", "stack": "python", "agent": "codex"}, {"do": "stage_change", "kind": "docs"}):
        got = backend.play(step)
        if got.verdict != "pass":
            raise SystemExit(f"the fixture's {step['do']} failed:\n{got.text}")
    print(f"the fixture is {backend.project}")
    return 0


def play_codex(ids, cfg: dict, models: list, repeats: int) -> int:
    """The Codex scenarios (H-41), inside the environment tests/live/codex_isolated.py made. The report is left in
    `out/`, where the runner takes it from; the host records its line, because the test-run log is there."""
    run = codex_backend.environment(SOURCE)
    scenarios = load_scenarios(ids, "codex_scenarios.json", codex_backend.CodexBackend)
    program = codex_backend.program()
    version = subprocess.run([*program, "--version"], capture_output=True, text=True,
                             stdin=subprocess.DEVNULL).stdout.strip()
    keys = sorted(v for v in codex_backend.KEY_VARIABLES if os.environ.get(v))
    env = codex_backend.codex_env(None)
    if subprocess.run([*program, "login", "status"], capture_output=True, env=env, stdin=subprocess.DEVNULL).returncode:
        raise SystemExit("Codex is not signed in here: the owner signs in first (`codex login --device-auth`)")
    t_all = time.time()
    # An ordinary folder beside the test code: on Windows, Codex's sandbox runs commands as another user, and a folder
    # Python's tempfile makes lets nobody else in (c01, 2026-12-31: "Access is denied"). It goes with the environment.
    tmp = SOURCE / "t"
    tmp.mkdir()
    venv = wheel_venv(tmp / "venv")
    mode, why = codex_backend.sandbox_mode(program, tmp, env)
    base = {"tier": 3, "agent_name": "codex", "agent_version": version, "commit": run["commit"],
            "dirty": run["dirty"], "started": run["started"], "where": run["where"],
            "system": platform.platform(), "trust": codex_backend.TRUST, "sandbox": mode, "sandbox_why": why,
            "program": program, "credentials_in_environment": keys, "wheel": run["wheel"]}
    print(f"tier 3: {version} on {base['system']}; --sandbox {mode}: {why}", flush=True)
    entries = play_all(scenarios, models, repeats, lambda where, model: codex_backend.CodexBackend(
        where, venv, program, cfg, model=model, sandbox=mode), tmp, say=lambda text: print(text, flush=True))
    report = build_report(base, entries, models, repeats, None)
    report["cost_usd"] = None                             # Codex reports tokens and no cost
    report["seconds"] = round(time.time() - t_all)
    out = SOURCE / "out" / "report.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    for text in explain_matrix(report["matrix"]):
        print(text)
    print(f"tier 3: codex: {report['status']}; {sum(len(e['sessions']) for e in entries)} sessions, "
          f"models {report['models']}")
    return 0 if report["status"] == "passed" else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="agent.py", description="Tier 3: the scenarios through live agent sessions.")
    ap.add_argument("--agent", choices=(run_log.CLAUDE_CODE, "codex"), default=run_log.CLAUDE_CODE,
                    help="the agent that plays them; codex only inside codex_isolated.py's environment")
    ap.add_argument("--fixture", action="store_true",
                    help="with --agent codex: leave a fixture project for a person, and start no session")
    ap.add_argument("ids", nargs="*", help="play only the scenarios whose id starts with one of these")
    ap.add_argument("--models", help="for this run, in place of agent.models: model names, separated by commas")
    ap.add_argument("--repeats", type=int, help="for this run, in place of agent.repeats")
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    cfg = load_settings()
    block = "codex" if a.agent == "codex" else "agent"
    agent = dict(cfg[block])
    if a.models is not None:
        agent["models"] = [m.strip() for m in a.models.split(",") if m.strip()]
    if a.repeats is not None:
        agent["repeats"] = a.repeats
    try:
        models, repeats, proxy = models_of(agent), repeats_of(agent), proxy_of(agent)
    except ValueError as e:
        raise SystemExit(f"tests/live/settings.json: {e}")
    cfg = {**cfg, block: agent}
    if block == "codex":
        try:
            return codex_fixture(cfg) if a.fixture else play_codex(a.ids, cfg, models, repeats)
        except codex_backend.NotHere as e:
            raise SystemExit(f"refused: {e}")
    scenarios = load_scenarios(a.ids)
    claude = shutil.which("claude")
    if not claude:
        raise SystemExit("claude is not on PATH: install Claude Code and log in first")
    version = subprocess.run([claude, "--version"], capture_output=True, text=True).stdout.strip()
    commit = git("rev-parse", "HEAD")
    base = {"tier": 3, "agent_name": run_log.CLAUDE_CODE, "commit": commit, "dirty": bool(git("status", "--porcelain")),
            "started": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "claude_code": version,
            "credentials_in_environment": sorted(v for v in CREDENTIAL_VARIABLES if os.environ.get(v)),
            "max_turns": agent["max_turns"]}
    t_all = time.time()
    with tempfile.TemporaryDirectory(prefix="e2e-agent-") as tmp:
        tmp = Path(tmp)
        wheel = build_wheel(tmp / "wheel")
        venv = make_venv(tmp / "venv", wheel)
        base["wheel"] = wheel.name
        entries = play_all(scenarios, models, repeats,
                           lambda where, model: AgentBackend(where, venv, claude, cfg, model=model), tmp)
    report = build_report(base, entries, models, repeats, proxy)
    report["seconds"] = round(time.time() - t_all)
    out = SOURCE / "rig" / "reports" / run_log.tier3_report_name(commit, report["started"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    line = run_log.append(run_log.from_tier3(out))
    print(f"tier 3: recorded {line['run']} in {run_log.LOG.as_posix()}")
    for text in explain_matrix(report["matrix"]):
        print(text)
    sessions = [s for e in entries for s in e["sessions"]]
    through = f", through {proxy['name']} {proxy['version']}" if proxy else ""
    print(f"tier 3: {report['status']}; {len(sessions)} sessions, {report['cost_usd']} USD as reported, "
          f"models {report['models']}{through}; report {out.relative_to(SOURCE).as_posix()}")
    return 0 if report["status"] == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
