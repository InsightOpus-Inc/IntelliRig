# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Session guard for Cursor: its hooks, translated for the shared guard.

Cursor runs a command before a shell command, before an MCP call and before a
tool call. This file turns each of those into the shape `rig_guard.py` checks,
and turns the verdict into what Cursor accepts. The rules, the registry
(`guard-rules.json`) and the lint are the same files the other adapters use.

  beforeShellExecution   the command, checked as a shell command
  beforeMCPExecution     the server and tool, checked as an MCP call
  preToolUse (Write)     the file being written, checked as an edit

  deny    {"permission": "deny"} with the reason for the person and the agent
  warn    {"permission": "ask"} before a shell command or an MCP call, where
          Cursor enforces it. Before a file write Cursor accepts "ask" and does
          not enforce it, so a warning there is delivered to the agent as a
          message and the write proceeds
  ask     {"permission": "ask"} before a shell command or an MCP call. Before
          a file write it is refused, unless the entry holds
          `cannot_ask: "warn"`: that one is delivered as a warning (H-29)
  allow   {"permission": "allow"}. Something must be printed: the hooks are
          registered with failClosed, under which empty output blocks

The hooks are registered with `failClosed: true`, so a guard that crashes,
times out or cannot start blocks the action.

What is not documented, and what this does about it: Cursor's documentation
gives the input of a Shell tool call and not of a Write. The path and the new
text are looked for under the key names in PATH_KEYS and TEXT_KEYS. A Write
whose path cannot be found is REFUSED, with the key names that were present,
so a wrong guess shows up at the first edit and never as a rule quietly not
applied.

Proof that the owner typed a plan's approval is read from an agent's session
transcripts, and Cursor's are not handled. The `plan_approved` check is
skipped and a write under an enforced plan carries a note. The commit gate
still holds code without an approved plan.

Contract read from Cursor's hooks documentation on 2026-11-29.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rig_guard                                          # noqa: E402

RIG = {
    "scope": "harness", "block": "session", "role": "hook", "fires": ["tool-call"], "reads": ["guard-rules"],
    "summary": "Cursor hooks: translates a shell command, an MCP call or a file write for the shared guard",
}

SKIPPED = ("plan_approved",)
PATH_KEYS = ("file_path", "path", "target_file", "filePath", "filename")
TEXT_KEYS = ("content", "contents", "new_string", "text", "code_edit", "new_content")
ASK_ENFORCED = ("beforeShellExecution", "beforeMCPExecution")


def as_dict(value) -> dict:
    """A tool's arguments, which may arrive as an object or as JSON text."""
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        try:
            parsed = json.loads(value)
            return parsed if isinstance(parsed, dict) else {}
        except ValueError:
            return {}
    return {}


def translate(payload: dict) -> tuple[dict | None, str]:
    """(a payload the shared guard understands, why not). (None, "") means the
    call is one this guard does not check."""
    event = str(payload.get("hook_event_name") or "")
    base = {"session_id": str(payload.get("conversation_id") or ""), "cwd": payload.get("cwd")}
    if event == "beforeShellExecution":
        return {**base, "tool_name": "Bash", "tool_input": {"command": str(payload.get("command") or "")}}, ""
    if event == "beforeMCPExecution":
        tool, server = str(payload.get("tool_name") or ""), str(payload.get("mcp_server_name") or "")
        name = tool if tool.startswith("mcp__") else f"mcp__{server}__{tool}"
        return {**base, "tool_name": name, "tool_input": as_dict(payload.get("tool_input"))}, ""
    if event == "preToolUse":
        tool, ti = str(payload.get("tool_name") or ""), as_dict(payload.get("tool_input"))
        if tool != "Write":
            return None, ""                               # shell and MCP calls arrive through their own hooks
        path = next((str(ti[k]) for k in PATH_KEYS if ti.get(k)), "")
        if not path:
            return None, (f"a Write call carries no path this guard recognises (it has: "
                          f"{', '.join(sorted(ti)) or 'no fields'}). Add the right name to PATH_KEYS in "
                          f"{HERE.name}/cursor_guard.py")
        parts = [str(ti[k]) for k in TEXT_KEYS if ti.get(k)]
        parts += [str(e.get("new_string") or "") for e in ti.get("edits") or [] if isinstance(e, dict)]
        root = Path(str(payload.get("cwd") or rig_guard.repo_root()))
        full = path if Path(path).is_absolute() else str(root / path)
        return {**base, "tool_name": "Edit", "tool_input": {"file_path": full, "content": "\n".join(parts)}}, ""
    return None, f"the guard was called for an event it does not handle: {event or 'none named'}"


def plan_note(registry_path: Path) -> str:
    try:
        cfg = json.loads((rig_guard.repo_root() / "rig.config.json").read_text(encoding="utf-8"))
        registry = rig_guard.load_registry(registry_path)
    except (OSError, ValueError, rig_guard.RegistryError):
        return ""
    if not (cfg.get("plan") or {}).get("enforce") or not any(e["kind"] in SKIPPED for e in registry.values()):
        return ""
    return ("[plan-approved-before-code] This adapter cannot prove a plan's approval from the session, so the "
            "write is not held here. The commit gate still refuses code without an approved plan: do not edit "
            "code before the owner has approved the plan in their own words.")


def deny(reason: str) -> dict:
    return {"permission": "deny", "user_message": reason, "agent_message": reason}


def evaluate(payload: dict, registry_path: Path = rig_guard.REGISTRY) -> dict:
    event = str(payload.get("hook_event_name") or "")
    call, why = translate(payload)
    if call is None:
        return deny(rig_guard.halt(why)["hookSpecificOutput"]["permissionDecisionReason"]) if why else {"permission": "allow"}
    # Cursor asks before a shell command or an MCP call, and not before a file write (H-29, decision 17).
    spec = rig_guard.evaluate(call, registry_path, skip_kinds=SKIPPED, can_ask=event in ASK_ENFORCED,
                              agent="cursor")["hookSpecificOutput"]
    if spec["permissionDecision"] == "deny":
        return deny(spec.get("permissionDecisionReason", ""))
    if spec["permissionDecision"] == "ask":
        # H-20 decision 1: Cursor asks for shell and MCP calls; where it cannot ask, the call is refused and the
        # reason says how the person decides it.
        text = "\n".join(n for n in (spec.get("permissionDecisionReason", ""), spec.get("additionalContext", "")) if n)
        if event in ASK_ENFORCED:
            return {"permission": "ask", "user_message": text, "agent_message": text}
        return deny("Cursor cannot put this call to the person here, so it is refused: ask the person to make it, "
                    "or to confirm it in their own words first. " + text)
    notes = [n for n in (spec.get("additionalContext", ""), plan_note(registry_path) if event == "preToolUse" else "") if n]
    if not notes:
        return {"permission": "allow"}
    text = "\n".join(notes)
    if event in ASK_ENFORCED and spec.get("additionalContext"):
        return {"permission": "ask", "user_message": text, "agent_message": text}
    return {"permission": "allow", "agent_message": text}


def main() -> int:
    if os.environ.get(rig_guard.DISABLE_ENV):
        print(json.dumps({"permission": "allow"}))
        return 0
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
        if not isinstance(payload, dict):
            raise ValueError("the payload is not an object")
        out = evaluate(payload)
    except Exception as e:                                # the translator itself must fail closed
        payload = {}
        out = deny(rig_guard.halt(f"the Cursor guard could not decide ({type(e).__name__}: {e})")
                   ["hookSpecificOutput"]["permissionDecisionReason"])
    rig_guard.trace({"tool_name": payload.get("hook_event_name"), "tool_input": {}},
                    {"hookSpecificOutput": {"permissionDecision": out["permission"]}})
    if payload:
        # H-26, decision 6: Cursor documents `model` and `cursor_version` on every agent hook input, and names the
        # session `conversation_id`.
        rig_guard.record(payload, agent="cursor", event=str(payload.get("hook_event_name") or ""),
                         decision=out["permission"], rules=list(rig_guard.FIRED),
                         session_id=str(payload.get("conversation_id") or ""),
                         agent_version=payload.get("cursor_version"))
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
