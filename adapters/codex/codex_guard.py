# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Session guard for Codex: a PreToolUse hook that reuses the shared guard.

Codex's hook contract is close to the one the Claude Code guard was written
for, so this file is a translator. It turns a Codex tool call into the shape
`rig_guard.py` already checks, and turns the verdict into what Codex accepts.
The rules, the registry (`guard-rules.json`) and the lint are the same files.

What is translated

  Bash          passed through; the command is in `tool_input.command`
  apply_patch   Codex edits files with a patch, and the patch is in
                `tool_input.command`. Each file the patch touches is checked
                as an edit to that path, with the lines it adds as the new text
  mcp__s__t     passed through
  anything else passed through under its own name

What Codex's contract does not allow, and what this does about it

  * `permissionDecision: "ask"` is not supported, and an unsupported output
    lets the call run. A `warn` entry is therefore delivered as
    `additionalContext`: the call proceeds and the model sees the reason. An
    `ask` entry is delivered as a deny whose reason says that the person runs
    the command, or confirms it in words first (H-20, decision 1). An `ask`
    entry that holds `cannot_ask: "warn"` is delivered as a warning instead
    (H-29, decision 17): a reminder is never made a refusal here.
  * An allowed call prints nothing. An explicit "allow" is never sent, so the
    guard cannot wave a call past Codex's own approval prompts.
  * A hook that errors or times out can let the call run. The guard itself
    answers `deny` whenever it cannot decide, and the hook command in
    hooks.json exits 2 when the guard cannot start at all, which blocks. A
    hook that Codex never runs is outside both: see the README on trust.
  * Proof that the owner typed a plan's approval is read from an agent's
    session transcripts, and the layout of Codex's is not handled here. The
    `plan_approved` check is skipped, and a code edit under an enforced plan
    carries a note saying so. The commit gate (`intellirig.plan_gate`) still holds
    code without an approved plan.

Contract read from the Codex hooks documentation on 2026-11-28 and again on
2026-12-31, and seen in live sessions of codex-cli 0.174.0 that day (H-41). The
second reading added `commandWindows`: Codex starts a hook in PowerShell on
Windows, so hooks.json holds a line of its own for it. The guard imports only the standard library and its sibling `rig_guard.py`.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rig_guard                                          # noqa: E402

RIG = {
    "scope": "harness", "block": "session", "role": "hook", "fires": ["tool-call"], "reads": ["guard-rules"],
    "summary": "Codex PreToolUse hook: translates a Codex tool call for the shared guard and its verdict back",
}

SKIPPED = ("plan_approved",)
ASK_IN_WORDS = ("Codex cannot put this call to the person, so it is refused: ask the person to run it themselves, "
                "or to confirm it in their own words before it is tried again. ")
_FILE_OP = re.compile(r"^\*\*\* (Add|Update|Delete) File: (.+?)\s*$")
_MOVE = re.compile(r"^\*\*\* Move to: (.+?)\s*$")


def patch_files(patch: str) -> list[dict]:
    """[{op, path, added}] for every file a patch touches. `added` is the text
    of the lines the patch adds to that file."""
    out: list[dict] = []
    for line in (patch or "").splitlines():
        m = _FILE_OP.match(line)
        if m:
            out.append({"op": m.group(1).lower(), "path": m.group(2), "added": []})
            continue
        if not out:
            continue
        mv = _MOVE.match(line)
        if mv:                                            # a rename writes the destination too
            out.append({"op": "update", "path": mv.group(1), "added": out[-1]["added"]})
        elif line.startswith("+") and not line.startswith("+++"):
            out[-1]["added"].append(line[1:])
    return [{**f, "added": "\n".join(f["added"])} for f in out]


def calls(payload: dict) -> list[dict] | None:
    """The call as one or more payloads the shared guard understands. None when
    a patch names no file: what it would change cannot be seen."""
    tool = str(payload.get("tool_name") or "")
    ti = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    command = ti.get("command")
    if isinstance(command, list):
        command = " ".join(str(c) for c in command)
    if tool != "apply_patch":
        return [{**payload, "tool_input": {**ti, "command": command} if command is not None else ti}]
    files = patch_files(str(command or ""))
    if not files:
        return None
    root = Path(str(payload.get("cwd") or rig_guard.repo_root()))
    return [{**payload, "tool_name": "Write" if f["op"] == "add" else "Edit",
             "tool_input": {"file_path": str(root / f["path"]), "content": f["added"]}} for f in files]


def plan_note() -> str:
    """Say that the session-level plan check did not run, when a plan is enforced."""
    try:
        cfg = json.loads((rig_guard.repo_root() / "rig.config.json").read_text(encoding="utf-8"))
        enforced = bool((cfg.get("plan") or {}).get("enforce"))
    except (OSError, ValueError, AttributeError):
        return ""
    return ("[plan-approved-before-code] This adapter cannot prove a plan's approval from the session, so the "
            "edit is not held here. The commit gate still refuses code without an approved plan: do not edit "
            "code before the owner has approved the plan in their own words.") if enforced else ""


def evaluate(payload: dict, registry_path: Path = rig_guard.REGISTRY) -> dict | None:
    """Codex's hook output, or None for an allowed call with nothing to say."""
    translated = calls(payload)
    if translated is None:
        return rig_guard.halt("an apply_patch call names no file, so what it would change cannot be checked")
    notes: list[str] = []
    for call in translated:
        # Codex has no ask (H-29, decision 17): an entry that says to warn where an agent cannot ask is a warning.
        spec = rig_guard.evaluate(call, registry_path, skip_kinds=SKIPPED, can_ask=False,
                                  agent="codex")["hookSpecificOutput"]
        if spec["permissionDecision"] == "deny":
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                           "permissionDecisionReason": spec.get("permissionDecisionReason", "")}}
        if spec["permissionDecision"] == "ask":
            # H-20 decision 1: Codex has no ask, and lets an unsupported answer run, so an ask is a deny that says
            # how the person decides it.
            return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                           "permissionDecisionReason": ASK_IN_WORDS + spec.get("permissionDecisionReason", "")}}
        if spec.get("additionalContext"):
            notes.append(spec["additionalContext"])
    if str(payload.get("tool_name")) == "apply_patch":
        try:
            registry = rig_guard.load_registry(registry_path)
        except rig_guard.RegistryError:
            registry = {}
        if any(e["kind"] in SKIPPED for e in registry.values()) and plan_note():
            notes.append(plan_note())
    notes = list(dict.fromkeys(notes))
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": "\n".join(notes)}} if notes else None


def main() -> int:
    if os.environ.get(rig_guard.DISABLE_ENV):
        return 0
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        if not isinstance(payload, dict):
            raise ValueError("the payload is not an object")
    except Exception as e:
        print(json.dumps(rig_guard.halt(f"the hook payload could not be read ({type(e).__name__}: {e})")))
        return 0
    why = rig_guard.no_call(payload)
    if why:                                               # no tool is named: nothing to translate or to judge
        print(json.dumps(rig_guard.halt(why)))
        return 0
    try:
        out = evaluate(payload)
    except Exception as e:                                # the translator itself must fail closed
        out = rig_guard.halt(f"the Codex translator raised {type(e).__name__}: {e}")
    decision = ((out or {}).get("hookSpecificOutput") or {}).get("permissionDecision", "allow")
    rig_guard.trace(payload, {"hookSpecificOutput": {"permissionDecision": decision}})
    # H-26, decision 6: Codex documents `model` on every hook input; the line holds it when the input does.
    rig_guard.record(payload, agent="codex", event=str(payload.get("hook_event_name") or "PreToolUse"),
                     decision=decision, rules=list(rig_guard.FIRED))
    if out:
        print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
