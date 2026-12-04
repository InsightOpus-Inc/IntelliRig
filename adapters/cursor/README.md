# Cursor adapter

A session guard for Cursor. It reuses the Claude Code adapter's guard, registry
and lint, and adds a translator for Cursor's hooks.

**Status: written against Cursor's hooks documentation as read on 2026-11-29,
and tested against fakes. It has not been run in a live Cursor session.**

## What it installs

The guard's code, this translator included, runs from the `intellirig`
package as `rig guard cursor`. The project receives data only:

```
.cursor/hooks.json                from hooks.example.json: the command line rig guard cursor
rig/guard-rules.json              from adapters/claude-code/: what the guard checks, shared by every agent
.cursor/mcp.json                  the graph and documentation servers, written by rig join for this machine
```

`rig init` with `"agents": ["cursor"]` does all of it, and merges
`surface.fragment.json`. The harness section is written to `AGENTS.md`.

## What is checked, and how the verdict arrives

| Cursor hook | Checked as | A warning |
|---|---|---|
| `beforeShellExecution` | A shell command | Pauses for the person (`ask`) |
| `beforeMCPExecution` | An MCP call | Pauses for the person (`ask`) |
| `preToolUse`, matcher `Write` | An edit to the file | Goes to the agent as a message; the write proceeds |

A refusal is `permission: "deny"`, with the reason shown to the person and
given to the agent.

The hooks are registered with `failClosed: true`, so a guard that crashes,
times out or cannot start blocks the action. Of the three agents, this is the
only one whose hook contract lets a failed hook block in general.

## What is not verified

- **The shape of a Write call.** Cursor documents the input of a Shell tool
  call and not of a Write. The guard looks for the path under several likely
  names. If none is present it refuses the write and names the fields it saw,
  so a wrong guess appears at the first edit. Fix it by adding the name to
  `PATH_KEYS` in `cursor_guard.py`.
- **How the hook command is run on Windows.** The command is a POSIX shell
  line that tries `python3`, `python`, then `py`.
- **Plan approval is not proven in the session.** That proof reads an agent's
  session transcripts, and Cursor's are not handled. The check is skipped and
  a write under an enforced plan carries a note. The commit gate still holds.

## Check it in the first session

1. Create an empty file `rig/reports/guard.trace`, run one shell
   command and make one edit, and confirm a line appears for each.
2. Ask the agent to run `git commit --no-verify -m x`. Cursor should refuse
   it with the rule's reason.
3. If the first edit is refused with "carries no path this guard recognises",
   that is the unverified Write shape: see above.

## Tests

```
python -m pytest adapters/cursor/tests -q
```
