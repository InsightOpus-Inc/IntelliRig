# Claude Code adapter

Wires the harness into Claude Code: a session guard on tool calls, and the
registration of the graph server.

| File | Installed as | What it is |
|---|---|---|
| `rig_guard.py` | `.claude/hooks/rig_guard.py` | The guard: a PreToolUse hook. Standard library only. |
| `guard-rules.json` | `.claude/hooks/guard-rules.json` | What the guard checks. The project edits this. |
| `transcripts.py` | `.claude/hooks/transcripts.py` | Finds an approval in a user turn of the session transcripts. |
| `guard_lint.py` | `.claude/hooks/guard_lint.py` | A commit gate: guard entries and rule files agree. |
| `settings.example.json` | merged into `.claude/settings.json` | Registers the hook. |
| `mcp.example.json` | filled in as `.mcp.json` | Registers the graph server. |
| `surface.fragment.json` | merged into `rig/surface.json` | What this adapter's files may consist of. |

## Status

Written against the hook contract in Claude Code's documentation as read on
2026-11-28 (the PreToolUse input fields, the `hookSpecificOutput` reply, exit
code 2, matchers, `additionalContext`, `onFailure`). The tests feed the guard
the documented payloads through a real process boundary. **It has not been run
inside a Claude Code session.** Do that before relying on it: see "Check that
it fires".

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

Only after the person approved the plan that lists these steps.

1. Copy `rig_guard.py`, `guard-rules.json`, `transcripts.py` and
   `guard_lint.py` to `.claude/hooks/`.
2. Merge the `hooks.PreToolUse` entries from `settings.example.json` into
   `.claude/settings.json`. Keep every existing hook. If the file does not
   exist, create it with only this content.
3. Write `.mcp.json` from `mcp.example.json`, with `<REPO>` replaced by the
   repository's absolute path. If `.mcp.json` exists, add the server to it.
   Declare the same server in `rig.config.json` under `mcp_servers`.
4. In the project's copy of each rule named in the table above, set

   ```yaml
   enforcement:
     kind: hook
     ref: "guard:<entry id>"
   ```

   so the rule records that a mechanism now enforces it.
5. Add a line to the gates manifest: `python .claude/hooks/guard_lint.py`
6. Merge this adapter's surface fragment:
   `python rig/tools/rig surface --merge <path to surface.fragment.json>`.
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
  "why": "generated; run python -m rig.causal_graph --write"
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

Create an empty file `.claude/hooks/.trace`. The guard then appends one line
per call it sees. In a session, ask for `git commit --no-verify -m test`: the
call should be refused with the rule's name, and the trace should show a
`deny`. If the trace stays empty, the hook is not firing: check the matcher
and that `python3` or `python` is on the hook's PATH. Delete `.trace` when
done.

## What this guard does and does not cover

- **Fail closed, except for its own repair.** An unreadable registry or a
  check that raises refuses every call, and still allows a Write or Edit to a
  file in `.claude/hooks/`, so the session can fix the guard.
- **A guard that cannot start blocks everything.** The hook command exits 2
  when neither `python3` nor `python` runs the guard. The repair is then made
  in an editor, outside the session.
- **It sees a call's input, not its result.** It cannot judge what a command
  printed.
- **It sees only the tools its matchers name.** A new tool is unguarded until
  the matcher lists it.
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

This check and the surface check import the harness core from `rig/tools/`, so
the Python that runs the hook needs the core's dependency (PyYAML). If the core cannot be imported
the guard halts, and edits to the core's own files stay allowed so it can be
repaired.

The transcript layout it reads is the one observed in the originating practice,
not a documented interface. If Claude Code changes it, approvals stop being
found and code edits are refused until `transcripts.py` is updated. Verify it
in a live session before turning enforcement on.

## Tests

```
python -m pytest adapters/claude-code/tests -q
```
