# Adapters

An adapter wires the harness into one coding agent's own hook mechanism.

The commit gates in `core/` work with any agent, because they run in git. An
adapter adds the **session guard**: a check on each tool call an agent makes,
before it runs. Most rules about how a session works (do not probe production,
do not publish without asking, read the plan before writing code) can only be
enforced there, because no git hook sees the call.

| Adapter | Agent | Holds |
|---|---|---|
| [`claude-code/`](claude-code/README.md) | Claude Code | A PreToolUse session guard, its registry and lint, hook and MCP registration templates |
| [`cursor/`](cursor/README.md) | Cursor | A translator for Cursor's shell, MCP and tool-call hooks; the only contract of the three that lets a failed hook block |
| [`codex/`](codex/README.md) | Codex | A translator that runs the same guard and registry under Codex's PreToolUse hook; a warning cannot pause a call there |

## What an adapter contains

```
adapters/<agent>/
  README.md        agent versions tested; what the hook contract can and cannot enforce
  ...              the hook configuration and the guard entry point
```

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
