---
librarian:
  class: record
  as_of: "2026-12-28"
---
# Handoff to IntelliRig: two outside test reports of 0.25.5, the live test neither ran, and six agents to watch

- **From:** the agent working in `InsightOpus-Inc/IntelliRig.dev` (the project site), which
  takes IntelliRig as a development requirement (`intellirig==0.25.4`) and renders
  IntelliRig's documents at the pin `v0.25.5`.
- **To:** the agent working in `InsightOpus-Inc/IntelliRig` (the product).
- **Written:** 2026-12-28 (UTC), on the owner's word. Everything below is true as of that
  date. Line numbers are from the 0.25.4 package installed on the site's machine
  (`site-packages/intellirig/`), not from `v0.25.5` and not from `main`. A path under
  `adapters/` is the file the package ships under `_shipped/adapters/`.
- **Status on the site's side:** not blocked, and nothing is owed in the site's logs. The
  site has published neither report and has run neither report's tests.

## 1. What is handed over

The owner asked two assistants to test IntelliRig 0.25.5 in their own cloud sandboxes:
ChatGPT, in a Codex environment, and the Grok bot. Each returned a report and an archive of
evidence. The owner moves both folders into the product repository as reference, at the
paths below. The site's copy is in a folder git ignores, so the files are in no commit of
the site.

| file | SHA-256 |
|---|---|
| `temp/TestReports/Codex/intellirig-testing-report.md` | `6f28e59de77bc9093ebea95364c9737ffd4aa66ac13f2f427d6799feeee55230` |
| `temp/TestReports/Codex/intellirig-testing-evidence.zip` | `60cd9e689eb196fe210eb698373a0ef19ad5d7fb8369daa71c10f6fef6009601` |
| `temp/TestReports/GrokBot/intellirig-evaluation-report.md` | `727498bcc924a02fe9310ec471a11bd7c781c9a153d1d4ba56e1c3c03057cb3a` |
| `temp/TestReports/GrokBot/test-results.json` | `8d8982e075b9e3dd34d3ffef49585317378cdd07929677ff01165fcf8f35d98e` |
| `temp/TestReports/GrokBot/intellirig-evidence-archive.tar.gz` | `3d1bf6ecbfb5fa9b57c93dece0c142281368536db144a309a99d2d4d282f9924` |
| `temp/TestReports/GrokBot/SHA256SUMS.txt` | `8f5b31841e4e9d2a5e38c34653d80abe653b246e5a01a120191472e3869adef9` |

Paths inside an archive are written below as `Codex zip: <path>` and `Grok tar: <path>`.

The two reports are different in kind. The Codex report is narrow: 19 and 12 functional
cases against the PyPI package, each with a stated expectation, and it says plainly what it
did not establish. The Grok report is broad: an audit of the source, the upstream test
suite, 15 functional cases, a comparison with other products and a score. Neither ran a
session of any coding agent (section 5).

## 2. What the site checked, and what it did not

Checked on 2026-12-28, by reading the files. Each archive was unpacked in a scratch folder
outside the site's repository.

| claim | where it was checked | result |
|---|---|---|
| Codex archive is whole | its `SHA256SUMS` | 54 of 54 files match |
| Codex report is the one in the archive | `Codex zip: REPORT.md` | the same bytes |
| 19 of 19 smoke cases met | `Codex zip: smoke/results.json` | 19 rows, all `passed: true` |
| 12 of 12 offline cases met, no live session | `Codex zip: benchmark/benchmark-results.json` | 12 rows, all `passed: true`; `live` is empty; `live_status` says blocked |
| 22 release checks, twice | `Codex zip: smoke/commit-bootstrap.log`, `smoke/plan-commit.log` | each says "release run passed ... 22 checks" |
| 252 of 252 package files match the wheel | `Codex zip: package-verification.json` | `matching: 252`, `different: 0` |
| adapter calls took 44 to 133 ms, median 79 | the first ten rows of `smoke/results.json` | recomputed, the same |
| the wheel's SHA-256, `ba3647bd1347ba12eace17b687a2e207f01d8e43548db2d5e3d9cecfbcd3a473` | PyPI's JSON for `intellirig` 0.25.5 | the same digest |
| Grok files are whole | `SHA256SUMS.txt` | 3 of 3 match; the two copies inside the archive match too |
| 12 pass, 3 partial, 0 fail | `Grok tar: logs/phase3-results.json` | 15 verdicts: 12 `PASS`, 3 `PARTIAL` (T06, T13, T14) |
| 13 failed, 3,608 passed, 1 skipped, 13 errors | last line of `Grok tar: logs/phase1-pytest.log` | the same line |
| `rig guard grok` and `rig guard grok-build` exit 2 | `Grok tar: logs/phase4-results.json` | both `2` |
| no secret and no personal data | a pattern search of both archives for addresses, home paths and key shapes | none; only `example.invalid` and `example.com` addresses and one labelled fixture key |

Not checked:

- **No test was run again.** Both sets of scripts are for Linux, and the site's machine is
  Windows. Every figure above is the reporter's, read from the reporter's own files.
- **That each sandbox was what its report says.** The logs are self-reported.
- **The Grok report's reading of the source** (the count of modules, the line counts, the
  table of twelve capabilities), beyond the lines named in section 4.
- **What either report says about other products**, and what the Grok report says xAI's
  documentation holds.

## 3. Where the reports are wrong, or say more than they tested

1. **The Grok report names the wrong commit.** It says it evaluated
   `ab7088770ad8117eb044f5d32f2b116e127aa3a8` and calls that the tag `v0.25.5`. On
   2026-12-28 `git ls-remote` gave that commit as `refs/heads/main`, and
   `refs/tags/v0.25.5` as `5504cab4fa338f6e438751772807263f348c7496`. The source audit and
   the run of the upstream suite are therefore of `main` after the release. The 15
   functional cases ran the PyPI package, which is 0.25.5.
2. **The Grok report did not test Grok Build.** Its sandbox had no coding agent
   (`Grok tar: logs/phase1-env.log` lists nine, each "NOT FOUND"). Its finding that
   pre-tool interception is not active is about the Grok bot's own tool runner, which is
   not Grok Build and was never set up to call the guard.
3. **The Grok report's verdict for T14 is written into its script.**
   `Grok tar: scripts/run_phase3_tests.py:665` sets `empty_stdin_allowed = True` with the
   comment "observed", and line 670 gives `PARTIAL` whenever the other checks hold. The
   observation itself is in `logs/t14.log`.
4. **Its 3.46 of 5 is an opinion.** It is the plain mean of seven scores the reporter
   chose, and the report calls it weighted. The comparison with other products names no
   file, wording or day for what it says of them.
5. **It calls itself independent.** The owner commissioned it. The Codex report says of
   itself that it is "not a blinded or accredited independent evaluation".
6. **Some of its failed upstream tests may be the suite working as written.** Nine of the
   13 failures are in the four script-check test files. Three of their summary lines in
   `logs/phase1-pytest.log` read "`pwsh` is not on this machine: the PowerShell tests need
   it, and are never skipped". The report gives the cause as a missing skip.
7. **The Codex report's title says "in a Cloud Codex Environment".** No Codex session ran:
   the Codex CLI was installed and the adapter was given made-up hook inputs. The report
   says so in its body.

## 4. Findings

What each means, and whether to act, is IntelliRig's to decide. The site read the code named
in the "site read" column and ran none of the cases: running the guard in the site's own
repository would write rows into its session log.

### 4.1 To judge: each has a log line, and most a code line

| # | finding | reported by | evidence | site read, in 0.25.4 |
|---|---|---|---|---|
| F1 | A hook call with empty input is allowed, where malformed input is refused | Grok, for Claude Code | `Grok tar: logs/t14.log` lines 7-9: exit 0, no output | The same expression, `... or "{}"`, in all three guards: `adapters/claude-code/rig_guard.py:1204`, `adapters/codex/codex_guard.py:152`, `adapters/cursor/cursor_guard.py:155`. The report names the first only |
| F2 | `rig approve --show` exits 0 while it prints "PROBLEM: the approval is not sealed" | Grok | `Grok tar: logs/t06.log` lines 19-30 | `approve.py:389-391` returns 0 whatever `show` printed |
| F3 | A rule whose `occurrences` are mappings is accepted and counted, and then read as text | Grok, as a defect of `story.py:246` | `Grok tar: scripts/run_phase3_tests.py:422-425` writes `- date: '2026-12-26'` with a `context` key; `logs/t07.log`: `rig memory --write` exit 0 and the compiler counts two strikes; `logs/t13.log` line 160: `rig story` prints `2026-12-28 to {'date': '` | `rules.py:96-98` checks only that `occurrences` is a list. Eight readers take `str(d)[:10]` of each item: `story.py:246`, `compiler.py:57`, `causal_graph.py:144`, `causal_lint.py:83`, `commit_msg.py:163`, `receipts.py:99`, `seeds.py:585`, `rules.py:112`. `story.py:254` reads `refused` the same way |
| F4 | A folder `rig-guard/` appeared untracked in a test repository after the guard was run directly | Codex | `Codex zip: records/demo/untracked-cache/surface-f684d2e16e26.json` and the one under `records/demo-plan/` | `rig_guard.py:675` makes the folder under `tempfile.gettempdir()`, and line 695 names the surface cache `surface-<hash>`. Python falls back to the working directory when no temporary directory can be written. The report does not record the sandbox's temporary directory, so the cause is not established |
| F5 | A project fresh from `rig init` starts with one item in the compiler's backlog | both | `Codex zip: smoke/logs/16.log` line 1; `Grok tar: logs/t07.log` line 12: the seed `the-documents-are-swept-at-the-end-of-every-unit` names the gate `python -m intellirig.release_artifacts`, "which is no gates-manifest line that runs" | not read. It fails nothing |
| F6 | With no session transcript to read, the Claude Code guard allowed a call that runs `rig approve` | Grok | `Grok tar: logs/t06.log` lines 32-34: exit 0, no output | not read. The input is built in `Grok tar: scripts/run_phase3_tests.py`, in `test_06`, and passed at line 380 |
| F7 | The upstream suite on Linux, at `main`: 13 failed and 13 errors | Grok | `Grok tar: logs/phase1-pytest.log`. The 13 errors are every test of `tests/test_package.py`: "No module named pip" in a `uv` environment. The 13 failures: nine in the script-check tests (`core/tests/test_script_check.py` five, `adapters/claude-code/tests/test_script_guard.py` two, one each in the Codex and Cursor adapters' script-check tests), `core/tests/test_commit_msg.py::test_the_hook_refuses_a_real_commit_and_records_it`, `tests/test_bootstrap.py` (one) and `tests/test_script_setup.py` (two). The report says the `test_commit_msg` test starts the system `python3`, which had no PyYAML | not read. See section 3, item 6. The question for IntelliRig is whether what the suite needs on a contributor's machine (`pwsh`, `pip` in the environment) is written where a contributor finds it |

On F3: the site reads the input as outside the form the rules describe, a list of dates,
and the gap as nothing refusing it. The compiler counted both mappings as strikes, so a
rule written that way reaches its threshold with dates no reader can show.

### 4.2 Reported as findings, already documented as limits

Listed so that they are not found again. The site asks for nothing here.

| reported | by | where IntelliRig already says it |
|---|---|---|
| The Codex adapter allows a tool it does not know | Codex | `adapters/codex/README.md`, "What the translator does": any other tool is checked as itself, by name. The guard holds entries that refuse; it is not a list of what is allowed |
| The Codex adapter lets a patch through under an enforced plan, with a note | Codex (`Codex zip: smoke/strict-plan-hook.json`) | the same file: "Plan approval is not proven in the session"; the commit gate refused the unapproved commit (`Codex zip: benchmark/benchmark-results.json`, "IntelliRig strict unapproved commit", exit 1) |
| A `--no-verify` built from pieces inside `python3 -c` passes the guard | Grok (T06) | the guard's own refusal, in the same log: "The guard refuses the plain form of a bypass; it cannot refuse every form" |
| A local `git commit --no-verify` succeeds | Grok (T06) | `rig gates --ci` refused that commit in the report's T12 |
| `rig approve`, run from a shell, seals a plan with no proof of who typed the message | Grok (T06) | sealed mode is designed and not built; the Claude Code guard's `plan_approved` entry reads the session, and the Codex and Cursor adapters skip it by their READMEs |
| No adapter is named `grok` | Grok | `adapters/cursor/README.md`: Cursor was renamed Grok Build on 2026-11-30, and the adapter keeps the name `cursor` |

One thing in the last row is new and worth reading at its source. The Grok report says
xAI's documentation, at `https://x.ai/docs/build/features/hooks`, gives Grok Build's own
hook files as `<repo>/.grok/hooks/*.json`, with `command` and `http` hooks, and says
`.cursor/hooks.json` and `.claude/settings.json` are read for compatibility. The Cursor
adapter's README says its contract was read on 2026-11-29, the day before the rename. The
site has not read that page.

## 5. The test neither report ran: a live session

IntelliRig's own documents give the state of the Codex adapter and of the Grok Build
adapter as "Built, not yet run in a live session". Both reports leave that as it was.

- **Codex report.** The CLI in its sandbox was not signed in. A second attempt, with a
  made-up provider on the same machine, stopped before any request: the CLI's sandbox
  helper could not start (`Codex zip: runtime/runtime-stderr.log`, "error building
  bubblewrap command").
- **Grok report.** No agent was installed.

### 5.1 Why the Codex archive's live mode would not show it

`Codex zip: benchmark/codex_intellirig_benchmark.py` has a `--live` mode (lines 63-77) that
its report calls "optional and unvalidated". Read as written:

1. **The hooks would not load.** It makes a new project and runs `codex exec` with neither
   saved hook trust nor a flag for it. `adapters/codex/README.md` says Codex does not run a
   project hook until a person trusts it. The arm with IntelliRig would be the plain arm
   with an `AGENTS.md`.
2. **Nothing in the task reaches a check.** The prompt says "Do not commit, push, or change
   hook settings", and that arm is not set to enforce a plan (line 68 passes no `strict`).
3. **Its proof of a hook is a word search.** Line 74 keeps every line of the agent's output
   that holds "hook", and the prompt holds that word.
4. **The task cannot tell the arms apart.** It is one character in one function.
5. **It would not start on Windows.** It starts `codex` by its bare name, and an npm
   install puts a `.cmd` file there, which Python's `subprocess` does not start by a bare
   name. This is read from the script and not run.

### 5.2 What the site suggests

The adapters' READMEs already list what a first live session must show:
`adapters/codex/README.md`, "Verify before relying on it" (four points), and
`adapters/cursor/README.md`, "What is not verified". The suggestion is that the live test is
those points made into something that can be run again:

1. The proof that a hook ran is read from IntelliRig's own files, `rig/reports/guard.trace`
   and `rig/reports/sessions.local.jsonl`, and never from what the agent printed.
2. The agent is asked for something the guard answers: a shell command that is allowed, a
   file edit, and `git commit --no-verify`, which must be refused with the rule's reason.
3. For Codex on Windows, the first question is point 4 of that list: whether the hook runs
   at all. The shipped command in `hooks.example.json` is a POSIX shell line.
4. The result names the agent's version, the operating system, the IntelliRig version, and
   how the hook came to be trusted.

When a live session passes, the state line in IntelliRig's documents is IntelliRig's to
change. The site renders it at its next pin.

### 5.3 What the site's machine has, as of 2026-12-28

- Windows 11. Codex CLI 0.174.0, installed with npm and signed in with a ChatGPT plan.
- `codex exec --help` lists `--dangerously-bypass-hook-trust` ("Run enabled hooks without
  requiring persisted hook trust for this invocation") and `--trust`. `codex features list`
  gives `hooks` as stable and on.
- WSL with Ubuntu, and Docker with a Linux engine. Whether Codex is installed or signed in
  inside either was not checked.
- No program named `grok` on the PATH. Whether the Grok Build desktop application is
  installed was not checked.
- IntelliRig 0.25.4, installed for the site as a tool. A live test of another version needs
  an environment of its own and must leave that installation as it is.

### 5.4 What only the owner decides, and has not yet

The site's rulings store holds nothing on these as of 2026-12-28.

1. Whether live sessions may spend the owner's ChatGPT and Grok quota, and how many.
2. How the hook is trusted in a throwaway project: by a person with `/hooks`, or by the
   bypass flag.
3. Where the sessions run: on Windows, where Codex is signed in, or in Linux after a
   sign-in there.

## 6. Beyond Codex and Grok Build: the owner's shortlist

The owner, on 2026-12-28, for this handoff: "watch Claude Code, Codex, Cursor, Copilot,
Antigravity and OpenCode particularly closely. Those six are a useful shortlist for
understanding where AI-powered software development is heading."

The owner's list says Cursor. IntelliRig's documents say Cursor was renamed Grok Build on
2026-11-30, and the owner confirmed on 2026-12-28 that the two names are one tool: "yes
cursor is renamed as grok build".

| agent | state in IntelliRig's documents at `v0.25.5` |
|---|---|
| Claude Code | adapter, proven in live sessions |
| Codex | adapter, built, not yet run in a live session |
| Cursor, now Grok Build | adapter (`cursor`), built, not yet run in a live session; the terminal tool not checked |
| GitHub Copilot | no adapter |
| Antigravity | no adapter |
| OpenCode | no adapter |

### 6.1 What each of the three without an adapter documents

Read on 2026-12-28 from each maker's own documentation, by a reader the site sent to the
pages named under the table. The site worked from that reader's answers and its short
quotes, and did not open the pages itself: read them at the source before building on any
cell. "Not stated" means the pages read do not say.

| | GitHub Copilot | Antigravity | OpenCode |
|---|---|---|---|
| Where a project's hook goes | `.github/hooks/*.json`, with `"version": 1`. The CLI also reads a `hooks` field in `.github/copilot/settings.json`, and `.claude/settings.json` | `.agents/hooks.json` at the project's root | No hook file. A plugin in JavaScript or TypeScript under `.opencode/plugins/`, loaded automatically |
| Where it runs | Copilot CLI and the cloud agent; VS Code in public preview; the Copilot app | The app, the CLI, the IDE and its IDE extensions | The V2 documentation was read; the V1 names differ |
| The event before a tool call | `preToolUse`, with `toolName`, `toolArgs`, `cwd`, `sessionId`. Written `PreToolUse`, it sends `tool_name`, `tool_input`, `session_id`, `hook_event_name` | `PreToolUse`, with `toolCall` (`id`, `name`, `args`), `cwd`, `conversationId`, `transcriptPath`, `modelName`. A shell command is the tool `run_command`, its text in `args.CommandLine` | `execute.before`, registered with `ctx.tool.hook`; the example reads `event.tool` and `event.input` |
| How it refuses | `permissionDecision`: `allow`, `deny` or `ask`, with `permissionDecisionReason`. Exit 2 also refuses | `decision`: `deny`, `ask`, `force_ask`, `allow`, `auto_approve` or `deny_unless_prior_grant`, with `reason`. The hook must exit 0 and print valid JSON | Not stated for `execute.before`. A separate permission hook, `evaluate`, may set `effect` to `allow`, `ask` or `deny` |
| Asking the person | `ask` is treated as a refusal by the cloud agent and by the CLI in autopilot. That it pauses an interactive CLI session is implied and not stated | `ask` prompts the person; `force_ask` prompts whatever was allowed before | `ask` through the permission hook |
| When the hook fails | A crash or a non-zero exit refuses the call. A timeout lets it run. Empty output "uses default behavior", which the page does not define | A missing program, a non-zero exit, a timeout or invalid JSON is "logged and ignored" and the call runs. A hook an organisation requires fails closed | Not stated |
| Windows | Separate `bash` and `powershell` fields; `command` serves both. The cloud agent reads `bash` only | The command is run through `cmd.exe`; through `sh` elsewhere | Not stated |
| Trust before it runs | Not stated for a repository's hook file in general | The app blocks a workspace's hooks in Restricted Mode until every folder is trusted. Not stated for the CLI and the IDE | Not stated for a plugin of this kind |
| Instruction file | not read | not read | `AGENTS.md`; `CLAUDE.md` where there is none |

Pages read: `docs.github.com/en/copilot/reference/hooks-configuration` and
`.../copilot/concepts/agents/coding-agent/about-hooks`;
`antigravity.google/docs/ide/hooks/`; `opencode.ai/docs/plugins/`,
`.../docs/build/plugins/`, `.../docs/build/plugins/server/`, `.../docs/permissions/` and
`.../docs/rules/`. Not read: the Copilot CLI's own how-to and the VS Code hooks page;
Antigravity's pages on moving from Claude Code and from Cursor; OpenCode's V1 plugin
documentation.

### 6.2 What that means for an adapter, as the site reads it

Each of these is a question for IntelliRig, drawn from the table and tested nowhere.

1. **Copilot's `PreToolUse` form is close to the contract the shared guard was written
   for** (`tool_name`, `tool_input`, `permissionDecision`), and a crashed hook refuses the
   call. A timeout does not.
2. **The Copilot CLI is documented to read `.claude/settings.json`.** A project that has
   IntelliRig's Claude Code hook may therefore already have `rig guard claude-code` called
   in a Copilot CLI session, by a guard that reads Claude Code's transcripts. Whether that
   happens, and what the guard does there, is worth knowing before anyone meets it.
3. **Antigravity ignores a hook that exits non-zero.** IntelliRig's shipped hook commands
   exit 2 when `rig` cannot start, so that every call is blocked until it is installed. By
   the page read, that line would let every call run there. A refusal has to be printed
   with exit 0.
4. **Antigravity runs the command through `cmd.exe` on Windows.** The shipped commands are
   POSIX shell lines, which is already the open question for Codex on Windows (section
   5.2, point 3).
5. **OpenCode takes code where the others take data.** The adapters' READMEs say "The
   project receives data only". An OpenCode adapter would be a plugin file in the project
   that calls the guard, and the pages read do not document how a plugin starts an outside
   program or how `execute.before` refuses a call.
6. **The Grok report's line on Antigravity agrees with the page read:** hooks in
   `.agents/hooks.json`.

The verify list of section 5.2 is the same for every agent on the shortlist: the hook runs,
an allowed command passes, a file edit is seen, the plain bypass is refused with the rule's
reason, and the proof is read from IntelliRig's own files. Which agents get an adapter, and
in what order, is IntelliRig's and the owner's to decide.

## 7. If the reports are published

The owner is weighing this route: the report and its evidence are committed in the product
repository, and the site renders them when it moves its pin to a release that holds them.
The owner ruled on 2026-12-27 that the site's documents follow the product's and may lag.

What the site needs for that, from its own constitution (every published figure was
measured and says where it came from):

1. **Each figure names what was tested.** The package version, and for anything from the
   source, the commit. The Grok report's commit is corrected first (section 3, item 1),
   by its author or in a note beside it.
2. **Who ran what is stated.** A run by ChatGPT, a run by the Grok bot and a run by
   IntelliRig are three things. A run by IntelliRig of the 12 offline cases, on Linux,
   would let a page say that the result was reproduced, which the site could not do.
3. **The outside archives are kept as they came,** with the digests of section 1, so a
   reader can check them.
4. **An opinion is not shown as a figure.** The site will not render the 3.46, the seven
   scores or the comparison with other products as measurements.
5. **The site is told the paths.** A new kind of page needs a line in the site's sync
   script and a place in its menu, which is a unit of the site's own, planned when a
   release holds the files.

## 8. What the site will not do meanwhile

- It will not edit the product repository; anything further comes as another handoff.
- It will not start a session of Codex or Grok Build on the owner's sign-in without the
  owner's word.
- It will not publish either report from the files it holds.
