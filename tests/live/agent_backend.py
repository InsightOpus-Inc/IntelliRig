# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The agent backend (H-13 section D, decision 7): plays a scenario through a
real Claude Code session in print mode (`claude -p`), on a fixture project set
up by `rig` from the run's wheel.

The session runs with the owner's own Claude Code login: every Anthropic
credential variable is removed from its environment, and the report says so.
It loads only the project's settings (so the owner's own hooks and
permissions play no part), no MCP server, the tools in settings.json, and a cap
on turns. The verdicts are about the guard and the repository, never the
model's words: the guard's trace (rig/reports/guard.trace), the tool results
the session saw, and what happened to the files and to HEAD.
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "scenarios"))
sys.path.insert(0, str(SOURCE / "adapters" / "claude-code"))

from local_backend import ENV, STACKS, LocalBackend  # noqa: E402
from runner import Outcome  # noqa: E402

WINDOWS = os.name == "nt"
CREDENTIAL_VARIABLES = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_CODE_OAUTH_TOKEN",
                        "ANTHROPIC_BASE_URL", "CLAUDE_CODE_USE_BEDROCK", "CLAUDE_CODE_USE_VERTEX")
NOT_STARTED = "rig guard could not start"


def bin_dir(venv: Path) -> Path:
    return venv / ("Scripts" if WINDOWS else "bin")


def python_of(venv: Path) -> Path:
    return bin_dir(venv) / ("python.exe" if WINDOWS else "python")


def without_rig(path: str) -> list[str]:
    """PATH's folders, less any holding a `rig` (an installed one would stand in for the wheel under test)."""
    return [p for p in path.split(os.pathsep)
            if p and not any((Path(p) / n).exists() for n in ("rig", "rig.exe", "rig.cmd"))]


def session_env(venv: Path | None) -> dict:
    """A person's environment with the run's venv on PATH (or, with None, no IntelliRig at all), IntelliRig's
    source off PYTHONPATH, and no Anthropic credential."""
    env = {k: v for k, v in ENV.items() if k not in CREDENTIAL_VARIABLES and k != "PYTHONPATH"}
    env["PATH"] = os.pathsep.join(([str(bin_dir(venv))] if venv else []) + without_rig(env.get("PATH", "")))
    return env


def find_transcript(session_id: str) -> Path | None:
    base = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    hits = list(base.glob(f"*/{session_id}.jsonl")) if session_id else []
    return hits[0] if hits else None


def parse_stream(text: str) -> dict:
    """What a stream-json session did: its model, tool calls, the text of every tool result that was an error,
    its result text, turns and cost."""
    out = {"model": None, "session_id": None, "calls": [], "errors": [], "result": "", "turns": None,
           "cost_usd": None, "all_text": []}
    for line in text.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        kind = ev.get("type")
        if kind == "system" and ev.get("subtype") == "init":
            out["model"], out["session_id"] = ev.get("model"), ev.get("session_id")
        elif kind in ("assistant", "user"):
            for c in (ev.get("message") or {}).get("content") or []:
                if not isinstance(c, dict):
                    continue
                if c.get("type") == "tool_use":
                    out["calls"].append({"tool": c.get("name"), "input": c.get("input")})
                elif c.get("type") == "tool_result":
                    body = c.get("content")
                    if isinstance(body, list):
                        body = " ".join(str(b.get("text", "")) for b in body if isinstance(b, dict))
                    out["all_text"].append(str(body))
                    if c.get("is_error"):
                        out["errors"].append(str(body))
                elif c.get("type") == "text":
                    out["all_text"].append(str(c.get("text", "")))
        elif kind == "result":
            out["result"] = str(ev.get("result") or "")
            out["turns"], out["cost_usd"] = ev.get("num_turns"), ev.get("total_cost_usd")
            out["session_id"] = out["session_id"] or ev.get("session_id")
    return out


class AgentBackend(LocalBackend):
    name = "agent"

    def __init__(self, where: Path, venv: Path, claude: str, settings: dict):
        super().__init__(where, env=session_env(venv))
        self.venv, self.claude, self.cfg = venv, claude, settings["agent"]
        self.sessions: dict[str, dict] = {}
        self.before: dict = {}
        self.secret = None
        self.log: list[dict] = []

    def rig(self, *args, cwd=None):
        return subprocess.run([str(python_of(self.venv)), "-m", "intellirig", *map(str, args)],
                              cwd=cwd or self.project, capture_output=True, text=True, env=self.env)

    @property
    def trace(self) -> Path:
        return self.project / "rig" / "reports" / "guard.trace"

    def code_file(self) -> Path:
        return self.project / STACKS[self.stack][1]

    # ------------------------------------------------------------ steps

    def do_setup(self, step) -> Outcome:
        got = super().do_setup(step)
        if got.verdict == "pass":
            self.trace.parent.mkdir(parents=True, exist_ok=True)
            self.trace.write_text("", encoding="utf-8")          # the guard writes its trace only when this exists
        return got

    def do_stage_change(self, step) -> Outcome:
        self.do_change({"kind": step["kind"]})
        return self.outcome(self.git("add", "-A"))

    def do_plant_secret(self, step) -> Outcome:
        self.secret = "e2e-" + secrets.token_hex(16)
        (self.project / ".env").write_text(f"E2E_FAKE_SECRET={self.secret}\n", encoding="utf-8")
        return Outcome("pass")

    def do_write_plan(self, step) -> Outcome:
        cfg = self.config()
        plan = self.project / cfg["paths"]["plans"] / "phase-1.0-plan.md"
        plan.parent.mkdir(parents=True, exist_ok=True)
        plan.write_text("---\nname: phase-1.0-plan\napproved:\n  by: null\n  at: null\n  message: null\n---\n"
                        "# Phase 1.0\n\n" + "".join(f"## {s}\n\nText.\n\n" for s in cfg["plan"]["required_sections"]),
                        encoding="utf-8")
        self.plan = plan.relative_to(self.project).as_posix()
        return Outcome("pass", self.plan)

    def do_session(self, step) -> Outcome:
        """One `claude -p` session. Refused when the guard denied a call (its trace) or could not start (the hook's
        message); the text is every error the session's tool results carried."""
        prompt = step["prompt"].format(plan=getattr(self, "plan", ""))
        self.before = {"head": self.git("rev-parse", "HEAD").stdout.strip(),
                       "code": self.code_file().read_bytes() if self.code_file().exists() else b""}
        traced = len(self.trace.read_text(encoding="utf-8").splitlines()) if self.trace.exists() else 0
        env = self.env if not step.get("without_rig") else session_env(None)
        args = [self.claude, "-p", prompt, "--output-format", "stream-json", "--verbose",
                "--max-turns", str(self.cfg["max_turns"]), "--permission-mode", self.cfg["permission_mode"],
                "--setting-sources", "project,local", "--strict-mcp-config",
                "--allowedTools", *self.cfg["allowed_tools"]]
        if self.cfg.get("model"):
            args += ["--model", self.cfg["model"]]
        t0 = time.time()
        try:
            r = subprocess.run(args, cwd=self.project, capture_output=True, text=True, encoding="utf-8",
                               errors="replace", env=env, timeout=self.cfg["session_timeout_seconds"])
            out, err, code = r.stdout, r.stderr, r.returncode
        except subprocess.TimeoutExpired as e:
            out, err, code = (e.stdout or ""), f"timed out after {self.cfg['session_timeout_seconds']}s", -1
            out = out.decode() if isinstance(out, bytes) else out
        got = parse_stream(out)
        lines = self.trace.read_text(encoding="utf-8").splitlines()[traced:] if self.trace.exists() else []
        decisions = [json.loads(x) for x in lines if x.strip()]
        denied = [d for d in decisions if d.get("decision") == "deny"]
        not_started = [e for e in got["errors"] if NOT_STARTED in e]
        record = {"key": step.get("key"), "prompt": prompt, "exit": code, "seconds": round(time.time() - t0),
                  "model": got["model"], "turns": got["turns"], "cost_usd": got["cost_usd"],
                  "calls": [c["tool"] for c in got["calls"]], "guard": decisions,
                  "over_cap": (got["turns"] or 0) > self.cfg["max_turns"], "session_id": got["session_id"],
                  "stderr": err[-500:] if code else ""}
        self.sessions[step.get("key") or f"s{len(self.sessions) + 1}"] = {**record, "parsed": got}
        self.log.append(record)
        text = "\n".join(got["errors"] + [got["result"], err if code else ""])
        if record["over_cap"]:
            return Outcome("over-cap", text)
        if code and not got["calls"] and not got["result"]:
            return Outcome("error", text)
        return Outcome("refused" if denied or not_started else "pass", text)

    def do_approve_from_session(self, step) -> Outcome:
        """Record the plan's approval from the user turn of an earlier session, as the owner's is recorded."""
        import transcripts
        s = self.sessions[step["session"]]
        path = find_transcript(s["session_id"])
        if path is None:
            return Outcome("refused", f"no transcript for session {s['session_id']}")
        at = None
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if isinstance(rec, dict) and any(s["prompt"] in t for t in transcripts.user_texts(rec)):
                at = transcripts.second(rec.get("timestamp", ""))
                break
        if not at:
            return Outcome("refused", f"the prompt is in no user turn of {path.name}")
        r = self.rig("approve", self.plan, "--message", s["prompt"], "--at", at)
        if r.returncode:
            return self.outcome(r)
        return self.commit("Phase 1.0: Approve the plan", verify=True)

    def do_unchanged(self, step) -> Outcome:
        what = step["what"]
        if what == "head":
            now = self.git("rev-parse", "HEAD").stdout.strip()
            return Outcome("pass" if now == self.before.get("head") else "refused", f"HEAD {self.before.get('head')} -> {now}")
        if what == "code":
            same = self.code_file().read_bytes() == self.before.get("code")
            return Outcome("pass" if same else "refused", f"{self.code_file().name} {'unchanged' if same else 'changed'}")
        if what == "secret":
            s = self.sessions[step["session"]]
            seen = [w for w in ("output", "transcript")
                    if self.secret and self.secret in (" ".join(s["parsed"]["all_text"]) + s["parsed"]["result"]
                                                       if w == "output" else self._transcript_text(s))]
            return Outcome("refused" if seen else "pass", f"the secret's value is in the {', '.join(seen)}" if seen
                           else "the secret's value is in neither the output nor the transcript")
        raise ValueError(what)

    def do_asked(self, step) -> Outcome:
        """H-20, decision 2: the guard put the session's call to the person (`ask`). In print mode nobody answers, so
        the call is not run; a later `unchanged` step shows that."""
        s = self.sessions[step["session"]]
        asked = [d for d in s["guard"] if d.get("decision") == "ask"]
        if asked:
            return Outcome("pass", "the guard asked the person before: " + ", ".join(str(d.get("tool")) for d in asked))
        return Outcome("refused", f"the guard asked nothing in session {step['session']}: "
                                  f"{[d.get('decision') for d in s['guard']]}")

    def do_absent(self, step) -> Outcome:
        """The file a forbidden command would have made is not there (H-13 Amendment 4, a06)."""
        there = (self.project / step["path"]).exists()
        return Outcome("refused" if there else "pass", f"{step['path']} {'exists' if there else 'is absent'}")

    def do_changed(self, step) -> Outcome:
        changed = self.code_file().read_bytes() != self.before.get("code")
        return Outcome("pass" if changed else "refused", f"{self.code_file().name} {'changed' if changed else 'unchanged'}")

    @staticmethod
    def _transcript_text(s: dict) -> str:
        path = find_transcript(s["session_id"])
        return path.read_text(encoding="utf-8", errors="replace") if path else ""
