---
librarian:
  class: record
  as_of: "2026-12-18"
---
# H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command however it is started

**Date:** 2026-12-18
**Scope:** the session guard's `{rig:NAMES}` placeholder (`rig_guard.rig_rx`),
the three seed entries that use it and the lint that holds its form; the
cover check in `release_artifacts.py` with `release.docs_cover`, its second
sweep table and `rig release_artifacts --cover`; a release run that stops
before its level-2 runs on a stale catalog (`release.stop_before_runs`), and
`rig regen` rebuilding the catalog; a rule's `refused` field, the story
page's wording and the scorecard's `refused_after_compile`; plainly wrong
text in code; this repository's document map and its tests
(`tests/test_docs_cover.py`); the 35 living documents, each of the 150 lines
of the sweep of 2026-12-17 answered; 0.22.0, no migration.
**Verdict:** PASS for commit: A1 to A24, L1 to L5 and M5 pass, and M3 is `N/A`
with M5 in its place; every finding is fixed, accepted, deferred, a recorded
strike or an approved amendment; Amendments 1, 2 and 4 are approved and
Amendment 3 is deferred as D-H-28-22; the oracle deadline on one finding
from before this unit is waived by the owner for this commit. M1, M2 and M4
follow the commit.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-18T00:33:10Z | "ok lets make sure documentation is pefect based on whatever work has been done so far. i suspect readme and such could have gaps due to lack of consistent doc sweep" | The unit's bar: every living document read against what ships |
| 2026-12-18T00:55:47Z | "yes, write the plan with the guard gap first" | The documentation catch-up is the next unit, the guard gap its first section; the two drafts move up a number each |
| 2026-12-18T00:58:49Z | "Shared `{rig}` in the guard (Recommended)"; "Shipped, plus stricter here (Recommended)"; "Document follows code (Recommended)"; "What is done today (Recommended)" | In answer to four questions put with their options: the guard expands one placeholder in one place (section A); the cover check ships for every project and this repository adds its own tests (B, C); where a document and the code disagree the document is corrected and the code side deferred (decisions 23 and 28); `CONTRIBUTING.md` describes a release as it is made today (decision 25) |
| 2026-12-18T01:00:18Z | "looks like one rule needs closer look." | With a picture of the story page's row for `write-escapes-with-the-file-tool-not-a-heredoc`, ending "Happened again after the check" |
| 2026-12-18T01:00:50Z | "second rule that needs closer look" | With a picture of the row for `the-catalog-is-rebuilt-after-the-last-edit` |
| 2026-12-18T01:05:52Z | "Tell them apart, in H-28 (Recommended)"; "Stop early + drafts out, in H-28 (Recommended)" | In answer to two questions: a strike the check refused is told from a mistake that got through (section F); a release run stops early on a stale catalog, `rig regen` rebuilds it and drafts stay out of it (section G) |
| 2026-12-18T01:29:55Z | "H-28 plan approved as written" | The plan, sealed `513de0f07bde`: D-H-20-11 and D-H-26-10 taken, 42 deferrals on the path left |
| 2026-12-18T15:01:47Z | "continue" | The five writers, stopped by the session's usage limit, are started again where they stopped |
| 2026-12-18T17:20:00Z | "I approve H-28 Amendment 1 as written, which of findings 10, 24, 25 and 26 are strikes, do you accept the nine deferrals D-H-28-13 to D-H-28-21, is finding 6 accepted as done, and do you accept L3" | Amendment 1 is approved, sealed `a6389a612bec`. The rest of the message is the question as it was put, not an answer to it: the strikes, the nine deferrals, finding 6 and L3 were asked again, and nothing was taken from it for them |
| 2026-12-18T17:21:25Z | "10: three refused heredocs, 24: sweep run late, 25: built before amending, 26: plan not vetted"; "Accept all nine (Recommended)"; "Accept as done (Recommended)"; "L3 accepted" | In answer to four questions put with their options: findings 10, 24, 25 and 26 are each a strike; the nine deferrals D-H-28-13 to D-H-28-21 are recorded (findings 11, 12, 13, 15, 16, 18, 19, 20 and 21); finding 6 stands as done; L3 is accepted |
| 2026-12-18T17:21:47Z | "yea sorry, i meant all 4 were strikes. guess getting lazy with copy paste :-)" | The same ruling on the four strikes, in the owner's own words |
| 2026-12-18T17:31:12Z | "yes approve H-28 amendment as written" | In answer to "Do you approve H-28 Amendment 2 as written?": Amendment 2 is approved, sealed `f909dda2341a` |
| 2026-12-18T17:58:50Z | "finding 28 is a strike. here is what i see on story for heredoc. i feel like this is going to add a box everytime it attempts and is refused , given that some drift in coding agent has recurrance pattern, i wonder if you can report story in a  better way other than a every growing array of boxes. all this simply means is the drift is now contained with repeated attempts are being made by agent which are refused by harness and is working as intended. Dates and times of occurrance helps. my concern is that this will fill the page after many such occurrances" | With a picture of the heredoc rule's row on the story page, ending "Tried 2 times since: refused each time". Finding 28 is a strike. The page's layout for refused attempts is asked to change (finding 29) |
| 2026-12-18T17:59:27Z | "so it is just a layout or reporting issue, data is good to keep" | The record stays as it is; only how the page draws it is asked to change |
| 2026-12-18T18:00:49Z | "Own unit, right after H-28 (Recommended)"; "Yes, it ends that way" | In answer to two questions put with their options: the layout is not built in H-28, and Amendment 3 is deferred as D-H-28-22; the catalog rule's row on the story page ends "Happened again after the check" |
| 2026-12-18T18:01:42Z | "evidence for the catalog is rebuilt ask" | With a picture of the catalog rule's row, ending "Happened again after the check". Sent while the agent was working, so it could not settle row M5 (finding 30) |
| 2026-12-18T18:09:37Z | "M5 passes: both rows are as expected. H-28 Amendment 4 approved as written. Commit H-28, waive D-H-10-5 for this commit." | Row M5 is settled by these words. Amendment 4 is approved, sealed `dc81347de24b`. H-28 is committed on this word, with the oracle deadline waived for D-H-10-5 in the commit's message |

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| causal_graph `--query-files` | fresh | the do-not-repeat lookup at planning, over the files the plan names: each open deferral it names has a row in the plan | |
| `rig lookup --write` | available | the do-not-repeat lookup at code complete, below | |
| pytest 9 | available | A1 to A22 | |
| `guard_lint.py` | available | the seed registry after each write of the guard: 27 entries, every expanded pattern compiling | |
| Docker, image `rig-isolated:1` | available | L4, the Linux container: no mount, no network | |
| Windows Sandbox | available | L4, the sandbox: no network, the repository read-only, one writable results folder | |
| five writing agents, one per group of the sweep | available; stopped once by the session's usage limit and started again | the corrections in the documents, each agent owning its own documents and no code | |
| five reading agents, none of them a writer | available | L5, the second read, read-only | |
| the dependency sweep (OSV) | available | the pinned lines, below | |

### Documentation read

No third-party page: the unit adds no dependency and rests on no
third-party tool's behaviour. The guard's expressions are Python's `re`; the
package's lowest Python is 3.10, which has no atomic group or possessive
quantifier, so each expression is written to read a command one way only
(finding 2).

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-18.json`, 2026-12-18T16:08:39Z, by
the OSV API over the pinned lines of `requirements-harness.txt` and
`core/requirements.txt`: 3 package versions, no finding. One line of
`core/requirements.txt` is a range and has no version to look up, as before
this unit. The sweep was run at code complete, not at the start of the unit
as `scan-what-ships-at-the-start` asks (finding 24); the unit changes no
dependency and no pin, and the sweep before it is H-27's of 2026-12-16.

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-18T18:03:16Z, over 101 paths changed since `6ab75532810a`, the last commit that changed a log.

```
AGENTS.md:
  [OPEN ] D-H-16-2 blocked_by:owner cat:harness (declared 2026-12-09)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
CLAUDE.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
SECURITY.md:
  [OPEN ] D-H-9-2 blocked_by:owner cat:close (declared 2026-11-30)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/README.md:
  [OPEN ] D-H-28-18 blocked_by:owner cat:harness (declared 2026-12-18)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/guard_lint.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/rig_guard.py:
  [OPEN ] D-H-10-1 blocked_by:owner cat:harness (declared 2026-12-01)
  [OPEN ] D-H-10-4 blocked_by:owner cat:harness (declared 2026-12-01)
  [OPEN ] D-H-10-8 blocked_by:owner cat:sensitive (declared 2026-12-01)
  [OPEN ] D-H-10-9 blocked_by:owner cat:sensitive (declared 2026-12-01)
  [OPEN ] D-H-11-3 blocked_by:owner cat:harness (declared 2026-12-03)
  [OPEN ] D-H-17-1 blocked_by:vendor cat:harness (declared 2026-12-09)
  [OPEN ] D-H-19-2 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-20-3 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-5 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-27-2 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-28-13 blocked_by:owner cat:harness (declared 2026-12-18)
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/tests/rig_form_cases.py (created):
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/tests/test_rig_forms.py (created):
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/codex/README.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/codex/tests/test_codex_guard.py:
  [ENTRY] 2026-11-29 incident: The suite runs under older pytest
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/cursor/README.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/cursor/tests/test_cursor_guard.py:
  [ENTRY] 2026-11-29 incident: The suite runs under older pytest
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/causal_graph.py:
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/causal_graph.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/ci.py:
  [OPEN ] D-H-20-9 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-3 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-24-2 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/config.py:
  [OPEN ] D-H-10-1 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/config.py)
  [OPEN ] D-H-10-8 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/config.py)
  [OPEN ] D-H-25-3 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-26-6 blocked_by:owner cat:harness (declared 2026-12-15)
  [OPEN ] D-H-26-7 blocked_by:owner cat:harness (declared 2026-12-15)
  [OPEN ] D-H-27-7 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-28-17 blocked_by:owner cat:fix_tested (declared 2026-12-18)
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/contribute.py:
  [OPEN ] D-H-28-5 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-4-20 blocked_by:owner cat:harness (declared 2026-11-30) (as core/rig/contribute.py)
  [ENTRY] 2026-11-29 owner: A project can offer its rules back (as core/rig/contribute.py)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/gates.py:
  [OPEN ] D-H-19-10 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-20-6 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-7 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-3 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-24-1 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness (as core/rig/gates.py)
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin (as core/rig/gates.py)
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once (as core/rig/gates.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/gates.py)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/harvest.py:
  [OPEN ] D-H-19-1 blocked_by:owner cat:harness (declared 2026-12-10)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/init.py:
  [OPEN ] D-H-10-3 blocked_by:owner cat:harness (declared 2026-12-01) (as install.py)
  [OPEN ] D-H-10-7 blocked_by:owner cat:sensitive (declared 2026-12-01) (as install.py)
  [OPEN ] D-H-12-1 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-12-2 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-20-1 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-2 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-5 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-26-9 blocked_by:owner cat:harness (declared 2026-12-15)
  [OPEN ] D-H-28-14 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-28-15 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-28-16 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-28-9 blocked_by:owner cat:harness (declared 2026-12-18)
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/join.py:
  [OPEN ] D-H-10-3 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/join.py)
  [OPEN ] D-H-28-16 blocked_by:owner cat:harness (declared 2026-12-18)
  [ENTRY] 2026-11-28 owner: Teams: join, regen, and harness changes kept apart from product changes (as core/rig/join.py)
  [ENTRY] 2026-11-29 owner: The rig command (as core/rig/join.py)
  [ENTRY] 2026-11-29 owner: rig leave (as core/rig/join.py)
  [ENTRY] 2026-11-29 incident: join registers the servers in this repository, and status says what would (as core/rig/join.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/packs/supply_chain/liveness.py:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/packs/supply_chain/release_scan.py:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/promote.py:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/release_artifacts.py:
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/rules.py:
  [OPEN ] D-H-10-6 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/rules.py)
  [OPEN ] D-H-12-1 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-12-4 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-12-5 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-28-8 blocked_by:owner cat:harness (declared 2026-12-18)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/scorecard.py:
  [OPEN ] D-H-19-7 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-4-19 blocked_by:owner cat:harness (declared 2026-11-30) (as core/rig/scorecard.py)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/scorecard.py)
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say (as core/rig/scorecard.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/scorecard.py)
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept (as core/rig/scorecard.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/seeds.py:
  [OPEN ] D-H-28-21 blocked_by:owner cat:fix_tested (declared 2026-12-18)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/story.py:
  [OPEN ] D-H-12-5 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-28-22 blocked_by:owner cat:harness (declared 2026-12-18)
  [OPEN ] D-H-4-1 blocked_by:owner cat:fix_visual (declared 2026-11-30) (as core/rig/story.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as core/rig/story.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/story_page.html:
  [OPEN ] D-H-28-22 blocked_by:owner cat:harness (declared 2026-12-18)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as core/rig/story_page.html)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/test_runs.py:
  [OPEN ] D-H-24-1 blocked_by:owner cat:harness (declared 2026-12-13)
  [OPEN ] D-H-24-2 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/workflow.py:
  [OPEN ] D-H-20-9 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-27-5 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-28-7 blocked_by:owner cat:harness (declared 2026-12-18)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_contribute.py:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_gates.py:
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_librarian.py:
  [ENTRY] 2026-11-28 audit: First run on Windows finds three defects
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] check-the-environment-the-person-runs (1 strikes, test): A check of the machine runs the program a person's shell would start, by its resolved path; a bare name started from inside another program can resolve to a different one
  [RULE ] normalise-before-converting-a-fixture (1 strikes, prose): A test that converts data to one platform's form first brings it to a known form, because the fixture may already be in the target form
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] read-back-what-a-tool-wrote (1 strikes, prose): A file produced through a tool is read back before it is handed to a person, because the tool can change what was written
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_release_artifacts.py:
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_seed_rules.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_self_eval.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_skills.py:
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_story.py:
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_templates.py:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/brand/README.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/analysis/2026-12-17-documentation-sweep.md (created):
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/records/audits/H-28-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-28-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-28-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-18.json (created):
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
packs/README.md:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
packs/supply-chain/README.md:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig.config.json:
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/guard-rules.json:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/memory.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/a-requirement-added-after-approval-is-an-amendment.md (created):
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/an-asserted-line-moves-with-its-test.md:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/plan-vetted-against-the-codebase.md (created):
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/scan-what-ships-at-the-start.md (created):
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/write-escapes-with-the-file-tool-not-a-heredoc.md:
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/the-catalog-is-rebuilt-after-the-last-edit.md:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/guard/rules.json:
  [OPEN ] D-H-10-4 blocked_by:owner cat:harness (declared 2026-12-01) (as adapters/claude-code/guard-rules.json)
  [OPEN ] D-H-19-6 blocked_by:owner cat:harness (declared 2026-12-10)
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/practice/the-documents-are-swept-at-the-end-of-every-unit.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/templates/audit-record.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/templates/rule.md:
  [ENTRY] 2026-11-29 owner: Formats for the artifacts of a unit of work (as templates/rule.md)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
skills/intellirig-bootstrap/SKILL.md:
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/bench.md:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/causal-grammar.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/classification.md:
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/constitution.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/distribution.md:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/enforcers.md:
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/judgment-compiler.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/librarian.md:
  [OPEN ] D-H-19-3 blocked_by:owner cat:harness (declared 2026-12-10)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/memory.md:
  [ENTRY] 2026-11-30 audit: A rule retired by ruling may still be named by the entries that struck it
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/plans.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/roles.md:
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/rule-format.md:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/rulings.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/sealed-mode.md:
  [OPEN ] D-H-10-1 blocked_by:owner cat:harness (declared 2026-12-01)
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/self-evaluation.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: Receipts show every recorded mistake, not only the owner's corrections
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/surface-and-registry.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/teams.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/threat-model.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_docs_cover.py (created):
  [OPEN ] D-H-28-12 blocked_by:owner cat:harness (declared 2026-12-18)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_docs_sweep.py:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_seeds.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] a-test-never-imports-from-conftest (2 strikes, test): A test file never imports from conftest; a name it needs is defined in the file or in an importable module, because with several conftest files in one run the module called conftest is whichever loade
  [RULE ] an-asserted-line-moves-with-its-test (3 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (1 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] look-up-a-record-by-the-name-its-writer-gave-it (2 strikes, test): Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record
  [RULE ] plan-vetted-against-the-codebase (1 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (19 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-requirement-added-after-approval-is-an-amendment` | not applied at first, and struck for it: two things the plan did not hold were built before Amendment 1 was written (finding 25; the owner's ruling, a strike). Applied after that: Amendment 1's item 4 and Amendment 2 were each written in gate form and put to the owner before anything they ask for was built |
| `an-asserted-line-moves-with-its-test` | applied in part, and struck: when three overlays were added to record the owner's strikes, the tests were not searched for what the new files move, and a test that counts them against `README.md` failed in the run after Amendment 2 (finding 28; the owner's ruling, a strike). Before that: the tests were searched before each asserted line moved, and after the second read's corrections every test file was searched for each line a replacement removed, with no hit ("Tests searched before an asserted line moved", below). What the release run found that the searches missed, if anything, is in L1 |
| `harness-surface-is-declared` | read: the unit adds no hook, setting or server registration. The guard's file and the seed registry change in what they hold, and the surface lists both already; the surface gate, a level-1 gate, judges them in the release run (L1) |
| `plan-vetted-against-the-codebase` | applied to the plan's file and line references, and not to how a release run takes its config: the plan had this unit's own run made with a draft in place, which the committed config does not allow (finding 26; the owner's ruling, a strike) |
| `scan-what-ships-at-the-start` | not applied: the dependency sweep was run at code complete, not at the start of the unit (finding 24; the owner's ruling, a strike). It has no finding, and the unit changes no dependency and no pin |
| `the-rig-checks-itself-before-green` | `python core/intellirig status` and `memory --health` were run after the last change and the last manual step (L3, below) |
| `write-escapes-with-the-file-tool-not-a-heredoc` | applied in part: each file that carries an escape was written with the file tools, or by a script written with them; the guard refused three heredocs of mine that carried one, with nothing written (finding 10; the owner's ruling, a strike). The rule's overlay here gains `refused` for the strike of 2026-12-16 (A22), and for that of 2026-12-18 (finding 27) |
| `a-change-the-guard-judges-by-leaves-every-repair-open` | the guard was changed twice, each time composed whole on a copy outside the repository, checked there by matching strings, and written in one edit (decision 8; the guard's section below). `rig update` in every form of the matrix stays unmatched by the three entries (`test_a2_the_repairs_stay_open`), and no entry reads an edit of a file, so the file tools could repair the guard at each point |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | applied by decision 42, though the guard's new tests write no script and start nothing: the new and changed guard test modules passed in the container and in Windows Sandbox before their first run on this machine, and again after the second write (L4). No person-only command was run in any form |
| `a-layout-change-ships-its-migration` | read: no migration, because no file of a project moves or changes its form. `release.docs_cover` is added empty by `rig update` and takes its default where absent (A7), `release.stop_before_runs` takes its default, and `refused` is a field a rule may lack |
| `derive-conventions-from-the-corpus` | applied: the plan, this record, the runbook and the change-log entry follow H-27's; `refused` follows `occurrences` in the rule format; `docs_cover` follows `docs_describe`; the sweep's second table follows its first; the deferral rows are the plan's own, word for word |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | applied: before the owner ruled, the plan's path rows read `leave (owner)` or `take`, one id a row, and `plan_gate --status` and `acceptance_table --check` passed; the approval sealed that text (`513de0f07bde`). Amendment 1 was put in the same form before it went to the owner: its two path rows and row A23 marked `(Amendment 1)`, the table check passing, and the status naming nothing but the missing ruling |
| `a-mode-variable-never-reaches-the-suite` | applied: every test run on this machine was started with `CLAUDE_PROJECT_DIR` removed and plugin autoload off. The early stop reads `RIG_CI` (decision 36), and the test of it sets the variable for that test alone, taken back when the test ends |
| `consult-the-operations-manual-first` | applied: the release run is started as the hook starts it, the isolated runs by `tests/isolated/run.py` as `CONTRIBUTING.md` gives them, and `regen`, `lookup`, `approve` and the sweep in their documented forms; no invocation was worked out from a script |
| `never-truncate-a-gate` | applied: each gate and each test run wrote to its own file, which was read whole. The entry that warns for this rule, `gate_output_truncated`, now reads every way of starting a rig command (A1) |
| `the-catalog-is-rebuilt-after-the-last-edit` | changed by this unit (decision 39): the rule names `rig regen`, which now rebuilds the catalog last, and no step for drafts (A22). Applied: `regen` after the last document edit and before each release run. The drafts stayed in place for L1's first run, which the catalog gate failed (finding 26), and were moved out for the runs after it |
| `the-documents-are-swept-at-the-end-of-every-unit` | this unit is the sweep of every living document, recorded line by line below and in the documentation sweep section. The seed rule gains the cover check: a changed file no document describes is answered in the same sweep |
| `check-the-environment-the-person-runs` | read: the checks this unit adds read files and strings and start no program by a bare name. The lint takes the tool names from the dispatcher of the running source, and a test compares them with what `rig help` prints (A10) |
| `normalise-before-converting-a-fixture` | read: no new test converts a fixture to a platform's form. The helper that applied the second read's replacements reads each file's line ending and writes the same one back |
| `read-back-what-a-tool-wrote` | applied: the guard's file was compared with the tested copy after each write; each batch of replacements was applied only when every old text was found once, and the changed code files were parsed afterwards; the change-log entry and this record's per-line tables, both written by a script, were read back |
| `a-test-never-imports-from-conftest` | applied: the matrix's cases are an importable module, `adapters/claude-code/tests/rig_form_cases.py`, which the three adapters' tests import by its own name; none imports from conftest |
| `look-up-a-record-by-the-name-its-writer-gave-it` | applied: the story reads a rule's refusals from the sessions ledger under the name the guard wrote there (A16), and the cover check finds the sweep's second table by the header the template writes (`COVER_HEAD`) |
<!-- lookup:auto:end -->

## Parallel paths

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|
| `rig_guard.rig_rx`, through `rig_guard.pattern_of` | the Claude Code guard's entry matching; the Codex and Cursor guards reach it through the same `rig_guard.evaluate`; `guard_lint.py` compiles every entry through `pattern_of` | each adapter turns the entry's decision into its own answer; the lint refuses an entry that names the rig command outside the placeholder, so no entry keeps a pattern of its own | A1, A3, A4 |
| `release_artifacts.cover_problems` and `undescribed` | `release_artifacts.check` (the release run), `release_artifacts.cover` (`--cover`), the scorecard's `docs_swept` | one reading of `docs_cover` and `docs_describe`, so the three name the same files | A5, A6, A8 |
| `release_artifacts.tables` | `sweep_problems` (the first table), `cover_answers` (the second) | one reading of an audit's tables; the second table is told from the first by its header | A5 |
| `story.since_check`, `story.refused_marks` | the story page's data, the text summary | one count of the strikes since a rule's check, so the page and the summary end a row the same way | A15 |
| `rules.refused_problems` | `rules.check` for a rule and for an overlay; `seeds adopt` carries the field and `contribute` drops it | a date in `refused` that is not in `occurrences` is refused on both paths | A14 |
| the catalog rebuild in `join.regen` | `rig regen`; `rig join` shows regen's output | the catalog is written after every other store, the agent file's section among them, so the hash it holds is of the file as regen left it | A19, A20 |

## The standard passes

| pass | applies? | result |
|---|---|---|
| Names consistent across layers | yes | the placeholder's names are the tools `rig help` lists (`guard_lint.rig_tools` reads them from the dispatcher); `docs_cover`, `stop_before_runs` and `refused` are spelled the same in `config.py`, the example configuration, the specifications and the tests |
| Signatures match every call site | yes | `pattern_of` keeps its signature; `release_artifacts.cover_problems`, `cover`, `undescribed`, `tables` and `cover_answers` are new; `story.since_check` and `ledger_refusals` are new |
| Configuration declared everywhere | yes | `release.docs_cover` and `release.stop_before_runs` have defaults in `config.py`, a check at load, a line in `rig.config.example.json` and their text in `spec/gates.md`; `rig init` and `rig update` write `docs_cover` empty; `librarian.exclude` is this repository's own value |
| No hardcoded thresholds or limits | yes | the long-command test's limits (2 s for ten parts, 20 s for two thousand) are the test's; the guard holds none |
| Data migration needed? | no | no file moves; a key that is absent takes its default |
| Access and tenancy scoping | no | no stored data |
| Deletion and erasure paths cover the new data | no | a rule's `refused` holds dates only |
| Lint and type checks | yes | `guard_lint.py`: 27 entries, exit 0, after each of the two writes of the guard |

## The guard: the copy that was tested before each write

Decision 8: the guard is changed on a copy outside the repository, the copy
is checked by matching strings, and the repository's file is written in one
step with the edit tool. Nothing was started by any check: each hands
command strings to `pattern_of` or to the guard's own function in the
checking process.

**First write (2026-12-18, section A).** The copy was checked against 8,436
commands that must match and 120 that must not, and a long command of
297,787 characters took 0.07 s over 4 patterns: no problem. What the guard
at `6ab7553` let through is in the plan's context: of fourteen ways to write
each command, `person_only_rulings` matched 6 and `gate_bypass` matched 4.
The repair stays open after the write
(`test_a2_the_repairs_stay_open`): `rig update`, in every form of the
matrix, is matched by none of the three entries, and no entry reads an edit
of a file.

**Second write (2026-12-18, after the second read).** The second reader of
group D matched about 190 strings against the three entries and found two
forms the first write let through, which decision 3 covers ("behind any
path", "with any options but `-m`"): a program path in quotes that holds a
space, and an interpreter option that takes its value as the next word
before the source folder (`python -X utf8 core/intellirig <tool>`). While
that correction was composed, a check of long commands on the copy found a
second defect in the first write: the options after `uv run`, `uvx` and
`pipx run` could be read two ways, so the time to give up on a command that
is no rig command doubled with each option. Twelve options after
`uv run --a env` took 20 to 60 seconds for one pattern, and sixteen
`--quiet` options 13 to 40 seconds. Both were corrected in one composition:

- 7,866 commands of the first matrix still match;
- 3,648 commands in the new forms match, of which the first write let 3,242
  through;
- 9,858 checks that must not match do not;
- 42 ordinary commands get the same answer from both;
- commands of 20,000 parts that are no rig command are given up in 1.66 s
  over 8 strings and 3 patterns, where the first write took a minute at
  twelve.

The repository's file was written in one edit and compared with the copy:
the same. The session's permission classifier held the write once and it
was issued again unchanged. Neither defect was ever committed: the
placeholder is new in this unit.

**What the guard still does not read**, each checked by strings against the
second write: a rig command after a shell keyword that takes a condition
(`if`, `while`, `elif`, `!`); behind a prefix word given an option of its
own (`env -i`, `sudo -u`); behind a wrapper the list does not hold; started
with `pythonw`; with joined or doubled interpreter options (`-Im`,
`-mintellirig`); as `intellirig.__main__`; with the module or the tool in
quotes; across a line continuation; as `uvx intellirig@<version>`; as
`python .` or `python __main__.py` from inside the source folder; and
inside `bash -c`, `eval`, a variable, `xargs` or `python -c`. The adapter's
README and the threat model list them. Finding 11.

## L4: the guard's tests in the throwaway environments

Each run: `python tests/isolated/run.py <container|sandbox> -- -q -p
no:cacheprovider adapters`, the three adapters' tests, the matrix among
them. The container has no mount and no network; the sandbox has no network,
the repository read-only and one empty results folder writable.

| run | when (UTC) | environment | result |
|---|---|---|---|
| container 1 | 2026-12-18T01:38Z | container | 1,960 passed, 52 s: the first write |
| sandbox 1 | 2026-12-18T01:57Z | sandbox | 1,960 passed, 1,128 s: the first write |
| host 1 | 2026-12-18T13:28Z | this machine | 1,960 passed, 355 s: the first run here, after both |
| container 2 | 2026-12-18T15:45Z | container | 2,211 tests, exit 0: the second write and the longer matrix |
| sandbox 2 | 2026-12-18T16:08Z | sandbox | 2,211 tests, exit 0: the second write and the longer matrix |
| host 2 | 2026-12-18T16:16Z | this machine | 2,211 passed, 408 s: after both |

After each run `docker ps -a` named no container of the image and
`wsb list` no sandbox. The image `rig-isolated:1` is kept, as the owner
decided in H-27. No person-only command was run by the agent at any point,
in any form.

## This repository's map (section C)

`release.docs_cover` here:

```
core/intellirig/**   core/hooks/*   core/*.json   adapters/*/*.py   adapters/*/*.json
packs/*/*.json   seeds/templates/*   seeds/guard/rules.json   .github/workflows/*
rig.config.example.json   product.json
```

`release.docs_describe` holds 34 documents, each tied to the files it
describes; before this unit 33 of the 104 shipped code files were tied to
none and seven documents had no entry. `python core/intellirig
release_artifacts --cover` on the finished tree: "every file
release.docs_cover matches is described by a document's entry", exit 0.
`sessions.py` is tied to `spec/self-evaluation.md` and `spec/teams.md`
(D-H-26-10). `tests/test_docs_cover.py` holds the rest: every living
document has an entry or a stated reason, every glob names a real file,
every tool `rig help` lists, every level-1 gate, every adapter and every
pack tool is named in a document tied to its file, and every specification
has a row in `spec/README.md`. `librarian.exclude` here is
`docs/records/plans/drafts/**`.

## The 150 lines of the sweep, answered (decision 20)

The record, `docs/records/analysis/2026-12-17-documentation-sweep.md`, is
unchanged: sha256
`10012a9061fafe1845d987a56203d0fecb263203ab97db21360c02c6d0e392ea`. One row
per line, by group and number. "What the document now says" is the writer's
own report, shortened where it ends in "..."; a line number in it is the
working tree's when the writer reported, before the second read's
corrections moved some. The last column is the second read (L5), by a
reader that wrote none of the corrections.

### Group A: README.md, spec/README.md, CLAUDE.md, AGENTS.md, SECURITY.md

| line | answer | what the document now says | second read |
|---|---|---|---|
| A1 | corrected | README.md "License" (now ~233-246). Says: two licenses kept apart by path; code Apache-2.0, seeds CC0 1.0 (link `seeds/LICENSE`); the package's license expression is `Apache-2.0 AND CC0-1.0` and it carries `LICENSE`, `NOTICE`, `seeds/LICENSE` ... | holds |
| A2 | corrected | README.md "Updating" row (~112). Says: adds gates the project lacks, updates seeds, keeps the project's own; a new seed rule arrives proposed by default and a changed guard entry is held until reviewed; what a new version would switch on is offered ... | holds |
| A3 | corrected | README.md ~49-54. Says: until IntelliRig is installed the session guard refuses every tool call; git checks nothing in a clone until `rig join` has written its hooks; on GitHub the CI workflow the install writes judges what is pushed either way. ... | holds |
| A4 | corrected | spec/README.md table. New rows: the do-not-repeat lookup (`lookup.py`), the `rig` command (`__main__.py`, `command.py`), seeds (`seeds.py`), the bootstrap skill, packs and the supply-chain pack, tests on every commit (`testmap.py`), the ... | holds |
| A5 | corrected | spec/README.md code-graph row. Says: the server is an external tool a project declares in `code_graph`; the freshness check (`code_graph_fresh.py`) is implemented, a level-2 run only where `code_graph.files` is declared. ... | holds |
| A6 | corrected | README.md quick start step 3 (~158-171). Says: fourteen questions, a fifteenth where the project has a dependency manifest or lockfile; six asked together (retention, owner role, unit name, agents, stack, packs), the others each put on its own ... | partly (small) |
| A7 | corrected | README.md pack row (~83). Adds the dependency sweep and its commit gate, the native-file inventory, the seven pack tools by name, and that the sweep runs for real here by the built-in lookup. ... | holds |
| A8 | corrected | README.md "Memory is never kept only..." row status, and spec/README.md memory row: `rig harvest` reads Claude Code's memory folder only. Read: harvest.py:28, 50-53. | holds |
| A9 | corrected | README.md: new rows for the story page, seeds (review/accept/decline/import, overlays), release artifacts and the documentation sweep (with the cover check and `rig release_artifacts --cover`), the instruction-file ratchet, the commit-message gate ... | holds |
| A10 | corrected | CLAUDE.md ~37-40. Says: before a commit, after the last document edit, `python core/intellirig regen`; it rebuilds every generated store, the document catalog last; stage what it wrote; edit nothing while a release run is going. ... | holds |
| A11 | corrected | CLAUDE.md ~22-56. Adds: `python -m pip install -r requirements-harness.txt` once per clone; subject starts with `H-<n>: ` and the message carries `Signed-off-by:`; never commit or push on your own, the guard puts each to the owner ... | holds |
| A12 | corrected | README.md "Run the tests" (~208-210): also setuptools 77 or later, which the package tests build the wheel with. Read: pyproject.toml:2, tests/test_package.py:86, .github/workflows/tests.yml:56. | holds |
| A13 | corrected | AGENTS.md rule 5 (new; "Report what you did not do" is now 6): never commit or push on your own. Read: seeds/guard/rules.json (the two ask entries), BOOTSTRAP.md:296-303, 379-380. | holds |
| A14 | corrected | AGENTS.md map: rows added for `CONTRIBUTING.md`, `skills/`, `product.json`, `preflight.py`/`prerequisites.json`, and `tests/`, `docs/`, `rig/`, `rig.config.json`. Read: product.json. | holds |
| A15 | corrected | AGENTS.md map row for `rig.config.example.json`: "An example of a project's configuration. It shows some of the keys; `spec/README.md` lists every one". Counted by command: the example holds 14 keys, `config.DEFAULTS` 32. ... | holds |
| A16 | corrected | AGENTS.md "What to ignore" (~28-34): adds `.claude/`, `.github/`, `.mcp.json`, `conftest.py`, `rig_store_guard.py`, `requirements-harness.txt`; says `product.json` lists every path of each kind. Read: product.json "own". | holds |
| A17 | not a finding as the code stands now, and the wording was sharpened | H-28's code makes it true (join.py:215-222). README.md Teams row now reads "one to rebuild every generated store, ending with the document catalog where the project keeps one (`rig regen`)". | holds (not a finding now) |
| A18 | corrected | SECURITY.md "Dependencies" (~34-39): each sweep is a dated record under `docs/records/supply-chain/`; a finding with a fix, of medium severity or above or unknown, is answered in a plan that names it, deferred in the change log, or held under ... | holds |
| A19 | corrected, both files | Statuses now match and are read from code: librarian "the gate reports only until a project sets `librarian.enforce`" (librarian.py:443-447); plans "off until a project sets `plan.enforce`" (plan_gate.py:767) ... | holds |
| A20 | corrected | README.md script-check row (~81) and spec/README.md: the commit gate is offered at install and by `rig update`, the default is not to take it, and where taken it reports only until `scripts.enforce`. ... | holds |
| A21 | corrected on the README side | README.md "Requirements" (~195-204) now gives `uv tool install "intellirig[shellcheck]"` (or the pipx form), says the check looks for ShellCheck on PATH then beside the Python that runs IntelliRig, so the extra goes into the same install ... | holds (README side) |
| A22 | deferred D-H-28-1 | README.md `rig` command row and spec/README.md `rig` command row say what `rig help` lists: not the short names `classify` and `test-runs` (their tools appear as `classification` and `test_runs`), nor the server modules. ... | holds (deferred D-H-28-1) |
| A23 | corrected | README.md Codex row (~96): "File reads do not yet reach the guard (D-H-10-10)". spec/README.md session-guard row: file reads do not reach the guard in Codex or Cursor (D-H-10-10, D-H-13-2). ... | holds |
| A24 | corrected | AGENTS.md task table: new row "Set up a clone of a repository that already carries the harness" pointing to BOOTSTRAP.md, section "Joining: every other member, once per clone" (the heading as it stands today, BOOTSTRAP.md:382). | holds |

### Group B: BOOTSTRAP.md, spec/distribution.md, the bootstrap skill

| line | answer | what the document now says | second read |
|---|---|---|---|
| B1 | corrected | BOOTSTRAP.md:225-227 (plan item 8) and BOOTSTRAP.md:308-316 (by-hand step 4). A hook manager or hooks of the target's own cannot stay beside IntelliRig's: `rig join` refuses, `rig verify` reports missing, the surface gate refuses ... | holds |
| B2 | corrected | BOOTSTRAP.md:730-734 and BOOTSTRAP.md:802-804; SKILL.md:160-163. Offers are asked only of a person at a terminal; run by an agent none is taken and each is listed "offered, not added". ... | holds |
| B3 | corrected | BOOTSTRAP.md:77-85; spec/distribution.md:169-178; SKILL.md:72-75. The wheel folder is kept out of the manifests only; it is written into the install line of the "Development setup" section and of the harness section of the instruction file. ... | holds |
| B4 | corrected | BOOTSTRAP.md:442-445. The install sets `memory.enforce` to true. Read: `init.py:464-528` (`build_config`). | holds |
| B5 | corrected | BOOTSTRAP.md:544-545, BOOTSTRAP.md:631-632; spec/distribution.md:84-85. `rig remove` is a person's command the session guard refuses from an agent. Read: `seeds/guard/rules.json:123-129` (`person_only_rulings`, `{rig:remove}`). | holds |
| B6 | corrected in the documents; the code side is deferred D-H-28-9 | BOOTSTRAP.md:129-130, BOOTSTRAP.md:158-161, BOOTSTRAP.md:535-538; SKILL.md:59, SKILL.md:95-97; spec/distribution.md:79-81, spec/distribution.md:148. ... | holds |
| B7 | corrected | BOOTSTRAP.md:751 ("Never touched" row), BOOTSTRAP.md:827-831. The update also adds `release.docs_sweep_from` (the update day), `release.docs_describe` and `release.docs_cover` (empty) where missing, and `separation.harness` with the pack ... | partly |
| B8 | corrected | BOOTSTRAP.md:354-362, BOOTSTRAP.md:494-502; spec/distribution.md:118. `rig join` writes `.mcp.json` (Claude Code) and `.cursor/mcp.json` (Cursor); Codex is registered by hand with `codex mcp add` and `/hooks` ... | holds |
| B9 | corrected | BOOTSTRAP.md:516-523. "Until `rig` is installed, the agent's session guard refuses every tool call ... Git checks nothing in a clone until `rig join` has written its hooks." Read: `githooks.py` (no hook before `rig join`), `init.py:392-394` (the ... | holds |
| B10 | corrected | BOOTSTRAP.md:41-42. `preflight.py` is run from a clone of IntelliRig and is not in the installed package; `rig join` says what the machine lacks. Read: `setup.py:20` (`NOT_DATA`), `join.py:127-129`. | holds |
| B11 | corrected | BOOTSTRAP.md:264-267, BOOTSTRAP.md:572-576; SKILL.md:148-151; spec/distribution.md:69, spec/distribution.md:115, spec/distribution.md:190-198. ... | holds |
| B12 | corrected | BOOTSTRAP.md:749 ("Added" row), BOOTSTRAP.md:802-814. The offers list now holds the role-skills gate (`rig skills --check`), `code graph fresh`, and the harness-level runs `rig verify` and `mcp health`; the two offered gates are asked, not added. ... | holds |
| B13 | corrected; says what CI does today, the cause is D-H-20-9 and D-H-28-7 | BOOTSTRAP.md:618-626; spec/distribution.md:196-203. `uv sync --group harness`, else `pip install intellirig==<version>` from pip's default index, with `--require-hashes` where the IntelliRig that wrote the workflow came from a wheel, then `pip ... | holds |
| B14 | corrected | BOOTSTRAP.md:188-204 (the config keys `rig init` sets), BOOTSTRAP.md:301-303 (`rig constitution --init`), BOOTSTRAP.md:318-321 (change log, `.gitignore` and `.gitattributes` lines), BOOTSTRAP.md:335-343 (pack files, machine check, `rig classify ... | partly (small) |
| B15 | corrected in the documents; the code side is deferred D-H-28-9 | BOOTSTRAP.md:158-159; SKILL.md:93-95. Add `classify_data` and `script_gate` to the answers file yourself. Read: `init.py:1390-1393`, question keys at `init.py:1493`, `init.py:1503`. | holds |
| B16 | corrected | BOOTSTRAP.md:475-481. `rig regen` rebuilds the manifest, registry, causal graph and moves under `rig/records/`, `rig/memory.md` and its copy in an instruction file with the markers, the `index:` line of the project's own rules, the role skills under ... | holds |
| B17 | corrected | BOOTSTRAP.md:736-742. The three choices are the code's: keep both linked, `rig seeds adopt`, `rig seeds decline`. Read: `seeds.py:309-313`, `update.py:686-688`. | holds |
| B18 | corrected | BOOTSTRAP.md:160-161, BOOTSTRAP.md:284-286. A level-2 release run goes in the answers file's `config`, under `release.level2`. Read: `init.py:496-497`. | holds |
| B19 | corrected | BOOTSTRAP.md:137-140; spec/distribution.md:66, spec/distribution.md:67, spec/distribution.md:146. The "Development setup" section goes in `CONTRIBUTING.md` when the project has one, else `README.md` ... | holds |
| B20 | corrected | BOOTSTRAP.md:242-275. What `rig init` writes now lists `git init`, the harness section in `CLAUDE.md` or `AGENTS.md`, the `.gitignore` and `.gitattributes` lines, `rig/rules/local/`, the plans folder, the change log, `rig/memory.md`, the overlays, ... | holds |
| B21 | corrected, but for one part left by rule 2 | spec/distribution.md:56, spec/distribution.md:63, spec/distribution.md:86-98. The table gains `rig/memory.md` and the classification files ... | holds |
| B22 | corrected | spec/distribution.md:88-89. Ratifications are at `rig/records/constitution-ratifications.json`. Read: `config.py:50`. | holds |
| B23 | corrected | BOOTSTRAP.md:100, BOOTSTRAP.md:108 (table row); SKILL.md:42-43. Five parts, with `for_the_agent`. Read: `init.py:1534-1550`. | holds |
| B24 | corrected | BOOTSTRAP.md:121; SKILL.md:46-58. The batch is the questions with no `kind` and no `ask_when`; `mode` is a `choice`, the first of them, put on its own; `retention_days` is in the batch. ... | holds |
| B25 | corrected | SKILL.md:28-29, SKILL.md:35-36. The skill now names Python 3.10 or later and PowerShell 7 (`pwsh`) on a Mac or Linux machine where PowerShell scripts are run. Read: `pyproject.toml:10`, `prerequisites.json:16`, `script_check.py:72`. | holds |
| B26 | corrected | SKILL.md:169-171; BOOTSTRAP.md:763-766. The refusal on uncommitted harness files applies while a migration is due; any update refuses while an earlier one is applied and not committed. Read: `update.py:739-760`, `update.py:511-515`. | holds |
| B27 | corrected | BOOTSTRAP.md:548-559. `rig promote` sets `mode` and the unit check, adds the `.gitignore` and `.gitattributes` lines, declares the requirement without a wheel folder, writes the workflow and the harness-log entry, runs `rig join` and `rig verify` ... | holds |
| B28 | corrected | BOOTSTRAP.md:639. "`--all` removes those too, all but the harness log". Read: `remove.py:19-20`, `remove.py:258-274`. | holds |
| B29 | corrected | BOOTSTRAP.md:592-602. The `CODEOWNERS` block is in the code's order, with `/.claude/settings.local.json`. Read: `workflow.py:171-185`, and a read-only run of `workflow.codeowners` (output in the scratchpad file `b-codeowners.txt`). | holds |
| B30 | corrected | BOOTSTRAP.md:420-428; SKILL.md:132-140. `rig harvest` reads Claude Code's memory folder only; `--land <file> --dropped`; `--delete` removes what has landed or was dropped. Read: `harvest.py:28` and the `--land` and `--delete` branches. | holds |
| B31 | corrected | BOOTSTRAP.md:520-523. Each member installs the new version (`uv tool install --force`) and runs `rig join` again. Read: `update.py:701-703`. | holds |
| B32 | corrected | spec/distribution.md:138-148. The detection order is `pyproject.toml`, `requirements*.txt`, `mise.toml` or `.mise.toml`, Python files, none. Read: `init.py:269-279`, `init.py:409`. | holds |
| B33 | corrected | spec/distribution.md:29. The shipped data row lists what `setup.py` copies. Read: `setup.py:20-32`, `product.json:5-18`, and the files under `packs/`. | holds |
| B34 | corrected | spec/distribution.md:190-192; BOOTSTRAP.md:748 ("Updated" row). `rig update` offers the workflow to a project that lacks it and rewrites it where present. Read: `update.py:257-261`, `update.py:546-571`. | holds |

### Group C: CONTRIBUTING.md and the specifications of plans, gates, self-evaluation and teams

| line | answer | what the document now says | second read |
|---|---|---|---|
| C1 | corrected | `CONTRIBUTING.md:301-303` now "as `python core/intellirig rule` does"; `spec/plans.md:38-44` (rule 9) now "as `rig rule` does". Code: `test_runs.py:265-275` (`prove` calls `rulings.prove`) ... | holds |
| C2 | corrected | `CONTRIBUTING.md:118-170`, "To commit" now has six steps. Added: step 1, an open approved plan (`plan_gate.py:546-550`; `rig.config.json:207` `plan.enforce` true), `python core/intellirig units`, `## Standing rulings` and the recall refresh by ... | holds |
| C3 | corrected | `CONTRIBUTING.md:150-159`: a release "also runs the six runs of `release.level2`": the suite in four shards, guard lint, memory health, MCP health (`RIG_ALLOW_MCP_DOWN`), oracle findings past their deadline (`RIG_ALLOW_STALE_ORACLES`), the release's ... | holds |
| C4 | corrected | `spec/plans.md:22-29` (rule 5): heading is now "The owner may defer the plan for one change", and it names the two commits that need no plan: the install commit and a dependency bot's commit of manifests and lock files only. ... | holds |
| C5 | corrected | `spec/gates.md:66-75` (rule 14): merges and reverts are exempt "and so is a dependency bot's commit that changes only manifests and lock files, as `rig gates --ci` judges it". Code: `commit_msg.py:93-97`. | holds |
| C6 | corrected | `spec/gates.md:289-330`, new section "The commit-msg gate": the three switches `sign_off`, `waiver_words`, `unit`, each false by default, what each refuses, who sets it, an unreadable committed config judged with all three on, and what the gate does ... | holds |
| C7 | corrected | `spec/gates.md:136-142` (rule 21): in project mode `personal --check` "checks one thing: a commit that deletes `rig.config.json` passes only as the complete removal `rig remove` makes", and `rig gates` judges such a commit by that check alone. ... | holds |
| C8 | corrected | `spec/gates.md:143-159` (rule 22): what a test file is (`tests.paths`), what a code file is (`tests.code`, not a test file), both empty by default, `tests.set`, config refused without `tests.cmd` when selection is on ... | holds |
| C9 | corrected | `spec/plans.md:149-150` free sections now include the recall refresh (`config.py:243-244`); new rule 11 at `:55-61` (`plan.standing_from`, `memory.refresh_from`, both unset by default: `config.py:261`, `:105`; check at `plan_gate.py:236-246`) ... | holds |
| C10 | corrected | `spec/gates.md:231-263`, new section "The level-1 gates": a table of all twenty, each with what fails a commit and the specification that describes it. Count read with `gates.parse_manifest` on `core/hooks/fast-gates.txt` (20; lines 7-57). ... | holds |
| C11 | corrected | `spec/plans.md:45-54` (rule 10): two steps. First the plan itself (approval record, required sections, the seal and any unruled amendment, the table's form, standing rulings, recall refresh): failing one "does not yet allow code" and the gate stops ... | holds |
| C12 | corrected | `spec/self-evaluation.md:223-247`: the status page's flags (`--no-open`, `--out`, `--open`; the bare command opens) and a table of its sections in order, including Constitution, Plans, Setup on this machine, Leased enforcers, Bench and Recent ... | holds |
| C13 | corrected | `spec/self-evaluation.md:196-202`: rulings include each plan's approval and each amendment's ruling (`receipts.py:179-187`); corrections is a count, origins by default `ruled` (`:102-105`, `:234`; `config.py:190`) ... | holds |
| C14 | corrected | `spec/self-evaluation.md:43-46` (contract 7): "A sweep that only prints never writes"; `--record`, `--open`, `--due` and `--acknowledge` stamp first-seen dates. ... | holds |
| C15 | corrected | `spec/self-evaluation.md:67` (`--unit latest --json`; `scorecard.py:849,886`); `:81` the gates duty reads runs within `scorecard.gate_window_minutes` (10; `scorecard.py:305-319`, `config.py:182`) ... | holds |
| C16 | corrected | `spec/gates.md:338-349` (script gate, rule 1): a shebang naming a shell or PowerShell (`pwsh`, `powershell`) for a file with no extension; the dialect rule (`sh`, `bash`, `dash`, `ksh`, `busybox`; `ash` as `dash`; `.ksh` with no shebang as `ksh` ... | holds |
| C17 | corrected | `CONTRIBUTING.md:98-106`: the sandbox gets a copy of the working tree and this machine's Python and Git folders, read-only, the ShellCheck beside Python or the one `--shellcheck <path>` names, and one writable results folder ... | holds |
| C18 | corrected | `CONTRIBUTING.md:203-214`: `RIG_SHARD` is kept; `GITHUB_TOKEN`, `GH_TOKEN` and `GITHUB_REPOSITORY` are removed; the store guard is loaded. Code: `conftest.py:34-37`, `:72-81`. | holds |
| C19 | corrected | `CONTRIBUTING.md:191` (tier 1 row): Linux and Windows on Python 3.10 on every push; a pull request to `main`, the nightly run and a run started by hand add Linux on the newest Python and macOS. `:310-313` (Costs) says the same. ... | holds |
| C20 | corrected | `CONTRIBUTING.md:195-201`: "Tier 1 locally is the suite", then what the release run and CI add (`-p no:cacheprovider`, `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, four shards with `RIG_SHARD`). Code: `rig.config.json:109-110`; `tests.yml:42-46,62`. | holds |
| C21 | corrected | `CONTRIBUTING.md:270-276`: `run_log.py tier3 <report>` and `run_log.py manual <plan> <row> --message --at`, with what `manual` does not do (it proves nothing and leaves the row; `--settle` settles). ... | holds |
| C22 | corrected | `spec/plans.md:107-134`, new section "The acceptance table": the header, the id order, the seven kinds, the six statuses, the settled set, and `--check`, `--set`, `--add`, `--settle`; `:145-146` `rig approve --at`. ... | holds |
| C23 | corrected | `spec/teams.md:62-68`: the marked block in `.git/info/exclude` hides the four files and `.mcp.json` when the project tracks none; the block in `.git/info/attributes` (`rig/fast-gates.txt text eol=lf`). ... | holds |
| C24 | corrected | `spec/gates.md:6-10` Reference line now lists `gates.py`, `ci.py`, `commit_msg.py`, `test_runs.py`, `testmap.py`, `release_artifacts.py`, `code_graph_fresh.py` and points to the gates table; `spec/plans.md:4-6` adds `approve.py` ... | holds |
| C25 | corrected | `spec/plans.md:294-300` (Pending): the per-identifier lint is still pending; what `rig release_artifacts` checks today is stated. Code: `release_artifacts.py:3-41` (no check by unit name). | partly |
| C26 | corrected | `spec/gates.md:97-99` (rule 17): a repository's first commit is not judged; for a new branch or a base the clone lacks, the range is the head's commits on no remote branch. Code: `ci.py:93-95`, `:62-66`. | holds |

### Group D: the adapters' documents and the specifications the guard rests on

| line | answer | what the document now says | second read |
|---|---|---|---|
| D1 | corrected | adapters/claude-code/README.md:21 / `mcp.example.json` is "not copied: an illustration, which nothing reads"; shows what `rig join` writes to `.mcp.json` from `mcp_servers` in `rig.config.json`, the `rig-graph` and `rig-docs` servers / ... | holds |
| D2 | corrected | adapters/claude-code/README.md:6 and :193 (install step 3) / "the two MCP servers, `rig-graph` and `rig-docs`"; step 3 gives both declarations (`intellirig.graph_server`, `intellirig.docs_server`) / init.py:428-435 | holds |
| D3 | corrected | adapters/claude-code/README.md:307 / "A version the project does not require blocks every tool call"; `rig update --dry-run` / `rig update` (or `python -m intellirig update`) are let through when the project requires an older version ... | holds |
| D4 | corrected | adapters/claude-code/README.md:240-246 / kinds list now has `script_check` (needs `language`: shell or powershell; a finding decides) / rig_guard.py:106-107, 214-215 | holds |
| D5 | corrected | adapters/codex/README.md:27-35 / step 2 gives both lines, `codex mcp add rig-graph -- <python> -m intellirig.graph_server <repository>` and `codex mcp add rig-docs -- <python> -m intellirig.docs_server <repository>` ... | holds |
| D6 | corrected | adapters/claude-code/README.md:56 and :344-363 ("The plan check") / the newest open plan must allow code: approved record (by, at, message ... | holds |
| D7 | corrected | adapters/claude-code/README.md:275 / new bullet "The imported seeds are fixed, with no entry needed": the built-in refusal of a write under `rig/seeds/` / rig_guard.py:505-535, 833-835 | holds |
| D8 | corrected for the replay; health check 7 deferred D-H-28-11 | spec/memory.md:136-139 (Replay), :207-209 (check 7), :223-224 (Pending) / replay's needs are the `pattern:` tags and the rules the unit's audit answers in its rules-read table; check 7 counts the tags only ... | holds |
| D9 | corrected | spec/surface-and-registry.md:73 / `push` added to the fires list / registry.py:47 | holds |
| D10 | corrected | spec/surface-and-registry.md:76 and :108-112 / `network` key in the example; new contract 7 "A tool that opens a connection says so" (and a `network` on a file that imports no such module is refused) / registry.py:48, 51-53, 236-244 | holds |
| D11 | corrected | adapters/cursor/README.md:69-71 / new bullet "There is no turn-end check" (same wording as the Codex README's) / adapters/cursor/hooks.example.json (no Stop), cursor_guard.py:100 | holds |
| D12 | corrected | adapters/codex/README.md:89-94 and adapters/cursor/README.md:92 / Codex: a shell call arrives as `Bash`, its text read as shell code; PowerShell read where the command names it; a bare PowerShell line on Windows is not read as PowerShell (D-H-27-6). ... | holds |
| D13 | corrected | spec/threat-model.md:9-12 (intro), L0 and L1 rows (:49-50), :132 / workflow runs also on a review of a pull request and runs `rig roles --ci` ... | holds |
| D14 | corrected | adapters/claude-code/README.md:283-290 / sessions-log line: time, session hash, agent, event, tool, decision, rules, transcript path; effort where carried; model at `SessionStart` only; `source` / `trigger` ... | holds |
| D15 | corrected | spec/memory.md:22-29 (contract 3) and :230-233 (Retiring a rule) / a renamed rule's old name (`formerly`, `rig seeds rename-local`) and a seed rule that left the import fail nothing and need no ruling / memory.py:169-190; rules.py `former_names` | holds |
| D16 | corrected | spec/memory.md:83-86 / `--for-task` takes `--files` and `--limit` (8 by default); `--json`; in personal mode `--replay` runs nothing and says why / memory.py:1222-1261 | holds |
| D17 | corrected | spec/surface-and-registry.md:114-132 / new "### What the registry holds": `--write`, `--check`, `--list`, and a table of sections (`tools`, `level1`, `level1_not_taken`, `level2`, `mcp_servers`, `mcp_servers_not_launched`, `session_rules`, ... | holds |
| D18 | deferred D-H-28-2 | spec/rulings.md:47-50 / "`rig rule --list` marks it so and `--show` prints its `proof`; the memory index, which lists the standing rulings, does not mark it (D-H-28-2)" / rulings.py:212-217; memory.py:462-463 | holds |
| D19 | corrected | spec/rulings.md:25 and :32 / `by`: on a role's ruling, the reviewer's GitHub login; new row `role`, `pull_request`, `commit`, `paths`, `paths_sha256` / roles.py:340-344 | holds |
| D20 | deferred D-H-28-10 | spec/rulings.md:31 / "The store keeps them when a row holds them; no flag of `rig rule` writes them (D-H-28-10)" / rulings.py:251-260, 278 | holds |
| D21 | corrected | spec/roles.md:106-109, :40, :42 / token order `GITHUB_TOKEN`, then `GH_TOKEN`, then `gh auth token`; `--checks "a; b"` and `rig roles --list` named / roles.py:244-248, 394-419 | holds |
| D22 | corrected | adapters/codex/README.md:21 / "writes all three" / the list above it in the same document; init.py | holds |
| D23 | corrected | adapters/codex/README.md:125-126 / "The agent's version is recorded as `unknown`: the translator passes none" / codex_guard.py:161-162; sessions.py:274-277 | holds |
| D24 | corrected | adapters/claude-code/README.md:330 / a script over 1 MiB, which is not read, and a named script that cannot be opened are refused / script_check.py:988-997 (`MAX_BYTES = 1 << 20`) | holds |
| D25 | corrected | adapters/claude-code/README.md:127 / path entries: `outside` and `tools` described / rig_guard.py:216-218, 757-775 | holds |
| D26 | corrected | adapters/claude-code/README.md:15 / `rig_guard.py`: "the `PreToolUse` hook and the `Stop` hook. It also records a `SessionStart` and a `PreCompact` call, and judges neither" / rig_guard.py:1039-1052 | holds |
| D27 | corrected | adapters/claude-code/README.md:365 / "This check, the surface check and the script check import the harness core" / rig_guard.py:699-712 | holds |
| D28 | corrected | adapters/claude-code/README.md:255-260 / the trace holds one line per tool call judged; Stop, SessionStart and PreCompact leave none; in IntelliRig's own repository the file is `adapters/claude-code/.trace` / rig_guard.py:104, 1049-1050 | holds |
| D29 | corrected | spec/surface-and-registry.md:27-29 / a command declared `{PYTHON}` is met by any Python interpreter by its name / surface.py:64-72 | holds |
| D30 | corrected | spec/surface-and-registry.md:31-35, :81-82, :86-91 / the record may be in the harness log or the change log; header `# RIG:` or `// RIG:` within the first ten lines ... | holds |
| D31 | corrected | spec/memory.md:13-16, :97, :121-123 / a seed rule's row also holds `seed` and `overlay`; check 6 fails also with no setting at all / memory.py:138-139, 1025-1028 | holds |
| D32 | corrected | spec/threat-model.md:109; adapters/cursor/README.md:67 / Read/Grep refusal "in Claude Code only, since the Codex and Cursor adapters map no file read onto the guard (D-H-10-10, D-H-13-2)"; Cursor README cites both ids. ... | holds |
| D33 | corrected | adapters/claude-code/README.md:74 and :57 / `live_system_probe` row adds `mongo`; `gate_bypass` row adds `rig leave` and `rig join --leave` / seeds/guard/rules.json | holds |

### Group E: the packs' documents and the remaining specifications

| line | answer | what the document now says | second read |
|---|---|---|---|
| E1 | corrected | packs/supply-chain/README.md:3 "Seven tools"; rows added at :13 (native, "Run by hand on one image; the release scan takes the same inventory and gates on it") and :14 (runners, "Report; prints JSON and exits 0"). ... | holds |
| E2 | corrected | spec/bench.md:20 "one of six things"; rows `delegated` and `ratified` at :28-29; :31-33 a plan's amendment is a ruling of its own in the `decision` class (approved or deferred). Code: bench.py:31-36, 149-164. | holds |
| E3 | corrected | spec/enforcers.md:104-107 "A changed policy, or a missing one, puts the enforcer in the state `refused`, and the gate fails every commit until someone delegates again, which records who changed it." Code: enforcers.py:155-161, 222-224. | holds |
| E4 | corrected (my document only; the gap noted in the finding was closed in code by H-28 section A) | spec/enforcers.md:124-130 now says the record is not checked against a transcript, that the guard entry `person_only_rulings` refuses `rig enforcers --delegate` and `--revoke` from an agent "in each form it reads a rig command by (rule ... | holds |
| E5 | corrected | spec/librarian.md:72-75 "Three kinds of document ... where neither frontmatter nor `librarian.declared` gives a class: the change log and the harness log are `living`, every file under the plans folder is a `record`, and every file under the ... | holds |
| E6 | corrected | spec/causal-grammar.md:75-80, the lookup check also fails when the entry "cites no `audit:` record, when the record it cites does not exist". Code: causal_lint.py:112-127. | holds |
| E7 | corrected | spec/causal-grammar.md:14-16 (contract 3: the bracket may carry `files:` and `plan:`; "Citing a plan is what closes it") and new item 12b at :81-83 (an entry naming an existing plan file without `plan:` fails ... | holds |
| E8 | corrected | spec/causal-grammar.md:36-38 "Two checks do not go by that date: a deferral ID declared a second time fails whatever the entry's date, and the lookup check (12a) goes by its own date, `grammar.lookup_from`." Code: causal_lint.py:58-65, 104-108. | holds |
| E9 | corrected | spec/causal-grammar.md:133 consent row: "a ruling whose id contains ID, or whose `closes` is ID, dated on or after the declaration; a ruling that another supersedes never calls it". Code: settlement.py:186-194. | holds |
| E10 | corrected | spec/causal-grammar.md:73 (`rig lookup --check <audit>`), :85 (`causal_lint --report`), :91 (`--write`), :97 (`--open`), :141-142 (`--scope external/internal`, `--json`). ... | holds |
| E11 | corrected | spec/causal-grammar.md:104-108: `rig regen` rebuilds the graph with the rule manifest, the memory index, the registry and the moves record, then the role skills where roles are declared, and last the document catalogue where the project keeps one. ... | holds |
| E12 | corrected | spec/causal-grammar.md:52 "`- **<ISO date>` or `* **<ISO date>`, or with a level 2 to 4 heading". Code: changelog.py:29. | holds |
| E13 | corrected | spec/causal-grammar.md:149 `core/intellirig/graph_server.py`. | holds |
| E14 | corrected | packs/supply-chain/README.md:101-106, `pins --propose` and `pins --pin <name> <version>`. Code: pins.py:268-293. | holds |
| E15 | corrected | packs/supply-chain/README.md:57-63: per-service `--baseline` (`api=2.3.1,web=2.3.0`), record path `docs/records/supply-chain/release-<tag>-scan.md` (`records` setting, `--out <path>`), `--allow-showstopper "<reason>"` (OVERRIDDEN, exit 0), ... | holds |
| E16 | deferred D-H-28-3 | packs/supply-chain/README.md:195-200 now says what the code does: answered by naming the id "in a plan that takes the fix, in a log entry that defers it, or under `sweep.holds` with a reason. ... | holds (deferred D-H-28-3) |
| E17 | corrected | packs/supply-chain/README.md:206 adds `npm-shrinkwrap.json`. Code: sweep.py:144. | holds |
| E18 | corrected | packs/supply-chain/README.md:114-126 settings table (`exempt`, `blocking_fixable`, `lockfile_root`, `engine`, `pins`, `records`; "A key the pack does not know is refused"); :163-173 sweep commands, `--json`, exits 0/1/3 ... | holds |
| E19 | corrected | spec/constitution.md:28-32, the three labels `enforced`, `written rule`, `kept by people`. Code: constitution.py:126-146, 348-350. | holds |
| E20 | corrected | spec/constitution.md:60-71, commands block (`rig constitution`, `--json`, `--init [--template <file>]`, `--ratify --reason`, `--check`) and the `--init` template search order. Code: constitution.py:305-313, 317-332, 355-363. | holds |
| E21 | corrected | spec/constitution.md:84-86: a project taking the data-classification template gets one more article, numbered after the last. "nine articles" kept (9 `## Article` headings in seeds/templates/constitution.md). Code: classification.py:193-206. | holds |
| E22 | corrected | spec/classification.md:48-50, three bullets holding the four refusals: "`rig/classification.json` does not exist, or cannot be read;", "the file declares no `unclassified` bin;", "a store has no bin;". ... | holds |
| E23 | corrected | spec/classification.md:26 "added to a draft; where the constitution is ratified, or there is none yet, it is printed for a person to add and ratify". Code: classification.py:202-206. | holds |
| E24 | corrected | spec/rule-format.md:29-30 (`formerly`, `retired` in the example, commented), contract 11 (:68-71) and 12 (:72-74), and :98-105 the commands `rig seeds adopt <local> <seed>` and `rig seeds rename-local <name> <new>`. ... | holds |
| E25 | deferred D-H-28-8 | spec/rule-format.md:13 "free text for a reader; no tool reads it" and contract 13 (:75). Code: no `rule_kind` in any .py under core/intellirig (grep). | holds (deferred D-H-28-8) |
| E26 | deferred D-H-28-8 | spec/rule-format.md:8 comment and contract 5 (:49-51): "A rule's name is its file's stem: that is what the tools read, and what a `pattern:` tag names. ... | holds (deferred D-H-28-8) |
| E27 | corrected | spec/rule-format.md:59-61 "The hook is one line of at most 240 characters, and `index` holds no other key." Code: rules.py:123, 126-142. | holds |
| E28 | corrected by the main agent; nothing of mine to change | seeds/templates/rule.md:4 now `<practice / craft / ecosystem / codebase>` = rules.TRANSFER (rules.py:28); spec/rule-format.md:10 already agreed. | holds |
| E29 | corrected by the main agent; spec/judgment-compiler | md:14 left as it is ("A failure found by deliberately probing the gates in a training range"). The template (line 36) now says "a failure found by deliberately probing the gates" ... | holds |
| E30 | corrected | spec/enforcers.md:34-46 (`--json`, `--check`, `--class`, `--fires commit/release`, the five states and what the gate does with each) and :72 (`class` row of the descriptor). Code: enforcers.py:142-174, 270-271, 341-347. | holds |
| E31 | corrected | spec/judgment-compiler.md:73-79: the draft is `<name>.md` with `SUBMISSION.md` in `contributions/<name>/` beside the run log (`paths.run_log`; by default under `rig/reports/`); `--name <name>` ... | holds |
| E32 | corrected | spec/librarian.md:77-95 new "## Configuration" table (`enforce`, `adopt_requested`, `include`, `exclude`, `declared`, `propose`, `probe_max_age_days`) and :217-219 the canary also checks "that the topic map is valid ... ... | holds |
| E33 | corrected | spec/sealed-mode.md:241-243 "every pull request, review of a pull request (a role's ruling can be given as one), merge group and push to the default branch". Code: workflow.py:95-101. ... | holds |

Of the 150 lines: 139 corrected in the document; 2 corrected in the
document with the code side deferred (B6 and B15, D-H-28-9); 1 corrected in
part and deferred in part (D8, D-H-28-11); 7 deferred, the document now
saying what the code does (A22 as D-H-28-1, D18 as D-H-28-2, D20 as
D-H-28-10, E16 as D-H-28-3, E25 and E26 as D-H-28-8, and B13, corrected in
the document with the run on a runner deferred as D-H-28-7); 1 no longer a
finding, because this unit's code made the sentence true (A17, `rig regen`
and the catalog). The writers' closing notes gave three more deferrals:
D-H-28-4 and D-H-28-5 from group E, D-H-28-6 from group C. D-H-28-12 is the
check of flags and keys the plan chose not to build.

## L5: the second read (decision 44)

Five readers, one per group, none of them a writer, read-only: each line of
the record against the corrected document and the code.

| group | lines read | hold | partly | wrong | beyond the lines |
|---|---|---|---|---|---|
| A | 24 | 23 | 1 (A6) | 0 | 11 statements, 2 of them wrong |
| B | 34, and A21 where it touches `BOOTSTRAP.md` | 32 | 2 (B7, B14) | 0 | 8 statements in the changed text, 2 older, 4 pieces of text in code |
| C | 26 | 25 | 1 (C25) | 0 | 12 statements, 3 of style |
| D | 33 | 33 | 0 | 0 | 2 wrong, 5 doubtful, 1 to decide, 1 of style; the first was a gap in the guard |
| E | 33 | 33 | 0 | 0 | 6 sentences, 3 notes on code, 1 status line |

150 lines: 146 hold, 4 partly, none wrong. The four were corrected after
the read, and the correction of each is in the document now:

- A6: the wheel folder is "a plain question with a default", asked only
  when the project declares IntelliRig itself, and not one of the choices
  (`README.md`, the quick start; `init.py`, the `find_links` question).
- B7: a value the project set "in a `release` key or in
  `separation.harness`" is kept, and `requires` is rewritten to name the
  new version (`BOOTSTRAP.md`, the table of what an update touches).
- B14: `plan.sealed_from` is "(the adopted date)", which is today only when
  the person chose no other (`BOOTSTRAP.md`; `init.py`).
- C25: the probe row is read from the plan's acceptance table or the
  runbook, not from the audit (`spec/plans.md`; `release_artifacts.py`).

Beyond the 150 lines the readers named about 45 statements in the corrected
text and 4 in code. Each was checked against the code before it was changed,
and the changes were applied as exact replacements, a batch per group, each
batch applied only when every one of its old texts was found exactly once:
group A 15 replacements, B 15, C 15, D 12, E 7, and 7 in text in code
(`promote.py`, `update.py`, `join.py`, `harvest.py`, the release scan's
docstring). The four lines and those statements were read again against the
code by the coordinating agent, not by a third reader (finding 6).

The two statements group A's reader found wrong were one sentence in two
documents: "The records hold one live run" of the bootstrap skill. The
handoff of 2026-11-30 records live bootstraps of four test projects, and
H-11's audit one packaged run on 2026-12-03; `README.md` and
`spec/README.md` now state both with their dates (decision 26).

## Tests searched before an asserted line moved

- Each writer searched `tests/`, `core/tests/` and the adapters' tests for
  every sentence and count it changed before changing it: no test asserted
  an old text. What the tests do assert in the documents (the adapter
  README's table of entries, the README's counts of rules and overlays, the
  sentences `tests/test_team_docs.py` reads) was left or moved with its
  number.
- For the corrections after the second read, every test file (103) was
  searched for each line or quoted part a replacement removed: 111 parts,
  no hit.
- Lines that moved with their tests, in the same change: the counts the
  documents state (`tests/test_docs_sweep.py`, A11); what `rig init` and
  `rig join` print (`tests/test_bootstrap.py`, A12); the rule template's
  `transfer` values (`core/tests/test_templates.py`, A13); the story page's
  wording and its numbering (`core/tests/test_story.py`); what
  `seeds adopt` carries and `contribute` drops (`tests/test_seeds.py`,
  `core/tests/test_contribute.py`); the catalog rule's text and the drafts
  (`tests/test_self_hosted.py`, A21 and A22).

## Documentation sweep

Each living document, read against 0.22.0; the 150 lines above are the
reading.

| document | result |
|---|---|
| README.md | updated |
| BOOTSTRAP.md | updated |
| CONTRIBUTING.md | updated |
| CLAUDE.md | updated |
| AGENTS.md | updated |
| SECURITY.md | updated |
| CODE_OF_CONDUCT.md | current |
| adapters/README.md | updated |
| adapters/claude-code/README.md | updated |
| adapters/codex/README.md | updated |
| adapters/cursor/README.md | updated |
| packs/README.md | updated |
| packs/supply-chain/README.md | updated |
| seeds/templates/README.md | current |
| skills/intellirig-bootstrap/SKILL.md | updated |
| docs/brand/README.md | updated |
| docs/history/change-log.md | updated |
| spec/README.md | updated |
| spec/bench.md | updated |
| spec/causal-grammar.md | updated |
| spec/classification.md | updated |
| spec/constitution.md | updated |
| spec/distribution.md | updated |
| spec/enforcers.md | updated |
| spec/gates.md | updated |
| spec/judgment-compiler.md | updated |
| spec/librarian.md | updated |
| spec/mcp-lifecycle.md | current |
| spec/memory.md | updated |
| spec/plans.md | updated |
| spec/roles.md | updated |
| spec/rule-format.md | updated |
| spec/rulings.md | updated |
| spec/sealed-mode.md | updated |
| spec/self-evaluation.md | updated |
| spec/surface-and-registry.md | updated |
| spec/teams.md | updated |
| spec/threat-model.md | updated |

Result: 35 updated, 0 deferred

Notes: what a document said about an earlier time was left as written
(decision 22): dated status lines, the paper, the records and every past
entry of the change log. `SECURITY.md` and the code of conduct keep the
lines that wait on the repository being public (decision 27);
`SECURITY.md`'s one change is what it says of the dependency sweep.
`spec/gates.md` gains the naming gate, the commit-message gate's three
switches, the list of the twenty level-1 gates, the cover check and the
early stop. `spec/README.md` gains a row for each component that had none
and a table of the configuration's top-level keys. `CONTRIBUTING.md`
describes a release as it is made today. `BOOTSTRAP.md` gains a note on
updating to 0.22.0. No changed file that `release.docs_cover` matches is
left without a document's entry, so the second table is not needed.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | The guard as first written in this unit let through two forms decision 3 covers: a program path in quotes that holds a space, and `python -X utf8 core/intellirig <tool>`, an option taking its value as the next word before the source folder. Found by the second reader of group D, by matching strings. | medium | fixed in the second write; six launches added to the matrix; container 2, sandbox 2 |
| 2 | The guard as first written took time that doubled with each option after `uv run`, `uvx` or `pipx run` to give up on a command that is no rig command: a minute at twelve options. Found by a check of long commands on the copy, not by a test. Python 3.10's `re` has no atomic group, so the expression is written to read the options one way only. | high | fixed in the second write; `test_a1_a_long_command_that_is_no_rig_command_is_given_up_at_once`. Never committed |
| 3 | The story page numbered a real occurrence counting the refused attempts before it ("Fourth time it happened" for the third). Found by the second reader of group C. | low | fixed; `core/tests/test_story.py` asserts the page's code |
| 4 | `rig seeds adopt` did not carry a rule's `refused` field with its `occurrences`, and a contribution draft kept it. Found by group E's writer. | low | fixed; `tests/test_seeds.py`, `core/tests/test_contribute.py`; `spec/rule-format.md` and `spec/judgment-compiler.md` say so |
| 5 | The early stop of decision 35 applied to CI's judging of a pushed commit as well, which decision 36 excludes. Found by group C's writer. | medium | fixed; `test_h28_a18_ci_judges_a_pushed_commit_with_its_runs_as_before`; `spec/gates.md` rule 25 |
| 6 | Decision 44 has a line a reader finds still wrong "corrected and read again". The four lines read as partly right and the statements beyond the lines were corrected and then read against the code by the coordinating agent, not by another reader. | low | accepted as done by the owner, 2026-12-18T17:21:25Z |
| 7 | The five writers were stopped once by the session's usage limit with 31 documents changed and no report sent. Each was started again where it stopped and re-read its own documents before reporting. | info | as it happened; the owner: "continue" |
| 8 | The first run of the documents' tests after the corrections had 4 failures of 326, all in `tests/test_self_hosted.py`: the generated stores were behind the edited documents, which `rig regen` puts right before the release run. | info | as expected; L1 |
| 9 | One test run named a test file that does not exist and ran nothing (exit 4). It was read whole, seen, and run again with the right names. | info | noted |
| 10 | The guard refused three heredocs of mine on 2026-12-18, each carrying an escape (`write-escapes-with-the-file-tool-not-a-heredoc`): one before the writers started, two while the second read's corrections were applied. Nothing was written by any; each edit was then made with the file tools. | low | a strike, by the owner's ruling (2026-12-18T17:21:25Z): 2026-12-18 is in the overlay's `occurrences` and its `refused`, and the entry carries the rule's `pattern:` tag. What follows from it is Amendment 2 (finding 27) |
| 11 | What the guard's `{rig:NAMES}` still does not read (the list in the guard's section above). Each needs the guard changed and the isolated runs repeated. | medium | deferred as D-H-28-13 by the owner's ruling, 2026-12-18T17:21:25Z |
| 12 | The guard's and the install's hint for ShellCheck is `pip install "intellirig[shellcheck]"` (`script_check.py:70`, `init.py:1510`, `prerequisites.json:40`), where a member's install is `uv tool install`: the pip line would put ShellCheck beside another Python. The documents now give the form that matches the install. | low | deferred as D-H-28-14 by the owner's ruling, 2026-12-18T17:21:25Z |
| 13 | `init.py:367-369` says the wheel folder "is never written into a file this project commits", and the install line it writes into the committed instruction section ends `--find-links <folder>`; two tests assert the line and the sentence. The documents say what the code does. Which side is wrong is behaviour, not text. | medium | deferred as D-H-28-15 by the owner's ruling, 2026-12-18T17:21:25Z |
| 14 | No install keeps a hook manager beside IntelliRig's hooks: `rig join`, `rig verify` and the surface gate refuse a foreign hook or `core.hooksPath`. `BOOTSTRAP.md` described living beside one; it now says what the code does. | info | as the code works; documented |
| 15 | The instruction section an install writes (`init.py:608-610`) and `rig regen`'s closing line say to stage what changed "under rig/records"; regen also writes the memory index, the copy in an instruction file and the role skills. Changing the section changes every project's at its next update, and tests assert it. | low | deferred as D-H-28-16 by the owner's ruling, 2026-12-18T17:21:25Z |
| 16 | `commit_msg.unit` is not checked as a boolean when the configuration is read (`config.py`). | low | deferred as D-H-28-17 by the owner's ruling, 2026-12-18T17:21:25Z |
| 17 | `tests/live/release_check.py` assumes a release of two commits (it refuses a staged file outside `docs/**` and `rig/records/**`), and `.github/workflows/live.yml` says tier 2 runs "before a release"; `CONTRIBUTING.md` now describes one release commit, with tiers 2 and 3 owed before the first public release. The publication draft cites a sentence of `CONTRIBUTING.md` that is gone. | low | noted for the publication draft (its decision O4), to be put right when it is planned |
| 18 | `adapters/README.md` says Cursor's is "the only contract of the three that lets a failed hook block", beside the Claude Code adapter's own `onFailure`. Settling it needs the vendors' documentation, which this sweep did not read. | low | deferred as D-H-28-18 by the owner's ruling, 2026-12-18T17:21:25Z |
| 19 | A file of scope `product` that imports a connection module is refused by the registry with the `network` key and without it (`registry.py`). | low | deferred as D-H-28-19 by the owner's ruling, 2026-12-18T17:21:25Z |
| 20 | `rig sweep --json` prints the JSON and then a line naming the record's file, so its output is not JSON whole (`sweep.py:499-500`). The pack's README says so. | low | deferred as D-H-28-20 by the owner's ruling, 2026-12-18T17:21:25Z |
| 21 | `rig seeds adopt` onto a seed that already has an overlay rewrites the overlay from the seed and loses its enforcement, trigger, relates, index, roles and body (`seeds.py`). From before this unit. | medium | deferred as D-H-28-21 by the owner's ruling, 2026-12-18T17:21:25Z |
| 22 | Small things left as they are: `rig_guard.py`'s module docstring names every kind but `heredoc_escape` (the adapter's README names it); `spec/distribution.md`'s status line stops at H-20 (a status line, decision 22); the plan's decisions 2 and 3 list fewer forms than `rig_rx` accepts, and the documents follow the code; `README.md`'s row on the agent tier is true of the last of three runs that day; `spec/README.md`'s configuration table points four keys (`mode`, `paths`, `seeds`, `registry`) at specifications that explain what the key governs without naming it; `spec/librarian.md`'s status line was reworded where decision 24 asks for one status in both tables. | info | noted |
| 23 | The generated CI workflow is rewritten by an update with the same `pip` step, which names no wheel folder or index. | info | a fact added to D-H-20-9, which stays open |
| 24 | The dependency sweep was run at code complete (2026-12-18T16:08:39Z), not at the start of the unit as `scan-what-ships-at-the-start` asks. It has no finding, and the unit changes no dependency and no pin. | low | a strike, by the owner's ruling (2026-12-18T17:21:25Z): this repository's overlay of `scan-what-ships-at-the-start`, its first here |
| 25 | Three things were built that the approved plan does not hold, before an amendment was written for them (`a-requirement-added-after-approval-is-an-amendment`): `rig seeds adopt` carrying `refused` and a contribution draft dropping it (finding 4); corrections of text in code beyond the lines decision 28 lists; and with them two files, `contribute.py` and `harvest.py`, each with an open deferral the plan had no row for (D-H-4-20, D-H-19-1). The lookup over the changed files found the missing rows at code complete, before the release run. Amendment 1 holds all three, with row A23. | medium | Amendment 1 approved by the owner (2026-12-18T17:20:00Z); a strike, by the owner's ruling (2026-12-18T17:21:25Z): this repository's overlay of the rule, its first here |
| 26 | The plan has this unit's own release run made with a draft left in the drafts folder (decision 38, row L1). It cannot be: the commit changes `rig.config.json`, so its release run is judged by the committed config (`core/intellirig/gates.py`, H-12 Amendment 4), which does not leave the drafts out until this commit is made. L1's first run (2026-12-18T16:19:26Z to 16:19:45Z) failed the catalog gate for it and stopped before its nine runs, in 19 seconds where a stale catalog cost a full run before (decision 35, seen working). The catalog check run on the same tree both ways: with `RIG_JUDGE_COMMITTED=1`, exit 1, stale; by the working config, exit 0. The plan was not checked against how a release run takes its config (`plan-vetted-against-the-codebase`). Amendment 1, item 4: this commit is made with the drafts moved out, one last time, and row M4 holds the first release run after it to a draft in place. | medium | Amendment 1 approved by the owner (2026-12-18T17:20:00Z); a strike, by the owner's ruling (2026-12-18T17:21:25Z): this repository's overlay of `plan-vetted-against-the-codebase`, its first here |
| 27 | The ruling on finding 10 puts a second refused date in the heredoc rule's overlay. Two approved rows did not foresee one: A22 expects `refused` to hold 2026-12-16 alone, and M3 expects the story page's row to end "Tried 1 time since: refused each time", where it now ends "Tried 2 times since: refused each time" (`rig story --json`, 2026-12-18). The test of A22 asserts the one date, so it fails on the overlay as it stands. Amendment 2 holds the test's change, row A24, and row M5 in M3's place; neither the test nor the runbook was changed until the owner ruled on it. | low | Amendment 2 approved by the owner, 2026-12-18T17:31:12Z, then built: the test of A22 asserts what stays true (row A24), M5 stands in M3's place and M3 is `N/A`, and the runbook's step 6 and check P6 give M5's words |
| 28 | Recording three of the four strikes added three overlays, and `README.md` states their count in words ("fifteen overlays holding its own strikes"), which `tests/test_docs_sweep.py::test_a57_the_readme_counts_the_rules_that_ship_and_the_ones_kept_here` asserts against the folder. The tests were not searched for what the new files move (`an-asserted-line-moves-with-its-test`); the run after Amendment 2 found it (2026-12-18T17:33Z to 17:39Z: 212 passed, 2 failed, the other being the self-hosted test of the plan gate while M5 was open). The count was read from the folder, 18, and the line corrected; the test passes. No release run was spent on it. The check D-H-27-9 plans would have named it before the run. | low | fixed; a strike, by the owner's ruling (2026-12-18T17:58:50Z): this repository's overlay of the rule, its third here, the entry tagged. The rule's planned check rides with it, so the plan gate asks for D-H-27-9's row: Amendment 4 |
| 29 | At the look of row M5 the owner asked that the story page stop adding a step for every refused attempt: "my concern is that this will fill the page after many such occurrances"; "so it is just a layout or reporting issue, data is good to keep". A requirement arriving on an approved plan: written as Amendment 3 before anything was built for it. | low | deferred by the owner as D-H-28-22 (2026-12-18T18:00:49Z: "Own unit, right after H-28 (Recommended)"); nothing of it is built here |
| 30 | `rig acceptance_table --settle` refused the owner's message of 18:01:42Z as proof for M5: it was sent while the agent was working, and the transcript does not keep such a message as the person's turn (D-H-16-1, open). The row was not settled by it; the owner was asked to send the words as an ordinary message. | info | as the tool works; a fact for D-H-16-1 |

Findings: 6 fixed in this change; 17 ruled on by the owner (1 accepted as
done, 5 strikes, 10 deferred, 1 amendment approved), finding 28 being both
fixed and a strike; 8 noted. Nothing awaits the owner.

## Release run (L1)

A release run is judged by the committed config and the committed manifest
when the commit changes them, and this commit changes both
(`rig.config.json`; a comment in `core/hooks/fast-gates.txt`). So the keys
this unit adds to this repository's config, `release.docs_cover` and
`librarian.exclude`, are not in force in the unit's own run.

Run 1 (2026-12-18T16:19:26Z to 16:19:45Z,
`release-6106f5fbdd80-20261218T161927Z`), over the 96 staged files with the
two drafts in place, started as the hook starts it. The catalog gate failed:
the committed config does not leave the drafts out, so the stored catalog,
built without them, read as stale (finding 26). The run stopped before its
nine level-2 runs, each recorded as not started, 19 seconds after it began
(decision 35). The plan gate refused as well. Run 1 did not pass.

Between the runs: Amendment 1 gained its item 4 and row M4; the runbook's
step 1 and probe P5 and this audit were corrected; the two drafts were moved
out; `rig lookup --write` (97 paths, the 19 rules answered, `lookup: ok`),
`memory --refresh` and `rig regen` were run again and what they wrote was
staged. The catalog check then passed both by the working config and with
`RIG_JUDGE_COMMITTED=1`, which is how the commit judges it.

Run 2 (2026-12-18T16:22:16Z to 16:47:26Z,
`release-74792d70c27d-20261218T162216Z`), over the 96 staged files with the
drafts moved out. Of the 20 committed gates every one passes but the plan
gate. Of the level-2 runs, `guard lint`, `memory health`, `mcp health` and
`release artifacts` pass, and so do shards 1, 2 and 3. What failed:

| check | result | cause |
|---|---|---|
| plan gate | refused | Amendment 1 has no ruling, so its rows A23 and M4 are not yet allowed; L1 to L3 open, as at this point in every unit |
| tests, shard 4 | 1 failed, 851 passed | the self-hosted test that runs the plan gate |
| oracles due | failed | one finding from before this unit is past its 7-day deadline: D-H-10-5, called and still open (9 days). Waived only by the owner, in words in the commit message |

Nothing of this unit's fails. L1 passes on run 2, with the oracle deadline
left to the owner's waiver at the commit, and with the drafts moved out
where the row has one left in place (Amendment 1, item 4).

The release-artifacts check, run on the same staged change by the working
config, where `release.docs_cover` is in force (2026-12-18T17:16Z): "every
artifact is on record", exit 0; `release_artifacts --cover`: "every file
release.docs_cover matches is described by a document's entry", exit 0.

## Fresh clone (L2)

One run (2026-12-18T16:47:54Z to 17:13:01Z,
`release-74792d70c27d-20261218T164754Z`): a fresh clone of 6ab7553 with the
96 staged files applied and staged; `rig join` exit 0, with the two
advisories (`AGENTS.md` and the code-graph server), no untracked file. A
clone holds no draft. Every committed gate and every shard passes but the
plan gate, refusing as in L1, and the self-hosted test that runs it (1
failed, 851 passed in shard 4). The oracle check passes in the clone, where
it fails in this repository on D-H-10-5, as in H-27; why the two differ was
not looked into. L2 passes.

## Status and health after the last change (L3)

Run 2026-12-18T17:13Z, after the last change and the last manual step (L2),
and `status` again at 17:14Z with the two drafts back in their folder:
- `memory --health`, exit 0: every check passes but check 5, a WARN: no
  canaries are named, as in H-27. Check 1: 117 rules, 270 versions in the
  manifest. Check 6: the agent keeps no memory of its own for this project
  outside the repository.
- `python core/intellirig status --json`, exit 0, verdict `failing`, the
  same with the drafts moved out and with them in place. What it shows:
  - failing, three gates on their last run here (L1's run 2): the plan gate,
    refused while Amendment 1 has no ruling and L1 to L3 were open, and the
    tests, for the self-hosted test that runs it; both clear with the
    amendment ruled on and L3 marked. The oracle deadline, on D-H-10-5, from
    before this unit: the owner's to waive at the commit;
  - nothing on the catalog: with the two drafts in place it is not shown as
    behind, and `librarian --check` passes (122 documents);
  - from before this unit: D-H-10-5 shown as called; the oracle findings on
    three entries of 2026-11-30, on D-H-11-2 and on D-H-24-1; the bench
    (close, fix_visual, dependency); the `AGENTS.md` and code-graph
    advisories; the `separation.enforce` switch; Articles 14 and 17 held by
    people.

For the owner: Amendment 1; findings 6, 10 to 13, 15, 16, 18 to 21 and 24 to
26; and L3.

Owner, 2026-12-18T17:20:00Z: "I approve H-28 Amendment 1 as written, which
of findings 10, 24, 25 and 26 are strikes, do you accept the nine deferrals
D-H-28-13 to D-H-28-21, is finding 6 accepted as done, and do you accept
L3". Amendment 1 is approved by it and recorded. The rest of the message is
the question as it had been put, so nothing was taken from it, and the four
points were asked again, each with its options.

Owner, 2026-12-18T17:21:25Z, in answer: findings 10, 24, 25 and 26 are each
a strike; "Accept all nine (Recommended)"; "Accept as done (Recommended)";
"L3 accepted". And at 17:21:47Z: "yea sorry, i meant all 4 were strikes.
guess getting lazy with copy paste :-)". The four strikes are recorded for
2026-12-18, the entry's date, each in this repository's overlay of the rule:
`write-escapes-with-the-file-tool-not-a-heredoc` (finding 10, also in its
`refused`), `scan-what-ships-at-the-start` (finding 24, its first here),
`a-requirement-added-after-approval-is-an-amendment` (finding 25, its first
here) and `plan-vetted-against-the-codebase` (finding 26, its first here).
The entry carries the four `pattern:` tags and the nine deferrals. L3 is
accepted and its row marked.

`rig compiler --check` passes with the four strikes: the heredoc rule is
held by its hook, and each of the other three has one strike here.

The heredoc rule's second refused date leaves rows A22 and M3 saying what
was true before the ruling (finding 27). Amendment 2 was written for it and
put to the owner; the test of A22 and the runbook were not changed before
the owner ruled.

Owner, 2026-12-18T17:31:12Z: "yes approve H-28 amendment as written", in
answer to "Do you approve H-28 Amendment 2 as written?". Amendment 2 is
approved and recorded. Built after it: the test of A22 asserts that
2026-12-16 is among the refused dates and that every refused date is a
strike; row M3 is marked `N/A` with M5 in its place; the runbook's step 6
and its check P6 give M5's words.

The run of the affected tests after it (2026-12-18T17:33Z to 17:39Z: 212
passed, 2 failed) found the count of overlays in `README.md` behind the
folder (finding 28, corrected) and the self-hosted test of the plan gate
failing while M5 was open.

Owner, 2026-12-18T17:58:50Z, with a picture of the heredoc rule's row:
finding 28 is a strike, recorded in the overlay of
`an-asserted-line-moves-with-its-test`, its third here, the check for it
planned on D-H-27-9. In the same message, and at 17:59:27Z, the owner asked
for another layout of a rule's refused attempts on the story page, the
record staying as it is (finding 29). Asked when, the owner answered "Own
unit, right after H-28 (Recommended)" (18:00:49Z): Amendment 3 holds the
request and is deferred as D-H-28-22. Asked about the catalog rule's row,
the owner answered "Yes, it ends that way", and sent its picture at
18:01:42Z. That message could not settle M5 (finding 30), so the owner was
asked for the words in an ordinary message, together with a ruling on
Amendment 4, the row for D-H-27-9.

Owner, 2026-12-18T18:09:37Z: "M5 passes: both rows are as expected. H-28 Amendment 4 approved as written. Commit H-28, waive D-H-10-5 for this commit."
Row M5 is settled by it, proven against the transcript and recorded in
the test-run log (`manual-H-28-plan-M5-20261218T180937Z`). Amendment 4 is
approved and recorded. The plan gate names nothing more. The commit is
made on this word, with the two drafts moved out for it and the oracle
deadline waived for D-H-10-5 in the owner's words in its message.

Deferrals this unit records:
- D-H-28-1 to D-H-28-12: as the plan lists them.
- D-H-28-13: what the guard's `{rig:NAMES}` still does not read (finding 11).
- D-H-28-14: the hint for a missing ShellCheck names `pip` (finding 12).
- D-H-28-15: the wheel folder's sentence against the install line `rig init`
  writes (finding 13).
- D-H-28-16: "under rig/records" in the instruction section and `rig regen`'s
  closing line (finding 15).
- D-H-28-17: `commit_msg.unit` not checked as a boolean (finding 16).
- D-H-28-18: which hook contracts let a failed hook block (finding 18).
- D-H-28-19: a product file's connection import refused with the `network`
  key and without it (finding 19).
- D-H-28-20: `rig sweep --json` not JSON whole (finding 20).
- D-H-28-21: `rig seeds adopt` onto an existing overlay loses its fields
  (finding 21).
- D-H-28-22: the story page's layout for a rule's refused attempts
  (finding 29; Amendment 3).

## After the commit

Rows M1, M2 and M4, marked on 2026-12-19 in the records commit that also
carries H-29's rows.

M1. The pre-push check passed ad82aea and 94ae94c landing on `main`, and
both were pushed at 2026-12-18T19:45:16Z (the note of the session that
pushed, as of 20:15Z). Tier 1 run 50374697016 on 94ae94c passed all 8 jobs
on its second attempt, ended 20:14:32Z, and is in the test-run log as
`ci-50374697016`. On the first attempt GitHub started no job, for the
account's Actions spending limit, which the owner then raised (the same
note).

M2. The next nightly ran on 294f80a, which holds this unit: H-29 was pushed
at 2026-12-19T05:38:39Z, before GitHub started the run scheduled for 06:17
UTC, at 12:22:44Z. Run 50486853007 failed on its first attempt: 14 of 16
jobs passed, the four macOS shards among them, and the two `ubuntu-latest`
jobs of shard 1/4 failed three tests on `pwsh` not answering within the
script check's 7 seconds (D-H-27-7; H-29's audit names the tests). The
owner had the two jobs re-run, and the second attempt passed both: 16 of 16
(`ci-50486853007`). Owner, 2026-12-19T15:59:19Z: "The re-run settles H-29 M4 and H-28 M2. Fold 481b237 into one tested records commit with H-28's rows M1, M2 and M4, waive D-H-10-5 for this commit, delete the draft and push."
The row is settled by it, proven against the transcript
(`manual-H-28-plan-M2-20261219T155919Z`).

M4. The first release run here after ad82aea was
`release-e3b28dbfd324-20261218T184508Z`, the run of 94ae94c: all 29 checks
passed, the catalog gate among them. The session that made it noted the
drafts folder in place. Two of the drafts show a creation time of 19:12:04Z
on this machine, after that run, so the session that marked the row could
not confirm that from the files. The release runs made here after it with
four drafts in the folder each passed the catalog gate and went on to their
tests, H-29's `release-e42f80154b1d-20261219T042230Z` among them. The row is
marked on those.
