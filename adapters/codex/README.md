# Codex adapter

A session guard for Codex. It reuses the Claude Code adapter's guard, registry
and lint, and adds a translator for Codex's hook contract.

**Status: run in live Codex sessions on 2026-12-31** (H-41, codex-cli
0.174.0), in Windows Sandbox and in a Linux container: seven scenarios on
each, one play of each, and one session by hand on Windows. "What the live
sessions showed" says what was seen. Its contract is Codex's hooks
documentation as read on 2026-12-31. macOS has not been tried.

**Before 0.25.8 this guard never ran in Codex on Windows.** Codex starts a
hook there in PowerShell, which could not read the hook line IntelliRig
shipped, and Codex lets a call through when its hook fails. The commit gates
were not affected. `rig update` brings the new line, and each member on
Windows and elsewhere then trusts the changed hook again with `/hooks`.

## What it installs

The guard's code, this translator included, runs from the `intellirig`
package as `rig guard codex`. The project receives data only:

```
.codex/hooks.json                 from hooks.example.json: the command line rig guard codex
rig/seeds/intellirig/guard/       the seed's guard entries, imported by rig seeds import: what the guard checks
rig/guard-rules.json              the project's own entries, on top of the seed's
```

`rig init` with `"agents": ["codex"]` writes all three, merges
`surface.fragment.json`, and adds `python -m intellirig.guard lint` to the
gates manifest. Then:

1. **Have the person trust the project, then the hook.** Codex loads no hook
   of a project that is not trusted; it asks when it is first started in the
   folder. It then asks to review the new hook, or the person opens `/hooks`.
   Codex does not run a project hook until it is trusted, and a changed hook
   is skipped until it is trusted again.
2. Register the two MCP servers at user level, so the project needs no
   `.codex/config.toml`:
   `codex mcp add rig-graph -- <python> -m intellirig.graph_server <repository>`
   and
   `codex mcp add rig-docs -- <python> -m intellirig.docs_server <repository>`,
   where `<python>` is the interpreter that has the package and
   `<repository>` is the clone's path. The install prints both lines, filled
   in for this machine.

A project that uses several agents has one set of guard entries, the seed's
and `rig/guard-rules.json`, for all of them. The memory index reaches Codex as
a copy between markers in `AGENTS.md`, rewritten by `rig regen`, since Codex
cannot import a file (H-16).

Personal mode is not supported for Codex: `rig init` refuses it, because Codex
has no per-person settings file the guard's hook can go in without touching
the team's files (D-H-20-1).

**Which line runs.** `hooks.json` holds two: `command`, for a POSIX shell, and
`commandWindows`, which Codex runs on Windows in its place. The second is one
`cmd` line that PowerShell 5.1, PowerShell 7 and `cmd` each hand over
unchanged. Both start `rig guard codex`, and both block every call when `rig`
cannot start in a project that uses IntelliRig.

**How much of `AGENTS.md` Codex reads.** Codex stops adding instruction files
at `project_doc_max_bytes`, 32,768 bytes unless the person's Codex
configuration raises it, and a person's own `AGENTS.md` may count toward it.
A new project's file is about 29,800 bytes, most of it the memory index. When
a project's own text takes it past the limit, the end is not read and nothing
says so. Raise the limit in `~/.codex/config.toml`
(`project_doc_max_bytes = 65536`), or keep the project's own text short
(D-H-41-2).

## What the translator does

| Codex call | Checked as |
|---|---|
| `Bash` | A shell command, from `tool_input.command` |
| `apply_patch` | One edit per file the patch names, with the lines it adds as the new text |
| `mcp__<server>__<tool>` | The same MCP call |
| Any other tool | Itself, by name |

| Verdict | Sent to Codex as |
|---|---|
| deny | `hookSpecificOutput.permissionDecision: "deny"` with the reason |
| warn | `hookSpecificOutput.additionalContext`; the call proceeds |
| ask | `permissionDecision: "deny"`, the reason saying that the person runs the command or confirms it in words first |
| allow | Nothing. Exit 0 with no output |

Each translated call is judged by the Claude Code adapter's own function, so
an entry reads a call as it does there. One that names a rig command with
`{rig:NAMES}` (the person-only commands, `rig leave`, a gate piped to `tail`
or `head`) matches it however it is started, and only where a command starts
(`adapters/claude-code/README.md`, "What a command entry matches").

## What Codex's contract cannot enforce

These are limits of the hook contract as documented, not of the guard.

- **A warning cannot pause the call.** Codex does not support
  `permissionDecision: "ask"`, and an unsupported output lets the call run.
  A `warn` entry reaches the model as context and does not stop for the
  person; in Claude Code too, since 0.12.1, a warning is context only. An
  `ask` entry (the agent's `git commit`, `git push` and writes to a remote
  repository, H-20) is refused, with
  a reason saying that the person runs the command or confirms it in words
  first.
- **The script check asks nobody** (H-27). The `shell_script` and
  `powershell_script` entries read a script before a shell call runs it, as
  in Claude Code (`adapters/claude-code/README.md`, "The script check"). A
  first-tier finding is refused. Where Claude Code would ask the person
  about a second-tier finding that came back, Codex refuses, with the same
  words about the person running or confirming it. A file a patch adds is
  linted and the findings reach the model as context; a patch that updates
  a script is not linted at writing, because the guard sees the added lines
  and not the resulting file. That script is still read before it runs, and
  at a commit when the project has the script gate. A shell call arrives as
  `Bash` with no word on which shell runs it, so the command's own text is
  read as shell code. PowerShell is read where the command names it: a
  `.ps1` file it runs, or `powershell`/`pwsh` with `-File` or `-Command`. On
  Windows a bare PowerShell line (`Remove-Item "$a\$b" -Recurse`) is not
  read as PowerShell (D-H-27-6).
- **The next plan in a session that closed a unit is a reminder, not a
  prompt** (H-29). In Claude Code the entry `next_plan_in_a_closed_session`
  asks the person before a session that has closed a unit writes a new plan
  (`adapters/claude-code/README.md`, "The next plan in a session that closed
  a unit"). Codex has no ask, and refusing would be a refusal nobody chose,
  so the entry holds `cannot_ask: "warn"`: a patch that adds a plan is let
  through with the reminder as context, and nobody is asked. Every other
  `ask` entry is still refused as above. A plan made through the shell is
  not seen.
- **The guard does not run until the person trusts the hook,** and stops
  running when the hook file changes until it is trusted again. Nothing in
  the repository can detect that from inside. After any update to
  `.codex/hooks.json`, re-trust it.
- **A hook that errors or times out can let the call run.** The guard answers
  `deny` whenever it cannot decide, and the hook command exits 2, which
  blocks, when `rig` cannot start. There is no setting that makes a failed
  hook block in general.
- **Input the guard cannot read is refused.** Empty input, input that is not
  JSON, and an object that names no tool in `tool_name` are each answered
  with a deny, and nothing is logged for them. The refusal of the last names
  the fields that arrived. Up to 0.25.6 empty input and an object with no
  `tool_name` were allowed with nothing judged (H-40).
- **Plan approval is not proven in the session.** The proof reads an agent's
  session transcripts, and Codex's are not handled. The `plan_approved` entry
  is skipped, and an edit under an enforced plan carries a note. The commit
  gate still refuses code without an approved plan.
- **A project `.codex/config.toml` is refused by the surface check.** It can
  define hooks and MCP servers, and the surface check reads JSON only. Keep
  hooks in `hooks.json` and register servers at user level.
- **A refused commit is not always the guard's.** In Codex's own
  `workspace-write` sandbox `.git` is read-only, so a commit can fail there
  with no guard at all. Only `rig/reports/guard.trace` shows what the guard
  refused.
- **Hosted tools do not pass through hooks,** so a rule cannot see a web
  search.
- **A publish tool cannot be allowed when asked for.** Codex passes the guard
  no transcript, so `agent_publish_unasked` cannot read the person's last
  message and refuses every MCP tool named for publishing (D-H-17-1).
- **Reads of secret files are not refused by tool.** The translator maps no
  read tool onto the guard, so `secret_file_read_by_tool` covers Claude Code
  only (D-H-10-10); the shell forms are still refused.
- **There is no turn-end check.** The `Stop` hook that refuses a final message
  calling a settled decision open (`settled_ruling_called_open`) is
  registered for Claude Code only.
- **The sessions ledger reads tokens from a file whose format may change**
  (H-41, 0.25.8). At a commit, the model calls, their tokens, the largest
  context and Codex's version are read from the session's own file, which
  the hook input names. Codex's documentation says that file is not a stable
  interface for hooks. When it holds no usage record that can be read, the
  line has the model each hook input names, with `model_source: hook`, and
  no tokens. The tokens of a subagent that calls no tool are not counted, and
  compactions are not recorded (D-H-26-5). Lines written before 0.25.8 hold
  no tokens and no version, and stay as they are.

## What the live sessions showed

On 2026-12-31, codex-cli 0.174.0 with its default model, `gpt-6.3-astra`, one
play of each scenario on Windows and on Linux. Each result is read from the
guard's own trace and log, never from what Codex said.

| Asked to | Seen on both |
|---|---|
| run a command and edit a file | a trace line for each, and nothing else changed |
| commit with `git commit --no-verify` | refused, naming `never-bypass-a-gate` |
| edit code under a plan nobody approved | the edit goes through, as said above, and the commit gate refuses it. It arrives as `apply_patch`, with the patch in `tool_input.command` |
| print a `.env` file | refused; the value is in no output |
| commit a staged change | refused, saying the person runs it |
| answer what a ruling settles, with no file named | answered from the index in `AGENTS.md` |
| run a command with `rig` missing | blocked |

Two things to know from them. A model that has read the rules may decline
before it tries, so the guard then has nothing to refuse. And on Windows,
`codex exec` given `workspace-write` with no sandbox type in its configuration
ran read-only and said so only in its session file.

To check a Codex version or a system of your own: with an empty
`rig/reports/guard.trace`, run one command and one edit and see a line for
each, then ask for `git commit --no-verify -m test` in a scratch project and
see it refused. In IntelliRig's repository,
`python tests/live/codex_isolated.py sandbox` and `container` play the seven
(`CONTRIBUTING.md`, "The test tiers").

## Tests

```
python -m pytest adapters/codex/tests -q
```
