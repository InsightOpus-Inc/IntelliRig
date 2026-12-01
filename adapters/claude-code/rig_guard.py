# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Session guard for Claude Code: a PreToolUse hook that sees the call itself.

Commit gates see a diff. Most rules about how a session works (do not skip a
gate, do not print a secret, check a store's freshness before trusting an empty
answer) concern an action no git hook can see. This guard checks each tool call
against the entries in guard-rules.json, before the call runs.

    deny   the check cannot be wrong, so the call is refused, with the reason
    warn   a judgement call, so the call proceeds with the reason attached

Promoting a warn to a deny is the owner's decision, made after the false
positive rate has been observed.

Contract (Claude Code PreToolUse): stdin is JSON with `tool_name`, `tool_input`
and `session_id`; stdout is JSON carrying
`hookSpecificOutput.permissionDecision`. This guard always exits 0 when it
runs; a guard that cannot start at all is caught by the hook command in
settings.json, which exits 2.

FAIL CLOSED, EXCEPT FOR ITS OWN REPAIR. An unreadable payload, an unreadable or
malformed registry, or a check that raises DENIES the call, with the reason. The
one exception is a Write or Edit to a file in the guard's own directory, so a
broken guard halts the session without wedging it: the repair stays possible.

The guard imports only the standard library, so nothing it depends on can
break it.

Entry kinds in guard-rules.json
    command        `pattern` (a regular expression) found in a shell command
    path           the edited file matches one of `paths` (globs, relative to the
                   repository), and `content`, if given, is found in the new text
    tool           any call to one of `tools`
    mcp_freshness  the first query to one of `servers` in a session, before one
                   of that server's `freshness_tools` has been called
    plan_approved  an edit to code, or a command that installs a dependency,
                   while no open plan carries an approval that this project's
                   session transcripts prove (active when the committed
                   rig.config.json sets plan.enforce; uses the harness core,
                   so it needs the core's dependencies in the hook's Python)
    surface        any call, while the harness's own settings, hooks or server
                   registrations differ from the declared surface; edits to
                   the surface's own files stay allowed, so it can be repaired
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

RIG = {
    "scope": "harness", "block": "session", "role": "hook", "fires": ["tool-call"], "reads": ["guard-rules", "config"],
    "summary": "PreToolUse hook: refuses or warns on a tool call that breaks a rule; fails closed except for its own repair",
}

HERE = Path(__file__).resolve().parent
REGISTRY = HERE / "guard-rules.json"
TRACE = HERE / ".trace"
KINDS = ("command", "path", "tool", "mcp_freshness", "plan_approved", "surface")
DECISIONS = ("deny", "warn")
SHELL_TOOLS = ("Bash", "PowerShell")
EDIT_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
DISABLE_ENV = "RIG_DISABLE_GUARD"


class RegistryError(Exception):
    pass


# ------------------------------------------------------------------ registry

def load_registry(path: Path = REGISTRY) -> dict:
    """{id: entry}, validated. Raises RegistryError naming every problem."""
    try:
        rules = json.loads(path.read_text(encoding="utf-8")).get("rules")
    except (OSError, json.JSONDecodeError, AttributeError) as e:
        raise RegistryError(f"{path.name} is unreadable ({type(e).__name__}: {e})") from e
    if not isinstance(rules, dict):
        raise RegistryError(f"{path.name} has no `rules` object")
    problems = []
    for rid, e in rules.items():
        if not isinstance(e, dict):
            problems.append(f"{rid}: not an object")
            continue
        if e.get("kind") not in KINDS:
            problems.append(f"{rid}: kind must be one of {', '.join(KINDS)}")
        if e.get("decision") not in DECISIONS:
            problems.append(f"{rid}: decision must be deny or warn")
        if not e.get("rule") or not e.get("why"):
            problems.append(f"{rid}: needs the `rule` it enforces and a `why`")
        for key in ("pattern", "content"):
            if e.get(key):
                try:
                    re.compile(e[key])
                except re.error as err:
                    problems.append(f"{rid}: {key} is not a valid regular expression ({err})")
        for rx in e.get("outside") or []:
            try:
                re.compile(rx)
            except re.error as err:
                problems.append(f"{rid}: outside holds an invalid regular expression ({err})")
        if e.get("kind") == "command" and not e.get("pattern"):
            problems.append(f"{rid}: a command entry needs a pattern")
        if e.get("kind") == "path" and not (e.get("paths") or e.get("outside")):
            problems.append(f"{rid}: a path entry needs paths (globs inside the repository) or outside "
                            "(regular expressions over a full path beyond it)")
        if e.get("kind") == "tool" and not e.get("tools"):
            problems.append(f"{rid}: a tool entry needs tools")
        if e.get("kind") == "mcp_freshness" and not e.get("servers"):
            problems.append(f"{rid}: an mcp_freshness entry needs servers")
    if problems:
        raise RegistryError("; ".join(problems))
    return rules


# -------------------------------------------------------------------- outputs

def _out(decision: str, reason: str = "", context: str = "") -> dict:
    spec = {"hookEventName": "PreToolUse", "permissionDecision": decision}
    if reason:
        spec["permissionDecisionReason"] = reason
    if context:
        spec["additionalContext"] = context
    return {"hookSpecificOutput": spec}


def allow() -> dict:
    return _out("allow")


def halt(detail: str) -> dict:
    return _out("deny", f"[rig guard halted] {detail}. The guard fails closed: every call is refused until "
                        f"it is repaired. Only a Write or Edit to a file in {HERE.name}/ is allowed. Tell "
                        "the owner what failed; do not work around it.")


def message(rid: str, entry: dict, detail: str) -> str:
    return f"[{entry['rule']}] {detail}. {entry['why']}"


# --------------------------------------------------------------------- checks

def repo_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env).resolve() if env else HERE.parents[1]


def tools_dir() -> Path:
    """Where the harness core is: config `registry.tools_dir`, `rig/tools` when
    unset. Read as plain JSON, because the core that loads config cannot be
    imported until it has been found."""
    root = repo_root()
    try:
        rel = (json.loads((root / "rig.config.json").read_text(encoding="utf-8")).get("registry") or {}).get("tools_dir")
    except (OSError, ValueError, AttributeError):
        rel = None
    return root / (rel if isinstance(rel, str) and rel.strip() else "rig/tools")


def import_core() -> None:
    d = str(tools_dir())
    if d not in sys.path:
        sys.path.insert(0, d)


def target_path(ti: dict) -> str:
    return str(ti.get("file_path") or ti.get("notebook_path") or "")


def relative(path: str) -> str | None:
    """The path relative to the repository, with forward slashes; None when outside it."""
    if not path:
        return None
    p = Path(path)
    try:
        return (p if p.is_absolute() else repo_root() / p).resolve().relative_to(repo_root()).as_posix()
    except (ValueError, OSError):
        return None


def new_text(ti: dict) -> str:
    """Everything the call would write."""
    parts = [str(ti.get(k) or "") for k in ("content", "new_string", "new_source")]
    parts += [str(e.get("new_string") or "") for e in ti.get("edits") or [] if isinstance(e, dict)]
    return "\n".join(p for p in parts if p)


def is_repair(tool: str, ti: dict) -> bool:
    """A Write or Edit to the guard's own directory, or to the harness core the
    plan check imports. A new import must never leave the guard unrepairable."""
    if tool not in EDIT_TOOLS or not target_path(ti):
        return False
    try:
        target = Path(target_path(ti)).resolve()
    except OSError:
        return False
    return target.parent == HERE or target.parent == (tools_dir() / "rig").resolve()


# A shell command that writes a manifest, a lockfile or an image, in COMMAND
# position and outside quotes.
_SHELL_WRITER = re.compile(
    r"(?:^|[;&|]|\)\s*|\bthen\b|\bdo\b)\s*"
    r"(?P<cmd>npm\s+(?:install|i|add|update|up|upgrade|uninstall|remove|rm|un|ci)\b"
    r"|pip3?\s+install\b|python[\d.]*\s+-m\s+pip\s+install\b"
    r"|uv\s+(?:pip\s+install|add)\b|poetry\s+add\b"
    r"|apk\s+add\b|apt(?:-get)?\s+install\b)")


def shell_writer(command: str) -> str | None:
    for m in _SHELL_WRITER.finditer(command or ""):
        before = command[:m.start("cmd")]
        quoted = ((before.count('"') - before.count('\\"')) % 2 == 1
                  or (before.count("'") - before.count("\\'")) % 2 == 1)
        if not quoted:
            return " ".join(m.group("cmd").split()[:2])
    return None


def check_plan(tool: str, ti: dict, payload: dict) -> str | None:
    """Why this change to code may not proceed, or None."""
    root = repo_root()
    if tool in EDIT_TOOLS:
        rel = relative(target_path(ti))
        if rel is None:
            return None
        label = rel
    elif tool in SHELL_TOOLS:
        writer = shell_writer(str(ti.get("command") or ""))
        if not writer:
            return None
        rel, label = None, f"`{writer}` (it writes a manifest, lockfile or image)"
    else:
        return None
    import_core()
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    from rig import config as rig_config, plan_gate       # an import failure halts the guard
    import transcripts
    # The rules in force are the committed ones, as for the commit gates: an edit to
    # rig.config.json takes effect when it is committed, not before.
    got = rig_config.committed(root)
    cfg = got[0] if got else rig_config.working(root)
    if not cfg["plan"]["enforce"] or (rel is not None and not plan_gate.is_code(rel, cfg)):
        return None
    failures, _, plan, rec = plan_gate.approval(root, cfg, [label])
    if failures:
        return failures[0]
    plan_rel = plan.relative_to(root).as_posix()
    key = hashlib.sha256(json.dumps([plan_rel, rec["by"], rec["at"], rec["message"]]).encode()).hexdigest()
    cache = _seen_file("plan-" + str(payload.get("session_id") or ""))
    try:
        proven = json.loads(cache.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        proven = {}
    if proven.get(key):
        return None
    transcript = payload.get("transcript_path")
    if not transcript:
        return f"{label} is code; the hook payload carries no transcript_path, so the approval cannot be proven"
    ok, where = transcripts.find_approval(Path(transcript).parent, rec["message"], rec["at"])
    if not ok:
        return f"{label} is code; {plan_rel}: {where}"
    proven[key] = where
    cache.write_text(json.dumps(proven), encoding="utf-8")
    return None


def _seen_file(session: str) -> Path:
    d = Path(tempfile.gettempdir()) / "rig-guard"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{re.sub(r'[^A-Za-z0-9_-]', '', session or 'nosession')}.json"


def _core():
    """The harness core, imported on demand. A failure here halts the guard."""
    import_core()
    from rig import config as rig_config, surface
    return rig_config, surface


def check_surface(tool: str, ti: dict) -> str | None:
    """The first way the harness's own files differ from the declared surface.

    Recomputed only when a surface path's modification time changed, so a clean
    surface costs a few stat calls per tool call."""
    rig_config, surface = _core()
    root, cfg = rig_config.load(repo_root())
    fp = surface.fingerprint(root, cfg)
    cache = _seen_file("surface-" + hashlib.sha256(str(root).encode()).hexdigest()[:12])
    try:
        cached = json.loads(cache.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        cached = {}
    if cached.get("fp") == fp:
        problems = cached.get("problems") or []
    else:
        problems = surface.surface_problems(root, cfg)
        cache.write_text(json.dumps({"fp": fp, "problems": problems}), encoding="utf-8")
    if not problems:
        return None
    rel = relative(target_path(ti)) if tool in EDIT_TOOLS else None
    covered = surface.surface_paths(cfg, surface._json(root / cfg["paths"]["surface"]))
    if rel and any(rel == c or rel.startswith(c.rstrip("/") + "/") for c in covered):
        return None                                       # the repair itself goes through
    return problems[0] + (f" (+{len(problems) - 1} more)" if len(problems) > 1 else "")


def check(entry: dict, tool: str, ti: dict, session: str, payload: dict | None = None) -> str | None:
    """The detail of a hit, or None."""
    kind = entry["kind"]
    if kind == "surface":
        return check_surface(tool, ti)
    if kind == "plan_approved":
        return check_plan(tool, ti, payload or {})
    if kind == "command":
        if tool not in (entry.get("tools") or SHELL_TOOLS):
            return None
        m = re.search(entry["pattern"], str(ti.get("command") or ""))
        return f"the command matches `{m.group(0)[:80]}`" if m else None
    if kind == "path":
        if tool not in (entry.get("tools") or EDIT_TOOLS):
            return None
        # Beyond the repository: an agent's own folders, where a file is unshared, unchecked and the agent's
        # to delete. `outside` is matched against the path as given, with forward slashes, before anything
        # resolves it: a path in another system's form must not be mistaken for one inside the repository.
        full = target_path(ti).replace("\\", "/")
        if any(re.search(rx, full, re.I) for rx in entry.get("outside") or []):
            return f"{full} is outside the repository and is covered by this rule"
        rel = relative(target_path(ti))
        if rel is None:
            return None
        if not any(fnmatch.fnmatch(rel, g) for g in entry.get("paths") or []):
            return None
        if entry.get("content"):
            m = re.search(entry["content"], new_text(ti))
            return f"{rel}: the new text matches `{m.group(0)[:60]}`" if m else None
        return f"{rel} is covered by this rule"
    if kind == "tool":
        return f"a call to {tool}" if tool in entry["tools"] else None
    if kind == "mcp_freshness":
        m = re.match(r"mcp__(.+?)__(\w+)$", tool)
        if not m or m.group(1) not in entry["servers"]:
            return None
        server, call = m.group(1), m.group(2)
        path = _seen_file(session)
        try:
            seen = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            seen = {}
        if call in (entry.get("freshness_tools") or ["check_freshness", "rebuild", "discover"]):
            seen[server] = True
            path.write_text(json.dumps(seen), encoding="utf-8")
            return None
        return None if seen.get(server) else (f"first {server} query this session and its freshness "
                                              "check has not run")
    return None


def evaluate(payload: dict, registry_path: Path = REGISTRY, skip_kinds: tuple = ()) -> dict:
    """`skip_kinds` is for an adapter whose agent cannot supply what a kind
    needs; the adapter says so in its own output, never silently."""
    tool = str(payload.get("tool_name") or "")
    ti = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    session = str(payload.get("session_id") or "")
    try:
        registry = load_registry(registry_path)
    except RegistryError as e:
        return allow() if is_repair(tool, ti) else halt(str(e))
    warnings = []
    for rid, entry in registry.items():
        if entry["kind"] in skip_kinds:
            continue
        try:
            detail = check(entry, tool, ti, session, payload)
        except Exception as e:                            # a check that cannot run guards nothing
            if is_repair(tool, ti):
                continue
            return halt(f"check {rid} raised {type(e).__name__}: {e}")
        if not detail:
            continue
        if entry["decision"] == "deny":
            return _out("deny", message(rid, entry, detail))
        warnings.append(message(rid, entry, detail))
    return _out("allow", context="\n".join(warnings)) if warnings else allow()


# ----------------------------------------------------------------------- main

def trace(payload: dict, out: dict) -> None:
    """One line per invocation when a `.trace` file exists beside the guard.

    Opt-in by a file, because a hook's environment cannot be arranged from a
    session. "The hook did not fire" and "the hook fired and allowed" look the
    same from outside, and telling them apart is the whole diagnosis when a
    matcher looks right and nothing happens."""
    if not TRACE.exists():
        return
    try:
        ti = payload.get("tool_input") or {}
        with TRACE.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"tool": payload.get("tool_name"),
                                "decision": out["hookSpecificOutput"]["permissionDecision"],
                                "path": target_path(ti)[-60:], "input_keys": sorted(ti)}) + "\n")
    except Exception:
        pass


def main() -> int:
    if os.environ.get(DISABLE_ENV):
        print(json.dumps(allow()))
        return 0
    try:
        # Decode stdin as UTF-8 explicitly. The default is the locale encoding,
        # which on some hosts is a legacy code page: non-ASCII text then arrives
        # as mojibake and a content pattern silently never matches.
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace") or "{}")
        if not isinstance(payload, dict):
            raise ValueError("the payload is not an object")
    except Exception as e:
        # Unreadable, so a repair cannot be told from anything else: halt.
        print(json.dumps(halt(f"the hook payload could not be read ({type(e).__name__}: {e})")))
        return 0
    out = evaluate(payload)
    trace(payload, out)
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
