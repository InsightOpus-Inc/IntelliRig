# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The session guard, run from the installed package.

    rig guard claude-code     # a PreToolUse hook: the payload on stdin, the decision on stdout
    rig guard codex
    rig guard cursor
    rig guard lint            # a commit gate: the guard's registry and the rule files agree

A project's agent settings hold only this command line. The guard's code is
the package's, never a file in the project's tree, where the agent it judges
could edit it and a commit would spread the edit to the team. What the guard
reads is the project's: its `rig.config.json`, its rules, and its own guard
registry (`registry.guard_rules`, `rig/guard-rules.json`) when it has one,
the packaged registry when it does not. Its trace, when switched on, goes to
the project's local reports.

When the running IntelliRig does not meet the version the project requires,
every tool call is refused with the command that installs the right one. When
the project requires an older version than the one running, `rig update
--dry-run` and `rig update` (or `python -m intellirig update`) are allowed,
since they are what brings the project up to it.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from . import shipped

RIG = {
    "scope": "harness", "block": "session", "role": "gate", "fires": ["commit-l1", "tool-call"],
    "reads": ["guard-rules", "rules", "config"],
    "summary": "runs an agent's session guard, or the guard lint, from the installed package",
}

AGENTS = {"claude-code": "rig_guard", "codex": "codex_guard", "cursor": "cursor_guard"}
GUARD_RULES = "seeds/guard/rules.json"            # the shipped entries, a seed (H-12)


def project_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return Path(env).resolve()
    from . import config as rig_config
    try:
        return rig_config.find_root(Path.cwd())
    except rig_config.ConfigError:
        return Path.cwd().resolve()


def _plain_config(root: Path) -> dict:
    """rig.config.json as plain JSON: read before the guard runs, so a config the core refuses still has a guard."""
    try:
        path = root / "rig.config.json"
        if path.is_file():
            text = path.read_text(encoding="utf-8")
        else:                                     # deleted in the working tree only: HEAD's is in force (H-20)
            import subprocess
            r = subprocess.run(["git", "-C", str(root), "show", "HEAD:rig.config.json"], capture_output=True,
                               timeout=5, stdin=subprocess.DEVNULL)
            text = r.stdout.decode("utf-8", "replace") if r.returncode == 0 else "{}"
        doc = json.loads(text)
        return doc if isinstance(doc, dict) else {}
    except (OSError, ValueError, Exception):
        return {}


def own_path(root: Path) -> Path:
    """The project's own guard entries (`registry.guard_rules`): data the project owns."""
    return root / ((_plain_config(root).get("registry") or {}).get("guard_rules") or "rig/guard-rules.json")


def seed_registry(root: Path) -> Path | None:
    """The guard entries of the project's seeds, when it imported them (read in place in a dev seed)."""
    for s in _plain_config(root).get("seeds") or []:
        if isinstance(s, dict) and s.get("source"):
            d = str(s["dev"]).rstrip("/") if s.get("dev") else f"rig/seeds/{s['source']}"
            if (root / d / "guard" / "rules.json").is_file():
                return root / d / "guard" / "rules.json"
    return None


def registry_path(root: Path) -> Path:
    """Where the guard reads its entries: the imported seed's, with the project's own merged on top by the guard;
    the project's own alone when it imported none; else the packaged seed."""
    mine = own_path(root)
    return seed_registry(root) or (mine if mine.is_file() else shipped.path(GUARD_RULES))


def set_up(root: Path) -> bool:
    """Is a session guard set up here: seed guard entries imported, or entries of the project's own."""
    return seed_registry(root) is not None or own_path(root).is_file()


def _adapter():
    d = str(shipped.path("adapters/claude-code"))
    if d not in sys.path:
        sys.path.insert(0, d)
    return __import__("rig_guard")


def entries(root: Path) -> dict:
    """The guard entries in force here, as the guard assembles them: {} when no guard is set up. Raises the
    guard's RegistryError when they cannot be read."""
    if not set_up(root):
        return {}
    return _adapter().assemble(registry_path(root), own_path(root), root / "rig" / "seed-choices.json")


def prepare(root: Path) -> None:
    """Point the adapter scripts at this project, and at this package for the core."""
    os.environ.setdefault("RIG_PROJECT_DIR", str(root))
    os.environ["RIG_GUARD_REGISTRY"] = str(registry_path(root))
    os.environ["RIG_GUARD_OWN"] = str(own_path(root))
    os.environ["RIG_GUARD_CHOICES"] = str(root / "rig" / "seed-choices.json")
    os.environ["RIG_GUARD_TRACE"] = str(root / "rig" / "reports" / "guard.trace")
    os.environ["RIG_GUARD_SESSIONS"] = str(root / "rig" / "reports" / "sessions.local.jsonl")   # H-26, decision 3
    os.environ["RIG_CORE_DIR"] = str(Path(__file__).resolve().parents[1])
    for agent in ("claude-code", "codex", "cursor"):          # each adapter imports the claude-code one
        d = str(shipped.path(f"adapters/{agent}"))
        if d not in sys.path:
            sys.path.insert(0, d)


def version_problem(root: Path) -> str | None:
    from . import __version__, requirement
    return requirement.problem(_plain_config(root).get("requires") or [], __version__)


# The calls that bring a project requiring an older IntelliRig up to the running one (H-12, Amendment 5).
# H-30, decision 3: `--to <version>` beside `--dry-run`, in either order; a version is digits and dots, so nothing
# can ride along after it. The update itself still refuses a version that is not the one running.
UPDATE_CALL = re.compile(r"^\s*(?:rig|(?:python3?|py)(?:\.exe)?\s+-m\s+intellirig)\s+update"
                         r"(?:\s+(?:--dry-run|--to(?:\s+|=)=*v?\d[\w.+-]*)){0,2}\s*$")


def _calls(agent: str, mod, payload: dict) -> list[dict]:
    """The calls a payload makes, in the shape the shared guard reads."""
    if agent == "claude-code":
        return [payload]
    if agent == "codex":
        return list(mod.calls(payload) or [])
    call, _ = mod.translate(payload)
    return [call] if call else []


def update_call(agent: str, mod, payload: dict) -> bool:
    calls = _calls(agent, mod, payload)
    return bool(calls) and all(c.get("tool_name") in ("Bash", "PowerShell")
                               and UPDATE_CALL.match(str((c.get("tool_input") or {}).get("command") or ""))
                               for c in calls)


def run(agent: str) -> int:
    root = project_root()
    from . import personal
    if not personal.present(root):                       # H-20, decision 13: nothing here to guard
        if agent == "cursor":
            print(json.dumps({"permission": "allow"}))
        print(f"rig guard: {personal.NOT_SET_UP}", file=sys.stderr)
        return 0
    prepare(root)
    mod = __import__(AGENTS[agent])
    why = version_problem(root)
    if why:
        from . import __version__, requirement
        try:
            payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
        except Exception:                                  # an unreadable payload is refused, as below
            payload = None
        # An event that is recorded and never judged (H-26, decision 3) is told nothing: what a hook prints at a
        # session's start or before a compaction is read as context, not as a refusal.
        if isinstance(payload, dict) and payload.get("hook_event_name") in __import__("rig_guard").RECORDED_EVENTS:
            return 0
        if requirement.behind(_plain_config(root).get("requires") or [], __version__):
            try:
                allowed = isinstance(payload, dict) and update_call(agent, mod, payload)
            except Exception:
                allowed = False
            if allowed:
                if agent == "cursor":
                    print(json.dumps({"permission": "allow"}))
                return 0
            why = (f"this project requires an older IntelliRig than {__version__}, the one running. Run "
                   "`rig update --dry-run`, show the owner what it would change, then run `rig update`: until "
                   "then those are the only calls allowed. Or, if the owner does not want the update, install "
                   "the version the project requires: " + ", ".join(
                       f'pip install "{r.replace(" ", "")}"'
                       for r in requirement.package_requirements(_plain_config(root).get("requires") or [])))
        rig_guard = __import__("rig_guard")
        if agent == "cursor":
            print(json.dumps(mod.deny(f"rig guard: {why}")))
        elif not os.environ.get(rig_guard.DISABLE_ENV):
            print(json.dumps(rig_guard.halt(why)))
        return 0
    return mod.main()


def lint() -> int:
    root = project_root()
    if not set_up(root):
        # No session guard is set up here: the packaged registry is no claim this project's rules must answer.
        print("guard lint: this project imported no guard entries and has none of its own; nothing to check")
        return 0
    prepare(root)
    import guard_lint
    return guard_lint.main()


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["lint"]:
        return lint()
    if len(argv) != 1 or argv[0] not in AGENTS:
        print(f"usage: rig guard <{'|'.join(AGENTS)}>   or   rig guard lint", file=sys.stderr)
        return 2
    return run(argv[0])


if __name__ == "__main__":
    sys.exit(main())
