---
librarian:
  class: record
  as_of: "2026-12-16"
---
# H-27: Every shell and PowerShell script is checked before it runs and before it is committed

**Date:** 2026-12-16
**Scope:** the script check (`core/intellirig/script_check.py`) and its
PowerShell helper (`ps_script_check.ps1`); the session guard's `script_check`
kind and its two seed entries, `shell_script` and `powershell_script`; the
script gate in the gates manifest, offered by `rig init` and `rig update`;
the `scripts` block of the configuration; five seed rules; ShellCheck as a
prerequisite (the `shellcheck` extra, the pin, `preflight.py`, the advisory
from `rig join`); the registry's `level1_not_taken`; this repository's rule
`a-destructive-fixture-runs-first-where-nothing-can-be-lost` and the runner
under `tests/isolated/`; 0.21.0, no migration.
**Verdict:** PASS for commit: A1 to A27 and L1 to L5 pass, every finding is
fixed, accepted, deferred or a recorded strike, but findings 3 and 15, which
the first run on GitHub (M4) answers; the oracle deadline on two findings
from before this unit is the owner's to waive at the commit. M2 to M5 follow
the commit.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-16T16:58:09Z | "start on H-27" | The guard-script draft is planned as H-27 |
| 2026-12-16T17:19:35Z | "ok we have to be careful testing this though. cant have any mistakes leading to deletes" | Decisions 23 to 27: inert fixtures, a check that cannot run what it judges, a fenced process starter in the tests, no sample run by the build session, live sessions only in a container |
| 2026-12-16T17:34:09Z | "yes, rewrite H-27 with the tiers and the commit gate" | The plan covers every finding in tiers, not deletes alone, and adds the commit gate |
| 2026-12-16T21:29:25Z | "i dont want any generated test script on windows to impact this development pc" | Decision 28: the test modules pass in a Linux container and in Windows Sandbox before their first run on this machine |
| 2026-12-16T21:36:28Z | "yes go ahead" | Decision 29: the step is a standing rule of this repository, with a committed runner and a section in `CONTRIBUTING.md` |
| 2026-12-16T21:39:56Z | "H-27 plan approved as written" | The plan, sealed `2dac3c498789`: no deferral taken, every deferral on the path left |
| 2026-12-16T22:46:47Z | "yes, build the image and keep it, M1 completed on powershell terminal if you want to inspect output." | The container image is built and kept between runs (finding 1); M1 is done |
| 2026-12-17T01:07:37Z | "H-27 Amendment 1 approved as written" | Amendment 1, sealed `5c6cab490257`: the seed rule states prose and a project's overlay records the hook (finding 27); row A27 |
| 2026-12-17T04:33:07Z | "6,8,11,27,28,29,30 - accept suggestions. 25 - defer a cleanup and accept for now." | Finding 25 is accepted for now and its clean-up deferred as D-H-27-8. Where this record held a suggestion it is taken: finding 8 deferred as D-H-27-6; finding 29, L5 accepted on run 11 and the fixed budget deferred as D-H-27-7; finding 30 accepted as built. For findings 6, 11, 27 and 28 this record held a choice and no suggestion, and L3 is not named: the owner is asked, and nothing is read into the words |
| 2026-12-17T04:36:30Z | "6- accept as built. 11 - strike , 27 strike, 28 strike, accept L3" | Finding 6 stands as built; findings 11, 27 and 28 are strikes on `write-escapes-with-the-file-tool-not-a-heredoc`, `derive-conventions-from-the-corpus` and `an-asserted-line-moves-with-its-test`; L3 accepted |
| 2026-12-17T14:10:56Z | "28 - plan deferral, For an-asserted-line-moves-with-its-test at its second strike: plan the check on a deferral as D-H-27-9" | `an-asserted-line-moves-with-its-test`, at its second strike, is planned on D-H-27-9 (finding 31) |
| 2026-12-17T14:13:34Z | "yes" | In answer to "Do you approve H-27 Amendment 2 as written?": Amendment 2, sealed `638b5d4a36c9`, gives D-H-27-9 its row in the plan's path table, left by the owner |
| 2026-12-17T16:35:34Z | "commit h-27. acknowledge the D-H-11-2 history finding, waive D-H-10-5 for this commit" | The commit is made. The missed pickup of D-H-11-2 by H-19's plan is acknowledged as history in `rig/records/oracle-acknowledgements.json`; the oracle deadline is waived for this commit for D-H-10-5, in these words in the commit message |
| 2026-12-17T21:04:55Z | "yes" | In answer to "Shall I wait for the next nightly and then make one records-only commit marking H-27 M4 and M5, H-26 M2, H-23 M2 and H-24 M3, with your waiver for D-H-10-5?": the nightly of 2026-12-18 passed on 6ab7553, and the five rows are marked in one records-only commit made after H-28's, with findings 3 and 15 answered from M4; the oracle deadline is waived for that commit for D-H-10-5 |

The owner's choices at planning (ShellCheck is a prerequisite and the guard
refuses without it; a script that cannot be read is refused; `find` is the
guard's own check; the fail-closed header is required only when a variable is
in a deleted path) are in the plan's decisions and its appendix.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| causal_graph `--query-files` | fresh | the do-not-repeat lookup at planning, and again over the files decision 29 added: each open deferral it names has a row in the plan | |
| `rig lookup --write` | available | the do-not-repeat lookup at code complete, below | |
| pytest 9 | available | A1 to A26 | |
| ShellCheck 0.11.0 (`shellcheck-py` 0.11.0.1) | available | the shell half of the check; installed by the owner into the Python that runs the gates (M1), built into the container image, mapped read-only into the sandbox | |
| Windows PowerShell 5.1 and PowerShell 7 | available | the PowerShell half: 5.1 on this machine and in the sandbox, 7 in the container | |
| Docker, image `rig-isolated:1` | available | L5, the Linux container: no mount, no network | |
| Windows Sandbox, `wsb` 0.8.114.0 | available | L5, the sandbox: no network, one writable results folder | |
| the dependency sweep (OSV) | available | the pin `shellcheck-py==0.11.0.1`, at the start of the unit | |
| web-fetch agent | available | the pages cited below, read through its reports | |

### Documentation read

Read 2026-12-16 through the web-fetch agent's reports, before the code that
rests on each page was written.

| page | what was taken from it |
|---|---|
| shellcheck.net/wiki/SC2115, SC2114, SC2164, SC2086 | what each code reports and its fix. SC2164: "Having a `set -e` command anywhere in the script will disable this message, even though it won't necessarily prevent the issue", which is why the fail-closed header is this module's own check |
| github.com/koalaman/shellcheck/wiki/Directive | the `disable=` forms (with or without `SC`, ranges, `all`), which the first tier's directive check reads |
| github.com/koalaman/shellcheck, `shellcheck.1.md` | `--norc`, `--shell`, `--format=json1`, `-` for standard input, and the exit codes: 1 is "scanned with some issues", 2 to 4 are failures of the run |
| learn.microsoft.com, `Parser.ParseInput` | "Parse input that does not come from a file"; the page does not say in words that the input is never run (finding 14) |
| learn.microsoft.com, `about_powershell_exe` (5.1) and `about_pwsh` (7.6) | `-File`, `-NoProfile`, `-NonInteractive`, `-ExecutionPolicy` (for the session only; ignored off Windows); `-Command -` reads commands from standard input, which is why it is never used |
| github.com/actions/runner-images: Ubuntu 24.04 (image 20261129.29.1), Windows Server 2025 (20261207.357.1), macOS 15 arm64 (20261207.0585.1) | PowerShell 7.6.10 on all three; ShellCheck 0.9.0 from apt on Ubuntu and none on the others (finding 3); Windows PowerShell 5.1 is not mentioned on the Windows page (finding 15) |
| learn.microsoft.com, Windows Sandbox overview (updated 2026-10-08), its install page, its `.wsb` configuration page and its command-line page | the editions (Pro, Enterprise, Education; "Windows Sandbox is currently not supported on Windows Home edition"), the configuration's `Networking`, `MappedFolder` and `ReadOnly`, and for `wsb exec`: "there is no way to retrieve the output of a command run in Sandbox" |
| github.com/PowerShell/PowerShell, release v7.7.1 | the Linux x64 archive's name and its SHA-256, pinned in `tests/isolated/Dockerfile` |

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-16.json`, 2026-12-16T21:40:54Z, by
the OSV API over the pinned lines of `requirements-harness.txt` and
`core/requirements.txt`: 3 packages, `shellcheck-py==0.11.0.1` among them, no
finding. One line of `core/requirements.txt` is a range and has no version to
look up, as before this unit. ShellCheck itself is a GPL-3.0 program that
`shellcheck-py` downloads into the wheel; it is run as a separate program and
is an optional extra of the package, never a hard dependency.

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-17T16:36:39Z, over 70 paths changed since `66c20c78e890`, the last commit that changed a log.

```
BOOTSTRAP.md:
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice
  [ENTRY] 2026-11-30 owner: An update names shipped rules that resemble a local one, for the owner to decide
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
CONTRIBUTING.md:
  [ENTRY] 2026-11-29 owner: A project can offer its rules back
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
README.md:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/guard_lint.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/rig_guard.py:
  [OPEN ] D-H-10-1 blocked_by:owner cat:harness (declared 2026-12-01)
  [OPEN ] D-H-10-4 blocked_by:owner cat:harness (declared 2026-12-01)
  [OPEN ] D-H-10-8 blocked_by:owner cat:sensitive (declared 2026-12-01)
  [OPEN ] D-H-10-9 blocked_by:owner cat:sensitive (declared 2026-12-01)
  [OPEN ] D-H-11-3 blocked_by:owner cat:harness (declared 2026-12-03)
  [OPEN ] D-H-17-1 blocked_by:vendor cat:harness (declared 2026-12-09)
  [OPEN ] D-H-19-2 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-20-11 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-3 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-5 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-27-2 blocked_by:owner cat:harness (declared 2026-12-16)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/tests/test_script_guard.py (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/codex/README.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/codex/tests/test_codex_script_check.py (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/cursor/README.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/cursor/tests/test_cursor_script_check.py (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/hooks/fast-gates.txt:
  [ENTRY] 2026-11-29 owner: Leased enforcers: gates from an outside authority, under a recorded delegation
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/__init__.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/config.py:
  [OPEN ] D-H-10-1 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/config.py)
  [OPEN ] D-H-10-8 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/config.py)
  [OPEN ] D-H-25-3 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-26-6 blocked_by:owner cat:harness (declared 2026-12-15)
  [OPEN ] D-H-26-7 blocked_by:owner cat:harness (declared 2026-12-15)
  [OPEN ] D-H-27-7 blocked_by:owner cat:harness (declared 2026-12-16)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member (as core/rig/config.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/config.py)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as core/rig/config.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/init.py:
  [OPEN ] D-H-10-3 blocked_by:owner cat:harness (declared 2026-12-01) (as install.py)
  [OPEN ] D-H-10-7 blocked_by:owner cat:sensitive (declared 2026-12-01) (as install.py)
  [OPEN ] D-H-12-1 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-12-2 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-20-1 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-2 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-5 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-26-9 blocked_by:owner cat:harness (declared 2026-12-15)
  [OPEN ] D-H-4-4 blocked_by:owner cat:fix_tested (declared 2026-11-30) (as install.py)
  [ENTRY] 2026-11-28 owner: Teams: join, regen, and harness changes kept apart from product changes (as install.py)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness (as install.py)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member (as install.py)
  [ENTRY] 2026-11-29 owner: The rig command (as install.py)
  [ENTRY] 2026-11-29 incident: A plan named in prose is not closed, and the lint now says so (as install.py)
  [ENTRY] 2026-11-29 owner: Memory is never kept only where an agent can purge it (as install.py)
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source (as install.py)
  [ENTRY] 2026-11-29 incident: What the first real bootstrap showed (as install.py)
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness (as install.py)
  [ENTRY] 2026-11-29 owner: A constitution, for this repository and for every project that bootstraps (as install.py)
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install (as install.py)
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice (as install.py)
  [ENTRY] 2026-11-30 audit: The installer dates its records in UTC, and knows a rule it promoted under either guard entry (as install.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as install.py)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent (as install.py)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as install.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree (as install.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/join.py:
  [OPEN ] D-H-10-3 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/join.py)
  [ENTRY] 2026-11-28 owner: Teams: join, regen, and harness changes kept apart from product changes (as core/rig/join.py)
  [ENTRY] 2026-11-29 owner: The rig command (as core/rig/join.py)
  [ENTRY] 2026-11-29 owner: rig leave (as core/rig/join.py)
  [ENTRY] 2026-11-29 incident: join registers the servers in this repository, and status says what would (as core/rig/join.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/ps_script_check.ps1 (created):
  [OPEN ] D-H-27-3 blocked_by:owner cat:harness (declared 2026-12-16)
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/registry.py:
  [ENTRY] 2026-11-29 incident: What the first real bootstrap showed (as core/rig/registry.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/script_check.py (created):
  [OPEN ] D-H-27-1 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-27-3 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-27-4 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-27-7 blocked_by:owner cat:harness (declared 2026-12-16)
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/update.py:
  [OPEN ] D-H-4-3 blocked_by:owner cat:decision (declared 2026-11-30) (as update.py)
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for (as update.py)
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source (as update.py)
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness (as update.py)
  [ENTRY] 2026-11-29 incident: An update does not mistake a document class for a change to the document (as update.py)
  [ENTRY] 2026-11-30 audit: The installer dates its records in UTC, and knows a rule it promoted under either guard entry (as update.py)
  [ENTRY] 2026-11-30 owner: An update names shipped rules that resemble a local one, for the owner to decide (as update.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as update.py)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as update.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree (as update.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_script_check.py (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_seed_rules.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-26-audit.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-27-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-26-plan.md: none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-27-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-27-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-16.json (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
preflight.py:
  [ENTRY] 2026-11-28 audit: First run on Windows finds three defects
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] check-the-environment-the-person-runs (1 strikes, test): A check of the machine runs the program a person's shell would start, by its resolved path; a bare name started from inside another program can resolve to a different one
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] normalise-before-converting-a-fixture (1 strikes, prose): A test that converts data to one platform's form first brings it to a known form, because the fixture may already be in the target form
  [RULE ] read-back-what-a-tool-wrote (1 strikes, prose): A file produced through a tool is read back before it is handed to a person, because the tool can change what was written
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
prerequisites.json:
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
pyproject.toml:
  [OPEN ] D-H-11-1 blocked_by:consent=owner-publish-release cat:ops (declared 2026-12-03)
  [OPEN ] D-H-11-2 blocked_by:owner cat:harness (declared 2026-12-03)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
requirements-harness.txt:
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-12-08 incident: H-15: The suite runs on every Python IntelliRig supports, with the harness's pytest moved to 9
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-test-never-imports-from-conftest (2 strikes, test): A test file never imports from conftest; a name it needs is defined in the file or in an importable module, because with several conftest files in one run the module called conftest is whichever loade
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig.config.example.json:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig.config.json:
  [OPEN ] D-H-26-10 blocked_by:owner cat:harness (declared 2026-12-15)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-11-30 owner: H-2: Code changes in this repository need a plan the owner approved
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/memory.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/oracle-acknowledgements.json: none (no entry, open deferral or rule has touched this file)
rig/records/registry.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rig/records/sessions.jsonl: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-destructive-fixture-runs-first-where-nothing-can-be-lost.md (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/an-asserted-line-moves-with-its-test.md:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/derive-conventions-from-the-corpus.md (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/write-escapes-with-the-file-tool-not-a-heredoc.md:
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/guard/rules.json:
  [OPEN ] D-H-10-4 blocked_by:owner cat:harness (declared 2026-12-01) (as adapters/claude-code/guard-rules.json)
  [OPEN ] D-H-19-6 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-20-11 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-23-1 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-11-29 owner: A constitution, for this repository and for every project that bootstraps (as adapters/claude-code/guard-rules.json)
  [ENTRY] 2026-11-29 owner: rig leave (as adapters/claude-code/guard-rules.json)
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project (as adapters/claude-code/guard-rules.json)
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused (as adapters/claude-code/guard-rules.json)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/craft/a-delete-is-confined-to-a-root-the-script-made.md (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/craft/a-deleted-path-is-proven-non-empty.md (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/craft/a-script-fails-closed.md (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/practice/a-script-handed-over-names-what-it-deletes.md (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/practice/a-script-is-checked-before-it-runs.md (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/seed.json:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
skills/intellirig-bootstrap/SKILL.md:
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/distribution.md:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/gates.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/surface-and-registry.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/teams.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/isolated/Dockerfile (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/isolated/fence.py (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/isolated/run.py (created):
  [OPEN ] D-H-27-8 blocked_by:owner cat:harness (declared 2026-12-16)
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/isolated/sandbox_run.ps1 (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_bootstrap.py:
  [ENTRY] 2026-11-29 audit: A project with history can be bootstrapped in one commit
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_docs_sweep.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_isolated.py (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_package.py:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_release_runs.py:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_script_setup.py (created):
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_self_hosted.py:
  [ENTRY] 2026-11-30 incident: H-6: The status page reads a sharded release run as its shards, and the rule from its second occurrence
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-08 incident: H-15: The suite runs on every Python IntelliRig supports, with the harness's pytest moved to 9
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-test-never-imports-from-conftest (2 strikes, test): A test file never imports from conftest; a name it needs is defined in the file or in an importable module, because with several conftest files in one run the module called conftest is whichever loade
  [RULE ] an-asserted-line-moves-with-its-test (2 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] look-up-a-record-by-the-name-its-writer-gave-it (2 strikes, test): Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (18 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-change-the-guard-judges-by-leaves-every-repair-open` | the guard's new kind was composed whole on a copy of the tree, tested there, and written in one step with the file tool (decision 21, finding 19). The two seed entries were written only after the owner had installed ShellCheck (M1), because they are in force here the moment they exist; a script check that raises never halts the guard (`test_a_command_that_cannot_be_read_never_halts_the_guard`), and an edit with the file tools is never refused by it, so the repair stays open |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | written in this unit and applied from its first occurrence: the test modules of the check, of the guards and of the runner passed in the container and in Windows Sandbox before their first run on this machine, and again after the last change (L5, above) |
| `a-layout-change-ships-its-migration` | read: no migration, because no file of a project moves or changes its form; `scripts` is read with its defaults, the gate is offered with a question, and the entries and rules arrive as seeds (decision 22). A20 runs `rig update` on a project the version before laid out, answered yes, no and with no terminal |
| `an-asserted-line-moves-with-its-test` | applied in part, and struck (findings 26 and 28; the owner, 2026-12-17T04:36:30Z). Moved with the change after a search of the tests: the seed-rule count (106 to 111) in two tests, the list of `rig init`'s questions, the README's counts of seed rules, of this repository's own rules and, with the new overlay, of its overlays (fourteen to fifteen), and the adapter README's row per guard entry, which the documents' test reads. Missed by the search and found by a run: the practice count (61 to 63), the number of offers `rig update` makes (6 to 7) in two tests, and the number of seed rules `rig init` records a hook for (13 to 14) |
| `derive-conventions-from-the-corpus` | not applied where it mattered, and struck (finding 27; the owner, 2026-12-17T04:36:30Z): the plan gave the seed rule a `hook` claim without reading how the seed rules a guard entry holds state their enforcement. Amendment 1 puts the rule in that form. Applied elsewhere: the plan, this record, the runbook, the deferral lines and the overlays follow the previous unit's forms, read before each was written |
| `harness-surface-is-declared` | read: no settings file, hook registration or server registration changes; the guard's matcher already sends the shell and edit tools. The gates manifest gains a line here, named by the change-log entry |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | the plan was checked with `plan_gate --status` and `acceptance_table --check` each time before it was put to the owner, the last time with 36 rows and every deferral on the path as `leave (owner)`, one id per row |
| `the-rig-checks-itself-before-green` | L3 runs `python core/intellirig status` and `memory --health` after the last change and the last manual step; nothing is called green before it |
| `write-escapes-with-the-file-tool-not-a-heredoc` | every test, fixture text and regular expression was written with the file tools or as a script file first; one heredoc carrying an escape was refused by the guard and wrote nothing (finding 11) |
| `a-mode-variable-never-reaches-the-suite` | read: the unit adds no mode variable. The tests make a tool absent by patching the finder, not by an environment variable |
| `consult-the-operations-manual-first` | the release run is started as the commit hook starts it (`PYTHONPATH=core python -m intellirig.gates`) and the tests as `CONTRIBUTING.md` gives them; the throwaway runs go through the committed runner, whose three commands `CONTRIBUTING.md` now gives |
| `never-truncate-a-gate` | each gate, test and throwaway run wrote its whole output to its own file, which was then printed with every line; no run was piped through head or tail. Once, the level-1 gates' output file was first read through a filter that kept the failing lines, and then printed whole before anything was concluded from it |
| `the-catalog-is-rebuilt-after-the-last-edit` | the drafts are held out first, then `rig regen`, then `librarian --write`, after the last edit to the plan's rows and to this record |
| `the-documents-are-swept-at-the-end-of-every-unit` | the sweep above: each document `release.docs_describe` maps to a changed file and each living document touched was read against 0.21.0; 12 updated, two current |
| `check-the-environment-the-person-runs` | ShellCheck is found as a person's shell would find it, on `PATH`, and then beside the Python that runs the check, and it is started by that resolved path (finding 2); M1 was read back by running the program beside the gates' Python, not a bare name; `preflight.py` probes the same two places |
| `normalise-before-converting-a-fixture` | A7's carriage-return case writes its fixture as bytes with the line endings it names, so git's or the editor's conversion cannot change what is tested; the gate reads a staged script as bytes from the index |
| `read-back-what-a-tool-wrote` | the guard's file was compared byte for byte with the tested copy after the write (finding 19); the lines `rig regen` wrote for the six new rules were read back in `rig/memory.md`; what `rig init`, `rig update` and `rig seeds import` wrote in the fixture projects is read back by A20; M1 was read back |
| `a-test-never-imports-from-conftest` | the new test files define their helpers in the file or import them from importable modules (`tests/isolated/fence.py`, `intellirig.script_check`); none imports from conftest |
| `look-up-a-record-by-the-name-its-writer-gave-it` | the gate's manifest line is one constant, `config.OFFERED_GATES`, read by the code that writes the manifest, by the registry and by the advisory that looks for the line; the guard finds a second-tier finding it refused under the key it stored it with (path, code and the line's text) |
<!-- lookup:auto:end -->

## Parallel paths

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|
| `script_check.judge_call` | the Claude Code guard's `script_check` kind; the Codex and Cursor guards reach it through the same `rig_guard.evaluate` | each adapter turns the verdict into its own answer: Codex has no ask and refuses, Cursor answers `ask` | A1, A9, A11, A15 |
| `script_check.judge` | `judge_call` (a run), `judge_write` (a written script), `check` (the gate), `rig script_check <file>` | one reading of a script, so the three give the same code, line and tier | A19 |
| `script_check.policy` | the guard, the gate, the command line | one reading of `scripts`; `accepted` is honoured at a run and at a commit | A10, A17 |
| `config.OFFERED_GATES` | `registry.build` (a gate not taken is no problem), `update.offers` and `update.version_manifest`, `init.manifest_lines` | a gate added to the table without its question would be imposed by an update, or refused by the registry when declined | A20 |
| `config.scripts_problems`, `config.script_code`, `config.SCRIPTS_FIRST_TIER` | `config.validate`; `script_check` under its own names | one list of first-tier codes for the validation and for the check | A10 |
| `script_check.machine_advisories` | `rig join`; `rig update` shows join's output | one wording for a machine that lacks a tool | A20 |
| `tests/isolated/fence.py` | `core/tests/test_script_check.py` and the three adapters' script tests | each test module fences the process starter and checks its canary the same way | A22, A23 |

## The standard passes

| pass | applies? | result |
|---|---|---|
| Names consistent across layers | yes | the entries' names, the rule's name and the gate's command are the same in the seed registry, the adapter README (the documents' test reads the rows), the manifest and `OFFERED_GATES` |
| Signatures match every call site | yes | `judge`, `judge_call`, `judge_write` and `check` are new; `update.version_manifest` gained `taken`, and its one caller passes it |
| Configuration declared everywhere | yes | `scripts` has defaults in `config.py`, a line in `rig.config.example.json`, a table in `spec/gates.md`, and this repository's own value |
| No hardcoded thresholds or limits | yes | the 7-second budget and the five findings shown at a warning are constants in `script_check.py`, stated in the plan (decisions 7 and 15); the tiers, the quoting codes and the destructive commands are configuration |
| Data migration needed? | no | no file moves; `scripts` is read with its defaults (decision 22) |
| Access and tenancy scoping | no | no stored data |
| Deletion and erasure paths cover the new data | no | no stored data; the guard's per-session file gains each second-tier finding it refused, as the script's path, the code and the line's text, no more |
| Lint and type checks | yes | `guard_lint.py`: 27 entries, each naming a rule; `script_check` on the three hook scripts, `sandbox_run.ps1` and the helper: no finding |

## Documentation sweep

Each living document the change touches, and each document
`release.docs_describe` maps to a changed file, read against 0.21.0.

| document | result |
|---|---|
| README.md | updated |
| BOOTSTRAP.md | updated |
| CONTRIBUTING.md | updated |
| AGENTS.md | current |
| adapters/claude-code/README.md | updated |
| adapters/codex/README.md | updated |
| adapters/cursor/README.md | updated |
| skills/intellirig-bootstrap/SKILL.md | updated |
| spec/gates.md | updated |
| spec/distribution.md | updated |
| spec/surface-and-registry.md | updated |
| spec/teams.md | updated |
| spec/threat-model.md | current |
| docs/history/change-log.md | updated |

Result: 12 updated, 0 deferred

Notes: `CONTRIBUTING.md` gains "What your machine needs" and the route for
each kind of machine. The adapter README gains a row per entry, the section
"The script check" and what the check does not see. `spec/gates.md` gains
"The script gate". `README.md` now counts 111 seed rules and six rules of
this repository's own. `AGENTS.md` points at `BOOTSTRAP.md` and says nothing
of prerequisites. `spec/threat-model.md` was read because it says what a
guard that reads shell commands cannot stop; that stays true, since the
check is a net for mistakes and not a boundary. `rig.config.example.json`
gains the `scripts` block and the version.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | The approved plan contradicts itself on the container image: decision 28 has it "built once", and the forbidden actions name an image left behind after a run. Removing it means the full download at every run. | low | as the owner decided, 2026-12-16T22:46:47Z: "yes, build the image and keep it". `rig-isolated:1` (447 MB) stays; `python tests/isolated/run.py image --remove` removes it |
| 2 | On this machine `pip` puts ShellCheck beside Python, in a folder that is not on the shell's `PATH`. The check looks on `PATH`, then in the scripts folder of the Python running it. | info | as built; `test_a13_shellcheck_is_found_beside_the_running_python` |
| 3 | GitHub's Ubuntu image carries ShellCheck 0.9.0 from apt, and the check takes the first `shellcheck` on `PATH`. Which one a job uses depends on whether the Python the workflow sets up comes first on `PATH`. The tests assert codes and tiers, not a version; a difference between the two versions would show as a failing test at M4. At M4 (tier 1 run 50142799057, 2026-12-17) no test failed on Ubuntu, so no difference shows in what the tests assert. The log shows shellcheck-py 0.11.0.1 being installed and does not show which `shellcheck` the check then ran, so which of the two ran is not known. | low | answered in part at M4; which one ran stays unknown, and the workflow installing ShellCheck itself is D-H-27-5 |
| 4 | Container run 1 found a defect the Windows runs could not: on Linux `.\bare.ps1` in a PowerShell call was not resolved, so the script was not read. PowerShell takes either separator on every system. | medium | fixed before any host run; `test_a12_a24_a_powershell_file_needs_its_header_on_every_route`, container run 2 |
| 5 | The first Windows Sandbox runs failed in the tests, not in the check: five fixtures were refused by the fence's own inert-fixture rule, which was stricter than the fixtures, and two test inputs were wrong. | low | fixed before any host run; sandbox run 7 |
| 6 | A read-only `find` after a bare `cd` is refused in an inline command (SC2164, first tier), because `find` is in `scripts.destructive` and the code holds one. Seen live in this session: `cd <folder>; find . -name <file>` was refused with the fix `cd ... \|\| exit`. The fix is one edit and the refusal names it; a project can take `find` out of `scripts.destructive`. | low | accepted as built (owner, 2026-12-17T04:36:30Z) |
| 7 | `a-script-is-checked-before-it-runs` is the first seed rule whose enforcement is `kind: hook`; the others are prose or a gate. In a fixture project `rig seeds import` brought the rule and both entries together, and `seeds --check` and `guard lint` passed there. | info | superseded by finding 27: the claim breaks a project that lacks the entries |
| 8 | In Cursor, and in Codex on Windows, a bare PowerShell command arrives as a shell command with no word on the shell, so it is read as shell code; PowerShell is read only where the command names it (`powershell -File`, `-Command`, a `.ps1`). And a script written by Cursor, or updated by a Codex patch, is not linted at writing, because the guard sees the new text of the edit and not the resulting file; only a file a Codex patch adds is. Both are stated in the adapters' READMEs. | medium | deferred as D-H-27-6 (owner, 2026-12-17T04:33:07Z) |
| 9 | `rig init` and `rig update` failed for a project that declined the script gate: the registry refused a tool that declares a commit gate and is not in the manifest. The same held for H-25's role-skills gate when declined, which no test had covered. The registry now records an offered gate a project has not taken (`level1_not_taken`), and `registry.py` changed though the plan does not name it. | medium | fixed; `test_a20_update_answered_no_adds_no_gate_and_still_completes`; the lookup below covers the file |
| 10 | Run through `rig`, the gate printed a `RuntimeWarning` from `runpy`, because validating the configuration imported `script_check` before it ran as the main module. The validation of `scripts` moved into `config.py`, where the other blocks are validated. | low | fixed |
| 11 | The guard refused one heredoc of mine that carried an escape (`write-escapes-with-the-file-tool-not-a-heredoc`); nothing was written through it, and the edit was made with the file tools. | low | a strike (owner, 2026-12-17T04:36:30Z), recorded in the rule's overlay |
| 12 | A21 installs a stand-in `shellcheck-py` wheel built in the test: the suite has no package index, so the real one cannot be downloaded there. It proves that the extra's name resolves and that the check finds a program installed beside that Python; the real package is proven by M1 and by every CI job's install. | low | as built |
| 13 | `rig update` prints the advisory through `rig join`'s output, which it already shows, not by a second call. The join test runs in-process with the tools patched absent. | info | as built |
| 14 | Microsoft's page for `Parser.ParseInput` does not state that the input is never run. The helper's safety rests on what it calls: A22 reads the helper with its own parser and fails on a call or dot-source operator, an invoking member, or a command that runs or deletes. | info | as built |
| 15 | GitHub's Windows image page does not mention Windows PowerShell 5.1. A24's test fails when 5.1 is missing on Windows, so its presence is shown at M4. At M4 (tier 1 run 50142799057, 2026-12-17) all four Windows jobs passed, A24's test among them. | info | answered at M4: Windows PowerShell 5.1 is on the Windows runner |
| 16 | The documentation does not say what `powershell -File <path>` does with standard input. It was measured on this machine with one harmless line (`Write-Output`) on standard input: the helper received it, parsed it and ran none of it. | info | as measured |
| 17 | ShellCheck does not report SC2086 for a variable assigned a literal it can see is safe. The second-tier fixtures use a parameter. | info | as built |
| 18 | At writing, a file is linted when its name or its first line says it is a script, whatever its extension; the gate reads the extensions in decision 11, and a file with no extension and a shell shebang. A `.txt` holding a script is linted when written and not at a commit. | low | as built |
| 19 | The guard's file was written whole, in one step, with the file tool, after the change passed on a copy; the result was compared byte for byte with the tested copy. The session's permission classifier held the write once and it was issued again unchanged. | info | as decision 21 states |
| 20 | With `rig update` the two entries and the five rules arrive proposed and are in force only after `rig seeds accept`; with `rig seeds import` and `rig init` they are in force at once. `BOOTSTRAP.md` says to install ShellCheck before accepting them. | info | as the seeds mechanism works; documented |
| 21 | A Windows Sandbox run of these tests takes about 8 minutes and a container run about 45 seconds, so the rule's step costs about 9 minutes after each change to the check. | info | as built |
| 22 | H-26's runbook names a workflow file `nightly.yml`; the nightly is a schedule in `tests.yml`. It is a record and is not edited; this unit's runbook names the scheduled run of `tests.yml`. | info | noted |
| 23 | `core/intellirig/config.py` was rewritten with LF line endings by the script that moved the validation; git converts them at the commit and the difference is the added lines alone. | info | as built |
| 24 | An untracked, ignored `build/lib/` folder sits at the repository root from an earlier package build. It is not this unit's and was left alone. | info | noted |
| 25 | The runner removes the sandbox and its copy of the repository, and keeps each run's results folder (`rig-isolated-out-*`, two small files) in the machine's temporary folder so the result can be read afterwards; twelve are there after this unit. Nothing removes them. | low | accepted for now, and the clean-up deferred as D-H-27-8 (owner, 2026-12-17T04:33:07Z) |
| 26 | Three tests assert a count of seed rules. Two were moved with the five new rules; the third, the count of practice rules in `tests/test_self_hosted.py` (61 to 63), was found by a host run of that module and moved then, before the release run. | low | fixed; the search of the tests before the change missed it |
| 27 | The first release run (L1, below) found that the seed rule's `hook` claim, which decisions 17 and 18 give it, breaks a project that takes the rule without the guard entries, or declines the rule: its `guard lint` fails and it cannot commit. Two existing tests in `tests/test_seeds.py` set up such projects. Every other guarded seed rule states `prose`, and `rig init` records the hook in the project's overlay; the plan did not follow that form (`derive-conventions-from-the-corpus`). Finding 7 had noted the difference and judged it harmless from one fixture with every seed; that was wrong. | high | fixed by Amendment 1, approved 2026-12-17T01:07:37Z: the seed rule states prose, and row A27's test sets up the three projects. A project that takes the entries later, through `rig update` and `rig seeds accept`, gets no overlay, because only `rig init` writes one; that is so for every guarded seed rule and is not changed here. A strike on `derive-conventions-from-the-corpus` (owner, 2026-12-17T04:36:30Z), recorded in a new overlay of the rule |
| 28 | The same run found two more asserted lines the search missed: `tests/test_release_runs.py` counts the offers `rig update` makes (6, now 7 with the script gate). With finding 26 that is three asserted lines in this unit found by a run and not by the search before the change. A fourth came with Amendment 1 itself: `tests/test_bootstrap.py` asserts how many seed rules `rig init` records a hook for (13, now 14, the amended rule being one more), and the second release run found it; before building the amendment the tests were searched for the rule's name and its enforcement, not for that count. | medium | fixed in the tests, each time after a run found it; a strike on `an-asserted-line-moves-with-its-test` (owner, 2026-12-17T04:36:30Z), recorded in the rule's overlay |
| 31 | The strike of finding 28 is the second this repository records on `an-asserted-line-moves-with-its-test` (2026-12-11, 2026-12-16), and the rule is prose. `rig compiler --check` refuses a rule with two strikes that is still prose with no decision. A new overlay also moved a count the documents' test asserts, the README's number of overlays (fourteen to fifteen); this time the tests were searched first and the line moved with the change. | medium | planned on D-H-27-9 (owner, 2026-12-17T14:10:56Z) |

| 29 | Sandbox run 10 failed one test of 404, `core/tests/test_script_check.py::test_a4_a_heredoc_is_read_and_what_cannot_be_read_is_refused`: the second of its five calls was refused with "the check ran out of its 7 seconds before `shellcheck.EXE` started", where the test expects ShellCheck's SC2115. The call was refused, which is the direction the check fails in; the test failed because it reads the reason. Sandbox run 11, the same tree eleven minutes later, passed all 404, and timed that whole test at 2.2 s. Run 10 as a whole was a fifth slower than runs 9 and 11 (578 s against 481 s and 485 s). What took seven seconds inside that one call was not established: the run keeps `pytest.txt` and `exit.txt` alone. Nothing Amendment 1 changed is read by that test. First occurrence. The budget is a constant, `BUDGET_SECONDS`, that a project cannot set; how near a call comes to it in the sandbox was not measured (run 11 times whole tests, the slowest being the two that start PowerShell most, 59 s and 52 s). | medium | not reproduced; L5 accepted on run 11, and the fixed budget deferred as D-H-27-7 (owner, 2026-12-17T04:33:07Z) |
| 30 | Row L1 expects the release run to pass "every gate and shard, the new gate among them". A release run is judged by the committed manifest, and the script gate's line arrives with this commit, so no release run before the commit runs it; the gate was run by itself on the staged change each time (no finding in a staged script). The row was written without checking that. The same holds for L2. From the next commit on, every commit here runs the gate. | low | accepted as built (owner, 2026-12-17T04:33:07Z) |

## Release run (L1)

Run 1 (2026-12-17T00:12:19Z to 00:37:00Z, `release-cd36e391d95f-20261217T001220Z`),
over the 61 staged files with the two drafts held out, started as the hook
starts it. A release run is judged by the committed manifest, which does not
yet hold the script gate's line; of the 19 gates it holds, every one passes
but the plan gate, which refuses while L1 to L3 are open. The script gate was
run on the staged change apart from this run, with the other level-1 gates
(2026-12-17T00:10Z: no finding in a staged script). Of the level-2 runs,
`guard lint`, `memory health`, `mcp health` and `release artifacts` pass.
What failed:

| check | result | cause |
|---|---|---|
| plan gate | refused | L1 to L3 open, as at this point in every unit |
| tests, shard 4 | 1 failed, 372 passed | the self-hosted test that runs the plan gate |
| tests, shard 3 | 3 failed, 355 passed | `test_seeds.py::test_picking_rule_by_rule_starts_with_exactly_the_rules_accepted` (finding 27); two tests of `test_release_runs.py` (finding 28) |
| tests, shard 1 | 1 failed, 368 passed | `test_seeds.py::test_choose_without_picking_puts_only_those_groups_in_force` (finding 27) |
| tests, shard 2 | passed | |
| oracles due | failed | two findings from before this unit are past their 7-day deadline: D-H-10-5, called and still open (8 days), and the missed pickup of D-H-11-2 by H-19's plan (7 days). Waived only by the owner, in words in the commit message |

Run 1 did not pass.

Run 2 (2026-12-17T02:35:10Z to 03:02:50Z, `release-a5b1f8e28b5e-20261217T023510Z`),
over the 62 staged files with Amendment 1 built. Shards 1, 2 and 3 pass, so
the four tests of findings 27 and 28 pass in a release run. What failed:

| check | result | cause |
|---|---|---|
| plan gate | refused | L1 to L3 open |
| tests, shard 4 | 2 failed, 371 passed | the self-hosted test that runs the plan gate; `test_bootstrap.py::test_every_agent_and_the_pack_install_together_and_commit`, the count in finding 28, corrected after the run |
| oracles due | failed | D-H-10-5 and the missed pickup of D-H-11-2, as in run 1 |

Run 2 did not pass either: the bootstrap test is a failure of this unit's.

Run 3 (2026-12-17T03:05:30Z to 03:32:45Z, `release-91c79dc582d4-20261217T030531Z`),
over the 62 staged files with that test corrected. The script gate, run by
itself on the same staged change just before: no finding in a staged script.
Every committed gate and every shard passes but three:

| check | result | cause |
|---|---|---|
| plan gate | refused | L1 to L3 open |
| tests, shard 4 | 1 failed, 372 passed | the self-hosted test that runs the plan gate |
| oracles due | failed | D-H-10-5 and the missed pickup of D-H-11-2, from before this unit; waived only by the owner, in words in the commit message |

Nothing of this unit's fails. L1 passes on run 3, with the oracle deadline
left to the owner's waiver at the commit and the new gate run apart from the
release run (finding 30).

## Fresh clone (L2)

One run (2026-12-17T03:34:14Z to 04:01:44Z, `release-0ca1f8220944-20261217T033414Z`):
a fresh clone of c7621a9 with the 62 staged files applied and staged;
`rig join` exit 0, with the two advisories (`AGENTS.md` and the code-graph
server), no untracked file. Every committed gate and every shard passes but
the plan gate, refusing while L2 and L3 are open, and the self-hosted test
that runs it (1 failed, 372 passed). The script gate, run by itself in the
clone afterwards: no finding in a staged script. The oracle check passes in
the clone, where it fails in this repository on the two findings past their
deadline; why the two differ was not looked into. L2 passes.

## Status and health after the last change (L3)

Run 2026-12-17T04:02Z, after the last change and the last manual step (L2):
- `memory --health`, exit 0: every check passes but check 5, a WARN: no
  canaries are named, as in H-26. Check 6: the agent keeps no memory of its
  own for this project outside the repository.
- `python core/intellirig status --json`, exit 0, verdict `failing`. What it
  shows:
  - failing, three gates on their last run here (L1's run 3): the plan gate,
    refused while L1 to L3 were open, and the tests, for the self-hosted test
    that runs it; both clear with L3 marked. The oracle deadline, on D-H-10-5
    and the missed pickup of D-H-11-2, from before this unit: the owner's to
    waive at the commit;
  - the plan not closed, no log entry citing it: status reads the committed
    change log, and the staged entry cites the plan, so it clears at the
    commit;
  - one commit gate that has not run on this machine yet and will at the
    next commit: the script gate (finding 30);
  - from before this unit: D-H-10-5 shown as called; the oracle findings on
    three entries of 2026-11-30, on D-H-11-2 and on D-H-24-1; the bench
    (close, fix_visual, dependency); the `AGENTS.md` and code-graph
    advisories; the `separation.enforce` switch; Articles 14 and 17 held by
    people.

For the owner: findings 6, 8, 11, 25, 27, 28, 29 and 30.

Owner, 2026-12-17T04:33:07Z: "6,8,11,27,28,29,30 - accept suggestions. 25 -
defer a cleanup and accept for now." Findings 8, 25, 29 and 30 are settled
by it, as the rulings table says. Asked about finding 6 (as built, or a
narrower rule deferred), findings 11, 27 and 28 (each a strike or not), and
L3.

Owner, 2026-12-17T04:36:30Z: "6- accept as built. 11 - strike , 27 strike,
28 strike, accept L3". Finding 6 stands as built. The three strikes are
recorded for 2026-12-16, the entry's date, each in this repository's overlay
of the rule: `write-escapes-with-the-file-tool-not-a-heredoc` (finding 11),
`derive-conventions-from-the-corpus` (finding 27, its first here) and
`an-asserted-line-moves-with-its-test` (finding 28, its second here). L3 is
accepted.

With its second strike `an-asserted-line-moves-with-its-test` is still
prose with no decision, and `rig compiler --check` refuses that: it is
promoted to a check, planned on a deferral, or kept prose by the owner's
decision. Put to the owner; finding 31.

Owner, 2026-12-17T14:10:56Z: "28 - plan deferral, For
an-asserted-line-moves-with-its-test at its second strike: plan the check on
a deferral as D-H-27-9". The rule's overlay names the deferral
(`enforcement.planned`), and `rig compiler --check` passes. Because the
entry strikes the rule, the plan gate asks for the deferral's row in the
plan: Amendment 2, approved by the owner 2026-12-17T14:13:34Z.

Deferrals this unit records:
- D-H-27-1: a recursive delete run by an interpreter.
- D-H-27-2: a script reached indirectly at a run.
- D-H-27-3: a general linter for PowerShell.
- D-H-27-4: batch files and shells ShellCheck does not read.
- D-H-27-5: `rig workflow` installing ShellCheck for the CI job.
- D-H-27-6: PowerShell read as PowerShell in Cursor and in Codex on Windows,
  and a script those agents edit linted at writing (finding 8).
- D-H-27-7: the check's time budget as the project's setting (finding 29).
- D-H-27-8: the sandbox runner clearing its earlier results folders
  (finding 25).
- D-H-27-9: a check that finds, before a release run, the tests asserting
  what the staged change moves (findings 28 and 31).

## L5: the throwaway environments

Each run: `python tests/isolated/run.py <container\|sandbox> --` and the
test modules of the check, of the three guards, of the configuration, of the
seed rules and of the runner. The container has no mount and no network and
runs PowerShell 7.7.1; the sandbox has no network, the repository read-only
and one empty results folder writable, and runs Windows PowerShell 5.1.

| run | when (UTC) | environment | result |
|---|---|---|---|
| container 1 | 2026-12-16 | container | 359 passed, 1 failed: finding 4 |
| container 2 | 2026-12-16 | container | 360 passed |
| sandbox 7 | 2026-12-16 | sandbox | 360 passed, 405 s; the sandbox runs before it are finding 5 and the runner's own first steps |
| container 3 | 2026-12-16 | container | 403 passed, 1 failed: the seed-count test, 106 expected and 111 found, corrected in the test |
| container 4 | 2026-12-16 | container | 404 passed, 47 s |
| sandbox 8 | 2026-12-16 | sandbox | 404 passed, 474 s |
| container 5 | 2026-12-16T23:41:30Z | container | 404 passed, 45 s: after the last change to `script_check.py` |
| sandbox 9 | 2026-12-16T23:42:26Z | sandbox | 404 passed, 481 s: after the last change to `script_check.py` |
| container 6 | 2026-12-17T02:12:46Z | container | 404 passed, 47 s: with Amendment 1's seed rule |
| sandbox 10 | 2026-12-17T02:13:42Z | sandbox | 403 passed, 1 failed, 578 s: finding 29 |
| sandbox 11 | 2026-12-17T02:24:36Z | sandbox | 404 passed, 485 s, the 30 slowest tests timed: the same tree as sandbox 10 |

The first run on this machine of these modules came after container 2 and
sandbox 7: 360 passed. After container 5 and sandbox 9 the unit's tests ran
on this machine again (2026-12-17T00:00:08Z): 431 passed, the setup, package
and documents' tests among them. A24's test passed in each environment, so
the container ran PowerShell 7 and the sandbox Windows PowerShell 5.1. After
each run `wsb list` named no sandbox and `docker ps -a` no container of the
image. With Amendment 1's seed rule the same set passed in container 6 and,
on the second run, in the sandbox (run 11; run 10 is finding 29). The setup,
seeds and release-runs tests, which write no script and are not in this set,
passed on this machine with that seed rule (37, among them A27's test and
the four L1 had failed). Each sandbox run leaves its
results folder, `rig-isolated-out-*` in
the machine's temporary folder, holding `exit.txt` and `pytest.txt` alone
(finding 25). No fixture or sample script was run through a shell at any
point, here or in either environment.

## L4: what the check costs a call

Measured 2026-12-16T23:58Z on this machine: 20 runs of each, every run a new
guard process started as the hook starts it, with the guard's log and trace
pointed at scratch files so the repository's records gained no line. The
scripts read held only `echo` and `Write-Output` lines.

| call | slowest | median | fastest | the guard's answer |
|---|---|---|---|---|
| a call with nothing to read (`git status`) | 0.13 s | 0.13 s | 0.12 s | nothing printed |
| a shell script, read with ShellCheck | 0.20 s | 0.17 s | 0.16 s | context only: the script's third-tier finding |
| a PowerShell script, read under Windows PowerShell 5.1 | 0.84 s | 0.72 s | 0.68 s | nothing printed |
| a PowerShell script that does not parse | 0.83 s | 0.71 s | 0.68 s | deny, naming the script |

The budget is 7 seconds for all of a call's child processes. Each series
includes its first run; which run was the slowest was not recorded.
