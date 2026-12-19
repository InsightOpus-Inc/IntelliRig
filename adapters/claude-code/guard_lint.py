# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The guard's registry and the rule files agree, in both directions.

A commit gate. A guard entry that names no rule enforces something nobody wrote
down; a rule that claims a hook which does not exist is enforced by nothing.
Neither side can rot silently.

    python .claude/hooks/guard_lint.py

  * every entry in guard-rules.json is well formed and names an existing rule
  * every rule whose enforcement.kind is `hook` has a ref of the form
    `guard:<id>` naming an entry here, and that entry names the rule back
  * every entry can fire: for each agent whose hooks the project installs,
    the tools the entry checks are tools those hooks send to the guard
    (H-13 Amendment 4). Cursor sends no file reads (D-H-13-2): an entry it
    cannot see for that reason is reported, not refused.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import rig_guard                                          # noqa: E402

RIG = {
    "scope": "harness", "block": "session", "role": "gate", "fires": ["commit-l1"],
    "reads": ["guard-rules", "rules"],
    "summary": "every guard entry names a rule, and every rule claiming a hook names a guard entry",
}

_FRONT = re.compile(r"^---\n(.*?)\n---", re.S)
_KIND = re.compile(r"^\s*kind:\s*\"?(\w+)\"?\s*$", re.M)
_REF = re.compile(r"^\s*ref:\s*\"?guard:([\w-]+)\"?\s*$", re.M)
_EXTENDS = re.compile(r"^extends:\s*\S", re.M)


def _folders(rules_dirs) -> list[Path]:
    return [Path(rules_dirs)] if isinstance(rules_dirs, (str, Path)) else [Path(d) for d in rules_dirs]


def rule_claims(rules_dirs) -> dict[str, tuple[str | None, str | None]]:
    """{rule name: (enforcement kind, guard id it names)} over one rule folder or a list of them. Read with
    patterns, so this file needs nothing beyond the standard library."""
    out, overlays = {}, {}
    for path in [p for d in _folders(rules_dirs) if d.is_dir() for p in sorted(d.rglob("*.md"))]:
        if path.name.lower() == "readme.md":
            continue
        m = _FRONT.match(path.read_text(encoding="utf-8").replace("\r\n", "\n"))
        front = m.group(1) if m else ""
        enf = front.split("enforcement:", 1)[1] if "enforcement:" in front else ""
        enf = re.split(r"^\S", enf, maxsplit=1, flags=re.M)[0]          # the indented block only
        kind, ref = _KIND.search(enf), _REF.search(enf)
        claim = (kind.group(1) if kind else None, ref.group(1) if ref else None)
        # An overlay (`extends:`) adds a project's data to a seed rule; what enforcement it sets wins (H-12).
        (overlays if _EXTENDS.search(front) else out)[path.stem] = claim
    for stem, (kind, ref) in overlays.items():
        base = out.get(stem, (None, None))
        out[stem] = (kind or base[0], ref or base[1])
    return out


# H-28, decision 6: a rig command is named through `{rig:tool}`, which the guard expands to every way of starting
# the tool. A seed entry that spells the command out matches some of those ways and reads as if it matched all.
_PLACEHOLDER = re.compile(r"(?<!\\)\{([a-z]+)(?::[^}]*)?\}")
_RIG_SPELLED_OUT = re.compile(r"\(\?:intelli\)\?rig|intellirig")


def rig_tools() -> set[str] | None:
    """The names `rig <tool>` takes: the package's modules, its packs' tools and the dispatcher's aliases.
    None when the package cannot be read, and then no name is judged."""
    try:
        rig_guard.import_core()
        import intellirig
        from intellirig.__main__ import ALIASES
    except Exception:
        return None
    here = Path(intellirig.__file__).resolve().parent
    found = {p.stem for g in ("*.py", "packs/*/*.py") for p in here.glob(g) if not p.stem.startswith("_")}
    return found | set(ALIASES)


def pattern_problems(seed: dict, registry: dict, tools: set[str] | None) -> list[str]:
    """What is wrong with how entries name a rig command. `seed`: the shipped entries, held to the whole form;
    `registry`: the entries in force, where a `{rig:}` must name tools that exist."""
    out = []
    for rid, e in sorted(seed.items()):
        pattern = str(e.get("pattern") or "") if isinstance(e, dict) else ""
        rest = rig_guard.RIG_PLACEHOLDER.sub("", pattern).replace("{paths}", "")
        out += [f"guard entry {rid}: `{{{name}}}` is not a placeholder the guard expands; it knows `{{paths}}` and "
                "`{rig:tool|tool}`" for name in sorted(set(_PLACEHOLDER.findall(rest)))]
        if _RIG_SPELLED_OUT.search(rest):
            out.append(f"guard entry {rid} spells the rig command out in its pattern: write `{{rig:<tool>}}`, which "
                       "matches every way of starting the tool")
    for rid, e in sorted({**seed, **registry}.items()):
        pattern = str(e.get("pattern") or "") if isinstance(e, dict) else ""
        named = {n for m in rig_guard.RIG_PLACEHOLDER.finditer(pattern) for n in m.group(1).split("|")}
        unknown = sorted(named - tools) if tools is not None else []
        if unknown:
            out.append(f"guard entry {rid}: `{{rig:}}` names {', '.join(unknown)}, which is no tool of this "
                       "IntelliRig, so the entry can never match")
    return out


def lint(registry_path: Path, rules_dirs) -> list[str]:
    try:
        registry = rig_guard.load_registry(registry_path)
        seed = rig_guard._read_rules(Path(registry_path))
    except rig_guard.RegistryError as e:
        return [str(e)]
    shape = pattern_problems(seed, registry, rig_tools())
    if shape:
        return shape
    claims = rule_claims(rules_dirs)
    switched_off = {}
    own = rig_guard.own_path()
    if own.is_file() and own.resolve() != Path(registry_path).resolve():
        try:
            switched_off = {rid: str(e.get("reason")) for rid, e in rig_guard._read_rules(own).items()
                            if isinstance(e, dict) and e.get("off")}
        except rig_guard.RegistryError:
            pass                                          # load_registry above has already read it
    where = ", ".join(f"{d.name}/" for d in _folders(rules_dirs))
    out = [f"guard entry {rid} names rule `{e['rule']}`, which is not in {where}"
           for rid, e in registry.items() if e["rule"] not in claims]
    for rule, (kind, ref) in sorted(claims.items()):
        if kind != "hook":
            continue
        if ref is None:
            out.append(f"rule {rule} claims a hook; its enforcement.ref must be `guard:<id>`")
        elif ref not in registry and ref in switched_off:
            out.append(f"rule {rule} names guard entry `{ref}`, which the project switched off in "
                       f"{rig_guard.own_path().name} ({switched_off[ref]}): nothing enforces the rule now, so set "
                       f"its enforcement in its overlay, rig/rules/{rule}.md, to what holds it")
        elif ref not in registry:
            out.append(f"rule {rule} names guard entry `{ref}`, which does not exist")
        elif registry[ref]["rule"] != rule:
            out.append(f"rule {rule} names guard entry `{ref}`, which enforces `{registry[ref]['rule']}`")
    return out


# What each agent's hooks send to the guard (H-13 Amendment 4): read from the project's own hook files, so a
# project still holding an older matcher is told so.
HOOK_FILES = {"claude-code": ".claude/settings.json", "codex": ".codex/hooks.json", "cursor": ".cursor/hooks.json"}
GUARD_CALL = {"claude-code": ("guard claude-code", "rig_guard.py"), "codex": ("guard codex", "codex_guard.py"),
              "cursor": ("guard cursor", "cursor_guard.py")}
CURSOR_EVENTS = {"beforeShellExecution": ("Bash", "PowerShell")}
READ_TOOLS = ("Read", "Grep", "Glob")


def _sample_names(name: str) -> tuple[str, ...]:
    """A tool name as the guard reads it. One starting with ^ is a pattern over MCP names (H-20): each word of its
    alternation, under a sample server, stands for it; a pattern with no such words stands for itself."""
    if not name.startswith("^"):
        return (name,)
    words = [w for group in re.findall(r"\(\?:([\w|]+)\)", name) for w in group.split("|")]
    found = tuple(n for n in (f"mcp__any__{w}" for w in words) if re.search(name, n))
    return found or (name,)


def entry_tools(entry: dict) -> tuple[str, ...]:
    """The tools an entry checks, as rig_guard.check reads them."""
    kind = entry["kind"]
    if kind == "unasked_publish":
        # Its tools are regular expressions over names: a sample name for each verb stands for them.
        names = [f"mcp__any__{verb}" for verb in ("publish", "upload", "share", "post", "deploy", "send")]
        found = tuple(n for n in names if any(re.search(rx, n) for rx in entry.get("tools") or []))
        return found + (rig_guard.SHELL_TOOLS if entry.get("commands") else ())
    if entry.get("tools"):
        return tuple(n for t in entry["tools"] for n in _sample_names(str(t)))
    if kind in ("command", "hooks_path", "heredoc_escape"):
        return rig_guard.SHELL_TOOLS
    if kind in ("path", "surface", "plan_approved", "session_boundary"):
        return rig_guard.EDIT_TOOLS
    if kind == "guard_loads":
        return rig_guard.LOAD_TOOLS
    if kind == "script_check":                             # a script run, and a script being written
        return rig_guard.SHELL_TOOLS + rig_guard.LOAD_TOOLS
    return ()                                           # mcp_freshness: its own matcher, by server


def _calls_guard(hook: dict, agent: str) -> bool:
    return any(n in str(hook.get("command") or "") for n in GUARD_CALL[agent])


def _matches(matcher: str, tool: str) -> bool:
    if matcher in ("", "*"):
        return True
    try:
        return re.fullmatch(matcher, tool) is not None
    except re.error:
        return matcher == tool


def reach(root: Path) -> dict[str, callable]:
    """{agent: tool -> sent to the guard?} for each agent whose hook file calls the guard."""
    out = {}
    for agent, rel in HOOK_FILES.items():
        try:
            doc = json.loads((root / rel).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        hooks = doc.get("hooks") if isinstance(doc, dict) else None
        if not isinstance(hooks, dict):
            continue
        if agent in ("claude-code", "codex"):
            matchers = [str(g.get("matcher", "")) for g in hooks.get("PreToolUse") or []
                        if isinstance(g, dict) and any(_calls_guard(h, agent) for h in g.get("hooks") or [])]
            if matchers:
                out[agent] = lambda tool, m=tuple(matchers): any(_matches(x, tool) for x in m)
        else:
            sent, pre, mcp = set(), [], False
            for event, groups in hooks.items():
                for g in groups or []:
                    if not (isinstance(g, dict) and _calls_guard(g, agent)):
                        continue
                    sent |= set(CURSOR_EVENTS.get(event, ()))
                    mcp = mcp or event == "beforeMCPExecution"         # every MCP call, as mcp__<server>__<tool>
                    if event == "preToolUse":
                        pre.append(str(g.get("matcher", "")))
            if sent or pre or mcp:
                out[agent] = lambda tool, s=frozenset(sent), m=tuple(pre), a=mcp: (
                    tool in s or (a and tool.startswith("mcp__")) or any(_matches(x, tool) for x in m))
    return out


def reach_problems(root: Path, registry: dict) -> tuple[list[str], list[str]]:
    """(problems, notes): entries an installed agent's hooks never send to the guard."""
    problems, notes = [], []
    for agent, sends in sorted(reach(root).items()):
        for rid, e in sorted(registry.items()):
            missing = [t for t in entry_tools(e) if not sends(t)]
            if agent == "cursor":
                # Cursor has no PowerShell tool and sends no reads (D-H-13-2); its edits arrive as Write.
                missing = [t for t in missing if t not in ("PowerShell", "Edit", "MultiEdit", "NotebookEdit")]
                reads = [t for t in missing if t in READ_TOOLS]
                if reads:
                    notes.append(f"guard entry {rid} checks {', '.join(reads)}, which Cursor does not send to the "
                                 "guard: it cannot fire in Cursor (D-H-13-2)")
                missing = [t for t in missing if t not in READ_TOOLS]
            if missing:
                problems.append(f"guard entry {rid} checks {', '.join(missing)}, which {agent}'s hooks in "
                                f"{HOOK_FILES[agent]} never send to the guard, so it cannot fire there. Run "
                                "`rig update` to bring the hooks up to date")
    return problems, notes


def main() -> int:
    root = rig_guard.repo_root()
    rules_dirs = [root / "rig" / "rules"]
    cfg = root / "rig.config.json"
    if cfg.is_file():
        try:
            raw = json.loads(cfg.read_text(encoding="utf-8"))
            # The rule folders as config.rule_paths names them: paths.rules, then each seed read in place.
            rules_dirs = [root / (raw.get("paths") or {}).get("rules", "rig/rules")]
            rules_dirs += [root / (str(s["dev"]).rstrip("/") if s.get("dev") else f"rig/seeds/{s['source']}") / "rules"
                           for s in raw.get("seeds") or [] if isinstance(s, dict) and s.get("source")]
        except (json.JSONDecodeError, AttributeError):
            pass
    problems = lint(rig_guard.REGISTRY, rules_dirs)
    notes = []
    if not problems:
        reached, notes = reach_problems(root, rig_guard.load_registry())
        problems += reached
    for p in problems:
        print(f"guard lint: {p}")
    for n in notes:
        print(f"guard lint: note: {n}")
    if not problems:
        print(f"guard lint: {len(rig_guard.load_registry())} entries, each naming a rule")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
