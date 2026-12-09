# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The pre-commit gate runner: the harness's only enforcement trigger.

Two levels inside one hook:

  Level 1, every commit: each command in the gates manifest. Keep the total
  under about 30 seconds, or people start bypassing it.
  Level 2, releases: level 1 plus the runs in config `release.level2`. A
  release is any commit that stages one of `release.trigger_paths`; the
  `release.force_env` variable set to 1 forces level 2 on any commit.

Every run appends one JSON record to the run log, carrying the environment and
runtime it ran on. "When did this gate last fail" is then a search, and a
claim that a suite passed is backed by a machine record. A record that cannot
say where it ran is worth nothing: a suite can be green for months on an
interpreter the product does not ship on.

Level-2 runs can be made shorter, because a release check that takes minutes
gets skipped. `release.parallel` is how many level-2 runs go at once. A run
with `"shards": N` is started N times, each with `RIG_SHARD` set to `i/N`
(1-based); the command must run only its share, and the shares must add up to
everything. Each shard is recorded as a run of its own.

A level-2 run may fix variables for its command in `set` (for example
`{"PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"}`, so that a broken plugin installed
for some other project cannot fail this one's suite).

A level-2 run that needs something (a container engine, a test image) declares
it in `requires`. When the requirement is missing the run FAILS with the
operator's next action. It never falls back to another environment, because a
fallback silently restores the blindness the requirement exists to remove.

Adding a gate is one line in the manifest. A gate is any command that exits
non-zero on a violation and prints its reason on the last line.

Do not bypass a failing gate with --no-verify. Fix it, or record an explicit
waiver from the owner in the commit message.
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from . import config as rig_config

RIG = {
    "scope": "harness", "block": "gates", "role": "hook",
    "fires": ["commit-l1", "commit-l2"], "writes": ["run-log"],
    "summary": "the pre-commit gate runner: level 1 on every commit, level 2 on releases",
}


# What git exports to a hook to bind it to the commit in progress. A level-1
# gate needs them: it inspects that commit. A level-2 run is the project's own
# test suite, and a test that calls git in a scratch repository while these
# are set would read, or write, the index of the commit being made.
# The same goes for what the committing command passed along: an identity or a
# setting given with `git -c` reaches every git a test starts.
COMMIT_BINDINGS = ("GIT_DIR", "GIT_INDEX_FILE", "GIT_WORK_TREE", "GIT_PREFIX", "GIT_OBJECT_DIRECTORY",
                   "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_REFLOG_ACTION")
COMMIT_PREFIXES = ("GIT_CONFIG_", "GIT_AUTHOR_", "GIT_COMMITTER_")


def _run(cmd: list[str], cwd: Path, detached: bool = False, extra: dict | None = None) -> subprocess.CompletedProcess:
    # stdin is closed on purpose: a child that inherits the hook's stdin can
    # hang waiting on it.
    # A detached run (level 2: the test suite) builds repositories of its own, so it
    # inherits neither the commit's bindings nor the switch to the committed config.
    env = {k: v for k, v in os.environ.items()
           if k not in COMMIT_BINDINGS and k != rig_config.JUDGE_ENV
           and not k.startswith(COMMIT_PREFIXES)} if detached else None
    if extra:
        env = {**(os.environ if env is None else env), **{str(k): str(v) for k, v in extra.items()}}
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env,
                          stdin=subprocess.DEVNULL)


def as_argv(cmd) -> list[str]:
    """A command from config or the manifest as an argv list. The bare word
    `python` becomes the interpreter running the hook, so gates and the runner
    never disagree about which Python they are."""
    parts = list(cmd) if isinstance(cmd, (list, tuple)) else shlex.split(str(cmd))
    return [sys.executable if p == "python" else p for p in parts]


def parse_manifest(text: str) -> list[tuple[str, list[str]]]:
    gates = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if line:
            gates.append((line, as_argv(line)))
    return gates


def read_manifest(path: Path) -> list[tuple[str, list[str]]]:
    return parse_manifest(path.read_text(encoding="utf-8")) if path.exists() else []


def judged_manifest(root: Path, rel: str) -> tuple[str, str | None]:
    """(the manifest that judges the next commit, the working copy's when it differs).

    As the config is (H-5), the manifest is read from the commit's parent (H-17, decision 6, D-H-5-1): a commit
    that removes a gate's line is still judged by that gate. With nothing committed, the working copy decides."""
    path = root / rel
    work = path.read_text(encoding="utf-8") if path.is_file() else ""
    r = _run(["git", "show", f"HEAD:{rel}"], root)
    if r.returncode != 0:
        return work, None
    norm = lambda t: t.replace("\r\n", "\n")    # noqa: E731
    return r.stdout, (work if norm(work) != norm(r.stdout) else None)


def staged_log_names(root: Path, cfg: dict, rel: str) -> bool:
    """Does a log this commit stages add a line naming `rel`? A harness file that changes is named in its entry."""
    logs = [cfg["paths"][k] for k in ("change_log", "harness_log") if cfg["paths"].get(k)]
    added = _run(["git", "diff", "--cached", "-U0", "--", *logs], root).stdout
    return any(ln.startswith("+") and not ln.startswith("+++") and rel in ln for ln in added.splitlines())


def staged_files(root: Path) -> list[str]:
    out = _run(["git", "diff", "--cached", "--name-only"], root).stdout
    return [ln.strip() for ln in out.splitlines() if ln.strip()]


def host_runtime() -> str:
    return f"host: py{sys.version.split()[0]}"


def expand(runs: list[dict]) -> list[dict]:
    """Level-2 runs with each sharded run written out as its shards."""
    out = []
    for run in runs:
        n = int(run.get("shards") or 1)
        if n <= 1:
            out.append(run)
            continue
        out += [{**run, "label": f"{run['label']} [{i}/{n}]", "set": {**(run.get("set") or {}), "RIG_SHARD": f"{i}/{n}"}}
                for i in range(1, n + 1)]
    return out


class Runner:
    def __init__(self, root: Path, cfg: dict):
        self.root = root
        self.cfg = cfg
        self.report = root / cfg["paths"]["run_log"]
        self.lock = threading.Lock()          # runs in parallel share the terminal and the run log

    def record(self, check: str, status: str, seconds: float, detail: str,
               environment: str, runtime: str) -> None:
        self.report.parent.mkdir(parents=True, exist_ok=True)
        with self.lock, self.report.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "check": check, "status": status, "seconds": round(seconds, 2),
                "detail": detail[:400], "environment": environment,
                "runtime": runtime,
            }) + "\n")

    def gate(self, label: str, cmd: list[str], environment: str = "host",
             runtime: str = "", detached: bool = False, extra: dict | None = None) -> bool:
        runtime = runtime or host_runtime()
        t0 = time.time()
        try:
            r = _run(cmd, self.root, detached, extra)
            ok, tail = r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()
        except OSError as e:
            # A missing binary is a named failure, not a traceback.
            ok, tail = False, [f"could not start: {e}"]
        dt = time.time() - t0
        self.record(label, "pass" if ok else "fail", dt,
                    tail[-1] if tail else "", environment, runtime)
        with self.lock:
            print(f"  {'ok  ' if ok else 'FAIL'} {label}  ({runtime})  {dt:.1f}s")
            if not ok:
                print("\n".join("       " + ln for ln in tail[-15:]))
        return ok

    def blocked(self, run: dict) -> str | None:
        """The operator's next action when a requirement is missing, else None."""
        for req in run.get("requires") or []:
            try:
                met = _run(as_argv(req["check"]), self.root, extra=run.get("set")).returncode == 0
            except OSError:
                met = False
            if not met:
                return str(req.get("unavailable") or f"requirement failed: {req['check']}")
        return None

    def level2(self, run: dict) -> bool:
        label, env = run["label"], run.get("environment", "host")
        why = self.blocked(run)
        if why:
            self.record(label, "fail", 0.0, why.splitlines()[0], env, "unavailable")
            with self.lock:
                print(f"  FAIL {label}\n       {why}\n       There is no fallback to another environment.")
            return False
        runtime = ""
        if run.get("runtime_cmd"):
            try:
                out = _run(as_argv(run["runtime_cmd"]), self.root).stdout.strip()
            except OSError:
                out = ""
            runtime = f"{env}: {out.splitlines()[0][:80] if out else 'unknown'}"
        ok = self.gate(label, as_argv(run["cmd"]), env, runtime, detached=not run.get("_judged"), extra=run.get("set"))
        if not ok and run.get("waiver"):
            with self.lock:     # H-17, decision 3: the run names its own waiver, which needs the owner's words
                print(f"       waived only by the owner: {run['waiver']}=1, with their words in the commit message")
        return ok

    def main(self) -> int:
        rel = self.cfg["release"]
        staged = staged_files(self.root)
        full = (any(p in staged for p in rel["trigger_paths"])
                or os.environ.get(rel["force_env"]) == "1")
        # H-17, decision 8: a commit that stages the harness log changes the harness, and runs the harness level.
        harness = bool(rel.get("harness_runs")) and self.cfg["paths"].get("harness_log") in staged
        print(f"rig gates: level {'2 (release)' if full else '1 (fast)'}" + (", with the harness level" if harness else ""))

        man = self.cfg["paths"]["gates_manifest"]
        text, changed = judged_manifest(self.root, man)
        ok = True
        if changed is not None:
            print(f"rig gates: judged by the committed manifest; {man} changes with this commit")
            if man in staged and not staged_log_names(self.root, self.cfg, man):
                why = (f"this commit changes the gates manifest {man}, and no log entry it stages names it. "
                       f"Which gates judge commits is a harness change: name `{man}` in the entry")
                self.record("manifest change", "fail", 0.0, why, "host", host_runtime())
                print(f"  FAIL manifest change\n       {why}")
                ok = False
        # Run every gate and report every failure; stopping at the first hides the rest.
        ok = all([self.gate(label, cmd) for label, cmd in parse_manifest(text)]) and ok
        if full or harness:
            runs = expand(rel["level2"]) if full else []
            have = {r["label"] for r in runs}
            # A harness-level run checks this project as this commit leaves it, as a level-1 gate does: it keeps the
            # commit's bindings and is judged by the committed config, so a commit that moves the project to another
            # version (H-12, Amendment 4) is checked by the version the project required before it.
            runs += [{**r, "_judged": True} for r in expand(rel.get("harness_runs") or [])
                     if harness and r["label"] not in have]
            workers = max(1, int(rel.get("parallel") or 1))
            if workers == 1 or len(runs) < 2:
                results = [self.level2(run) for run in runs]
            else:
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    results = list(pool.map(self.level2, runs))       # every run finishes; none is cancelled by a failure
            ok = all(results) and ok
        if not ok:
            print("\ncommit blocked: fix the failing gate (do not --no-verify past it)")
            return 1
        return 0


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    # A commit is judged by the rules in force before it: this runner and every gate
    # it starts read the config committed at HEAD (the working copy when none is).
    os.environ[rig_config.JUDGE_ENV] = "1"
    try:
        root = rig_config.find_root()
        got = rig_config.judged(root)
        cfg = got[0] if got else rig_config.working(root)
    except (OSError, rig_config.ConfigError) as e:
        # Fail closed: a harness that cannot read its config guards nothing.
        print(f"rig gates: {e}\ncommit blocked: repair rig.config.json")
        return 1
    if got and got[1] != "committed":
        print(f"rig gates: judged by the {got[1]}")
    elif got:
        for line in got[2]:
            print(f"rig gates: location key from this commit's config: {line}")
        try:
            if rig_config.working(root) != cfg:
                print("rig gates: judged by the committed config; rig.config.json changes with this commit")
        except (OSError, rig_config.ConfigError):
            print("rig gates: judged by the committed config; the working copy's rig.config.json cannot be read")
    return Runner(root, cfg).main()


if __name__ == "__main__":
    sys.exit(main())
