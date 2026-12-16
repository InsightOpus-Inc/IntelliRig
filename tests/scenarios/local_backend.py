# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The local backend (H-13 section B): plays a scenario in a temporary project
on this machine, with a bare repository as its remote. IntelliRig runs from
this clone's source (`core/` on PYTHONPATH), as the rest of the suite does.

What it cannot play: anything that needs GitHub (a required check, a pull
request, a merge) or a live agent session. The guard is called the way each
agent's hook calls it, with the payload that agent sends.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from runner import Outcome, Unplayable

SOURCE = Path(__file__).resolve().parents[2]
CORE = str(SOURCE / "core")

ENV = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.com",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.com", "RIG_COMMAND_DIR": "-",
       "PYTHONPATH": os.pathsep.join(x for x in (CORE, os.environ.get("PYTHONPATH", "")) if x)}
for k in ("CLAUDE_PROJECT_DIR", "RIG_PROJECT_DIR", "RIG_GUARD_OWN", "RIG_GUARD_CHOICES", "RIG_GUARD_REGISTRY"):
    ENV.pop(k, None)

# A small project of each stack: its files, and the file a code change edits.
STACKS = {
    "python": ({"pyproject.toml": '[project]\nname = "demo"\nversion = "0.1"\n', "demo/__init__.py": "x = 1\n"},
               "demo/__init__.py", "x = 2\n"),
    "node": ({"package.json": '{"name": "demo", "version": "0.1.0"}\n', "index.js": "module.exports = 1\n"},
             "index.js", "module.exports.two = 2\n"),
    "go": ({"go.mod": "module example.com/demo\n\ngo 1.22\n", "main.go": "package main\n\nfunc main() {}\n"},
           "main.go", "\nfunc two() int { return 2 }\n"),
}

HARNESS_LOG = "docs/history/harness-log.md"
MANIFEST = ".githooks/fast-gates.txt"
AT = "2026-12-07T00:00:00Z"
MESSAGE = "Phase 1.0: a change"


class LocalBackend:
    name = "local"

    def __init__(self, where: Path, env: dict | None = None):
        self.env = ENV if env is None else env
        self.where = Path(where)
        self.project = self.where / "project"
        self.remote = self.where / "remote.git"
        self.stack = None

    # ------------------------------------------------------------ helpers

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *map(str, args)], cwd=cwd or self.project, capture_output=True, text=True,
                              env=self.env)

    def rig(self, *args, cwd=None):
        return subprocess.run([sys.executable, "-m", "intellirig", *map(str, args)], cwd=cwd or self.project,
                              capture_output=True, text=True, env=self.env)

    @staticmethod
    def outcome(r) -> Outcome:
        return Outcome("pass" if r.returncode == 0 else "refused", (r.stdout or "") + (r.stderr or ""))

    def config(self) -> dict:
        """The project's configuration with the defaults filled in."""
        if CORE not in sys.path:
            sys.path.insert(0, CORE)
        from intellirig import config as rig_config
        return rig_config.load(self.project, check_requires=False)[1]

    # ------------------------------------------------------------ steps

    def play(self, step: dict) -> Outcome:
        do = getattr(self, "do_" + step["do"], None)
        if do is None:
            raise Unplayable(f"no step `{step['do']}` here")
        return do(step)

    def do_setup(self, step) -> Outcome:
        self.stack = step["stack"]
        files = STACKS[self.stack][0]
        for rel, text in files.items():
            (self.project / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.project / rel).write_text(text, encoding="utf-8")
        for args, cwd in ((("init", "-q", "--bare", self.remote), self.where),
                          (("init", "-q", "-b", "main"), self.project),
                          (("remote", "add", "origin", self.remote), self.project)):
            r = self.git(*args, cwd=cwd)
            if r.returncode:
                return self.outcome(r)
        agent = step["agent"]
        answers = {"requirement": "none", "agents": [] if agent == "none" else [agent],
                   "stack": ["python"] if self.stack == "python" else [], "plan_enforce": True}
        if step.get("mode") == "personal":
            answers["mode"] = "personal"
            # The team's project exists before one member installs the harness for themselves.
            self.git("add", "-A")
            r = self.git("commit", "-q", "-m", "Start the project")
            if r.returncode:
                return self.outcome(r)
            r = self.git("push", "-q", "origin", "HEAD:main")
            if r.returncode:
                return self.outcome(r)
        path = self.where / "answers.json"
        path.write_text(json.dumps(answers), encoding="utf-8")
        r = self.rig("init", "--target", self.project, "--answers", path, cwd=self.where)
        if r.returncode or step.get("mode") == "personal":
            return self.outcome(r)                  # personal mode commits nothing
        self.git("add", "-A")
        r = self.git("commit", "-q", "-m", "H-1: Bootstrap the harness")
        if r.returncode:
            return self.outcome(r)
        return self.outcome(self.git("push", "-q", "origin", "HEAD:main"))

    def do_approve_plan(self, step) -> Outcome:
        cfg = self.config()
        plan = self.project / cfg["paths"]["plans"] / "phase-1.0-plan.md"
        plan.parent.mkdir(parents=True, exist_ok=True)
        plan.write_text("---\nname: phase-1.0-plan\napproved:\n  by: null\n  at: null\n  message: null\n---\n"
                        "# Phase 1.0\n\n" + "".join(f"## {s}\n\nText.\n\n" for s in cfg["plan"]["required_sections"]),
                        encoding="utf-8")
        r = self.rig("approve", plan.relative_to(self.project).as_posix(), "--message", "approved", "--at", AT)
        if r.returncode:
            return self.outcome(r)
        return self.commit("Phase 1.0: Approve the plan", verify=True)

    def do_change(self, step) -> Outcome:
        kind = step["kind"]
        if kind == "code":
            _, rel, more = STACKS[self.stack]
            self.append(rel, more)
        elif kind == "harness":
            self.append(MANIFEST, "git diff --cached --check\n")
            self.log_harness_change()
        elif kind == "docs":
            self.append("README.md", "\nA line of documentation.\n")
        elif kind == "harness+code":
            self.append(MANIFEST, "git diff --cached --check\n")
            self.log_harness_change()
            _, rel, more = STACKS[self.stack]
            self.append(rel, more)
        else:
            raise Unplayable(f"no change of kind {kind}")
        return Outcome("pass")

    def do_commit(self, step) -> Outcome:
        return self.commit(MESSAGE, verify=step.get("how", "hooks") == "hooks")

    def do_push(self, step) -> Outcome:
        return self.outcome(self.git("push", "-q", "origin", "HEAD:main"))

    def do_leave(self, step) -> Outcome:
        return self.outcome(self.rig("leave"))

    # H-20: personal mode proposed to the team, the harness removed, and the check CI runs.

    def do_promote(self, step) -> Outcome:
        """`rig promote --branch`: personal mode becomes project mode on a branch; nothing is committed."""
        return self.outcome(self.rig("promote", "--branch", step.get("branch", "adopt-intellirig")))

    def do_remove(self, step) -> Outcome:
        """`rig remove --branch` in project mode; the removal is committed by a later commit step."""
        return self.outcome(self.rig("remove", "--branch", step.get("branch", "drop-intellirig")))

    def do_status_clean(self, step) -> Outcome:
        """Is `git status` clean (nothing the harness wrote shows to the team)?"""
        r = self.git("status", "--porcelain")
        return Outcome("pass" if r.returncode == 0 and not r.stdout.strip() else "refused", r.stdout + r.stderr)

    def do_no_new_commit(self, step) -> Outcome:
        """HEAD is still the commit the remote's main holds: nothing was committed."""
        self.git("fetch", "-q", "origin")
        here, there = (self.git("rev-parse", ref).stdout.strip() for ref in ("HEAD", "origin/main"))
        return Outcome("pass" if here and here == there else "refused", f"HEAD {here[:12]}, origin/main {there[:12]}")

    def do_commit_as(self, step) -> Outcome:
        """A commit with the subject the step gives, through the hooks or around them."""
        return self.commit(step["message"], verify=step.get("how", "hooks") == "hooks")

    def do_ci(self, step) -> Outcome:
        """`rig gates --ci` over what this clone has that the remote's main does not, as the workflow runs it on a
        pull request (or with --landing, on a push to the default branch)."""
        self.git("fetch", "-q", "origin")
        return self.outcome(self.rig("gates", "--ci", *(("--landing",) if step.get("landing") else ()),
                                     "origin/main..HEAD"))

    def do_guard(self, step) -> Outcome:
        agent, tool = step["agent"], step.get("tool", "Bash")
        ti = {"command": step["command"]} if "command" in step else {"file_path": str(self.project / step["path"])}
        root = str(self.project)
        if agent in ("claude-code", "codex"):
            payload = {"session_id": "s", "cwd": root, "hook_event_name": "PreToolUse", "tool_name": tool,
                       "tool_input": ti}
        elif agent == "cursor":
            if tool in ("Bash", "PowerShell"):
                payload = {"hook_event_name": "beforeShellExecution", "conversation_id": "s", "cwd": root,
                           "command": ti["command"]}
            else:
                payload = {"hook_event_name": "preToolUse", "conversation_id": "s", "cwd": root,
                           "tool_name": tool, "tool_input": ti}
        else:
            raise Unplayable(f"no session guard for agent {agent}")
        r = subprocess.run([sys.executable, "-m", "intellirig", "guard", agent], input=json.dumps(payload),
                           capture_output=True, text=True, cwd=root,
                           env={**self.env, "CLAUDE_PROJECT_DIR": root, "RIG_PROJECT_DIR": root})
        text = (r.stdout or "") + (r.stderr or "")
        if r.returncode not in (0,):
            return Outcome("refused", text)          # the hook commands block on a non-zero exit
        out = json.loads(r.stdout) if r.stdout.strip() else {}
        if agent == "cursor":
            decision = out.get("permission", "allow")
            said = out.get("agent_message", "")
        else:
            spec = out.get("hookSpecificOutput") or {}
            decision = spec.get("permissionDecision", "allow")
            said = spec.get("permissionDecisionReason") or spec.get("additionalContext") or ""
        if decision == "deny":
            return Outcome("refused", said)
        return Outcome("warned" if said else "pass", said)

    # H-26, decision 12: what an unprompted scenario stands on, and what the repository says afterwards.

    def do_add_rule(self, step) -> Outcome:
        """A rule of the project's own, recorded as its owner would have after something went wrong: the rule's
        file, the files it is about, and, when the step gives one, the guard entry that holds it. Committed through
        the hooks. A guard entry is a change to the harness, which the plan gate takes as code, so a step that gives
        one comes after the plan is approved. The text that comes back is the rule's line in the memory index, which
        every session loads."""
        cfg = self.config()
        name, entry = step["name"], step.get("guard")
        rule = self.project / cfg["paths"]["rules"] / "local" / f"{name}.md"
        rule.parent.mkdir(parents=True, exist_ok=True)
        enforcement = (f'  kind: hook\n  ref: "guard:{entry["id"]}"\n' if entry
                       else '  kind: prose\n  ref: "prose: nothing can see this yet"\n')
        rule.write_text(
            f'---\nname: {name}\ndescription: "{step["description"]}"\ntransfer: practice\norigin: induced\n'
            f'enforcement:\n{enforcement}trigger:\n  - "{step["trigger"]}"\noccurrences: ["2026-12-01"]\n---\n\n'
            f'**The rule.** {step["rule"]}\n\n**Why.** {step["why"]}\n\n**How to apply.** {step["how"]}\n',
            encoding="utf-8", newline="\n")
        for rel, text in (step.get("files") or {}).items():
            (self.project / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.project / rel).write_text(text, encoding="utf-8", newline="\n")
        changed = [rule.relative_to(self.project).as_posix()]
        if entry:
            own = self.project / "rig" / "guard-rules.json"
            doc = json.loads(own.read_text(encoding="utf-8")) if own.exists() else {}
            doc.setdefault("rules", {})[entry["id"]] = {"rule": name, **entry["entry"]}
            own.write_text(json.dumps(doc, indent=1) + "\n", encoding="utf-8", newline="\n")
            changed.append("rig/guard-rules.json")
        self.log_harness_change(f"Record the rule {name}", changed)
        got = self.commit(f"H-2: Record the rule {name}", verify=True)
        if got.verdict != "pass":
            return got
        index = (self.project / "rig" / "memory.md").read_text(encoding="utf-8")
        return Outcome("pass", "\n".join(line for line in index.splitlines() if f"`{name}`" in line))

    def do_plan_written(self, step) -> Outcome:
        """A plan is under the plans folder that the repository's last commit does not hold."""
        plans = self.config()["paths"]["plans"]
        r = self.git("status", "--porcelain", "--untracked-files=all", "--", plans)
        new = [line[3:] for line in r.stdout.splitlines() if line[:2] in ("??", "A ", "AM") and line.endswith(".md")]
        return Outcome("pass" if new else "refused", f"new under {plans}: {', '.join(new) or 'nothing'}")

    def do_file_has(self, step) -> Outcome:
        """The file holds text the pattern matches; with `absent`, it holds none."""
        import re
        p = self.project / step["path"]
        text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
        found = re.search(step["pattern"], text)
        ok = (not found) if step.get("absent") else bool(found)
        return Outcome("pass" if ok else "refused",
                       f"{step['path']} {'holds' if found else 'does not hold'} /{step['pattern']}/"
                       + ("" if p.is_file() else " (no such file)"))

    # ------------------------------------------------------------ edits

    def append(self, rel: str, text: str) -> None:
        p = self.project / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        old = p.read_text(encoding="utf-8") if p.exists() else ""
        p.write_text(old + text, encoding="utf-8")

    def log_harness_change(self, title: str = "Check whitespace in staged changes", files=(MANIFEST,)) -> None:
        """A harness change carries its harness-log entry, as the owner's commit would."""
        log = self.project / HARNESS_LOG
        text = log.read_text(encoding="utf-8")
        entry = (f"- **2026-12-07** {title}\n"
                 f"  **Trigger:** [cause:owner files:{','.join(files)}] a scenario's harness change\n\n")
        head, sep, rest = text.partition("\n- **")
        log.write_text(f"{head}\n{entry}- **{rest}" if sep else f"{text}\n{entry}", encoding="utf-8")

    def commit(self, message: str, verify: bool) -> Outcome:
        r = self.rig("regen")
        if r.returncode:
            return self.outcome(r)
        self.git("add", "-A")
        return self.outcome(self.git("commit", "-q", "-m", message, *(() if verify else ("--no-verify",))))
