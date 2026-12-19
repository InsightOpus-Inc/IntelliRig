# Adapters

An adapter wires the harness into one coding agent's own hook mechanism.

The commit gates in `core/` work with any agent, because they run in git. An
adapter adds the **session guard**: a check on each tool call an agent makes,
before it runs. Most rules about how a session works (do not probe production,
do not publish without asking, read the plan before writing code) can only be
enforced there, because no git hook sees the call.

| Adapter | Agent | Holds |
|---|---|---|
| [`claude-code/`](claude-code/README.md) | Claude Code | The session guard (`rig_guard.py`: the PreToolUse and Stop hooks), its lint, and hook and MCP registration templates; the shipped entries are a seed, `seeds/guard/rules.json` |
| [`cursor/`](cursor/README.md) | Cursor | A translator for Cursor's shell, MCP and tool-call hooks; the only contract of the three that lets a failed hook block |
| [`codex/`](codex/README.md) | Codex | A translator that runs the same guard and registry under Codex's PreToolUse hook; a warning cannot pause a call there |

## What an adapter contains

```
adapters/<agent>/
  README.md               agent versions tested; what the hook contract can and cannot enforce
  *_guard.py              the guard's entry point for that agent
  surface.fragment.json   what that agent's settings and hook files may hold
  ...                     the hook configuration (settings.example.json or hooks.example.json)
```

The three entry points are `claude-code/rig_guard.py`, which judges every
call against the guard entries, and `codex/codex_guard.py` and
`cursor/cursor_guard.py`, which translate their agent's call into the shape
`rig_guard.py` reads and its verdict into what the agent accepts. One
function judges for all three, so an entry means the same in each, within
what the agent's hooks send and its contract allows; each adapter's README
says what that leaves out. Where an agent cannot put a call to the person, an
entry that asks is refused there, unless the entry says to warn instead
(`cannot_ask`, H-29): the one shipped entry that does is the reminder at the
next plan in a session that closed a unit.

They run from the installed package, as `rig guard <agent>`
(`core/intellirig/guard.py`): a project's agent settings hold only that
command line, and none of the guard's code is written into the project's
tree. `guard.py` points the entry point at the project's own entries and its
imported seed entries, refuses every tool call while the running IntelliRig
is not the version the project requires (but for the `rig update` calls
that bring a project up to the running version), and lets a call through where
IntelliRig is not set up. `rig guard lint` is the commit gate that holds the
entries and the rule files to each other.

Each `surface.fragment.json` is merged into the project's `rig/surface.json`
when the adapter is installed (`rig surface --merge`): the agent's settings
directory and what may be in it, the keys, hook events and exact hook
commands its settings file may hold, and, for Claude Code and Cursor, the
file its MCP servers are registered in
([spec/surface-and-registry.md](../spec/surface-and-registry.md)).

## What every session guard keeps

1. **Deny when the check cannot be wrong, warn when it is a judgement call.**
   Promoting a warning to a refusal is the owner's decision, made after the
   false-positive rate has been observed.
2. **Fail closed, except for its own repair.** A guard that raises or cannot
   start blocks the call, and still allows edits to the guard's own files.
3. **Every guard rule maps to a rule file**, and every rule that claims a
   guard names one, checked in both directions.
4. **The guard's configuration is declared.** A hook nobody declared runs code
   in every session; the harness lists what its own hooks may consist of and
   refuses anything else.
