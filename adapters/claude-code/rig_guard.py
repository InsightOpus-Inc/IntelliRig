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
A defect anywhere else in the guard's own code is answered the same way (H-26
Amendment 1): `main` catches it, lets that repair through and refuses every
other call.

The guard imports only the standard library, so nothing it depends on can
break it.

Entry kinds in guard-rules.json
    command        `pattern` (a regular expression) found in a shell command.
                   `{paths}` in the pattern stands for a file name matching one
                   of the entry's `basenames` and none of its `except` (globs)
    path           the edited file matches one of `paths` (globs, relative to the
                   repository), and `content`, if given, is found in the new text;
                   or its file name matches `basenames` and not `except`, inside
                   the repository or not (for Grep, also a `glob` aimed at such
                   files)
    hooks_path     a shell command that sets core.hooksPath to anything but the
                   directory of the committed config's gates manifest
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
    unasked_publish a call to a tool whose name matches one of `tools` (regular
                   expressions), or a shell command matching `commands`, when
                   the person's last message does not match one of `asked`:
                   an agent's own publish or upload tool runs only when the
                   owner asked in that turn (H-17, decision 12). With no
                   transcript to read, it is not proven that they asked
    open_claim     the Stop hook, not a tool call: a final message matching one
                   of `phrases`, in a turn where no tool call matched one of
                   `lookups`, is refused once (Claude Code Stop: `decision:
                   block` with a `reason`; allowed when `stop_hook_active`)
    guard_loads    a Write, Edit or MultiEdit that would leave a Python file in
                   the guard's own directory unable to compile. The resulting
                   text is compiled and never run; an Edit whose old text is not
                   in the file is left to the tool (H-26 Amendment 1)
    script_check   a shell call that runs a script, or holds a recursive delete,
                   in the entry's `language` (shell or powershell), on which the
                   harness's script check has a finding (H-27). The finding's
                   tier decides, whatever the entry's `decision`: refused, put
                   to the person, or allowed with the findings attached. A
                   Write, Edit or MultiEdit of a script gets its findings as a
                   warning and is never refused. Uses the harness core,
                   ShellCheck and PowerShell; a script is read, never run
    session_boundary a Write, Edit, MultiEdit or NotebookEdit that would create
                   a plan (a `*.md` directly in the plans folder, not README.md)
                   in a session whose marker in the local session log says it
                   closed a unit, with no cleared or new context since (H-29).
                   It reads the edit tools only, never a file in a folder under
                   the plans folder, and it answers nothing when the log or the
                   config cannot be read: it is a reminder, and never halts

An entry whose decision is `ask` may hold `cannot_ask: "warn"`: an agent that
cannot put the call to the person then delivers it as a warning, where without
it the call is refused (H-29, decision 17).
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import warnings
from pathlib import Path

RIG = {
    "scope": "harness", "block": "session", "role": "hook", "fires": ["tool-call", "turn-end"],
    "reads": ["guard-rules", "config", "transcripts"],
    "summary": "PreToolUse hook: refuses or warns on a tool call that breaks a rule; fails closed except for its own "
               "repair. Stop hook: refuses once a final message that calls a decision open with no rulings lookup",
}

HERE = Path(__file__).resolve().parent
# Run as `rig guard <agent>`, the package sets these: the project's own registry (data in its tree, or the
# packaged one), and a trace file under the project's local reports, never inside the installed package.
# The shipped entries are a seed: `seeds/guard/rules.json` beside `adapters/`, in this repository and in the
# package's shipped data alike.
REGISTRY = Path(os.environ.get("RIG_GUARD_REGISTRY") or HERE.parent.parent / "seeds" / "guard" / "rules.json")
TRACE = Path(os.environ.get("RIG_GUARD_TRACE") or HERE / ".trace")
OWN_ENV, CHOICES_ENV = "RIG_GUARD_OWN", "RIG_GUARD_CHOICES"
KINDS = ("command", "path", "tool", "mcp_freshness", "plan_approved", "surface", "hooks_path", "open_claim",
         "unasked_publish", "heredoc_escape", "guard_loads", "script_check", "session_boundary")
DECISIONS = ("deny", "warn", "ask")
CANNOT_ASK = ("warn", "deny")                            # what an agent that cannot ask does with an asking entry
SHELL_TOOLS = ("Bash", "PowerShell")
EDIT_TOOLS = ("Write", "Edit", "MultiEdit", "NotebookEdit")
LOAD_TOOLS = ("Write", "Edit", "MultiEdit")              # the calls `guard_loads` can work out the result of
DISABLE_ENV = "RIG_DISABLE_GUARD"
SESSIONS_ENV = "RIG_GUARD_SESSIONS"
# Hook events with no call to judge (H-26, decision 3): the guard allows them and prints nothing, here and in
# `rig guard` while the versions differ. Each is written to the session log but those in UNWRITTEN_EVENTS.
RECORDED_EVENTS = ("SessionStart", "PostCompact", "PreCompact")
# A compaction is recorded when it has completed, at `PostCompact` (H-29, Amendment 1). A setup whose settings still
# register `PreCompact`, as 0.20.0 to 0.22.0 wrote them, is answered with nothing and is not counted a second time.
UNWRITTEN_EVENTS = ("PreCompact",)
# The rules behind the last decision `evaluate` made, for the session log: a deny's rule, or every ask's.
FIRED: list[str] = []
# The plan the last call would have created in a session that had closed a unit, for the session log (H-29).
BOUNDARY: list[str] = []
# The local session log, as the ledger writes it (intellirig.sessions WRITTEN and FRESH; a test holds them equal).
WRITTEN_EVENT = "Written"
FRESH_SOURCES = ("clear", "startup")                     # a SessionStart of these sources begins a new context


class RegistryError(Exception):
    pass


# ------------------------------------------------------------------ registry

def own_path() -> Path:
    """The project's own entries (D-H-4-24): added to the seed's, replacing one by id, or switching one off."""
    return Path(os.environ.get(OWN_ENV) or repo_root() / "rig" / "guard-rules.json")


def choices_path() -> Path:
    """The project's choices about its seeds: rules declined or not yet accepted, and guard entries held."""
    return Path(os.environ.get(CHOICES_ENV) or repo_root() / "rig" / "seed-choices.json")


def _read_rules(path: Path) -> dict:
    try:
        rules = json.loads(path.read_text(encoding="utf-8")).get("rules")
    except (OSError, json.JSONDecodeError, AttributeError) as e:
        raise RegistryError(f"{path.name} is unreadable ({type(e).__name__}: {e})") from e
    if not isinstance(rules, dict):
        raise RegistryError(f"{path.name} has no `rules` object")
    return rules


def assemble(path: Path = REGISTRY, own: Path | None = None, choices: Path | None = None) -> dict:
    """The entries in force: the seed's, less those of a rule or entry the project declined or has not accepted,
    a held entry at the version the owner kept, then the project's own on top. An own entry with an id the seed
    uses replaces it; `{"off": true, "reason": "..."}` switches it off (H-12: D-H-4-24, decisions 4, 15, 17).
    A registry that is itself the project's file (the layout before seeds) is read as it is."""
    rules = dict(_read_rules(path))
    own = own_path() if own is None else own
    if own.resolve() == path.resolve():
        return rules
    choices = choices_path() if choices is None else choices
    chosen = {}
    if choices.is_file():
        try:
            chosen = json.loads(choices.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            raise RegistryError(f"{choices.name} is unreadable ({type(e).__name__}: {e})") from e
    out = {str(k) for part in ("declined", "proposed") for k in (chosen.get(part) or {})}
    for key, held in (chosen.get("held") or {}).items():
        rid = str(key).removeprefix("guard:")
        copy = path.parent / "held" / f"{rid}@{(held or {}).get('keep')}.json"
        try:
            rules[rid] = json.loads(copy.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            raise RegistryError(f"the held entry {rid} is unreadable ({copy.name}: {type(e).__name__})") from e
    rules = {rid: e for rid, e in rules.items()
             if f"guard:{rid}" not in out and not (isinstance(e, dict) and e.get("rule") in out)}
    if own.is_file():
        for rid, e in _read_rules(own).items():
            if isinstance(e, dict) and e.get("off"):
                if not str(e.get("reason") or "").strip():
                    raise RegistryError(f"{own.name}: {rid} is switched off with no reason")
                rules.pop(rid, None)
            else:
                rules[rid] = e
    return rules


def load_registry(path: Path = REGISTRY) -> dict:
    """{id: entry} in force (see `assemble`), validated. Raises RegistryError naming every problem."""
    rules = assemble(path)
    problems = []
    for rid, e in rules.items():
        if not isinstance(e, dict):
            problems.append(f"{rid}: not an object")
            continue
        if e.get("kind") not in KINDS:
            problems.append(f"{rid}: kind must be one of {', '.join(KINDS)}")
        if e.get("decision") not in DECISIONS:
            problems.append(f"{rid}: decision must be deny, warn or ask")
        if not e.get("rule") or not e.get("why"):
            problems.append(f"{rid}: needs the `rule` it enforces and a `why`")
        if "cannot_ask" in e and e["cannot_ask"] not in CANNOT_ASK:
            problems.append(f"{rid}: cannot_ask must be warn or deny (what an agent that cannot ask the person does "
                            "with this entry)")
        for key in ("pattern", "content"):
            if e.get(key):
                try:
                    re.compile(pattern_of(e) if key == "pattern" else e[key])
                except re.error as err:
                    problems.append(f"{rid}: {key} is not a valid regular expression ({err})")
        if "{paths}" in str(e.get("pattern") or "") and not e.get("basenames"):
            problems.append(f"{rid}: the pattern uses {{paths}}, so the entry needs basenames")
        for rx in e.get("outside") or []:
            try:
                re.compile(rx)
            except re.error as err:
                problems.append(f"{rid}: outside holds an invalid regular expression ({err})")
        if e.get("kind") == "command" and not e.get("pattern"):
            problems.append(f"{rid}: a command entry needs a pattern")
        if e.get("kind") == "heredoc_escape" and not e.get("content"):
            problems.append(f"{rid}: a heredoc_escape entry needs content (what counts as an escape in the body)")
        if e.get("kind") == "script_check" and e.get("language") not in ("shell", "powershell"):
            problems.append(f"{rid}: a script_check entry needs a language of shell or powershell")
        if e.get("kind") == "path" and not (e.get("paths") or e.get("outside") or e.get("basenames")):
            problems.append(f"{rid}: a path entry needs paths (globs inside the repository), basenames (file "
                            "names, anywhere) or outside (regular expressions over a full path beyond it)")
        if e.get("kind") == "tool" and not e.get("tools"):
            problems.append(f"{rid}: a tool entry needs tools")
        if e.get("kind") == "mcp_freshness" and not e.get("servers"):
            problems.append(f"{rid}: an mcp_freshness entry needs servers")
        if e.get("kind") == "unasked_publish":
            if not (e.get("tools") or e.get("commands")) or not e.get("asked"):
                problems.append(f"{rid}: an unasked_publish entry needs tools or commands, and asked "
                                "(regular expressions)")
            for rx in list(e.get("tools") or []) + list(e.get("commands") or []) + list(e.get("asked") or []):
                try:
                    re.compile(rx)
                except re.error as err:
                    problems.append(f"{rid}: {rx!r} is not a valid regular expression ({err})")
        if e.get("kind") == "open_claim":
            if not e.get("phrases") or not e.get("lookups"):
                problems.append(f"{rid}: an open_claim entry needs phrases and lookups (regular expressions)")
            for rx in list(e.get("phrases") or []) + list(e.get("lookups") or []):
                try:
                    re.compile(rx)
                except re.error as err:
                    problems.append(f"{rid}: {rx!r} is not a valid regular expression ({err})")
    if problems:
        raise RegistryError("; ".join(problems))
    return rules


# A file name in a shell command: it starts the string or follows a space, a
# separator, a quote, `=` or `(`, and ends at the end, a space, a quote or a separator.
_NAME_START = r"(?:^|(?<=[\s/\\\"'=(]))"
_NAME_END = r"(?=$|[\s|;&\"')>,])"


def _glob_rx(glob: str) -> str:
    return "".join("[\\w.-]*" if c == "*" else "[\\w.-]" if c == "?" else re.escape(c) for c in glob)


# A rig command in a shell command (H-28, decisions 1 to 3). `{rig:tool|tool}` in an entry's pattern stands for
# every way of starting one of those tools, and only where a command starts, so a search or a message that
# holds the words is not a command (D-H-20-11).
#   where: the start of the string, or after `;`, `&`, `|`, `(`, `{`, `$(`, a backtick or a line break;
#   before it, any number of: an assignment, `env`, `command`, `exec`, `nohup`, `time`, `sudo`, a shell keyword,
#     `uv run`, `uvx`, `pipx run`, each with its options;
#   then: the installed command (`rig`, `intellirig`, with `.exe`, `.cmd` or `.bat`, behind any path); or an
#     interpreter with `-m intellirig <tool>` or `-m intellirig.<tool>`; or an interpreter with the source
#     folder (`core/intellirig`, or its `__main__.py`). A path in quotes may hold a space, and an interpreter
#     option may take its value as the next word (`-X utf8`, `-W ignore`).
RIG_PLACEHOLDER = re.compile(r"\{rig:([a-z0-9_-]+(?:\|[a-z0-9_-]+)*)\}")
_WORD = r"[^\s|;&]+"
# Each of these reads a command one way only, so a long command that is no rig command is given up at once:
# an option's name does not begin with a third `-`, and its value is neither an option nor a prefix word.
_PREFIX_WORDS = r"env|command|exec|nohup|time|sudo|then|do|else|uv|uvx|pipx"
_OPTIONS = rf"(?:\s+-{{1,2}}(?!-)[\w-]+(?:={_WORD}|\s+(?!-)(?!(?:{_PREFIX_WORDS})\s){_WORD})?)*"
_CMD_AT = r"(?:^|[;&|({`\n]|\$\()\s*"
_CMD_PREFIX = (r"(?:(?:[A-Za-z_][A-Za-z0-9_]*=(?:\"[^\"]*\"|'[^']*'|[^\s|;&]*)|env|command|exec|nohup|time|sudo"
               rf"|then|do|else|uv\s+(?:tool\s+)?run{_OPTIONS}|uvx{_OPTIONS}|pipx\s+run{_OPTIONS})\s+)*")


def _behind_a_path(name: str, sep: str = r"[/\\]") -> str:
    """`name` alone or behind a path. In quotes the path may hold a space."""
    return (rf"(?:\"(?:[^\"\n]*{sep})?{name}\"|'(?:[^'\n]*{sep})?{name}'"
            rf"|[\"']?(?:[^\s\"'|;&]*{sep})?{name}[\"']?)")


_PYTHON = (_behind_a_path(r"(?i:python[\d.]*|py)(?i:\.exe)?")
           + rf"(?:\s+-(?:[XW]\s+{_WORD}|(?![XW]\s)(?!m(?:\s|$)){_WORD}(?:\s+(?!-){_WORD}(?=\s+-))?))*")
_RIG_EXE = _behind_a_path(r"(?i:(?:intelli)?rig(?:\.exe|\.cmd|\.bat)?)")
_RIG_SOURCE = _behind_a_path(r"(?i:intellirig)(?:[/\\]__main__\.py|[/\\])?", sep="")


def rig_rx(names: str) -> str:
    """Every way to start one of the rig tools in `names` (`a|b`), at a command position."""
    tool = rf"(?:{names})(?![\w.-])"
    return (rf"(?:{_CMD_AT}{_CMD_PREFIX}(?:{_RIG_EXE}\s+{tool}"
            rf"|{_PYTHON}\s+-m\s+intellirig(?:\s+|\.){tool}"
            rf"|{_PYTHON}\s+{_RIG_SOURCE}\s+{tool}))")


def pattern_of(entry: dict) -> str:
    """The entry's pattern, with `{rig:tool|tool}` expanded to every way of starting those rig tools, and
    `{paths}` expanded from its basenames and except."""
    pattern = RIG_PLACEHOLDER.sub(lambda m: rig_rx(m.group(1)), str(entry.get("pattern") or ""))
    if "{paths}" not in pattern:
        return pattern
    names = "|".join(_glob_rx(g) for g in entry.get("basenames") or []) or "(?!)"
    excepts = "|".join(_glob_rx(g) for g in entry.get("except") or [])
    not_excepted = f"(?!(?:{excepts}){_NAME_END})" if excepts else ""
    return pattern.replace("{paths}", f"(?i:{_NAME_START}{not_excepted}(?:{names}){_NAME_END})")


def _name_matches(name: str, entry: dict) -> bool:
    name = name.lower()
    return (any(fnmatch.fnmatchcase(name, g.lower()) for g in entry.get("basenames") or [])
            and not any(fnmatch.fnmatchcase(name, g.lower()) for g in entry.get("except") or []))


# A glob that matches files like these is aimed at everything, not at secrets.
_ORDINARY = ("x.py", "x.txt", "x.md", "x.json", "x.yml", "x.yaml", "x.js", "x.ts", "x.toml", "x.cfg", "x.ini")


def _glob_aims_at(glob: str, entry: dict) -> bool:
    last = re.split(r"[/\\]", glob)[-1]
    if not last or any(fnmatch.fnmatchcase(o, last) for o in _ORDINARY):
        return False
    samples = [g.replace("*", "x").replace("?", "x") for g in entry.get("basenames") or []]
    return any(fnmatch.fnmatchcase(s.lower(), last.lower()) for s in samples if _name_matches(s, entry))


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


def no_call(payload: dict) -> str | None:
    """Why a payload cannot be judged as a call, or None when it can (H-40, decisions 1 and 2).

    A payload holds a call when `tool_name` is non-empty text. One that does not was let through with nothing
    judged: an agent sending its own field names (`toolName`), or an empty object, reached the allow at the end
    of `evaluate`. The sentence names the fields that arrived, so the person can see whose contract it is. The
    field is read by its key, never searched for in the text: a command that holds the word is no tool name."""
    name = payload.get("tool_name")
    if isinstance(name, str) and name.strip():
        return None
    fields = sorted(str(k)[:40] for k in payload)
    shown = ", ".join(fields[:20]) + (f" and {len(fields) - 20} more" if len(fields) > 20 else "")
    return ("the hook payload names no tool in `tool_name`, so there is no call to judge (it holds: "
            f"{shown or 'no fields'})")


def message(rid: str, entry: dict, detail: str) -> str:
    return f"[{entry['rule']}] {detail}. {entry['why']}"


# --------------------------------------------------------------------- checks

def repo_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR") or os.environ.get("RIG_PROJECT_DIR")
    return Path(env).resolve() if env else HERE.parents[1]


def tools_dir() -> Path:
    """Where the harness core is: config `registry.tools_dir`, `rig/tools` when
    unset. Read as plain JSON, because the core that loads config cannot be
    imported until it has been found. Run by the installed package, the core is
    that package (RIG_CORE_DIR), never code in the project's tree."""
    if os.environ.get("RIG_CORE_DIR"):
        return Path(os.environ["RIG_CORE_DIR"])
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
    """The file a call acts on. Grep names it in `path`."""
    return str(ti.get("file_path") or ti.get("notebook_path") or ti.get("path") or "")


def relative(path: str) -> str | None:
    """The path relative to the repository, with forward slashes; None when outside it."""
    if not path:
        return None
    p = Path(path)
    try:
        return (p if p.is_absolute() else repo_root() / p).resolve().relative_to(repo_root()).as_posix()
    except (ValueError, OSError):
        return None


# A heredoc's opening (`<<TAG`, `<<-'TAG'`, `<<"TAG"`), and a redirect or tee target on the line that opens it.
_HEREDOC = re.compile(r"<<-?[ \t]*(['\"]?)([A-Za-z_][\w-]*)\1")
_HEREDOC_TARGET = re.compile(r"(?:(?<![<>])>{1,2}\|?|\btee(?:[ \t]+-\S+)*)[ \t]*(['\"]?)([^\s'\";&|<>]+)\1")


def check_heredoc_escape(command: str, escape: str) -> str | None:
    """A heredoc whose body holds a backslash escape, unless the line opening it writes it outside the repository
    (`write-escapes-with-the-file-tool-not-a-heredoc`, D-H-11-4). A heredoc fed to an interpreter writes wherever
    its script says, so it counts as writing here."""
    for m in _HEREDOC.finditer(command):
        start = command.find("\n", m.end())
        if start < 0:
            continue
        opening = command[command.rfind("\n", 0, m.start()) + 1:start]
        rest = command[start + 1:]
        end = re.search(rf"^[ \t]*{re.escape(m.group(2))}[ \t]*$", rest, re.M)
        body = rest[:end.start()] if end else rest
        hit = re.search(escape, body)
        if not hit:
            continue
        target = _HEREDOC_TARGET.search(opening)
        if target and relative(target.group(2)) is None:
            continue
        return f"a heredoc ({m.group(2)}) carries `{hit.group(0)}` in its body"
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
    return (target.parent == HERE or target.parent == (tools_dir() / "intellirig").resolve()
            or target in (REGISTRY.resolve(), own_path().resolve(), choices_path().resolve()))


def resulting_text(tool: str, ti: dict, current: str) -> str | None:
    """The text a Write, Edit or MultiEdit would leave in a file that now holds `current`. None when an edit's old
    text is not in the file: the tool refuses that call itself."""
    if tool == "Write":
        return str(ti.get("content") or "")
    text = current.replace("\r\n", "\n")
    for e in ([ti] if tool == "Edit" else ti.get("edits") or []):
        if not isinstance(e, dict):
            return None
        old = str(e.get("old_string") or "").replace("\r\n", "\n")
        new = str(e.get("new_string") or "").replace("\r\n", "\n")
        if not old:
            if text:                                      # an empty old text only ever creates a file
                return None
            text = new
        elif old not in text:
            return None
        else:
            text = text.replace(old, new) if e.get("replace_all") else text.replace(old, new, 1)
    return text


def check_guard_loads(tool: str, ti: dict) -> str | None:
    """A Write, Edit or MultiEdit that would leave a Python file in the guard's own directory unable to compile
    (`a-change-the-guard-judges-by-leaves-every-repair-open`, H-26 Amendment 1): a guard that does not compile
    cannot start, and the hook command then blocks every call, its repair included. The resulting text is compiled
    and never run."""
    if tool not in LOAD_TOOLS or not target_path(ti):
        return None
    try:
        target = Path(target_path(ti)).resolve()
    except OSError:
        return None
    if target.parent != HERE or target.suffix != ".py":
        return None
    current = ""
    if tool != "Write":
        try:
            current = target.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None                                   # nothing to apply the edit to: the tool's to refuse
    text = resulting_text(tool, ti, current)
    if text is None:
        return None
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            compile(text, target.name, "exec", dont_inherit=True)
    except (SyntaxError, ValueError, OverflowError, RecursionError) as e:
        line = getattr(e, "lineno", None)
        what = getattr(e, "msg", None) or str(e) or type(e).__name__
        return f"{target.name} would not compile after this call ({f'line {line}: ' if line else ''}{what})"
    return None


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


# Seeds are fixed (H-12, decision 3): a project's imported seeds are an exact copy of what was published, and
# only `rig seeds import`, `update` and `remove` write there. Built into the guard, not an entry, so a project
# that imported no guard entries still has its seeds kept.
SEEDS_DIR = "rig/seeds/"
_SEED_PATH = r"[\"']?[^\s\"'|;&<>]*?\brig[/\\]seeds(?:[/\\]|(?=[\s\"'|;&)]|$))"
_SEED_SHELL = re.compile(
    r"(?:(?<![<>=-])[0-9&]?>{1,2}\|?\s*|\btee\b(?:\s+-{1,2}[\w-]+)*\s+)" + _SEED_PATH
    + r"|(?:^|[;&|(]\s*)(?:sed|perl)\s+(?:[^|;&]*\s)?-[a-zA-Z]*i[^|;&]*\s" + _SEED_PATH
    + r"|(?i:\b(?:rm|rmdir|unlink|del|erase|rd|mv|move|ren|rename|touch|truncate|chmod|Remove-Item|ri|Move-Item|"
      r"mi|Rename-Item|rni|Set-Content|sc|Add-Content|ac|Out-File|Clear-Content|New-Item|ni|git\s+rm|git\s+mv)\b)"
      r"[^|;&]*?\s" + _SEED_PATH
    + r"|(?i:\b(?:cp|copy|Copy-Item|cpi)\b)[^|;&]*\s" + _SEED_PATH + r"[^\s|;&]*[\"']?\s*(?:$|[|;&)])")


def seed_write(tool: str, ti: dict) -> str | None:
    """Why a call that would change an imported seed is refused, or None."""
    if tool in EDIT_TOOLS:
        rel = relative(target_path(ti))
        hit = rel if rel and rel.startswith(SEEDS_DIR) else None
    elif tool in SHELL_TOOLS:
        m = _SEED_SHELL.search(str(ti.get("command") or ""))
        hit = f"the command `{m.group(0)[:80]}`" if m else None
    else:
        return None
    if not hit:
        return None
    return (f"[seeds are fixed] {hit} would change a seed under {SEEDS_DIR}, which is kept exactly as it was "
            "published and is checked against its lock at every commit. What the project records about a seed rule "
            "(a strike, a ruling, how it is enforced) goes in its overlay, rig/rules/<name>.md; a seed it does not want "
            "is declined (rig seeds decline <name> --reason \"...\"). Only rig seeds import, update and remove write "
            f"under {SEEDS_DIR}")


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
    from intellirig import config as rig_config, plan_gate       # an import failure halts the guard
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


# `git [-c x] config [options] core.hooksPath <value>`, and the newer `git config set`.
_HOOKS_PATH_SET = re.compile(
    r"\bgit\b(?:\s+-[cC]\s+\S+)*\s+config\b(?:\s+set\b)?(?:\s+(?:--file|-f)\s+\S+|\s+--?[\w-]+)*"
    r"\s+[\"']?(?i:core\.hookspath)[\"']?\s+(?P<v>\"[^\"]*\"|'[^']*'|[^\s;&|)]+)")


def configured_hooks_dir(root: Path) -> str:
    """The directory of the gates manifest in the committed config, as `rig join`
    sets it; the working config before the first commit. Plain JSON, like
    tools_dir, so a broken core cannot hide a hooks change."""
    text = None
    try:
        r = subprocess.run(["git", "-C", str(root), "show", "HEAD:rig.config.json"], capture_output=True,
                           timeout=5, stdin=subprocess.DEVNULL)
        text = r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        text = None
    if text is None:
        try:
            text = (root / "rig.config.json").read_text(encoding="utf-8")
        except OSError:
            text = "{}"
    try:
        doc = json.loads(text)
        manifest = (doc.get("paths") or {}).get("gates_manifest")
        in_tree = bool((doc.get("registry") or {}).get("tools_dir"))
    except (ValueError, AttributeError):
        manifest, in_tree = None, True
    if os.environ.get("RIG_CORE_DIR") and not in_tree:
        return ".git/hooks"                               # installed as a package: rig join writes git's own hooks
    if not isinstance(manifest, str) or not manifest.strip():
        manifest = ".githooks/fast-gates.txt"
    return manifest.rsplit("/", 1)[0] if "/" in manifest else "."


def check_hooks_path(command: str) -> str | None:
    """Why this command moves the hooks somewhere they were not configured, or None."""
    root = repo_root()
    for m in _HOOKS_PATH_SET.finditer(command or ""):
        value = m.group("v").strip("\"'")
        want = configured_hooks_dir(root)
        p = Path(value)
        try:
            same = (p if p.is_absolute() else root / p).resolve() == (root / want).resolve()
        except OSError:
            same = False
        if not same:
            return f"the command sets core.hooksPath to `{value}`; this project's hooks are in `{want}`"
    return None


def _seen_dir() -> Path:
    """The folder the guard keeps what it has seen in: `rig-guard/` under the machine's temporary folder.

    A temporary folder that is the project's root, or under it, is not used (H-40, decision 8). Python gives the
    working directory when no temporary folder can be written, and the cache then sat in the project, untracked:
    seen in a sandbox whose only writable folder was the project. The cache then goes under the project's local
    reports, which a project ignores and where the session log already is. In every other case nothing changes."""
    temp = Path(tempfile.gettempdir()).resolve()
    root = repo_root().resolve()
    if temp == root or root in temp.parents:
        return root / "rig" / "reports" / "guard-cache"
    return temp / "rig-guard"


def _seen_file(session: str) -> Path:
    d = _seen_dir()
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{re.sub(r'[^A-Za-z0-9_-]', '', session or 'nosession')}.json"


def _core():
    """The harness core, imported on demand. A failure here halts the guard."""
    import_core()
    from intellirig import config as rig_config, surface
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


SCRIPTS_SEEN = "script_check:refused"


def check_script(entry: dict, tool: str, ti: dict, session: str, payload: dict) -> tuple[str, str] | None:
    """(decision, detail) when the harness's script check has a finding on a shell call or on a script being
    written, or None (H-27). The decision is the finding's, `deny`, `ask` or `warn`, whatever the entry says. A
    second-tier finding refused once is remembered for the session, so the same file run again with it is put to
    the person. A write is never refused, and a write that cannot be checked gets a warning: no repair is blocked
    by this kind. Nothing of a script is run."""
    language = entry["language"]
    if tool in LOAD_TOOLS:
        name = target_path(ti)
        if not name:
            return None
        try:
            current = "" if tool == "Write" else Path(name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None                                   # nothing to apply the edit to: the tool's to refuse
        text = resulting_text(tool, ti, current)
        if text is None:
            return None
        try:
            import_core()
            from intellirig import config as rig_config, script_check
            if script_check.language_of(Path(name).name, text.encode("utf-8")) != language:
                return None
            note = script_check.judge_write(name, text, rig_config.load(repo_root())[1])
        except Exception as e:                            # a check that cannot run never refuses a write
            return "warn", f"{Path(name).name} was not checked as a script ({type(e).__name__}: {e})"
        return ("warn", note) if note else None
    if tool not in (entry.get("tools") or SHELL_TOOLS):
        return None
    command = str(ti.get("command") or "")
    import_core()
    from intellirig import config as rig_config, script_check
    if not script_check.needs_check(command):
        return None                                       # nothing to read: no child process is started
    root, cfg = rig_config.load(repo_root())
    path = _seen_file(session)
    try:
        seen = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        seen = {}
    if not isinstance(seen, dict):
        seen = {}
    cwd = str(payload.get("cwd") or "") or str(root)
    verdict = script_check.judge_call(command, tool, Path(cwd), root, cfg, language, seen.get(SCRIPTS_SEEN) or [])
    if verdict["refused"]:
        seen[SCRIPTS_SEEN] = list(seen.get(SCRIPTS_SEEN) or []) + verdict["refused"]
        path.write_text(json.dumps(seen), encoding="utf-8")
    if not verdict["decision"]:
        return None
    return verdict["decision"], verdict["detail"]


def session_name(session_id: str) -> str:
    """A session as the local log names it: by a hash, never by its id. The writer of a log row and every reader
    of one name a session through this."""
    return hashlib.sha256(session_id.encode("utf-8")).hexdigest()[:16] if session_id else ""


def closed_units(agent: str, session_id: str) -> dict | None:
    """This agent's marker for this session in the local log, when it says the session closed a unit and no cleared
    or new context was logged for the session after it (H-29, decision 14). None for a session with no id, no
    marker, or one that closed nothing. Raises when the log cannot be read or holds a line that is no JSON object;
    the one caller answers nothing then."""
    name = session_name(session_id)
    if not name:
        return None
    marker = None
    for line in sessions_log().read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if str(row.get("agent") or "claude-code") != agent or row.get("session") != name:
            continue
        if row.get("event") == WRITTEN_EVENT:
            marker = row
        elif row.get("event") == "SessionStart" and row.get("source") in FRESH_SOURCES:
            marker = None                                 # the context that closed the unit is gone
    names = (marker or {}).get("closed")
    held = isinstance(names, list) and names and all(isinstance(n, str) for n in names)
    return marker if held and isinstance(marker.get("closed_at"), str) else None


def check_session_boundary(tool: str, ti: dict, session: str, agent: str) -> str | None:
    """A Write, Edit, MultiEdit or NotebookEdit that would create a plan, in a session that has already closed a
    unit (`a-new-unit-starts-in-a-new-session`; H-29, decisions 12 to 15). A plan is what the plan gate reads as
    one: a `*.md` directly in the committed config's plans folder, not README.md. An edit to a plan that exists, a
    file in a folder under the plans folder (a draft) and a file anywhere else are not this check's.

    It fails open: whatever goes wrong here (no log, a line that is no JSON, a config that cannot be read), it
    answers nothing, because it is a reminder and a session must never be locked by it."""
    try:
        if tool not in EDIT_TOOLS:
            return None
        target = target_path(ti)
        name = re.split(r"[/\\]", target.rstrip("/\\"))[-1]
        if not fnmatch.fnmatch(name, "*.md") or name.lower() == "readme.md":
            return None
        rel = relative(target)
        root = repo_root()
        if rel is None or (root / rel).exists():
            return None
        import_core()
        from intellirig import config as rig_config
        got = rig_config.committed(root)                  # the rules in force are the committed ones, as for a plan
        cfg = got[0] if got else rig_config.working(root)
        plans = str(cfg["paths"]["plans"]).replace("\\", "/").strip("/")
        if rel.rsplit("/", 1)[0] != plans:
            return None
        marker = closed_units(agent, session)             # the log is read only for a call that would create a plan
        if not marker:
            return None
        BOUNDARY[:] = [rel]
        return (f"this session closed {', '.join(marker['closed'])} with the commit of {marker['closed_at']}, and "
                f"{rel} would be a new plan")
    except Exception:
        return None


def check(entry: dict, tool: str, ti: dict, session: str, payload: dict | None = None, agent: str = "claude-code"):
    """The detail of a hit, or None. A `script_check` entry answers (decision, detail): its finding decides."""
    kind = entry["kind"]
    if kind == "session_boundary":
        return check_session_boundary(tool, ti, session, agent)
    if kind == "script_check":
        return check_script(entry, tool, ti, session, payload or {})
    if kind == "surface":
        return check_surface(tool, ti)
    if kind == "guard_loads":
        return check_guard_loads(tool, ti)
    if kind == "plan_approved":
        return check_plan(tool, ti, payload or {})
    if kind == "command":
        if tool not in (entry.get("tools") or SHELL_TOOLS):
            return None
        m = re.search(pattern_of(entry), str(ti.get("command") or ""))
        return f"the command matches `{m.group(0)[:80]}`" if m else None
    if kind == "hooks_path":
        if tool not in (entry.get("tools") or SHELL_TOOLS):
            return None
        return check_hooks_path(str(ti.get("command") or ""))
    if kind == "heredoc_escape":
        if tool not in (entry.get("tools") or SHELL_TOOLS):
            return None
        return check_heredoc_escape(str(ti.get("command") or ""), entry["content"])
    if kind == "path":
        if tool not in (entry.get("tools") or EDIT_TOOLS):
            return None
        if entry.get("basenames"):
            # By file name, wherever the file is: a key in the home folder is as secret as one in the repository.
            name = re.split(r"[/\\]", target_path(ti).rstrip("/\\"))[-1]
            if name and _name_matches(name, entry):
                return f"{name} is covered by this rule"
            glob = str(ti.get("glob") or "")
            if glob and _glob_aims_at(glob, entry):
                return f"the glob `{glob}` is aimed at files this rule covers"
            if not (entry.get("paths") or entry.get("outside")):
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
        # A name starting with ^ is a pattern (H-20): an MCP server's name is the person's choice.
        hit = any(re.search(n, tool) if str(n).startswith("^") else tool == n for n in entry["tools"])
        return f"a call to {tool}" if hit else None
    if kind == "unasked_publish":
        named = any(re.search(rx, tool) for rx in entry.get("tools") or [])
        cmd = str(ti.get("command") or "") if tool in SHELL_TOOLS else ""
        named = named or any(re.search(rx, cmd) for rx in entry.get("commands") or [] if cmd)
        if not named:
            return None
        asked = last_user_text(Path(str((payload or {}).get("transcript_path") or "")))
        if asked is not None and any(re.search(rx, asked, re.I) for rx in entry["asked"]):
            return None
        return (f"a call to {tool}, and " + ("the person's last message does not ask to publish" if asked is not None
                                             else "there is no transcript to show the person asked to publish"))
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


def evaluate(payload: dict, registry_path: Path = REGISTRY, skip_kinds: tuple = (), can_ask: bool = True,
             agent: str = "claude-code") -> dict:
    """`skip_kinds` is for an adapter whose agent cannot supply what a kind
    needs; the adapter says so in its own output, never silently.

    `can_ask` is false for an adapter whose agent cannot put this call to the
    person. An asking entry that holds `cannot_ask: "warn"` is then answered as
    a warning; every other ask stays an ask, which that adapter refuses (H-29,
    decision 17). `agent` is the adapter's name, as the session log writes it."""
    tool = str(payload.get("tool_name") or "")
    ti = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    session = str(payload.get("session_id") or "")
    del FIRED[:]
    del BOUNDARY[:]
    try:
        registry = load_registry(registry_path)
    except RegistryError as e:
        return allow() if is_repair(tool, ti) else halt(str(e))
    except Exception as e:                                # a defect in the guard's own code: still repairable
        return allow() if is_repair(tool, ti) else halt(f"loading {registry_path.name} raised "
                                                        f"{type(e).__name__}: {e}")
    fixed = seed_write(tool, ti)
    if fixed:
        return _out("deny", fixed)
    warnings, asks = [], []
    plan_asked = False                                    # a person is asked about the plan BOUNDARY names
    for rid, entry in registry.items():
        if entry["kind"] in skip_kinds:
            continue
        try:
            detail = check(entry, tool, ti, session, payload, agent)
        except Exception as e:                            # a check that cannot run guards nothing
            if is_repair(tool, ti):
                continue
            del BOUNDARY[:]
            return halt(f"check {rid} raised {type(e).__name__}: {e}")
        if not detail:
            continue
        decision = entry["decision"]
        if isinstance(detail, tuple):                     # a script_check: the finding's tier decides
            decision, detail = detail
        if decision == "ask" and not can_ask and entry.get("cannot_ask") == "warn":
            decision = "warn"                             # this agent cannot ask, and the entry says to warn there
        if decision == "deny":
            FIRED[:] = [str(entry["rule"])]
            del BOUNDARY[:]                               # refused: nobody is asked about the plan
            return _out("deny", message(rid, entry, detail))
        (asks if decision == "ask" else warnings).append(message(rid, entry, detail))
        if decision == "ask":
            FIRED.append(str(entry["rule"]))
            plan_asked = plan_asked or entry["kind"] == "session_boundary"
    if not plan_asked:
        del BOUNDARY[:]                                   # a warning asks nobody: the log row names no plan
    # H-20 decision 1: an ask puts the call to the person in the agent's own interface; a deny still wins, and the
    # warnings on the same call travel with the question.
    if asks:
        return _out("ask", "\n".join(asks), context="\n".join(warnings))
    return _out("allow", context="\n".join(warnings)) if warnings else allow()


# ----------------------------------------------------------------------- stop

def _genuine_user_turn(rec: dict) -> bool:
    """A turn the person typed: not a tool result, not an injected record."""
    if rec.get("type") != "user" or rec.get("isMeta"):
        return False
    content = (rec.get("message") or {}).get("content")
    if isinstance(content, str):
        return bool(content.strip())
    return isinstance(content, list) and any(isinstance(c, dict) and c.get("type") == "text" for c in content) \
        and not any(isinstance(c, dict) and c.get("type") == "tool_result" for c in content)


def last_user_text(transcript: Path) -> str | None:
    """The text of the person's last message, or None when the transcript cannot be read."""
    try:
        lines = transcript.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    for ln in reversed(lines):
        try:
            rec = json.loads(ln)
        except ValueError:
            continue
        if isinstance(rec, dict) and _genuine_user_turn(rec):
            content = (rec.get("message") or {}).get("content")
            if isinstance(content, str):
                return content
            return "\n".join(str(c.get("text") or "") for c in content if isinstance(c, dict) and c.get("type") == "text")
    return ""


def turn_calls(transcript: Path) -> tuple[list[str], str]:
    """(the tool calls made since the person's last message, each as `name input`; the last text the agent wrote)."""
    try:
        lines = transcript.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return [], ""
    recs = []
    for ln in lines:
        try:
            rec = json.loads(ln)
        except ValueError:
            continue
        if isinstance(rec, dict):
            recs.append(rec)
    start = max((i for i, r in enumerate(recs) if _genuine_user_turn(r)), default=-1)
    calls, said = [], ""
    for rec in recs[start + 1:]:
        if rec.get("type") != "assistant":
            continue
        for c in (rec.get("message") or {}).get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                calls.append(f"{c.get('name', '')} {json.dumps(c.get('input') or {})}")
            elif isinstance(c, dict) and c.get("type") == "text" and str(c.get("text") or "").strip():
                said = str(c["text"])
    return calls, said


def stop(payload: dict, registry_path: Path = REGISTRY) -> dict | None:
    """The Stop hook (H-16, decision 10). A final message that calls a decision open, when no rulings lookup ran in
    the turn, is refused once, naming the lookup. `stop_hook_active` means it was refused already: allow."""
    if payload.get("stop_hook_active"):
        return None
    try:
        registry = load_registry(registry_path)
    except Exception as e:                                # fail closed, once: the next stop is allowed
        return {"decision": "block", "reason": f"[rig guard halted] the guard's registry could not be read: {e}"}
    calls, said = turn_calls(Path(str(payload.get("transcript_path") or "")))
    text = str(payload.get("last_assistant_message") or said or "")
    for rid, e in registry.items():
        if e["kind"] != "open_claim":
            continue
        hit = next((m for m in (re.search(p, text, re.I) for p in e["phrases"]) if m), None)
        if not hit or any(re.search(rx, c, re.I) for rx in e["lookups"] for c in calls):
            continue
        detail = (f"your final message says `{hit.group(0)[:80]}`, and no rulings lookup ran in this turn. Look it "
                  f"up (`rig rule --list`, `rig rule --show <id>`, the rig-docs `ask` or `conflicts` tool, or a read of "
                  f"the rulings store), then say what the record holds")
        if e["decision"] == "deny":
            return {"decision": "block", "reason": message(rid, e, detail)}
        return {"systemMessage": message(rid, e, detail)}
    return None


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


def sessions_log() -> Path:
    """The local session log (H-26, decision 3): under the project's local reports, which git ignores."""
    return Path(os.environ.get(SESSIONS_ENV) or repo_root() / "rig" / "reports" / "sessions.local.jsonl")


def session_line(payload: dict, agent: str = "claude-code", event: str = "PreToolUse", decision: str | None = None,
                 rules: list[str] | None = None, session_id: str | None = None,
                 agent_version: str | None = None, at: str | None = None, plan: str | None = None) -> dict:
    """One hook call as the sessions ledger reads it. The session is named by a hash; the model, the effort and the
    agent's version are written only when the agent's own input carried them, and nothing is guessed. `plan` is
    the new plan a session that had closed a unit went to write (H-29, decision 21): the local log holds it, and
    the ledger counts it without its name."""
    import datetime
    sid = str(session_id if session_id is not None else payload.get("session_id") or "")
    line = {"at": at or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "session": session_name(sid), "agent": agent, "event": event}
    if plan:
        line["plan"] = str(plan)
    if payload.get("tool_name"):
        line["tool"] = str(payload["tool_name"])
    if decision:
        line["decision"] = decision
    if rules:
        line["rules"] = list(rules)
    if payload.get("transcript_path"):
        line["transcript"] = str(payload["transcript_path"])
    # Claude Code documents `model` on SessionStart alone; Codex and Cursor document it on every hook input. A field
    # an agent's documentation does not show is not read, even when an input happens to carry it (H-26).
    documented = agent != "claude-code" or event == "SessionStart"
    if documented and isinstance(payload.get("model"), str) and payload["model"]:
        line["model"] = payload["model"]
    effort = payload.get("effort")
    if isinstance(effort, dict) and isinstance(effort.get("level"), str) and effort["level"]:
        line["effort"] = effort["level"]
    if agent_version:
        line["agent_version"] = str(agent_version)
    for key in ("source", "trigger"):                     # SessionStart's source, PostCompact's trigger; no summary
        if event in RECORDED_EVENTS and isinstance(payload.get(key), str) and payload[key]:
            line[key] = payload[key]
    return line


def log_session(line: dict) -> None:
    """Append one line to the session log. A log that cannot be written never changes what the guard decided."""
    try:
        path = sessions_log()
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(line, sort_keys=True) + "\n")
    except Exception:
        pass


def record(payload: dict, **what) -> None:
    """Record one hook call in the session log; whatever goes wrong here, the guard's decision stands."""
    try:
        log_session(session_line(payload, **what))
    except Exception:
        pass


def for_the_hook(out: dict) -> dict | None:
    """What Claude Code is told (H-13 Amendment 5). Claude Code takes a hook's `allow` as permission given, which
    would skip the person's own permission rules and prompts. So an allow is said by printing nothing, and a warning
    by context with no decision; a deny is printed as it is."""
    spec = out.get("hookSpecificOutput") or {}
    if spec.get("permissionDecision") != "allow":
        return out
    context = spec.get("additionalContext")
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": context}} if context else None


def answer(payload: dict) -> dict | None:
    """What the hook is told for one payload; None says nothing."""
    event = payload.get("hook_event_name")
    if event in RECORDED_EVENTS:                          # never judged, and nothing is said
        if event not in UNWRITTEN_EVENTS:
            record(payload, event=event)
        return None
    if event == "Stop":
        said = stop(payload)
        record(payload, event="Stop")
        return said
    why = no_call(payload)
    if why:                                               # nothing to judge, trace or record, as for malformed input
        return halt(why)
    out = evaluate(payload)
    trace(payload, out)
    record(payload, decision=out["hookSpecificOutput"]["permissionDecision"], rules=list(FIRED),
           plan=BOUNDARY[0] if BOUNDARY else None)
    return for_the_hook(out)


def defect(payload: dict, e: Exception) -> dict | None:
    """What a defect in the guard's own code answers (H-26 Amendment 1), as `evaluate` answers a registry or a check
    that raises: the repair is let through by saying nothing, and every other call gets the halt. The Stop hook and
    the recorded events have no call to refuse, so they say nothing. This calls nothing but `is_repair` and `halt`;
    if `is_repair` raises too, the call is refused."""
    event = payload.get("hook_event_name")
    if event == "Stop" or event in RECORDED_EVENTS:
        return None
    tool = str(payload.get("tool_name") or "")
    ti = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    try:
        if is_repair(tool, ti):
            return None
    except Exception:
        pass
    return halt(f"the guard's own code raised {type(e).__name__}: {e}")


def main() -> int:
    if os.environ.get(DISABLE_ENV):
        return 0
    try:
        # Decode stdin as UTF-8 explicitly. The default is the locale encoding,
        # which on some hosts is a legacy code page: non-ASCII text then arrives
        # as mojibake and a content pattern silently never matches. Empty input
        # is not an empty object: it fails to parse, and is refused as unreadable.
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
        if not isinstance(payload, dict):
            raise ValueError("the payload is not an object")
    except Exception as e:
        # Unreadable, so a repair cannot be told from anything else: halt.
        print(json.dumps(halt(f"the hook payload could not be read ({type(e).__name__}: {e})")))
        return 0
    try:
        said = answer(payload)
    except Exception as e:                                # a defect in the guard's own code (H-26 Amendment 1)
        said = defect(payload, e)
    if said:
        print(json.dumps(said))
    return 0


if __name__ == "__main__":
    sys.exit(main())
