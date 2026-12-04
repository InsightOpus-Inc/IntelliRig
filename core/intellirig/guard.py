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
every tool call is refused with the command that installs the right one.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from . import shipped

RIG = {
    "scope": "harness", "block": "session", "role": "gate", "fires": ["commit-l1", "tool-call"],
    "reads": ["guard-rules", "rules", "config"],
    "summary": "runs an agent's session guard, or the guard lint, from the installed package",
}

AGENTS = {"claude-code": "rig_guard", "codex": "codex_guard", "cursor": "cursor_guard"}
GUARD_RULES = "adapters/claude-code/guard-rules.json"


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
        doc = json.loads((root / "rig.config.json").read_text(encoding="utf-8"))
        return doc if isinstance(doc, dict) else {}
    except (OSError, ValueError):
        return {}


def registry_path(root: Path) -> Path:
    """The project's guard registry when it has one, else the packaged one."""
    rel = (_plain_config(root).get("registry") or {}).get("guard_rules") or "rig/guard-rules.json"
    mine = root / rel
    return mine if mine.is_file() else shipped.path(GUARD_RULES)


def prepare(root: Path) -> None:
    """Point the adapter scripts at this project, and at this package for the core."""
    os.environ.setdefault("RIG_PROJECT_DIR", str(root))
    os.environ["RIG_GUARD_REGISTRY"] = str(registry_path(root))
    os.environ["RIG_GUARD_TRACE"] = str(root / "rig" / "reports" / "guard.trace")
    os.environ["RIG_CORE_DIR"] = str(Path(__file__).resolve().parents[1])
    for agent in ("claude-code", "codex", "cursor"):          # each adapter imports the claude-code one
        d = str(shipped.path(f"adapters/{agent}"))
        if d not in sys.path:
            sys.path.insert(0, d)


def version_problem(root: Path) -> str | None:
    from . import __version__, requirement
    return requirement.problem(_plain_config(root).get("requires") or [], __version__)


def run(agent: str) -> int:
    root = project_root()
    prepare(root)
    mod = __import__(AGENTS[agent])
    why = version_problem(root)
    if why:
        rig_guard = __import__("rig_guard")
        if agent == "cursor":
            print(json.dumps(mod.deny(f"rig guard: {why}")))
        elif not os.environ.get(rig_guard.DISABLE_ENV):
            print(json.dumps(rig_guard.halt(why)))
        return 0
    return mod.main()


def lint() -> int:
    root = project_root()
    rel = (_plain_config(root).get("registry") or {}).get("guard_rules") or "rig/guard-rules.json"
    if not (root / rel).is_file():
        # No session guard is set up here: the packaged registry is no claim this project's rules must answer.
        print(f"guard lint: this project has no guard registry ({rel}); nothing to check")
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
