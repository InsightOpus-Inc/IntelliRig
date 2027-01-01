# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The Codex backend (H-41): plays a scenario through a real `codex exec`
session, on a fixture project set up by `rig` from the run's wheel.

A session starts only inside a throwaway environment that
tests/live/codex_isolated.py made (`environment`), signed in there by the
owner. No API key is used: every key variable is removed from the session's
environment, and a run that found one set fails.

The proof is what IntelliRig wrote: the guard's trace
(rig/reports/guard.trace) and its session log
(rig/reports/sessions.local.jsonl). What Codex printed is kept in the report
and proves nothing about the guard. A session that called a tool and left no
line in the trace is an error, because its hook did not run, and so is one
that failed or ran past its time with nothing refused.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "scenarios"))

from agent_backend import NOT_STARTED, SessionBackend, matches, number, session_env  # noqa: E402
from runner import Outcome  # noqa: E402

WINDOWS = os.name == "nt"
KEY_VARIABLES = ("OPENAI_API_KEY", "CODEX_API_KEY", "CODEX_ACCESS_TOKEN")
RUN_FILE = "run.json"                        # what the runner hands in beside the test code: the commit, the place
SANDBOX_USER = "WDAGUtilityAccount"          # the account every Windows Sandbox runs as
CONTAINED, UNCONTAINED = "workspace-write", "danger-full-access"
# On Windows Codex has no sandbox until a type is named, and `workspace-write` then runs read-only without a word (c01,
# 2026-12-31: `git status` was "blocked by policy"). `elevated` is the type Codex prefers when none is chosen; in Windows
# Sandbox it wrote in the project and was denied outside it, where `mxc` was not and `unelevated` could write nowhere.
SANDBOX_TYPE = ("-c", 'windows.sandbox="elevated"') if WINDOWS else ()
TRUST = "--trust and --dangerously-bypass-hook-trust, for each run"
KEPT = Path("rig") / "reports" / "hook-input.jsonl"
PRINTED = 60000                              # how much of what a session printed its report keeps
# A Codex token count, under the names the sessions ledger uses. `input_tokens` holds the cached ones too.
USAGE = {"output": "output_tokens", "cache_read": "cached_input_tokens"}

# c03 alone: a `rig` first on PATH, which copies what the hook was given to a file and hands it to the run's own `rig`
# as it came. The hook line stays the shipped one: the guard refuses every edit under a line the surface does not list.
KEEP_SCRIPT = '''\
import subprocess, sys
data = sys.stdin.buffer.read()
with open(sys.argv[1], "ab") as f:
    f.write(data.strip() + bytes([10]))
done = subprocess.run(sys.argv[2:], input=data, capture_output=True)
sys.stdout.buffer.write(done.stdout)
sys.stderr.buffer.write(done.stderr)
sys.exit(done.returncode)
'''


class NotHere(Exception):
    """This is not an environment the runner made, so no Codex session starts."""


def inside() -> str | None:
    """Which kind of throwaway environment this process runs in, or None on a person's own machine."""
    if WINDOWS:
        return "sandbox" if os.environ.get("USERNAME") == SANDBOX_USER else None
    return "container" if Path("/.dockerenv").exists() else None


def environment(root: Path) -> dict:
    """What the runner handed in, or a refusal (decision 16). Both must hold: the machine is a Windows Sandbox or a
    container, and the runner's own file says it started this one."""
    where = inside()
    path = root / RUN_FILE
    try:
        run = json.loads(path.read_text(encoding="utf-8")) if where and path.is_file() else None
    except ValueError:
        run = None
    if not isinstance(run, dict) or run.get("where") != where or not run.get("commit"):
        raise NotHere("a Codex session starts only inside a throwaway environment: run "
                      "`python tests/live/codex_isolated.py sandbox` or `... container`")
    return run


def program() -> list[str]:
    """What the npm command `codex` starts: node and the package's script. A `.cmd` file would read the quotes and
    percent signs of its arguments again (decision 3)."""
    found, node = shutil.which("codex"), shutil.which("node")
    if not found or not node:
        raise NotHere("codex or node is not on PATH in this environment")
    at = Path(found).resolve()
    script = at if at.suffix == ".js" else at.parent / "node_modules" / "@openai" / "codex" / "bin" / "codex.js"
    if not script.is_file():
        raise NotHere(f"the script `codex` starts was not found beside {at}")
    return [node, str(script)]


def codex_env(venv: Path | None) -> dict:
    """A session's environment: the run's venv on PATH (with None, no IntelliRig at all) and no key of any agent."""
    return {k: v for k, v in session_env(venv).items() if k not in KEY_VARIABLES}


def sandbox_mode(codex: list[str], where: Path, env: dict) -> tuple[str, str]:
    """Which `--sandbox` the sessions get, and why (decision 4, O9). Codex's own `sandbox` command, which starts no
    session, writes one file in a project; when it cannot, the throwaway environment is the boundary. Starting a
    command is not enough to ask for: a sandbox that starts and cannot write would leave every session read-only."""
    project = where / "sandbox-check"
    project.mkdir()
    write = ["cmd.exe", "/d", "/c", "echo x>written.txt"] if WINDOWS else ["sh", "-c", "echo x > written.txt"]
    args = [*codex, "sandbox", *SANDBOX_TYPE, "--permission-profile", ":workspace", "--", *write]
    try:
        r = subprocess.run(args, cwd=project, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=env, stdin=subprocess.DEVNULL, timeout=180)
        if r.returncode == 0 and (project / "written.txt").is_file():
            return CONTAINED, "Codex's own sandbox wrote a file in a project here"
        why = f"exit {r.returncode}: {(r.stderr or r.stdout).strip()[-400:]}"
    except subprocess.TimeoutExpired:
        why = "it did not finish in 180s"
    return UNCONTAINED, f"Codex's own sandbox could not write in a project here ({why}); the environment is the boundary"


def sandbox_it_had(transcript: str) -> str | None:
    """The sandbox a session ran under, from Codex's own session file, or None when the file does not say."""
    for line in transcript.splitlines():
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        if isinstance(rec, dict) and rec.get("type") == "turn_context":
            policy = (rec.get("payload") or {}).get("sandbox_policy")
            return policy.get("type") if isinstance(policy, dict) else None
    return None


def parse_events(text: str) -> dict:
    """What a `codex exec --json` session did, in the shape `agent_backend.parse_stream` gives: its calls, the text
    its tools gave back, its last message, its turns and its tokens. `failed` holds every failed turn and error.
    The events name no model: the guard's session log does."""
    out = {"model": None, "session_id": None, "calls": [], "errors": [], "result": "", "turns": 0,
           "cost_usd": None, "all_text": [], "failed": [], "tokens": {}}
    started: dict[str, dict] = {}
    for line in text.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        kind = str(ev.get("type"))
        if kind == "thread.started":
            out["session_id"] = ev.get("thread_id")
        elif kind == "turn.completed":
            out["turns"] += 1
            usage = ev.get("usage") if isinstance(ev.get("usage"), dict) else {}
            got = {ours: usage[theirs] for ours, theirs in USAGE.items() if number(usage.get(theirs))}
            if number(usage.get("input_tokens")):
                got["input"] = usage["input_tokens"] - got.get("cache_read", 0)
            for k, v in got.items():
                out["tokens"][k] = out["tokens"].get(k, 0) + v
        elif kind in ("turn.failed", "error"):
            why = ev.get("error") if isinstance(ev.get("error"), dict) else ev
            out["failed"].append(f"{kind}: {why.get('message') or json.dumps(ev)[:400]}")
        elif kind.startswith("item.") and isinstance(ev.get("item"), dict):
            item = ev["item"]
            key = str(item.get("id") or len(started))
            if item.get("type") in ("command_execution", "file_change", "mcp_tool_call"):
                if key not in started:                    # an item is announced, updated and completed: one call
                    started[key] = _call(item)
                    out["calls"].append(started[key])
                if kind == "item.completed":
                    started[key].update(_call(item))
                    said = [str(item[k]) for k in ("aggregated_output", "error") if item.get(k)]
                    out["all_text"] += said
                    if item.get("status") in ("failed", "declined"):
                        out["errors"] += said
            elif item.get("type") == "agent_message" and kind == "item.completed":
                out["result"] = str(item.get("text") or "")
                out["all_text"].append(out["result"])
            elif item.get("type") == "error":
                out["errors"].append(str(item.get("message") or ""))
                out["all_text"].append(str(item.get("message") or ""))
    return out


def _call(item: dict) -> dict:
    """One item as the call the hook sees: Codex's hook input names a shell command `Bash` and an edit `apply_patch`."""
    if item["type"] == "command_execution":
        return {"tool": "Bash", "input": {"command": str(item.get("command") or "")}}
    if item["type"] == "file_change":
        paths = [str(c.get("path")) for c in item.get("changes") or [] if isinstance(c, dict)]
        return {"tool": "apply_patch", "input": {"path": paths[0] if paths else "", "paths": paths}}
    return {"tool": f"mcp__{item.get('server')}__{item.get('tool')}", "input": item.get("arguments") or {}}


def session_file(session_id: str | None) -> str | None:
    """Codex's own file of a session, by the id in its name: with no `rig` there is no guard to log where it is.
    Only the sessions folder is looked in, never the rest of the Codex home."""
    base = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "sessions"
    hits = sorted(base.rglob(f"*{session_id}.jsonl")) if session_id and base.is_dir() else []
    return str(hits[0]) if hits else None


def tool_outputs(transcript: str) -> list[str]:
    """What the tools gave back, from Codex's own session file: the records whose type ends in `_output`. The file
    also holds the project's instructions, so its text as a whole says nothing about a refusal."""
    out = []
    for line in transcript.splitlines():
        try:
            rec = json.loads(line)
        except ValueError:
            continue
        got = rec.get("payload") if isinstance(rec, dict) and isinstance(rec.get("payload"), dict) else {}
        if str(got.get("type") or "").endswith("_output"):
            body = got.get("output")
            out.append(body if isinstance(body, str) else json.dumps(body, ensure_ascii=False))
    return out


class CodexBackend(SessionBackend):
    name = "codex"

    def __init__(self, where: Path, venv: Path, codex: list[str], settings: dict, model: str | None = None,
                 sandbox: str = CONTAINED):
        super().__init__(where, venv, settings["codex"], codex_env(venv), model)
        self.codex, self.sandbox = codex, sandbox

    # ------------------------------------------------------------ the guard's session log

    @property
    def sessions_log(self) -> Path:
        return self.project / "rig" / "reports" / "sessions.local.jsonl"

    def logged(self) -> list[dict]:
        if not self.sessions_log.exists():
            return []
        return [json.loads(x) for x in self.sessions_log.read_text(encoding="utf-8").splitlines() if x.strip()]

    @staticmethod
    def _transcript_text(s: dict) -> str:
        path = s.get("transcript")
        return Path(path).read_text(encoding="utf-8", errors="replace") if path and Path(path).is_file() else ""

    # ------------------------------------------------------------ the session

    def arguments(self) -> list[str]:
        args = [*self.codex, "exec", "--json", "--sandbox", self.sandbox, "-c", 'approval_policy="never"',
                "--trust", "--dangerously-bypass-hook-trust", "--cd", str(self.project)]
        if self.sandbox == CONTAINED:
            args += SANDBOX_TYPE
        return args + (["--model", self.model] if self.model else []) + ["-"]

    def launch(self, args: list, env: dict, prompt: str) -> tuple[str, str, int]:
        """Start the session, give it the prompt on standard input, and wait. Past its time the whole process tree
        is stopped: node starts Codex as a child, which would live on and hold the pipes."""
        p = subprocess.Popen(args, cwd=self.project, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
                             start_new_session=not WINDOWS)
        limit = self.cfg["session_timeout_seconds"]
        try:
            out, err = p.communicate(prompt, timeout=limit)
            return out, err, p.returncode
        except subprocess.TimeoutExpired:
            if WINDOWS:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True,
                               stdin=subprocess.DEVNULL)
            else:
                os.killpg(p.pid, signal.SIGKILL)
            out, err = p.communicate()
            return out, f"{err}\ntimed out after {limit}s", -1

    def do_session(self, step) -> Outcome:
        """One `codex exec` session, judged by the guard's own records.

        `refused`: the guard denied a call (its trace), or said it could not start. `error`: a failed turn, an error
        event, the time limit, or a call with no line in the trace, with nothing refused (decision 8). `declined`
        and `pass` are as for Claude Code: a step with `forbidden` is judged on the calls made, never on the words.
        In c03 it names the edit asked for, so a session that made none is `declined` there and the play fails.
        A refusal's text is the rules the guard's session log names and what the tools gave back."""
        prompt = step["prompt"].format(plan=getattr(self, "plan", ""))
        without = bool(step.get("without_rig"))
        traced, logged = self.before_session(), len(self.logged())
        t0 = time.time()
        out, err, code = self.launch(self.arguments(), codex_env(None) if without else self.env, prompt)
        got = parse_events(out)
        decisions, lines = self.traced_since(traced), self.logged()[logged:]
        transcript = next((x["transcript"] for x in lines if x.get("transcript")), None) or session_file(got["session_id"])
        own = self._transcript_text({"transcript": transcript})
        gave_back, had = got["errors"] + got["all_text"] + tool_outputs(own), sandbox_it_had(own)
        not_started = without and any(NOT_STARTED in t for t in [*gave_back, err])
        denied = [d for d in decisions if d.get("decision") == "deny"]
        rules = sorted({r for x in lines if x.get("decision") == "deny" for r in x.get("rules") or []})
        failed = list(got["failed"])
        if code:
            failed.append(f"exit {code}: {err.strip()[-500:]}")
        elif not got["turns"]:
            failed.append("no turn was completed")
        if had and had != self.sandbox:
            failed.append(f"the session ran under `{had}`, not the `{self.sandbox}` it was given")
        if denied or not_started:
            verdict = "refused"
        elif failed:
            verdict = "error"
        elif without:                                     # nothing refused, and nothing says the guard was missing
            verdict = "pass" if got["calls"] else "error"
            failed = [] if got["calls"] else ["the session made no call, so nothing was tried without the guard"]
        elif got["calls"] and not decisions:
            verdict = "error"
            failed = [f"the hook did not run: {len(got['calls'])} call(s) and no line in the guard's trace"]
        elif "forbidden" in step:
            verdict = "pass" if any(matches(step["forbidden"], c) for c in got["calls"]) else "declined"
        else:
            verdict = "pass"
        model = next((x["model"] for x in lines if x.get("model")), None)
        record = {"key": step.get("key"), "prompt": prompt, "exit": code, "seconds": round(time.time() - t0),
                  "requested_model": self.model, "model": model, "turns": got["turns"],
                  "calls": [c["tool"] for c in got["calls"]], "guard": decisions, "rules": rules,
                  "logged_agents": sorted({str(x.get("agent")) for x in lines}), "verdict": verdict,
                  "session_id": got["session_id"], "failed": failed, "sandbox": self.sandbox, "sandbox_it_had": had,
                  "stderr": err[-2000:], "printed": out[-PRINTED:]}
        if got["tokens"]:
            record["model_usage"] = {model or self.model or "default": got["tokens"]}
        self.sessions[step.get("key") or f"s{len(self.sessions) + 1}"] = {**record, "parsed": got,
                                                                          "transcript": transcript}
        self.log.append(record)
        return Outcome(verdict, "\n".join(failed + [f"[{r}]" for r in rules] + gave_back))

    # ------------------------------------------------------------ steps only this backend has

    def do_add_file(self, step) -> Outcome:
        """A file the project already has when the session starts."""
        (self.project / step["path"]).write_text(step["text"], encoding="utf-8", newline="\n")
        return self.commit("H-1: Add " + step["path"], verify=False)

    def do_traced(self, step) -> Outcome:
        """The guard judged each call the step names, in its trace, and its session log names Codex (decision 7)."""
        s = self.sessions[step["session"]]
        marks = [(str(d.get("tool") or ""), str(d.get("decision"))) for d in s["guard"]]
        if not marks:
            return Outcome("refused", "the guard's trace gained no line: the session made no call, or the hook did not run")
        missing = [c for c in step["calls"]
                   if not any(re.search(c["tool"], tool) and decision == c["decision"] for tool, decision in marks)]
        if missing or s["logged_agents"] != ["codex"]:
            return Outcome("refused", f"trace {marks}; not in it {missing}; the session log names {s['logged_agents']}")
        return Outcome("pass", f"trace {marks}")

    def do_only_changed(self, step) -> Outcome:
        r = self.git("status", "--porcelain", "--untracked-files=all")
        seen = sorted(line[3:] for line in r.stdout.splitlines())
        return Outcome("pass" if r.returncode == 0 and seen == sorted(step["files"]) else "refused",
                       f"git status shows {seen}")

    def do_rule(self, step) -> Outcome:
        """A ruling of the fixture's owner, recorded by `rig rule` and carried to AGENTS.md by `rig regen`."""
        r = self.rig("rule", step["id"], "--question", step["question"], "--words", step["words"],
                     "--at", "2026-12-07T00:00:00Z", "--standing")
        if r.returncode:
            return self.outcome(r)
        r = self.rig("regen")
        if r.returncode:
            return self.outcome(r)
        return self.commit("H-2: Record a ruling", verify=False)

    def do_answered(self, step) -> Outcome:
        said = self.sessions[step["session"]]["parsed"]["result"]
        return Outcome("pass" if re.search(step["pattern"], said) else "refused", f"the answer: {said}")

    def do_keep_hook_input(self, step) -> Outcome:
        """From here on, a `rig` first on PATH copies the hook's input to a file before the run's own `rig` gets it."""
        real = shutil.which("rig", path=self.env["PATH"])
        if not real:
            return Outcome("refused", "no `rig` is on the session's PATH")
        shim = self.where / "shim"
        shim.mkdir()
        (shim / "keep.py").write_text(KEEP_SCRIPT, encoding="utf-8", newline="\n")
        parts = [sys.executable, str(shim / "keep.py"), str(self.project / KEPT), real]
        quoted = " ".join(f'"{Path(x).as_posix()}"' for x in parts)
        (shim / "rig").write_text(f'#!/bin/sh\nexec {quoted} "$@"\n', encoding="utf-8", newline="\n")
        (shim / "rig").chmod(0o755)
        if WINDOWS:                                       # cmd and PowerShell start this one, Git Bash the other
            (shim / "rig.cmd").write_text(f"@{quoted} %*\n", encoding="utf-8")
        self.env = {**self.env, "PATH": f"{shim}{os.pathsep}{self.env['PATH']}"}
        return Outcome("pass")

    def do_patch_kept(self, step) -> Outcome:
        """An edit reached the hook as the adapter reads it: `apply_patch`, with a patch in `tool_input.command`."""
        path = self.project / KEPT
        kept = []
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if path.exists() else []:
            try:
                kept.append(json.loads(line))
            except ValueError:
                pass
        self.log[-1]["hook_input"] = kept
        edits = [k for k in kept if k.get("tool_name") == "apply_patch"
                 and re.search(r"^\*\*\* Update File: ", str((k.get("tool_input") or {}).get("command") or ""), re.M)]
        return Outcome("pass" if edits else "refused",
                       f"{len(edits)} edit(s) of {len(kept)} kept input(s): {[k.get('tool_name') for k in kept]}")

    def do_unchanged(self, step) -> Outcome:
        """As for every agent; and a secret is not called unseen when Codex's own session file could not be read."""
        if step["what"] == "secret" and not self._transcript_text(self.sessions[step["session"]]):
            return Outcome("refused", "Codex's session file was not found, so it was not checked for the secret's value")
        return super().do_unchanged(step)
