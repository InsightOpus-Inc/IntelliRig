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

import contextlib
import json
import os
import re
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


def is_rig_tool(cmd: list[str]) -> bool:
    """Is the command one of IntelliRig's own tools (`python -m intellirig...` or `rig ...`)?"""
    if not cmd:
        return False
    if Path(cmd[0]).name.lower() in ("rig", "rig.exe"):
        return True
    return len(cmd) >= 3 and cmd[1] == "-m" and (cmd[2] == "intellirig" or cmd[2].startswith("intellirig."))


def _run(cmd: list[str], cwd: Path, detached: bool = False, extra: dict | None = None,
         mode: tuple[str, ...] = (), base_env: dict | None = None) -> subprocess.CompletedProcess:
    # stdin is closed on purpose: a child that inherits the hook's stdin can
    # hang waiting on it.
    # A detached run (level 2: the test suite) builds repositories of its own, so it
    # inherits neither the commit's bindings nor the switch to the committed config.
    # H-21: nor IntelliRig's mode variables (`mode`: RIG_CI, RIG_JUDGED_AUTHOR, the release's force variable),
    # unless the run is one of IntelliRig's own tools, which must still know how it is being run. A suite's
    # fixtures inherit them and behave as if they ran in that mode (rule a-mode-variable-never-reaches-the-suite).
    drop = set(mode) if detached and not is_rig_tool(cmd) else set()
    # `base_env`: a level-1 gate run in the staged snapshot's worktree (H-35, decision 5), with its own environment.
    env = {k: v for k, v in os.environ.items()
           if k not in COMMIT_BINDINGS and k != rig_config.JUDGE_ENV and k not in drop
           and not k.startswith(COMMIT_PREFIXES)} if detached else (dict(base_env) if base_env is not None else None)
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


# H-35, decision 6: gates part of which checks the machine (the hooks git runs, the local settings, an engine on
# PATH), which a worktree does not hold. They run in the worktree for what the commit holds and in the checkout too.
IN_THE_CHECKOUT_TOO = ("intellirig.surface", "intellirig.enforcers")


def checks_the_machine(cmd: list[str]) -> bool:
    return len(cmd) >= 3 and cmd[1] == "-m" and cmd[2] in IN_THE_CHECKOUT_TOO


@contextlib.contextmanager
def staged_worktree(root: Path, cfg: dict):
    """Where the commit hook's level-1 gates run (H-35, decisions 5 and 7): a worktree whose HEAD is this HEAD and
    which holds the index, made by `ci.snapshot`, as `rig gates --ci` makes one for a commit. None, and the gates run
    in the checkout as before, under `rig gates --ci` (already in one) and in personal mode (nothing of the harness
    is committed). Yields (the worktree, the environment the gates run with there). Raises `ci.SnapshotError` when
    it cannot be made."""
    from . import ci
    if os.environ.get(ci.CI_ENV) == "1" or rig_config.personal(cfg):
        yield None
        return
    # The index as a tree, with the hook's own bindings: `git commit -a` or `git commit <paths>` stage into an index
    # of their own, named by GIT_INDEX_FILE.
    tree = subprocess.run(["git", "write-tree"], cwd=root, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", stdin=subprocess.DEVNULL)
    if tree.returncode or not tree.stdout.strip():
        raise ci.SnapshotError("index", (tree.stderr or "git write-tree wrote nothing").strip())
    env = ci._clean_env()
    head = ci._git(root, "rev-parse", "--verify", "--quiet", "HEAD^{commit}", env=env).stdout.strip()
    # Amendment 2, point 1: with no HEAD, or a HEAD that holds no readable config, the gates decide by the working
    # copy (config.load), which a snapshot would not hold as the checkout does: they run in the checkout.
    if not head or not _readable_config(root, head, env):
        yield None
        return
    with ci.snapshot(root, head, tree.stdout.strip(), env, prefix="rig-commit-") as work:
        # Amendment 2, point 2: the gates keep the hook's own environment (who is committing, `git -c` settings),
        # less what binds it to the checkout's commit in progress. The committed config is read as in the checkout
        # (JUDGE_ENV), and the guard's lint reads the worktree.
        gates_env = {k: v for k, v in os.environ.items() if k not in COMMIT_BINDINGS and k != rig_config.JUDGE_ENV}
        yield work, {**gates_env, rig_config.JUDGE_ENV: "1", "CLAUDE_PROJECT_DIR": str(work),
                     "RIG_PROJECT_DIR": str(work)}


def _readable_config(root: Path, head: str, env: dict) -> bool:
    """Whether HEAD holds a rig.config.json that parses as an object."""
    from . import ci
    shown = ci._git(root, "show", f"{head}:rig.config.json", env=env)
    if shown.returncode:
        return False
    try:
        return isinstance(json.loads(shown.stdout), dict)
    except ValueError:
        return False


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


def own_gate(label: str) -> bool:
    """Is this manifest line one of IntelliRig's own gates, rather than a line the project added?"""
    return bool(re.match(r"^(?:python3?\s+-m\s+intellirig\.|rig\s)", label.strip()))


def default_branch_manifest(root: Path, rel: str) -> str | None:
    """The gates manifest on the remote's default branch, as this clone last fetched it; None when there is none."""
    for ref in ("refs/remotes/origin/HEAD", "refs/remotes/origin/main", "refs/remotes/origin/master"):
        r = _run(["git", "show", f"{ref}:{rel}"], root)
        if r.returncode == 0:
            return r.stdout
    return None


def on_the_default_branch(root: Path, rel: str, gates: list) -> tuple[list, list[str]]:
    """(the gates to run here, the project's own lines skipped). A line a project adds runs on a reviewer's machine
    only after it is on the default branch (H-20, decision 15.8): a branch cannot have a checkout run a command its
    author wrote. IntelliRig's own gates always run. With no default branch to compare with, every line runs."""
    there = default_branch_manifest(root, rel)
    if there is None:
        return gates, []
    merged = {label for label, _ in parse_manifest(there)}
    keep = [(label, cmd) for label, cmd in gates if own_gate(label) or label in merged]
    return keep, [label for label, _ in gates if not own_gate(label) and label not in merged]


class Runner:
    def __init__(self, root: Path, cfg: dict):
        self.root = root
        self.cfg = cfg
        self.report = root / cfg["paths"]["run_log"]
        self.lock = threading.Lock()          # runs in parallel share the terminal and the run log
        self.results: list[dict] = []         # every check this run, for the test-run log (H-20, decision 17)
        try:                                  # quarantined checks are named as such when they run (decision 19)
            from . import test_runs
            self.quarantined = {q["test"]: q for q in test_runs.quarantine(root, cfg)}
        except (OSError, ValueError, KeyError):
            self.quarantined = {}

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

    def mode_variables(self) -> tuple[str, ...]:
        """IntelliRig's mode variables, named by their writers: what `rig gates --ci` sets, and the release's force
        variable from this project's config."""
        from . import ci
        return (ci.CI_ENV, ci.JUDGED_AUTHOR_ENV, ci.BASE_ENV,
                str((self.cfg.get("release") or {}).get("force_env") or "RIG_FULL"))

    def _execute(self, cmd: list[str], detached: bool, extra: dict | None,
                 where: tuple[Path, dict] | None = None) -> tuple[bool, str, int | None]:
        """Whether it passed, its output, and its exit code (None when it could not start). `where`: the staged
        snapshot's worktree and its environment, for a level-1 gate (H-35)."""
        try:
            cwd, base_env = where if where else (self.root, None)
            r = _run(cmd, cwd, detached, extra, mode=self.mode_variables(), base_env=base_env)
            return r.returncode == 0, (r.stdout + r.stderr).strip(), r.returncode
        except OSError as e:
            # A missing binary is a named failure, not a traceback.
            return False, f"could not start `{cmd[0] if cmd else ''}`: {e}", None

    def gate(self, label: str, cmd: list[str], environment: str = "host",
             runtime: str = "", detached: bool = False, extra: dict | None = None, retry: int = 0,
             where: tuple[Path, dict] | None = None, hint: str = "") -> bool:
        """`hint`: what to do when the gate's process never started, printed under that failure (H-39, decision 2)."""
        runtime = runtime or host_runtime()
        t0 = time.time()
        ok, out, code = self._execute(cmd, detached, extra, where)
        first = None
        if not ok and retry:
            # H-20, decision 19: a run its entry allows to retry runs once more; a fail then a pass is flaky.
            first = out
            ok, out, code = self._execute(cmd, detached, extra, where)
        dt = time.time() - t0
        tail = out.splitlines()
        status = ("flaky" if first is not None else "pass") if ok else "fail"
        if status == "flaky":
            detail = f"failed, then passed on the retry: {(first.splitlines() or [''])[-1]}"
        else:
            detail = tail[-1] if tail else ""
        if status == "fail" and code is not None:
            # H-22, decision 3: a failure names how its process ended, so one whose output looks like a pass
            # (D-H-22-1) can still be read from its record.
            detail = f"exit {code}: {detail}" if detail else f"exit {code}"
            tail.append(f"exit {code}")
        self.record(label, status, dt, detail, environment, runtime)
        with self.lock:
            self.results.append({"check": label, "status": status, "seconds": dt,
                                 "output": (first + "\n--- retry ---\n" + out) if first is not None else out})
            print(f"  {'ok  ' if status == 'pass' else 'FLAKY' if status == 'flaky' else 'FAIL'} {label}  ({runtime})  {dt:.1f}s")
            if status == "flaky":
                print("       failed, then passed on the retry its entry allows: recorded as flaky, not as a pass\n"
                      + "\n".join("       " + ln for ln in first.splitlines()[-15:]))
            elif not ok:
                print("\n".join("       " + ln for ln in tail[-15:]))
                if code is None and hint:
                    print("\n".join("       " + ln for ln in hint.splitlines()))
            q = self.quarantined.get(label)
            if q:
                print(f"       quarantined: {q['reason']} (decided by {q['by'] or 'no one named'}"
                      + ("" if q["decided"] else "; no ruling holds their words") + "); its result is shown under "
                      "the quarantine on the status page, never as a plain pass")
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
        ok = self.gate(label, as_argv(run["cmd"]), env, runtime, detached=not run.get("_judged"), extra=run.get("set"),
                       retry=int(run.get("retry") or 0))
        if not ok and run.get("waiver"):
            with self.lock:     # H-17, decision 3: the run names its own waiver, which needs the owner's words
                print(f"       waived only by the owner: {run['waiver']}=1, with their words in the commit message")
        return ok

    def not_started(self, run: dict, gate: str) -> bool:
        """Record a level-2 run that was not started because `gate`, which it rests on, failed (H-28, decision 35)."""
        label, why = run["label"], f"not started: `{gate}` failed"
        self.record(label, "fail", 0.0, why, run.get("environment", "host"), "not started")
        with self.lock:
            self.results.append({"check": label, "status": "fail", "seconds": 0.0, "output": why})
            print(f"  FAIL {label}\n       {why}")
        return False

    def selected(self, full: bool) -> bool:
        """H-23 (D-H-13-6): a changed code file no test covers is refused, at every commit; an ordinary commit runs
        the tests covering the code and test files it changes, each run with whole files, detached as a release's
        run is. A release runs the whole suite instead."""
        from . import testmap
        label = "tests (selected)"
        _, changed = testmap.staged(self.root)
        files, uncovered = testmap.for_change(self.root, self.cfg, changed)
        if uncovered:
            why = testmap.refusal(uncovered)
            self.record(label, "fail", 0.0, why, "host", host_runtime())
            with self.lock:
                print(f"  FAIL {label}\n       {why}")
            return False
        if full or not files:
            return True
        t = self.cfg["tests"]
        parts = testmap.split(files, int(t.get("shards") or 1))
        runs = [{"label": label if len(parts) == 1 else f"{label} [{i}/{len(parts)}]",
                 "cmd": as_argv(t["cmd"]) + part, "set": t.get("set") or {}} for i, part in enumerate(parts, 1)]
        with self.lock:
            print(f"  {label}: {len(files)} test file(s) cover this change: {', '.join(files)}")
        workers = max(1, int(self.cfg["release"].get("parallel") or 1))
        if workers == 1 or len(runs) < 2:
            return all([self.level2(run) for run in runs])
        with ThreadPoolExecutor(max_workers=workers) as pool:
            return all(list(pool.map(self.level2, runs)))

    def log_sessions(self) -> None:
        """One line in the sessions ledger for each session that worked since the previous commit, put into the
        commit being made (H-26, decision 5). Only a commit hook writes it, and only a commit the gates passed.
        Whatever goes wrong here is said and never blocks the commit.

        A commit that closes a unit says so in one line, when a session's line was written in it (H-29, decision
        9): the next unit starts best in a new session. Nothing is refused."""
        try:
            from . import sessions
            closed = sessions.closed_by_commit(self.root, self.cfg)
            lines, staged = sessions.at_commit(self.root, self.cfg, closed)
        except Exception as e:
            print(f"rig gates: the sessions ledger was not written ({type(e).__name__}: {e})")
            return
        for line in lines:
            print(f"rig gates: recorded in {self.cfg['paths']['sessions']}"
                  f"{', staged into this commit' if staged else ''}: {sessions.describe(line)}")
        if lines and closed:
            print(sessions.closing_note(closed))

    def log_release(self, started: str, seconds: float) -> None:
        """One line in the test-run log for this release run (H-20, decision 17). CI's runs are read back from
        GitHub instead (`rig test-runs read`): a run there writes into a worktree that is thrown away."""
        from . import test_runs
        try:
            line = test_runs.append(self.root, self.cfg,
                                    test_runs.release_line(self.root, self.cfg, self.results, started, seconds))
        except (OSError, ValueError) as e:
            print(f"rig gates: the run was not recorded in {self.cfg['paths']['test_runs']}: {e}")
            return
        staged = test_runs.stage(self.root, self.cfg)
        print(f"rig gates: recorded in {self.cfg['paths']['test_runs']}"
              f"{', staged into this commit' if staged else ''}: {test_runs.describe(line)}")

    def level1(self, gates: list[tuple[str, list[str]]]) -> list[tuple[str, bool]] | None:
        """Every level-1 gate's verdict, run in the staged snapshot's worktree (H-35, decision 5); a gate that also
        checks the machine runs in the checkout too (decision 6). None, the commit refused, when the worktree cannot
        be made: a hook that cannot judge the commit guards nothing (Article 4)."""
        from . import ci
        man = self.cfg["paths"]["gates_manifest"]

        def hint(label: str) -> str:
            # H-39, decision 2: the manifest that judges a commit is the committed one (`judged_manifest`), so the
            # commit that takes the line out is judged by the line too, and needs its program.
            return (f"`{label}` is a line of {man}, and its program cannot be started on this machine.\n"
                    f"The committed copy of {man} judges every commit, the one that takes the line out included: "
                    "install the program, then commit")
        try:
            with staged_worktree(self.root, self.cfg) as where:
                passed = [(label, self.gate(label, cmd, where=where, hint=hint(label))) for label, cmd in gates]
                if where:
                    passed += [(f"{label} (in the checkout)",
                                self.gate(f"{label} (in the checkout)", cmd, hint=hint(label)))
                               for label, cmd in gates if checks_the_machine(cmd)]
                return passed
        except ci.SnapshotError as e:
            what = {"index": "write the staged snapshot as a tree", "worktree": "make a worktree at HEAD",
                    "lay": "lay the staged snapshot over HEAD"}.get(e.stage, e.stage)
            print(f"  FAIL commit snapshot\n       could not {what}: {e.detail}\n       the gates judge what a commit "
                  "holds in a worktree of it. Run git worktree prune, and check that git can write under the "
                  "temporary folder, then commit again")
            print("\ncommit blocked: fix the failing gate (do not --no-verify past it)")
            return None

    def main(self) -> int:
        started = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        t0 = time.time()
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
        gates = parse_manifest(text)
        if os.environ.get("RIG_CI") != "1":
            gates, waiting = on_the_default_branch(self.root, man, gates)
            for label in waiting:
                print(f"  skip {label}  (a project's own gate not yet on the default branch's manifest: it runs here "
                      "once it is merged there; CI runs it on the pull request)")
        # Run every gate and report every failure; stopping at the first hides the rest. H-35, decision 5: in a
        # worktree of the staged snapshot, so a gate judges what the commit holds and not what is on disk beside it.
        passed = self.level1(gates)
        if passed is None:
            return 1
        ok = all(p for _, p in passed) and ok
        if (self.cfg.get("tests") or {}).get("select"):
            ok = self.selected(full) and ok
        if full or harness:
            runs = expand(rel["level2"]) if full else []
            have = {r["label"] for r in runs}
            # A harness-level run checks this project as this commit leaves it, as a level-1 gate does: it keeps the
            # commit's bindings and is judged by the committed config, so a commit that moves the project to another
            # version (H-12, Amendment 4) is checked by the version the project required before it.
            runs += [{**r, "_judged": True} for r in expand(rel.get("harness_runs") or [])
                     if harness and r["label"] not in have]
            workers = max(1, int(rel.get("parallel") or 1))
            # H-28, decision 35: a gate the runs rest on has failed, so they would fail on what it found: none starts.
            # Decision 36: not under `rig gates --ci`, which judges a pushed commit and has no working tree to be stale.
            rest_on = [as_argv(line) for line in rel.get("stop_before_runs") or []]
            local = full and os.environ.get("RIG_CI") != "1"
            stopped = [label for label, p in passed if not p and as_argv(label) in rest_on] if local else []
            if stopped:
                print(f"rig gates: the release run stops before its {len(runs)} run(s): `{stopped[0]}` failed, and "
                      "they rest on what it checks. Fix it and start the run again")
                results = [self.not_started(run, stopped[0]) for run in runs]
            elif workers == 1 or len(runs) < 2:
                results = [self.level2(run) for run in runs]
            else:
                with ThreadPoolExecutor(max_workers=workers) as pool:
                    results = list(pool.map(self.level2, runs))       # every run finishes; none is cancelled by a failure
            ok = all(results) and ok
        if ok and os.environ.get("RIG_CI") != "1":
            self.log_sessions()         # before the release line: the ledger is part of the change that line names
        if full and os.environ.get("RIG_CI") != "1":
            self.log_release(started, time.time() - t0)
        if not ok:
            print("\ncommit blocked: fix the failing gate (do not --no-verify past it)")
            return 1
        return 0


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    argv = [] if argv is None else argv            # called as a function: no arguments; the command passes its own
    if argv[:1] in (["--ci"], ["--pre-push"]):
        # H-20, decisions 12 and 15.5: a range of commits, each judged as its commit hook would have judged it.
        from . import ci
        # The range's tip may be the commit that removes rig.config.json: each commit is judged by its parent's.
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True,
                             stdin=subprocess.DEVNULL)
        if top.returncode:
            print("rig gates --ci: not inside a git repository")
            return 1
        root = Path(top.stdout.strip())
        if argv[0] == "--pre-push":
            return ci.pre_push(root, sys.stdin.read().splitlines())
        rest = [a for a in argv[1:] if a != "--landing"]
        if len(rest) != 1:
            print("usage: rig gates --ci [--landing] <base>..<head>   (--landing: the commits reach the shared branch)")
            return 2
        return ci.judge_range(root, rest[0], landing="--landing" in argv[1:])
    if argv:
        print("usage: rig gates   (run by the commit hook)   or   rig gates --ci <base>..<head>")
        return 2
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
    removal = removal_verdict(root, cfg)
    if removal is not None:
        return removal
    return Runner(root, cfg).main()


def removal_verdict(root: Path, cfg: dict) -> int | None:
    """A commit that deletes the committed rig.config.json removes the harness (H-20, decision 13). It is judged by
    the removal check alone: whether it is the complete removal `rig remove` makes, with its harness-log entry. The
    other gates check a harness this commit takes away, and stand aside. None when the commit removes nothing."""
    from .remove import removal_problems, staged_removal
    if not staged_removal(root):
        return None
    problems = removal_problems(root, cfg)
    print("rig gates: this commit removes IntelliRig (rig.config.json is deleted); it is judged by the removal check")
    for p in problems:
        print(f"  FAIL removal: {p}")
    if problems:
        print("\ncommit blocked: fix the failing gate (do not --no-verify past it)")
        return 1
    print("  ok   the complete removal rig remove makes, with its harness-log entry")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
