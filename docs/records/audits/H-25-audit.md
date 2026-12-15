---
librarian:
  class: record
  as_of: "2026-12-14"
---
# H-25: People in every role ask the codebase through Claude in Slack, and their rulings hold the merge

**Date:** 2026-12-14
**Scope:** the `roles` block in `rig.config.json`; `rig roles` (`--add`,
`--list`, `--ci`, `--record`); `rig skills` (`--write`, `--check`,
`--channel`) and `rig regen` writing the skills last; `roles:` on rules and
overlays, `role:` on deferrals; the CI workflow on pull-request reviews; the
status page's roles section; the surface allowing the role skills
(Amendment 1); 0.19.0, no migration.
**Verdict:** PASS for commit: A1 to A14 and L1 to L3 pass, every finding is
fixed, accepted, deferred or left by the owner; M1 to M3 follow the push.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-14T21:42:29Z | "H-25 plan approved as written" | The plan, sealed `997e52571673`, every deferral on the path left |
| 2026-12-14T21:51:35Z | "H-25 Amendment 1 approved as written" | The surface lets the role skills in and nothing else; a comment does not withdraw an approval (sealed `57bc67254c39`) |
| 2026-12-14T23:50:07Z | "H-25 Amendment 2 approved as written" | D-H-10-3 and D-H-10-7 get rows, left (sealed `38c56490d0ea`) |
| 2026-12-15T01:32:31Z | "findings 1, 2 and 8 are not strikes; defer 10" | Findings 1, 2 and 8 are not strikes; finding 10 is deferred as D-H-25-7 |
| 2026-12-15T01:58:36Z | "finding 11 is not a strike" | Finding 11 is not a strike |
| 2026-12-15T02:24:36Z | "finding 12 is a strike" | Finding 12 is the second strike on `the-documents-are-swept-at-the-end-of-every-unit`, recorded in its overlay |
| 2026-12-15T03:53:02Z | "finding 14 left outside H-25; L3 accepted" | Finding 14 stays outside H-25; L3 accepted |
| 2026-12-15T17:59:57Z | "record it as a strike, then plan the macOS grep fix" | Finding 15 is a strike on `the-catalog-is-rebuilt-after-the-last-edit`, its fourth |

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| causal_graph `--query-files` | fresh | the do-not-repeat lookup at planning | |
| `rig lookup --write` | available | the do-not-repeat lookup at code complete, below | |
| pytest 9 | available | A1 to A14 | |
| a research agent (web) | available | grounding decision 2's role templates in published practice, 2026-12-14 | |
| Claude Tag, the test repository and the test channel | available, the owner running every Slack step | the platform observations of Appendix A | |

## Parallel paths

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|
| `roles.judge_role` | `roles.judge` (`--ci`), `roles.record` (`--record`) | one function decides whether a role is satisfied, so CI and the record cannot disagree about which approval counts | A7, A9, A14 |
| `roles.ruling_id` | `roles.record` (writes), `status.s_roles` through `roles.of_role` and `roles.owed` (read by role and pull request) | the writer's id; readers match by the fields the writer wrote | A9, A11 |
| `skills.compile_all` | `skills.write` (`--write`, `rig regen`), `skills.check` (the gate, the status page) | one compiler; the gate compares with exactly what `--write` writes | A4, A5, A12 |
| `config.roles_problems` | `config.validate` (every load), A1 | one validation; the glob check runs where the root is known | A1 |

## Documentation sweep

Each living document the change touches, and each document
`release.docs_describe` maps to a changed file, read against 0.19.0.

| document | result |
|---|---|
| spec/roles.md | updated (new) |
| spec/README.md | updated |
| spec/causal-grammar.md | updated |
| spec/rule-format.md | updated |
| spec/rulings.md | updated |
| spec/gates.md | updated |
| spec/surface-and-registry.md | updated |
| spec/teams.md | updated |
| README.md | updated |
| skills/intellirig-bootstrap/SKILL.md | current |
| BOOTSTRAP.md | current |
| CONTRIBUTING.md | current |
| docs/history/change-log.md | updated |
| spec/self-evaluation.md | updated |
| spec/distribution.md | current |
| spec/judgment-compiler.md | current |
| spec/threat-model.md | current |

Result: 11 updated, 0 deferred

Notes: the bootstrap skill is current because bootstrap declares no roles; a
project adds them later with `rig roles --add`. `spec/self-evaluation.md` now
lists the status page's Roles section. `spec/distribution.md` describes what
`rig join` writes and never mentions `rig regen` or skills;
`spec/judgment-compiler.md` describes how a rule is compiled, not a rule's
fields, which `spec/rule-format.md` holds; `spec/threat-model.md` names the
surface check without listing what it admits, which
`spec/surface-and-registry.md` holds. The release-artifacts check found the
last four missing from the sweep in the second release run (finding 12).

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | The session guard stopped every tool call during the build: `config.validate` was changed to read `cfg["roles"]` one edit before the default `roles: {}` was added, and the guard's own config load raised `KeyError: 'roles'`. An edit to `config.py` was still allowed and repaired it at once. The guard judges by `config.py`, so the order of the two edits mattered (`a-change-the-guard-judges-by-leaves-every-repair-open`). | medium | not a strike (owner, 2026-12-15T01:32:31Z) |
| 2 | One registry check was run as `registry --check 2>&1 \| tail -5`. Its output was two lines, so nothing was cut, but the command was piped through `tail` (`never-truncate-a-gate`). | low | not a strike (owner, 2026-12-15T01:32:31Z) |
| 3 | The guard refused two heredocs carrying an escape; nothing was written through them, and both were written with the file tools. | info | no strike, as in H-20 to H-24 |
| 4 | Building found that the surface would refuse `.claude/skills/` and that decision 7, read literally, would let a comment withdraw an approval. Written as Amendment 1 and approved before either was built. | info | Amendment 1 (owner, 2026-12-14T21:51:35Z) |
| 5 | `rig update` adds a version's missing gates without asking. Decision 5 has the skills gate offered instead: update leaves it out of the merge unless the project already has it, and offers it; on yes it is merged in. | info | as decided (decision 5) |
| 7 | The lookup at code complete found two open deferrals with no row in the plan: D-H-10-3 on `join.py` (changed to fold the skills into `rig regen`) and D-H-10-7 on `surface.py` (changed by Amendment 1). It also found four files the plan never names: `conftest.py` (removes the GitHub variables), `causal_graph.py` (a deferral's roles in the graph), `compiler.py` (passes the declared roles to the rule check), and `spec/surface-and-registry.md`; each serves a decision the plan states. Found before the release run, as `the-path-table-is-checked-against-what-changed` asks. | low | Amendment 2, for the owner |
| 8 | `core/tests/test_surface_registry.py` asserted that no tool in the core opens a connection; `roles.py` reads a pull request's reviews from GitHub, as decision 7 states, and declares `network`. The test was not searched before the code changed, so the first run of the core tests failed on it (`an-asserted-line-moves-with-its-test`). The test now allows `roles.py` alone, and only with its declaration. | low | fixed; not a strike (owner, 2026-12-15T01:32:31Z) |
| 9 | Seven failures of the first run came from the run, not the code: the version moved to 0.19.0 while the suite ran, so six update and CI tests compared 0.18.1 with the 0.19.0 their tools reported, and `rig regen` rewrote two stores mid-run, which the suite reported as a test changing a committed store. The rerun at 0.19.0 is the evidence: the network, update, CI and suite-environment tests, 61 passed. | info | none |
| 10 | Existing, since 2026-11-29: `core/tests/test_status.py` sets `RIG_COMMAND_DIR` in its own process and leaves it set, so `tests/test_suite_environment.py` fails when both run in one process, as they did in this unit's selected run. | low | deferred as D-H-25-7 (owner, 2026-12-15T01:32:31Z) |
| 6 | A test run was first started with `-n 6`; with plugin autoloading off, as this repository runs its suite, pytest refused the argument and ran nothing. Repeated without it. | info | no strike: nothing was misread |
| 13 | Recording finding 12's strike changed the text of `the-documents-are-swept-at-the-end-of-every-unit` (its overlay), a rule the plan's recall refresh had served. The plan gate then stopped allowing code until the refresh ran again, and the first L2 run failed on it. `rig memory --refresh` was run again and the changed rule read (the strike line this unit added); the plan stays approved. A strike recorded during a unit on a rule its plan's refresh served needs the refresh run again before the next release run. | info | fixed |
| 14 | L3's status page shows oracle findings about records from before this unit that H-24's L3 record does not list: two `grammar.pattern` findings and one `plan.acceptance_settled` finding on 2026-11-30 log entries; D-H-11-2 open on `pyproject.toml` when H-19 closed, and D-H-24-1 open on `core/intellirig/gates.py` when H-23 closed, neither plan having taken, left or proposed it. D-H-24-1 was declared by H-24, after H-23 closed. None comes from this unit's change. | low | left outside H-25 (owner, 2026-12-15T03:53:02Z) |
| 11 | The first release run was started as `python core/intellirig gates` without `PYTHONPATH=core`, which the commit hook sets (`core/hooks/pre-commit`). Every gate that runs `python -m intellirig.<tool>` failed at once with `No module named 'intellirig'`, so that run judged no gate; its test shards ran. Nothing was misread: the run was repeated as the hook starts it. The same shape is H-23's finding 12, a strike on `consult-the-operations-manual-first` (2026-12-13). | info | not a strike (owner, 2026-12-15T01:58:36Z) |
| 12 | The documentation sweep missed four documents that `release.docs_describe` maps to files this change touches: `spec/distribution.md` (`join.py`), `spec/judgment-compiler.md` (`compiler.py`), `spec/self-evaluation.md` (`status.py`) and `spec/threat-model.md` (`surface.py`), and one row held a note beside its result. The release-artifacts check refused both in the second release run. Each was read: `spec/self-evaluation.md` was updated with the status page's Roles section, the other three are current, and the note moved below the table. | low | fixed; a strike on `the-documents-are-swept-at-the-end-of-every-unit`, its second (owner, 2026-12-15T02:24:36Z); the rule's check is the release-artifacts gate, so the compiler asks no promotion |
| 15 | Recording M1 after the push: the first records-only commit was blocked. The catalog was rebuilt while the drafts folder (H-26, H-27) was still in place, and the drafts were held out only after, so the commit's catalog still described two documents that were no longer there. The librarian gate and the self-hosted tests built on it (shards 2 and 4) failed; every other check passed. The failed run's line stays in the test-run log (`release-5e88475c1550`). The drafts were held out, the catalog rebuilt and checked, and the commit made again (f947418, `release-c343db3a8e0c`, 28 checks passed). | low | fixed; a strike on `the-catalog-is-rebuilt-after-the-last-edit`, its fourth (owner, 2026-12-15T17:59:57Z); the rule's check is the librarian gate, which caught it |

## Release run (L1)

First run (2026-12-15T01:29:29Z, `release-4f08fa89a759-20261215T012929Z`): started without `PYTHONPATH=core` (finding 11), so every `python -m intellirig.<tool>` gate failed to import and judged nothing. Its four test shards ran: shards 1 to 3 passed, and shard 4 failed only `tests/test_self_hosted.py::test_every_commit_gate_passes_on_this_repository[plan_gate]`, the plan gate refusing while A10 and L1 to L3 are open (1 failed, 343 passed).

Second run (2026-12-15T01:54:09Z, `release-7c981455fc9c-20261215T015409Z`), as the hook starts it: every gate and shard passes but three. The plan gate refuses while A10 and L1 to L3 are open, and shard 4 fails only the self-hosted test that runs it (1 failed, 343 passed). The release-artifacts check refused the documentation sweep (finding 12, fixed).

Third run (2026-12-15T02:18:50Z, `release-6f705e178a82-20261215T021850Z`), over the fixed sweep: every gate and every shard passes but the plan gate, refusing while A10 and L1 to L3 are open, and the self-hosted test that runs it (1 failed, 343 passed). The release-artifacts check passes. L1 passes.

## Fresh clone (L2)

First run (2026-12-15T02:43:54Z, `release-aa71cbbe4a0c-20261215T024354Z`): a fresh clone of 837dd2e with the 41 staged files applied and staged; `rig join` exit 0, with the two advisories (`AGENTS.md` and the code-graph server). Every gate and every shard passes but the plan gate, which refused because the recall refresh was stale (finding 13), and the self-hosted test that runs it.

Second run (2026-12-15T03:08:10Z, `release-45956bb060ec-20261215T030810Z`): a new fresh clone of 837dd2e with the 41 staged files applied, the refresh run again; `rig join` exit 0, the same two advisories, no untracked file. Every gate and every shard passes but the plan gate, refusing while L2 and L3 are open, and the self-hosted test that runs it (1 failed, 343 passed). L2 passes.

## Status and health after the last change (L3)

Run 2026-12-15 after the last change and the last manual step (L2):
- `memory --health`, exit 0: every check passes but check 5, a WARN: no canaries are named, as in H-24.
- `python core/intellirig status`, exit 0. What it shows:
  - the stored results of the release runs: the plan gate refused while L2 and L3 were open, and the self-hosted test that runs it; both clear with L3 marked;
  - `python -m intellirig.skills --check` not measured: the committed manifest does not list it until this commit; run alone it passes ("role skills: no roles are declared");
  - the plan not closed, no log entry citing it; status reads the committed change log, and the staged entry cites the plan, so it clears at the commit;
  - the catalog behind its sources while the audit and plan were being marked; `librarian --write` runs after the last edit;
  - D-H-10-5 shown as called, the `AGENTS.md` and code-graph advisories, and the bench: as in H-24, from before this unit;
  - oracle findings on records from before this unit (finding 14).

Owner, 2026-12-15T03:53:02Z: "finding 14 left outside H-25; L3 accepted".

## Deferrals recorded on the change-log entry

- D-H-25-1: role skills delivered through the organization's skill library.
- D-H-25-2: `rig` run inside a Claude Tag session.
- D-H-25-3: a role picked from the asker's Slack user id.
- D-H-25-4: kinds of ruling within a role.
- D-H-25-5: a strike recorded when a recorded ruling is overturned.
- D-H-25-6: a holder required to be a member of the repository's organization.
- D-H-25-7: `core/tests/test_status.py` leaves `RIG_COMMAND_DIR` set in its process (finding 10).

### Do-not-repeat lookup

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-15T03:53:24Z, over 43 paths changed since `0a13c5571359`, the last commit that changed a log.

```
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
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
conftest.py:
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/hooks/fast-gates.txt:
  [ENTRY] 2026-11-29 owner: Leased enforcers: gates from an outside authority, under a recorded delegation
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/causal_grammar.py:
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/causal_grammar.py)
  [ENTRY] 2026-11-29 owner: The bench: who can rule on what (as core/rig/causal_grammar.py)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
core/intellirig/causal_graph.py:
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/causal_graph.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/compiler.py:
  [OPEN ] D-H-10-6 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/compiler.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/config.py:
  [OPEN ] D-H-10-1 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/config.py)
  [OPEN ] D-H-10-8 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/config.py)
  [OPEN ] D-H-25-3 blocked_by:owner cat:harness (declared 2026-12-14)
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/roles.py (created):
  [OPEN ] D-H-25-2 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-25-3 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-25-4 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-25-5 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-25-6 blocked_by:owner cat:harness (declared 2026-12-14)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
core/intellirig/rules.py:
  [OPEN ] D-H-10-6 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/rules.py)
  [OPEN ] D-H-12-1 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-12-4 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-12-5 blocked_by:owner cat:harness (declared 2026-12-04)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/rulings.py:
  [OPEN ] D-H-16-1 blocked_by:owner cat:harness (declared 2026-12-09)
  [OPEN ] D-H-19-4 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-25-5 blocked_by:owner cat:harness (declared 2026-12-14)
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/skills.py (created):
  [OPEN ] D-H-25-1 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-25-2 blocked_by:owner cat:harness (declared 2026-12-14)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
core/intellirig/status.py:
  [OPEN ] D-H-13-3 blocked_by:owner cat:harness (declared 2026-12-07)
  [OPEN ] D-H-20-7 blocked_by:owner cat:harness (declared 2026-12-11)
  [ENTRY] 2026-11-29 owner: The rig command (as core/rig/status.py)
  [ENTRY] 2026-11-29 owner: The status page says how firmly each article is held, in plain counts (as core/rig/status.py)
  [ENTRY] 2026-11-29 owner: Leased enforcers: gates from an outside authority, under a recorded delegation (as core/rig/status.py)
  [ENTRY] 2026-11-29 incident: What the first real bootstrap showed (as core/rig/status.py)
  [ENTRY] 2026-11-29 owner: A status page for the rig (as core/rig/status.py)
  [ENTRY] 2026-11-29 owner: The bench: who can rule on what (as core/rig/status.py)
  [ENTRY] 2026-11-29 incident: A finished unit of work is closed before the next is committed (as core/rig/status.py)
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install (as core/rig/status.py)
  [ENTRY] 2026-11-29 incident: join registers the servers in this repository, and status says what would (as core/rig/status.py)
  [ENTRY] 2026-11-30 incident: H-6: The status page reads a sharded release run as its shards, and the rule from its second occurrence (as core/rig/status.py)
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project (as core/rig/status.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] look-up-a-record-by-the-name-its-writer-gave-it (2 strikes, test): Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/surface.py:
  [OPEN ] D-H-10-7 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/surface.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/workflow.py:
  [OPEN ] D-H-20-9 blocked_by:owner cat:harness (declared 2026-12-11)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
core/tests/test_roles.py (created):
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
core/tests/test_skills.py (created):
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
core/tests/test_surface_registry.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-24-audit.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-25-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-24-plan.md: none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-25-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-25-runbook.md (created): none (no entry, open deferral or rule has touched this file)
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/registry.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/overlays/the-documents-are-swept-at-the-end-of-every-unit.md:
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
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
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/causal-grammar.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/gates.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-13 owner: H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup with
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] an-asserted-line-moves-with-its-test (1 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (2 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (3 strikes, gate): Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started 
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/roles.md (created):
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
spec/rule-format.md:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/rulings.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/self-evaluation.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: Receipts show every recorded mistake, not only the owner's corrections
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
spec/surface-and-registry.md:
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (17 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/teams.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-mode-variable-never-reaches-the-suite` | The role check reads `GITHUB_TOKEN`, `GH_TOKEN` and `GITHUB_REPOSITORY`; the root conftest removes all three before the suite runs, so a developer's token never reaches a test |
| `an-asserted-line-moves-with-its-test` | The surface's message for any other `.claude/` entry is unchanged; the workflow's new step and trigger are asserted in the new tests; `tests/test_ci.py` and `tests/test_update.py` ran unchanged against the change |
| `consult-the-operations-manual-first` | Tools ran as `python core/intellirig <tool>` and the suite as CONTRIBUTING.md gives it |
| `harness-surface-is-declared` | The surface lets `.claude/skills/` in only as Amendment 1 rules it, `intellirig-<declared role>`, and the surface file itself does not change |
| `never-truncate-a-gate` | Every test run's output went whole to its own file; one registry check was piped through `tail` (finding 2) |
| `the-catalog-is-rebuilt-after-the-last-edit` | `librarian --write` runs after the last document edit, row marks and audit lines included, before L1 and the commit |
| `the-documents-are-swept-at-the-end-of-every-unit` | The sweep above: eight spec documents and the README updated or written, the bootstrap skill, BOOTSTRAP and CONTRIBUTING read and current |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | Before each ruling, `acceptance_table --check` and `plan_gate --status`: the plan, Amendment 1 (rows A13, A14 marked) and Amendment 2 (rows marked `(Amendment 2)`) |
| `the-rig-checks-itself-before-green` | L3: `status` and `memory --health` after the last change |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Code, tests and records were written with the file tools; the heredocs the guard refused wrote nothing (finding 3) |
| `a-layout-change-ships-its-migration` | No file a project holds moves; `roles` defaults to empty and the skills gate is offered, not added, so no migration (decision 8) |
| `look-up-a-record-by-the-name-its-writer-gave-it` | Status finds a role's rulings with `roles.of_role` and `roles.ruling_id`, the writer's own functions, never by a name built elsewhere |
<!-- lookup:auto:end -->
