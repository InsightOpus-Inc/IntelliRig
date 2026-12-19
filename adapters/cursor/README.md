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
rig/seeds/intellirig/guard/       the seed's guard entries, imported by rig seeds import: what the guard checks
rig/guard-rules.json              the project's own entries, on top of the seed's
.cursor/mcp.json                  the graph and documentation servers, written by rig join for this machine
```

`rig init` with `"agents": ["cursor"]` does all of it, and merges
`surface.fragment.json`. The harness section is written to `AGENTS.md`.

Personal mode is not supported for Cursor: `rig init` refuses it, because
Cursor has no per-person settings file the guard's hook can go in without
touching the team's files (D-H-20-1).

## What is checked, and how the verdict arrives

| Cursor hook | Checked as | A warning |
|---|---|---|
| `beforeShellExecution` | A shell command | Pauses for the person (`ask`) |
| `beforeMCPExecution` | An MCP call | Pauses for the person (`ask`) |
| `preToolUse`, matcher `Write` | An edit to the file | Goes to the agent as a message; the write proceeds |

A refusal is `permission: "deny"`, with the reason shown to the person and
given to the agent. An `ask` entry (H-20) pauses a shell command or an MCP
call for the person with Cursor's own `ask`; where Cursor cannot ask, the call
is refused and the reason says that the person makes it or confirms it in
words first.

Each translated call is judged by the Claude Code adapter's own function, so
an entry reads a call as it does there. One that names a rig command with
`{rig:NAMES}` (the person-only commands, `rig leave`, a gate piped to `tail`
or `head`) matches it however it is started, and only where a command starts
(`adapters/claude-code/README.md`, "What a command entry matches").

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
  line: `rig guard cursor`, and when `rig` cannot start, a message saying how
  to install it and exit 2.
- **Plan approval is not proven in the session.** That proof reads an agent's
  session transcripts, and Cursor's are not handled. The check is skipped and
  a write under an enforced plan carries a note. The commit gate still holds.
- **File reads do not reach the guard.** The hooks send no reads and the
  translator handles no read event, so `secret_file_read_by_tool` cannot fire
  in Cursor; `rig guard lint` reports it (D-H-10-10, D-H-13-2). The shell
  forms of reading a secret are still refused.
- **There is no turn-end check.** The `Stop` hook that refuses a final message
  calling a settled decision open (`settled_ruling_called_open`) is
  registered for Claude Code only.
- **An allowed call may skip Cursor's own permissions.** The guard answers
  `{"permission": "allow"}` for a call it lets through, which may skip the
  person's own Cursor permission settings, as Claude Code's `allow` did before
  0.12.1 (D-H-13-2).
- **A publish tool cannot be allowed when asked for.** Cursor passes the guard
  no transcript, so `agent_publish_unasked` cannot read the person's last
  message and refuses every MCP tool named for publishing (D-H-17-1).
- **The script check reads a shell command as shell** (H-27). The
  `shell_script` and `powershell_script` entries read a script before a
  shell command runs it, as in Claude Code
  (`adapters/claude-code/README.md`, "The script check"): a first-tier
  finding is refused, and a second-tier finding that came back is put to the
  person with Cursor's own question. Cursor sends every shell command the
  same way, with no word on which shell runs it, so the command's own text
  is read as shell code. PowerShell is read where the command names it: a
  `.ps1` file it runs, or `powershell`/`pwsh` with `-File` or `-Command`. A
  bare PowerShell line typed into a PowerShell terminal
  (`Remove-Item "$a\$b" -Recurse`) is not read as PowerShell. A written
  script is not linted at writing: the guard sees the new text of an edit and
  not the resulting file. It is read before it runs, and at a commit when
  the project has the script gate (D-H-27-6).
- **The next plan in a session that closed a unit is a reminder, not a
  prompt** (H-29). In Claude Code the entry `next_plan_in_a_closed_session`
  asks the person before a session that has closed a unit writes a new plan
  (`adapters/claude-code/README.md`, "The next plan in a session that closed
  a unit"). Cursor does not ask before a file write, and refusing would be a
  refusal nobody chose, so the entry holds `cannot_ask: "warn"`: the write is
  allowed with the reminder as the agent's message, and nobody is asked.
  Cursor documents that message for a refused action; whether it reaches the
  agent on an allowed write is not documented, here or for any other warning
  on a file write. A plan made through the shell is not seen.
- **The sessions ledger holds the model and no tokens** (H-26). Every hook
  call's line in the local log, `rig/reports/sessions.local.jsonl`, takes
  the `model` the hook input names, which is the configured name (so "Auto"
  is recorded as given), and `cursor_version` as the agent's version. A
  commit's ledger line counts calls per model with `model_source: hook`; a
  call whose input names none counts as `unknown`. Tokens, cost, context
  size and compactions are not recorded for Cursor (D-H-26-3, D-H-26-5).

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
