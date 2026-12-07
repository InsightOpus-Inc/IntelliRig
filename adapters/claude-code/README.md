# Claude Code adapter

Wires the harness into Claude Code: a session guard on tool calls, and the
registration of the graph server.

The guard's code ships in the `intellirig` package and runs from there, as
`rig guard claude-code`. Nothing of it is written into the project: an agent
could edit a guard in its own tree, and a commit would carry the edit to the
whole team.

| File | In the project | What it is |
|---|---|---|
| `rig_guard.py` | not copied: runs from the package | The guard: a PreToolUse hook. Standard library only. |
| `transcripts.py` | not copied: runs from the package | Finds an approval in a user turn of the session transcripts. |
| `guard_lint.py` | not copied: the gate `python -m intellirig.guard lint` | A commit gate: guard entries and rule files agree. |
| `guard-rules.json` | `rig/guard-rules.json` | What the guard checks. Data: the project edits this. |
| `settings.example.json` | merged into `.claude/settings.json` | Registers the hook: the command line `rig guard claude-code`, and what to do when it cannot start. |
| `mcp.example.json` | filled in as `.mcp.json` by `rig join` | Registers the graph server. |
| `surface.fragment.json` | merged into `rig/surface.json` | What this adapter's files may consist of. |

## Status

Written against the hook contract in Claude Code's documentation as read on
2026-11-28 (the PreToolUse input fields, the `hookSpecificOutput` reply, exit
code 2, matchers, `additionalContext`, `onFailure`). The tests feed the guard
the documented payloads through a real process boundary.

It has been run in live sessions since H-11, and IntelliRig's tier-3 tests
run it in real `claude -p` sessions before each release (`CONTRIBUTING.md`,
"The test tiers"). Those sessions found two faults, both fixed in 0.12.1:

- **Reads did not reach the guard.** The hook's matcher sent only shell and
  edit tools, so the entry that refuses reading a secret file with Read or
  Grep never fired. The matcher is now
  `Bash|PowerShell|Read|Grep|Write|Edit|MultiEdit|NotebookEdit`.
  `rig guard lint` refuses an entry for a tool that an agent's hooks never
  send to the guard. Run `rig update` to bring a project's hooks up to date.
- **Its "allow" granted permission.** Claude Code takes a hook's
  `permissionDecision: "allow"` as permission given, and skips the person's
  own permission rules and prompts. The guard now prints nothing for a call
  it allows, and only `additionalContext` for a warning, so the person's
  settings still decide. It answers with a decision only to deny.

## What the shipped entries do

| Entry | Rule it enforces | Decision |
|---|---|---|
| `harness_surface` | `harness-surface-is-declared` | Deny every call while the harness's own hooks, settings or server registrations differ from `rig/surface.json`. Edits to those files stay allowed, so it can be repaired. |
| `plan_approved_before_code` | `plan-approved-before-code` | Deny an edit to code, or a dependency install, unless an open plan's approval is proven by a user turn in the transcripts. Inert until the project sets `plan.enforce`. |
| `gate_bypass` | `never-bypass-a-gate` | Deny the plain forms of skipping the hooks: `--no-verify`, `git commit -n`, `git -c core.hooksPath=...`, `--config-env` and `GIT_CONFIG_*` naming `core.hooksPath`, `--unset core.hooksPath`, `rig leave` |
| `hooks_path_moved` | `never-bypass-a-gate` | Deny `git config core.hooksPath <dir>` unless `<dir>` is the directory of the gates manifest in the committed config, where `rig join` puts it |
| `secret_file_printed` | `no-secret-values-in-the-transcript` | Deny reading a secret file (`.env*`, keys, `credentials.json`, `*.tfstate`; templates and `*.pub` excepted) with a shell reader, copying it, or opening it in an interpreter one-liner |
| `secret_file_read_by_tool` | `no-secret-values-in-the-transcript` | Deny the Read and Grep tools on the same files, inside the repository or not, and a Grep `glob` aimed at them |
| `environment_dumped` | `no-secret-values-in-the-transcript` | Deny printing the whole environment (`env`, `printenv`, `set`, `gci env:`) |
| `secret_variable_printed` | `no-secret-values-in-the-transcript` | Warn on printing a variable whose name looks like a secret's |
| `harness_file_written_by_shell` | `harness-surface-is-declared` | Deny the plain shell forms of writing, moving onto, deleting or re-permissioning a harness file (`.claude/`, the hooks, the guards and their registry, `rig.config.json`, `rig/surface.json`, `.git/config`); edits go through the editor, where `harness_surface` sees them |
| `gate_output_truncated` | `never-truncate-a-gate` | Warn when a harness gate is piped to `tail` or `head` |
| `outward_publish` | `no-outward-publish-without-asking` | Warn on common publish commands |
| `store_queried_before_freshness` | `check-freshness-before-trusting-a-derived-store` | Warn on the first `rig-graph` or `rig-docs` query of a session before its freshness check |

`gate_bypass` matches the flag anywhere in a git command, so a commit message
that quotes `--no-verify` is refused too. That is the deliberate side to err on.
The same holds for the secret and harness-file entries: a command that quotes
`cat .env` in its text is refused.

**These entries are speed bumps, not a boundary.** They refuse the plain form of
an action and make an attempt visible. A command built at runtime, or a write
through an interpreter, gets past every one of them. What stops that is the
sealed mode in [spec/sealed-mode.md](../../spec/sealed-mode.md), and the levels are set out in
[spec/threat-model.md](../../spec/threat-model.md).

A command entry may use `{paths}` in its pattern for a file name that matches
its `basenames` and none of its `except` (globs, case ignored). A path entry
with `basenames` matches by file name wherever the file is.

## Installing (for the bootstrapping agent)

`rig init` with `"agents": ["claude-code"]` does all of this. By hand, only
after the person approved the plan that lists these steps:

1. Copy `guard-rules.json` to `rig/guard-rules.json`.
2. Merge the `hooks.PreToolUse` entries from `settings.example.json` into
   `.claude/settings.json`. Keep every existing hook. If the file does not
   exist, create it with only this content.
3. Declare the graph server in `rig.config.json` under `mcp_servers`
   (`{"command": "{PYTHON}", "args": ["-m", "intellirig.graph_server", "{REPO}"]}`);
   `rig join` writes `.mcp.json` from it for this machine.
4. In the project's copy of each rule named in the table above, set

   ```yaml
   enforcement:
     kind: hook
     ref: "guard:<entry id>"
   ```

   so the rule records that a mechanism now enforces it.
5. Add a line to the gates manifest: `python -m intellirig.guard lint`
6. Merge this adapter's surface fragment:
   `rig surface --merge <path to surface.fragment.json>`.
   The fragment lists the exact hook command from `settings.example.json`. If
   you changed that command, change it in `rig/surface.json` too.
7. Rebuild the causal graph and the registry, since rule files and harness
   files changed.

## Adding a project's own entry

Add an object to `guard-rules.json`. Four kinds exist:

```json
"prod_probe": {
  "rule": "no-active-probes-in-production",
  "kind": "command",
  "decision": "warn",
  "pattern": "\\bkubectl\\s+exec\\b.*\\bcurl\\b",
  "why": "production is read-only; reproduce locally"
},
"generated_graph": {
  "rule": "generated-files-are-not-edited",
  "kind": "path",
  "decision": "deny",
  "paths": ["rig/records/causal-graph.json"],
  "why": "generated; run python -m intellirig.causal_graph --write"
}
```

`command` matches a shell command; `path` matches the edited file, and
optionally the new text; `tool` matches any call to a tool; `mcp_freshness`
warns on a store queried before its freshness check; `plan_approved` is the
plan check described below. Every entry names the
rule it enforces, and that rule must exist: the lint fails otherwise. Start a
new entry as `warn`, and promote it to `deny` once it has shown no false
positives.

## Check that it fires

Create an empty file `rig/reports/guard.trace`. The guard then appends one
line per call it sees. In a session, ask for `git commit --no-verify -m test`:
the call should be refused with the rule's name, and the trace should show a
`deny`. If the trace stays empty, the hook is not firing: check the matcher,
and that `rig` is on the PATH the session sees (`rig --version`). Delete the
trace when done.

## What this guard does and does not cover

- **Fail closed, except for its own repair.** An unreadable registry or a
  check that raises refuses every call, and still allows a Write or Edit to
  the registry, `rig/guard-rules.json`, so the session can fix it.
- **A guard that cannot start blocks everything.** When `rig` is not found,
  the hook command exits 2 with the instruction to install the project's
  development requirements and run `rig join`, and `onFailure: "block"`
  refuses the call. The repair is made outside the session.
- **A version the project does not require blocks everything.** The guard
  refuses every call with the command that installs the required version.
- **It sees a call's input, not its result.** It cannot judge what a command
  printed.
- **It sees only the tools its matchers name.** A new tool is unguarded until
  the matcher lists it. `rig guard lint` refuses a guard entry naming a tool
  the matcher does not send.
- **It never grants permission.** A call it allows still goes through the
  person's own permission settings.
- **It is a pattern matcher.** A command that reaches the same end by another
  spelling passes. The guard catches the ordinary case; the commit gates and
  the owner's review remain.
- **The person can turn hooks off.** Setting `RIG_DISABLE_GUARD` in the hook's
  environment makes it allow everything; that is the owner's switch, and a
  session cannot set it for itself.
## The plan check

With `plan.enforce` on, an edit to code is refused unless the newest open plan
carries an approval record whose message appears in a **user turn** of this
project's session transcripts, at the recorded time. An approval the agent
wrote into the plan itself is not in a user turn, so it is refused. A
dependency install from the shell counts as a change to code.

This check and the surface check import the harness core from the installed
package. If it cannot be imported the guard halts every call; the package is
mended by reinstalling it, outside the session.

The transcript layout it reads is the one observed in the originating practice,
not a documented interface. If Claude Code changes it, approvals stop being
found and code edits are refused until `transcripts.py` is updated. Verify it
in a live session before turning enforcement on.

## Tests

```
python -m pytest adapters/claude-code/tests -q
```
