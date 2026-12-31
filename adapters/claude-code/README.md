# Claude Code adapter

Wires the harness into Claude Code: a session guard on tool calls and on the
final message of a turn (the `Stop` hook, H-16), the same guard called at the
start of a session and before a compaction, where it only records (H-26), and
the registration of the two MCP servers, `rig-graph` and `rig-docs`.

The guard's code ships in the `intellirig` package and runs from there, as
`rig guard claude-code`. Nothing of it is written into the project: an agent
could edit a guard in its own tree, and a commit would carry the edit to the
whole team.

| File | In the project | What it is |
|---|---|---|
| `rig_guard.py` | not copied: runs from the package | The guard: the `PreToolUse` hook and the `Stop` hook. It also records a `SessionStart` and a `PostCompact` call, and judges neither. Standard library only. |
| `transcripts.py` | not copied: runs from the package | Finds an approval in a user turn of the session transcripts. |
| `guard_lint.py` | not copied: the gate `python -m intellirig.guard lint` | A commit gate: guard entries and rule files agree, every entry checks a tool the installed agents' hooks send, and no shipped entry spells a rig command out (`intellirig`, `(?:intelli)?rig`) where `{rig:NAMES}` belongs. |
| `seeds/guard/rules.json` (beside `adapters/`, not in it) | imported by `rig seeds import` into `rig/seeds/intellirig/guard/rules.json`, never edited there | The shipped entries: what the guard checks. |
| (none) | `rig/guard-rules.json` | The project's own entries, on top of the seed's: one with a seed entry's id replaces it, `{"off": true, "reason": "..."}` switches it off. Data: the project edits this. |
| `settings.example.json` | merged into `.claude/settings.json`; in personal mode, into `.claude/settings.local.json` | Registers the hooks (two `PreToolUse` matchers, `Stop`, `SessionStart` and `PostCompact`): the command line `rig guard claude-code`, and what to do when it cannot start. `Stop` has its own command, `rig guard claude-code \|\| exit 0`: exit 2 there would keep the session from ending, and the tool-call guard already blocks every call (H-35). |
| `mcp.example.json` | not copied: an illustration, which nothing reads | Shows what `rig join` writes to `.mcp.json` on each machine, from `mcp_servers` in `rig.config.json`: the `rig-graph` and `rig-docs` servers. In personal mode `rig join` writes it only when the project tracks no `.mcp.json`; otherwise it prints the `claude mcp add --scope local` lines to run. |
| `surface.fragment.json` | merged into `rig/surface.json` | What this adapter's files may consist of. |
| `surface.personal.json` | merged into a personal setup's `rig/surface.json` | What `.claude/settings.local.json` may hold in personal mode (H-20). |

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
  settings still decide. It answers with a decision only to deny, or to ask
  (H-20): an `ask` entry puts the call to the person in Claude Code's own
  prompt, with the reason; a deny on the same call wins, and its warnings
  travel with the question.

## What the shipped entries do

| Entry | Rule it enforces | Decision |
|---|---|---|
| `harness_surface` | `harness-surface-is-declared` | Deny every call while the harness's own hooks, settings or server registrations differ from `rig/surface.json`. Edits to those files stay allowed, so it can be repaired. |
| `plan_approved_before_code` | `plan-approved-before-code` | Deny an edit to code, or a dependency install, unless the newest open plan allows code and its approval is proven by a user turn in the transcripts ("The plan check", below). Inert until the project sets `plan.enforce`. |
| `gate_bypass` | `never-bypass-a-gate` | Deny the plain forms of skipping the hooks: `--no-verify`, `git commit -n`, `git -c core.hooksPath=...`, `--config-env` and `GIT_CONFIG_*` naming `core.hooksPath`, `--unset core.hooksPath`, and `rig leave` and `rig join --leave` however the rig command is started (`{rig:NAMES}`, below) |
| `hooks_path_moved` | `never-bypass-a-gate` | Deny `git config core.hooksPath <dir>` unless `<dir>` is where this project's hooks are: `.git/hooks` in a project, where `rig join` writes them; in IntelliRig's own repository, the directory of the gates manifest in the committed config |
| `secret_file_printed` | `no-secret-values-in-the-transcript` | Deny reading a secret file (`.env*`, keys, `credentials.json`, `*.tfstate`; templates and `*.pub` excepted) with a shell reader, copying it, or opening it in an interpreter one-liner |
| `secret_file_read_by_tool` | `no-secret-values-in-the-transcript` | Deny the Read and Grep tools on the same files, inside the repository or not, and a Grep `glob` aimed at them |
| `environment_dumped` | `no-secret-values-in-the-transcript` | Deny printing the whole environment (`env`, `printenv`, `set`, `gci env:`) |
| `secret_variable_printed` | `no-secret-values-in-the-transcript` | Warn on printing a variable whose name looks like a secret's |
| `harness_file_written_by_shell` | `harness-surface-is-declared` | Deny the plain shell forms of writing, moving onto, deleting (`git rm` included, `--cached` excepted) or re-permissioning a harness file (`.claude/`, the hooks, the guards and their registry, `rig.config.json`, everything under `rig/`, `.git/config`, `.git/info/exclude` and `.git/info/attributes`); edits go through the editor, where `harness_surface` sees them |
| `gate_output_truncated` | `never-truncate-a-gate` | Warn when `rig gates`, `compiler`, `causal_lint`, `causal_graph`, `verify` or `mcp_health`, however it is started, is piped to `tail` or `head` |
| `outward_publish` | `no-outward-publish-without-asking` | Warn on common publish commands |
| `agent_publish_unasked` | `no-outward-publish-without-asking` | Deny an MCP tool, under any server name, whose name starts with publish, upload, share, post, deploy or send, unless the person's last message asks for that; with no transcript to read, it is not proven that they asked, and the call is refused (H-17) |
| `commit_needs_the_owner` | `approval-to-build-is-not-approval-to-commit` | Ask the person before the agent's `git commit` (with `-C`, `-c` and git's global options, after `cd ... &&`); text that only mentions a commit is not asked about |
| `push_needs_the_owner` | `no-outward-publish-without-asking` | Ask before `git push`, `gh pr merge` and a `gh api` call that writes (`-X`/`--method` PUT, POST, PATCH or DELETE) |
| `repository_write_needs_the_owner` | `no-outward-publish-without-asking` | Ask before an MCP tool that commits to or merges in a remote repository (`push_files`, `create_or_update_file`, `delete_file`, `merge_pull_request`, `create_commit`, `update_ref`, under any server name) |
| `person_only_rulings` | `a-person-makes-the-ruling` | Deny ratifying the constitution (`rig constitution` with `--ratify`), delegating or revoking an enforcer (`rig enforcers` with `--delegate` or `--revoke`), and `rig remove`, however the rig command is started |
| `heredoc_escape` | `write-escapes-with-the-file-tool-not-a-heredoc` | Deny a heredoc whose text holds a backslash escape, unless it writes outside the repository; a project may set it to warn |
| `store_queried_before_freshness` | `check-freshness-before-trusting-a-derived-store` | Warn on the first `rig-graph` or `rig-docs` query of a session before its freshness check |
| `plan_narration` | `plan-states-the-settled-end-state` | Warn on an edit to a plan under `docs/records/plans/` whose new text narrates how it got there ("we first tried", "it turned out", "on second thought") |
| `live_system_probe` | `no-active-probes-in-production` | Warn on a shell command that reaches a system named `prod` or `production` with `curl`, `wget`, `http`, `psql`, `mysql`, `mongosh`, `mongo`, `redis-cli`, `kubectl exec` or `ssh` |
| `agent_memory_outside_repository` | `what-is-worth-remembering-goes-in-the-repository` | Deny a Write or Edit into the agent's own memory folder (`.claude/projects/<project>/memory/`), which is outside the repository |
| `agent_memory_written_by_shell` | `what-is-worth-remembering-goes-in-the-repository` | Warn on a shell write or copy into that memory folder |
| `settled_ruling_called_open` | `what-is-worth-remembering-goes-in-the-repository` | Deny, once, through the `Stop` hook: a final message that calls a decision open when no rulings lookup ran in the turn (`rig rule --list` or `--show`, a read of `rulings.json`, the `rig-docs` `ask` or `conflicts` tool) |
| `shell_script` | `a-script-is-checked-before-it-runs` | Deny a shell call whose code ShellCheck finds a first-tier fault in, read before it runs: the command, each script file it runs directly (`./x.sh`, `bash x.sh`, `source x.sh`), code given to `bash -c` and a heredoc fed to a shell. A second-tier finding is denied once, then put to the person if it comes back; the rest are warnings. A `Write` or `Edit` of a script is linted and warned about, never refused (H-27) |
| `powershell_script` | `a-script-is-checked-before-it-runs` | Deny the same for PowerShell code, read with PowerShell's own parser: a PowerShell call, a `.ps1` it runs, and `powershell -File` or `-Command` started from a shell call. Refused: a recursive delete whose path is the root of the drive when its variables are empty, a deleting script without its strict header, and a script that does not parse (H-27) |
| `next_plan_in_a_closed_session` | `a-new-unit-starts-in-a-new-session` | Ask the person before a `Write`, `Edit`, `MultiEdit` or `NotebookEdit` that would create a plan, in a session whose commit has already closed a unit: a `*.md` directly in the plans folder that does not exist yet, not `README.md`. The prompt names the plan the session closed, when, and the new file. Allowing it goes on in the same session; a cleared or new context is not asked ("The next plan in a session that closed a unit", below) (H-29) |

### The next plan in a session that closed a unit

`next_plan_in_a_closed_session` is a reminder with a prompt (H-29). The
commit that closes a unit marks each session that worked on it in the local
log ([spec/self-evaluation.md](../../spec/self-evaluation.md), "The sessions
ledger"). When such a session goes to write a new plan, the guard answers
`ask`, and Claude Code shows its own permission prompt with the reminder.

- **What it reads.** The edit tools, on a file that does not exist yet and
  is a plan as the plan gate reads one: a `*.md` directly in `paths.plans` of
  the committed config, not `README.md`. An edit to a plan that exists, a
  file in a folder under the plans folder (a draft) and a file anywhere else
  are not asked about. A plan made through the shell is not seen.
- **Which session.** The one whose marker in the local log, for this agent
  and this session, names a closed plan, with no `SessionStart` of source
  `clear` or `startup` logged after it. After `resume` or `compact` the
  session is still asked. A new session, a fork and a session that closed
  nothing are never asked.
- **It fails open.** A local log that is missing, unreadable or holds a line
  that is no JSON, and a config that cannot be read, raise no prompt and
  never halt the guard.
- **What is recorded.** The log row for the prompt names the plan asked
  about, and the next commit's ledger line counts it under `boundary`.
  Nothing records that the prompt was allowed; the ledger counts the plans
  asked about that exist when its line is written.
- **Switching it off.** As any entry: `{"off": true, "reason": "..."}` in
  `rig/guard-rules.json`, or declined at `rig seeds review`.
- **An agent that cannot ask.** The entry holds `cannot_ask: "warn"`: under
  Codex, and in Cursor before a file write, the agent is told the reminder
  and the write goes on. An asking entry without the field is refused there,
  as before.

### The script check

`shell_script` and `powershell_script` read code; they run none of it.
ShellCheck and a PowerShell helper take the code on standard input and print
what they find. The guard starts nothing else for them.

| Tier | What is in it | What the guard does |
|---|---|---|
| 1 | A recursive delete whose path can come out empty or as the root (`rm -rf "$A/$B"`, ShellCheck's SC2115 and SC2114); a `cd` with no exit on failure in code that holds a destructive command (SC2164); a `find` that deletes from a start path made only of variables; in a script file, a recursive delete with a variable in its path and no `set -eu` before it (PowerShell: no `Set-StrictMode -Version Latest` and `$ErrorActionPreference = 'Stop'`); a parse error; a `shellcheck disable` directive naming one of these | Refuses the call, naming the line, the code and the fix |
| 2 | In a script file: a warning, or an unquoted variable (SC2086), on a line that deletes, moves or overwrites | Refuses once, so the agent fixes it. If the same finding is there on the next run in the session, asks the person |
| 3 | In a script file: every other warning | Lets the call through with up to five findings attached |

An inline command gets the first tier only, and only when it holds a deleting
command. A call with nothing to read (`ls`, `git status`) starts no checker.
The checks for one call share a budget of seven seconds by default; a project
on a slow machine raises it with `scripts.seconds` (1 to 120), and a call
whose tool has not answered in time is refused, naming the setting.

A project sets its own policy under `scripts` in `rig.config.json`
([spec/gates.md](../../spec/gates.md), "The script gate"): `tiers` moves a
code to another tier (a first-tier code only with a reason), and `accepted`
names a script the project cannot change, by path and hash. A refusal of a
script file prints the entry ready to paste.

**ShellCheck is a prerequisite.** `pip install "intellirig[shellcheck]"`
brings it where its package has a build (Windows x64, macOS, Linux x64);
elsewhere it comes from the system's package manager. It is looked for on
`PATH` and then beside the Python that runs the guard. While it is absent, or
PowerShell is, a script run or a recursive delete is refused with the install
line, and every other command is untouched. `rig join` says so on a machine
that lacks either.

### What a command entry matches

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
with `basenames` matches by file name wherever the file is, and one with
`outside` (regular expressions) matches a full path beyond the repository,
as `agent_memory_outside_repository` does. An entry's `tools` names the
tools it checks, in place of its kind's own: the shell tools for a command
entry, the edit tools for a path entry (`secret_file_read_by_tool` names
`Read` and `Grep`).

A command entry names a rig command with `{rig:NAMES}` in its pattern (H-28),
`NAMES` being one or more tool names separated by `|`: `{rig:remove}`,
`{rig:gates|verify}`. The guard expands it (`rig_rx` in `rig_guard.py`) to
every way of starting one of those tools:

- the installed command: `rig` or `intellirig`, with or without `.exe`,
  `.cmd` or `.bat`, behind any path (in quotes, a path that holds a space),
  then the tool;
- an interpreter (`python`, `python3`, `python3.12`, `py`, with or without
  `.exe`, behind any path, with its options, `-X` and `-W` with the value
  that follows them), then `-m intellirig` and the tool, or the dotted
  module, `-m intellirig.<tool>`;
- the same interpreter, then a path ending in `intellirig`, with or without
  `/__main__.py`, then the tool: the form IntelliRig's own repository runs
  its source by.

The expansion matches only where a command starts: at the start of the
command, or after `;`, `&`, `|`, `(`, `{`, `$(`, a backtick or a line break.
Before the command it allows any number of these: a variable assignment
(`NAME=value`), `env`, `command`, `exec`, `nohup`, `time`, `sudo`, `then`,
`do`, `else`, `uv run` and `uv tool run` with their options, `uvx` and
`pipx run`. The words after the tool name are matched as the entry writes
them. Each part is read one way only, so a long command that starts no rig
tool is given up at once.

So a mention is not a command. `grep -n "rig remove" README.md`, a commit
message that holds the words and a search for `python core/intellirig remove`
are let through, and so is any other tool in each of these forms
(`rig status`). The expansion is a net, and these are its known holes. A
quoted string that holds one of those separators just before the words
(`"docs; rig remove explained"`) is still read as a command. And these are
not read:

- the words where no command starts with them: in a string given to another
  shell (`bash -c "..."`, `eval`), in a command built from a variable or by
  `xargs`, and in an inline program (`python -c`) that imports a tool;
- a command behind a shell keyword other than `then`, `do` and `else`
  (`if rig <tool>; then`, `while`, `elif`, `!`), behind a listed prefix
  given an option (`sudo -u me`, `env -i`, `time -p`), or behind a wrapper
  not listed (`timeout 5`, `nice`, `winpty`, `cmd /c`);
- `pythonw`; `-m` joined to another flag or to the module (`python -Im`,
  `-mintellirig`); the module written `intellirig.__main__` or in quotes;
- the tool name in quotes, or on the line after a backslash;
- `uvx intellirig@<version>`;
- the source started from inside its own folder (`python . <tool>`,
  `python __main__.py <tool>`).

`person_only_rulings`, the rig half of `gate_bypass` and
`gate_output_truncated` are written this way. The guard lint
(`guard_lint.py`) holds the form. It refuses a shipped entry whose pattern
spells a rig command out (`intellirig` or `(?:intelli)?rig` outside the
placeholder), and one holding a placeholder the guard does not expand: it
knows `{paths}` and `{rig:NAMES}`. In a shipped entry or one of the
project's own it refuses a `{rig:}` that names a tool this IntelliRig does
not have, because that entry can never match. A project's own entry may
still spell a command out.

## Installing (for the bootstrapping agent)

`rig init` with `"agents": ["claude-code"]` does all of this. By hand, only
after the person approved the plan that lists these steps:

1. Import the seed's guard entries with `rig seeds import` (the `guard`
   group), and write `rig/guard-rules.json` holding `{"rules": {}}` for the
   project's own entries.
2. Merge the `hooks.PreToolUse`, `hooks.Stop`, `hooks.SessionStart` and
   `hooks.PostCompact` entries from
   `settings.example.json` into `.claude/settings.json`, and set
   `cleanupPeriodDays` to the number of days the person chose for keeping
   session transcripts. Keep every existing hook. If the file does not exist,
   create it with only this content.
3. Declare the two servers in `rig.config.json` under `mcp_servers`:
   `rig-graph`
   (`{"command": "{PYTHON}", "args": ["-m", "intellirig.graph_server", "{REPO}"]}`)
   and `rig-docs`
   (`{"command": "{PYTHON}", "args": ["-m", "intellirig.docs_server", "{REPO}"]}`).
   `rig join` writes `.mcp.json` from them for this machine.
4. For each seed rule named in the table above, write its overlay,
   `rig/rules/<name>.md`, with

   ```yaml
   extends: intellirig/<name>@<version>
   enforcement:
     kind: hook
     ref: "guard:<entry id>"
   ```

   so the rule records that a mechanism now enforces it. The seed file is
   never edited.
5. Add a line to the gates manifest: `python -m intellirig.guard lint`
6. Merge this adapter's surface fragment:
   `rig surface --merge <path to surface.fragment.json>`.
   The fragment lists the exact hook command from `settings.example.json`. If
   you changed that command, change it in `rig/surface.json` too.
7. Rebuild the causal graph and the registry, since rule files and harness
   files changed.

## Adding a project's own entry

Add an object to the `rules` of `rig/guard-rules.json`. Two examples:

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
  "why": "generated; run rig regen"
}
```

`command` matches a shell command; `path` matches the edited file, and
optionally the new text; `tool` matches any call to a tool; `mcp_freshness`
warns on a store queried before its freshness check; `plan_approved` is the
plan check described below. The shipped entries also use `surface`,
`hooks_path`, `heredoc_escape`, `unasked_publish`, `open_claim` (the `Stop`
hook), `session_boundary` ("The next plan in a session that closed a unit",
above) and `script_check`, which needs a `language` of `shell` or
`powershell` and whose finding decides, whatever the entry's `decision`
("The script check", above). An asking entry may hold `cannot_ask`, `warn`
or `deny`: what an adapter whose agent cannot put the call to the person
does with it; without the field the call is refused there. `rig_guard.py`'s docstring describes each but
`heredoc_escape`, whose row is in the table above. One more kind,
`guard_loads`, is for a project that keeps the guard's code in its own tree,
as IntelliRig's own repository does (H-26 Amendment 1): it refuses a Write,
Edit or MultiEdit that would leave a Python file in the guard's directory
unable to compile, naming the line and the error. No shipped entry uses it,
because an installed project's guard is in the package. In a `tool` entry, a
tool name starting with `^` is a regular expression. Every entry names the
rule it enforces, and that rule must exist: the lint fails otherwise. The
decision is `deny`, `warn` or `ask`. Start a new entry as `warn`, and promote
it to `deny` once it has shown no false positives.

## Check that it fires

Create an empty file `rig/reports/guard.trace`. The guard then appends one
line per tool call it judges; a `Stop`, `SessionStart` or `PostCompact` call
leaves no line. In IntelliRig's own repository, where the guard runs from
source, the file is `adapters/claude-code/.trace`. In a session, ask for
`git commit --no-verify -m test`: the call should be refused with the rule's
name, and the trace should show a `deny`. If the trace stays empty, the hook
is not firing: check the matcher, and that `rig` is on the PATH the session
sees (`rig --version`). Delete the
trace when done.

## What this guard does and does not cover

- **Fail closed, except for its own repair.** An unreadable registry or a
  check that raises refuses every call, and still allows a Write or Edit to
  the registries it reads (`rig/guard-rules.json`, the imported seed entries,
  `rig/seed-choices.json`), so the session can fix it. A defect anywhere
  else in the guard's own code is answered the same way (H-26 Amendment 1):
  the edit that repairs it is let through and every other call is refused
  with what was raised.
- **Input it cannot read is refused.** Empty input, input that is not JSON,
  and an object that names no tool in `tool_name` are each refused with the
  halt, and nothing is logged for them. The refusal of the last names the
  fields that arrived, so a person can see whose contract was spoken. The
  events the guard records and never judges (`SessionStart`, `PostCompact`,
  `PreCompact`) and `Stop` hold no tool by their contract and are answered
  as before. Up to 0.25.6 empty input and an object with no `tool_name` were
  allowed with nothing judged; from 0.25.7 an agent that calls this guard
  with another contract's field names is refused on every call (H-40).
- **The imported seeds are fixed, with no entry needed.** Built into the
  guard, so it holds in a project that imported no guard entries: a Write or
  Edit under `rig/seeds/` is refused, and so are the plain shell forms of
  writing, moving, deleting, re-permissioning or copying onto a file there.
  Only `rig seeds import`, `update` and `remove` write under `rig/seeds/`.
  What a project records about a seed rule goes in its overlay,
  `rig/rules/<name>.md`.
- **It keeps a small cache outside the project.** What the surface check
  found for the files as they are, and what a session has already shown
  (a plan's approval proven, a store checked for freshness, a script it was
  refused) are kept in `rig-guard/` under the machine's temporary folder,
  so a clean surface costs a few stat calls for each tool call. Where that
  folder is the project's root or under it, which is what Python gives when
  no temporary folder can be written, the cache goes to
  `rig/reports/guard-cache/` instead, which git ignores (H-40). Up to 0.25.6
  it was then written into the project as `rig-guard/`, untracked. Either
  folder may be deleted at any time.
- **It keeps a local log of what it was called for** (H-26). Every hook call
  appends one line to `rig/reports/sessions.local.jsonl`, which git ignores:
  the time, a hash of the session's id, the agent, the event, the tool, the
  decision, the rules that fired and the path of the session's transcript,
  and for a new plan the guard asked about, that plan's path (H-29).
  It holds the reasoning effort where the hook input carries it; the model
  at `SessionStart` only, the one event Claude Code documents it on; and at
  `SessionStart` and `PostCompact`, the `source` or `trigger` the input
  names. This guard writes no agent version: the ledger reads Claude Code's
  from the transcript. It holds no prompt, no tool input and no part of the
  summary a compaction made. A `SessionStart` or a `PostCompact` call is
  recorded and answered with nothing. A compaction is recorded when it has
  completed (H-29): 0.20.0 to 0.22.0 recorded it at `PreCompact`, before it
  ran, and `rig update` moves the registration. A `PreCompact` call from
  settings that still hold it is answered with nothing and not recorded.
  Claude Code's hooks reference does not say from which version
  `PostCompact` exists, nor what an earlier version does with an event name
  it does not know. At a
  commit the log becomes the committed sessions ledger
  ([spec/self-evaluation.md](../../spec/self-evaluation.md), "The
  sessions ledger").
- **A guard that cannot start blocks everything, while IntelliRig is set
  up.** When `rig` is not found and `rig.config.json` is tracked at `HEAD` or
  present, the hook command exits 2 and `onFailure: "block"` refuses the
  call. Its message says what to do: in project mode, install `rig` for your
  user at the project's version and run `rig join`, or, if the team removed
  IntelliRig, pull the default branch; in personal mode, reinstall it, or
  reinstall it and run `rig remove`. The repair is made outside the session.
  The command tells the two modes apart with the shell alone, so it needs
  only `git` and `sh` on the PATH (H-26). The same command is registered for
  `SessionStart` and `PostCompact`, where the same exit refuses nothing:
  the session has started, the compaction has completed, and the message is
  shown.
  Where IntelliRig is not set up at all, the call is let through with a note
  naming `rig leave` for what is left in the clone (H-20).
- **A version the project does not require blocks every tool call.** The
  guard refuses each one with the command that installs the required
  version. When the project requires an older IntelliRig than the one
  running, two calls are let through, because they bring the project up to
  it: `rig update`, alone or with `--dry-run`, `--to <version>` or both, or
  the same as `python -m intellirig update`. A version is digits and dots,
  so nothing rides along after it; the update itself refuses a version that
  is not the one running. A `SessionStart`, a `PostCompact` or a
  `PreCompact` call is never refused for the version.
- **It sees a call's input, not its result.** It cannot judge what a command
  printed.
- **It sees only the tools its matchers name.** The first `PreToolUse`
  matcher sends the shell, read and edit tools; the second sends the
  `rig-graph` and `rig-docs` tools, MCP tools named for publishing, and MCP
  tools that write to a remote repository (H-20). A new tool is unguarded
  until a matcher lists it. `rig guard lint` refuses a guard entry naming a tool
  the matcher does not send.
- **It never grants permission.** A call it allows still goes through the
  person's own permission settings.
- **It is a pattern matcher.** A command that reaches the same end by another
  spelling passes. The guard catches the ordinary case; the commit gates and
  the owner's review remain.
- **The script check reads what it can find, and says what it cannot.** A
  script whose path holds a variable set elsewhere, a script the same call
  writes and runs, and `curl ... | sh` are refused, because they cannot be
  read first. So are a script over 1 MiB, which is not read, and a script
  named to a shell or to PowerShell, or by its extension, that cannot be
  opened. What it does not see at all: code an interpreter runs
  (`python -c`, `node -e`, `shutil.rmtree`); a script reached through `make`,
  `npm run` or another script; a batch file; a path whose variable holds a
  wrong but non-empty value; a delete through the PowerShell pipeline
  (`Get-ChildItem | Remove-Item`); and a script pasted from a chat into a
  terminal, which no session sees. For those, the seed rules beside the check
  (`a-deleted-path-is-proven-non-empty`, `a-script-fails-closed`,
  `a-delete-is-confined-to-a-root-the-script-made`,
  `a-script-handed-over-names-what-it-deletes`) are the only guard.
- **The person can turn hooks off.** Setting `RIG_DISABLE_GUARD` in the hook's
  environment makes it allow everything; that is the owner's switch, and a
  session cannot set it for itself.
## The plan check

With `plan.enforce` on, an edit to code is refused unless the newest open plan
allows code and its approval is proven. With no open plan it is refused.

The plan allows code when it passes what the commit gate asks of a plan
before code (`plan_problems` in `plan_gate.py`): an `approved:` record with
`by`, `at` and `message`, `by` being the repository's git identity; every
required section; the seal, which is the text still being the text that was
approved and every amendment having its ruling; a well-formed acceptance
table; and, for a plan approved on or after `plan.standing_from` or
`memory.refresh_from`, its Standing rulings section and a current recall
refresh. A plan-deferral record
(`kind: plan_deferral`, naming the deferral the plan is owed under) allows
code with the record alone checked.

The approval is proven when the record's message appears in a **user turn**
of this project's session transcripts, at the recorded time. An approval the
agent wrote into the plan itself is not in a user turn, so it is refused. An
approval the person sent while the agent was working is kept by Claude Code
as a queued record, never as their turn, so it cannot be proven either: the
refusal names the queued message and says to send the words again as an
ordinary message (H-39; `rig rule` and `acceptance_table --settle` give the
same sentence). A dependency install from the shell counts as a change to
code.

This check, the surface check and the script check import the harness core
from the installed package. If it cannot be imported the guard halts every
call; the package is mended by reinstalling it, outside the session.

The transcript layout it reads is the one observed in the originating practice,
not a documented interface. If Claude Code changes it, approvals stop being
found and code edits are refused until `transcripts.py` is updated. Verify it
in a live session before turning enforcement on.

## Tests

```
python -m pytest adapters/claude-code/tests -q
```
