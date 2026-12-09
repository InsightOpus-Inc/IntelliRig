---
name: H-17-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-09T16:48:42Z'
  message: H-17 plan approved as written
  fingerprint: 46c1387311049bc31dd749a315afd4f1
  left:
  - D-H-10-1
  - D-H-10-2
  - D-H-10-3
  - D-H-10-4
  - D-H-10-6
  - D-H-11-3
  - D-H-11-4
  - D-H-12-1
  - D-H-12-2
  - D-H-13-4
  - D-H-13-5
  - D-H-13-6
  - D-H-13-7
  - D-H-4-19
  - D-H-4-4
  - D-H-4-5
  - D-H-4-6
  acceptance:
    A1: 929260.a683c5.533a7d.7b7a80
    A2: 929260.a683c5.79cd49.a3ae55
    A3: 929260.a683c5.5c0f01.944db4
    A4: 929260.a683c5.1e239c.f2ef87
    A5: 929260.a683c5.241130.0abc59
    A6: 929260.a683c5.cec858.6c36d1
    A7: 929260.a683c5.6edfe9.84e96d
    A8: 929260.a683c5.efd464.bb2b12
    A9: 929260.a683c5.a2d713.9b5c4b
    A10: 929260.a683c5.c9b96d.b87edb
    A11: 929260.a683c5.bb9411.0ad5cb
    A12: 929260.a683c5.11db7f.04fa10
    A13: 929260.a683c5.555811.c1580b
    A14: 929260.a683c5.c9a9ef.788cfb
    A15: 929260.a683c5.7cf3f7.ac4512
    L1: 25bf8e.6a32ab.a6b6e5.be8ec8
    L2: 25bf8e.cdc6b1.cf775f.762d25
    L3: 25bf8e.6a32ab.68af1a.88bf0d
---
# H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)

## Deferrals taken: 4 (4 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-4-13 | harness | owner | The `commit-msg` gate refuses a commit whose subject does not start with its unit (decision 1) | A1, A2 | every commit in every project that switches it on |
| D-H-4-12 | fix_tested | owner | The plan gate judges a change against the plan its commit names, not the newest by file time (decision 5) | A8 | the plan gate on every code commit |
| D-H-5-1 | harness | owner | The gates manifest is read from the commit's parent, as the config is (decision 6) | A9 | every gate run |
| D-H-16-3 | harness | owner | Health check 6 matches its patterns against each record's decoded text, line by line (decision 7) | A10 | `memory --health`, `rig status` |

## Context

The gap register of 2026-12-08
(`docs/records/analysis/2026-12-08-originating-harness-gap-register.md`,
section 4 and row C7) found checks that the originating harness makes
mandatory and that are optional or missing here:

- **G1. A commit need not name its unit.** `commit_msg.py:9-20` checks the
  sign-off and the waiver words only; the scorecard attributes commits by the
  window between change-log entries (`scorecard.py:151`, `unit_commits`).
  D-H-4-13.
- **C7. An oracle finding past its deadline does not stop a release.**
  `oracles --due` exists (`oracles.py:26`), and the default level-2 list is
  empty (`config.py:249`).
- **G2, G3. A broken MCP server does not stop a release, and a harness change
  has no level of its own.** `mcp_health` declares `fires: commit-l2`
  (`mcp_health.py:34`), and nothing runs it.
- **G4. Nothing checks that a release has its scan record,** its tools
  table, its probe row or its parallel-paths row.
- **G7. The plan gate judges a change against the newest open plan by file
  time** (`plan_gate.py:147-155`, and the note at `:354`). D-H-4-12.
- **D-H-5-1.** `gates.py:200` reads the gates manifest from the working copy,
  so a commit that removes a gate's line is not judged by that gate.
- **G8. "Present it and stop"** is said only for amendments (`init.py:521`).
- **G9, G10.** Code-graph freshness, and smaller checks.

H-16 then added one of its own. After its release on 2026-12-09, the owner's
`rig status` failed health check 6 on a session that got nothing cut: the
check matches its truncation patterns against each transcript record as
encoded JSON, where line breaks are escaped, so a pattern meant for one line
ran across the git-status snapshot that opened the session (D-H-16-3). The
owner ruled that the fix joins this unit, and that this repository's release
run checks memory health, so a defect like it stops the release instead of
being found afterwards.

## Locked decisions

1. **Every commit names its unit, at the start of its subject.** The
   `commit-msg` gate refuses a commit whose subject does not begin with its
   unit, `H-<n>: ` or the product's label (`units.product_rx`, `Phase
   1.2: `). This covers every commit, records, logs, rules and plans
   included. Merges and reverts are exempt (owner, 2026-12-09). An escape
   variable, `RIG_NO_UNIT=1`, lets one commit through, and the gate writes
   `Unit-waived: yes` into the message so the escape is on the record. It
   is a config switch, `commit_msg.unit`: `rig init` turns it on, and
   `rig update` offers it with a yes/no (decision 3). This repository turns
   it on.
2. **The scorecard attributes a commit by the unit its subject names,**
   through the same parser. It falls back to the window only for a commit
   made before the gate was on.
3. **Default release runs, offered on update.** `rig init` writes into level
   2 `mcp_health` (when the project declares an MCP server) and
   `oracles --due`, each with its waiver variable. `rig update` asks yes or
   no for each missing one, and for the unit check of decision 1, and adds
   only what the person answers yes to; nothing is switched on silently
   (D-H-4-3, owner, 2026-12-09). In a run without a terminal, update adds
   nothing and says what it offered.
4. **This repository's release run checks memory health** (owner,
   2026-12-09). Its level 2 runs `python -m intellirig.memory --health`. A
   FAIL stops the release, a WARN does not. Other projects are unchanged.
   The release run also gets `mcp_health` and `oracles --due` (decision 3).
5. **The plan a change belongs to.** The plan gate judges a code change
   against the open plan whose unit the commit's subject names. When it
   names none, or names a unit with no open plan, the gate judges against
   the newest and says which it chose and why.
6. **The gates manifest is read from the commit's parent,** as the config is
   (H-5). A commit that removes a gate's line is still judged by that gate,
   and a change to the manifest needs a change-log entry naming it.
7. **Health check 6 reads text, not encoded records.** For each record the
   agent itself put into the session (H-16's `_injected`), the scanner
   decodes it, collects its text and matches each pattern within one line of
   that text. The test uses the git-status record of 2026-12-09, restated
   without personal data, and a real notice that a file arrived cut.
8. **A harness level.** A commit that stages the harness log
   (`paths.harness_log`) runs, between level 1 and a release, the harness
   suite and `mcp_health`.
9. **Release artifacts checked,** at a release:
   - the supply-chain scan record exists for the release, names its tag and
     passed, or was overridden with a reason (only when the pack is
     installed);
   - the unit's audit record has its "Tools used" table, and a row marked
     unavailable reads `proceed (owner): <reason>`;
   - a probe row is in the runbook when the commit changes agent settings,
     `rig.config.json`, an image file (`Dockerfile*`) or a dependency
     manifest;
   - a parallel-paths row is in the audit when a shared helper is added or
     moved, the helpers being the paths the project lists in
     `release.shared_helpers`.
10. **"Present it and stop"** is in the instruction section for every plan,
    not only for amendments.
11. **Code-graph freshness** is an optional pack check. A project that
    declares a code-graph server gets a release run that reindexes it and
    checks it against an independent walk of the tree. `rig verify` tells
    one that declares none.
12. **Smaller checks:**
    - a line ratchet on the instruction file, raised only by a change-log
      entry;
    - a test that every subprocess in the package sets `stdin`;
    - a test-session guard that fails when a test changed a committed store;
    - guard warnings for plan narration and for probes of live systems;
    - a refusal for an agent's own publish or upload tool unless the owner
      asked in that turn;
    - the registry reads the oracle list and the pin file.
13. **Release 0.14.0.** Nothing moves and no file changes form, so there is
    no migration; the new config keys have defaults that leave every
    existing project as it is until it answers decision 3's offer.

## Do-not-repeat lookup

Run 2026-12-09 with `rig causal_graph --query-files` on
`core/intellirig/commit_msg.py`, `core/hooks/commit-msg`, `scorecard.py`,
`config.py`, `init.py`, `update.py`, `gates.py`, `plan_gate.py`,
`mcp_health.py`, `oracles.py`, `memory.py`, `verify.py`, `registry.py`,
`packs/supply_chain/sweep.py`, `adapters/claude-code/rig_guard.py`,
`seeds/guard/rules.json`, `rig.config.json`,
`core/intellirig/migrations/__init__.py`. It runs again over the files
actually changed at code complete.

Rules returned:
- `a-layout-change-ships-its-migration`: decision 13 finds no layout
  change; checked again at code complete.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: this plan is put in
  gate form and checked before it is presented.
- `the-rig-checks-itself-before-green`: L3.
- `write-escapes-with-the-file-tool-not-a-heredoc`: every test with an escape
  is written with the file tool.

Entries returned include:
- "The release run cannot be failed by another project's pytest plugin"
  (2026-11-29). The new level-2 runs set the same environment.
- "Every gate reads the config committed before the commit it judges" (H-5).
  Decision 6 applies its method to the manifest.
- H-16. Its `_injected` stays the filter of decision 7.

Open deferrals returned: 25, of which 21 are eligible. Four are taken, the
rest are below.

## Deferrals on the path

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-13 | harness | take (owner) | Decision 1 |
| D-H-4-12 | fix_tested | take (owner) | Decision 5 |
| D-H-5-1 | harness | take (owner) | Decision 6 |
| D-H-16-3 | harness | take (owner) | Decision 7 |
| D-H-4-4 | fix_tested | leave (owner) | Agent detection at install is not a release check |
| D-H-4-5 | fix_tested | leave (owner) | A second sweep on one day overwriting the first is the sweep's record, not its check |
| D-H-4-6 | fix_tested | leave (owner) | Policing a deferred amendment is H-18's settlement work |
| D-H-4-19 | harness | leave (owner) | Findings as a server is not a release check |
| D-H-10-1 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-2 | harness | leave (owner) | The authority interface is not this unit |
| D-H-10-3 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-4 | harness | leave (owner) | Sealing is not this unit |
| D-H-10-6 | harness | leave (owner) | The compiler under a seal comes after sealing |
| D-H-11-3 | harness | leave (owner) | Refusal order in the guard is not touched |
| D-H-11-4 | harness | leave (owner) | The heredoc warning is in the H-20 draft |
| D-H-12-1 | harness | leave (owner) | Seeds from other sources are not this unit |
| D-H-12-2 | harness | leave (owner) | `--seeds own` is not this unit |
| D-H-13-4 | harness | leave (owner) | Test-run records per project are in the H-20 draft |
| D-H-13-5 | harness | leave (owner) | Per-commit test records are in the H-20 draft |
| D-H-13-6 | harness | leave (owner) | Tests chosen by changed files are a unit of their own |
| D-H-13-7 | harness | leave (owner) | The flaky-test policy is in the H-20 draft |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- Nothing a project left off is switched on by an update without the
  person's yes (decision 3, D-H-4-3).
- No test or script carries an escape through a heredoc:
  `write-escapes-with-the-file-tool-not-a-heredoc`.
- No hook, guard entry or settings change without its surface declaration
  and a change-log entry: `harness-surface-is-declared`.
- A test that needs a real transcript record restates it without personal
  data: `no-personal-data-in-committed-artifacts`.
- The originating project is not named in any file, commit message or
  record.
- Nothing is called green before L3: `the-rig-checks-itself-before-green`.
- No commit and no push without the owner's word; no `--no-verify`.

## A: Every commit names its unit

- `commit_msg.py`: the `unit` switch; the subject parser shared with
  `units.py`; merges and reverts exempt; `RIG_NO_UNIT=1` and
  `Unit-waived: yes`.
- `scorecard.py`: attribution by the subject, the window only before the
  gate.
- `config.py`: `commit_msg.unit`.

## B: Default release runs and the update's offer

- `init.py`: level 2 gets `mcp_health` (with an MCP server) and
  `oracles --due`, each with its waiver variable; `commit_msg.unit` on.
- `update.py`: the yes/no offer for each missing run and for the unit check;
  with no terminal, nothing added and the offer printed.
- This repository's `rig.config.json`: `memory --health`, `mcp_health` and
  `oracles --due` in level 2; `commit_msg.unit` on.

## C: The plan a change belongs to, and the manifest from the parent

- `plan_gate.py`: the plan named by the commit's subject (the subject read
  from `.git/COMMIT_EDITMSG` at `commit-msg`, and at pre-commit from the
  message when git has one); the newest otherwise, saying so.
- `gates.py`: the manifest read from the parent commit; a manifest change
  needs its log entry.

## D: Health check 6

- `memory.py`: `truncated_sessions` decodes each injected record and
  matches within lines of its text.

## E: The harness level and the release artifacts

- `gates.py`: the harness level when `paths.harness_log` is staged.
- A release-artifact check, `release_artifacts.py`, run at level 2: scan
  record, tools table, probe row, parallel-paths row;
  `release.shared_helpers` in `config.py`.

## F: The instruction section, the code-graph check, the smaller checks

- `init.py`: "present it and stop" for every plan.
- The code-graph pack check and `rig verify`'s line.
- The checks of decision 12, each with its test.

## G: Release

- Version 0.14.0 in `__init__.py`, `seeds/seed.json` and
  `rig.config.example.json`; `spec/gates.md`, `spec/plans.md`,
  `spec/memory.md`; the change-log entry.

## Standing rulings

- `plans-progress-in-sequence`: "plans progress in sequence" (2026-12-09).
  This unit is the next in sequence; H-20's personal mode waits for H-18 and
  H-19.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | with `commit_msg.unit` on: a commit whose subject is `Fix the gate`; `H-17: fix the gate`; `Phase 1.2: fix`; a records-only commit with no unit; a merge; a revert; `RIG_NO_UNIT=1` with no unit | refused naming the rule; allowed; allowed; refused; allowed; allowed; allowed, and the message carries `Unit-waived: yes` | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_commit_msg.py (H-17, A1) |
| A2 | auto | PASS | n/a | the scorecard on fixture history where a harness commit falls inside a product unit's window | the commit is scored under the unit its subject names | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_self_eval.py (H-17, A2) |
| A3 | auto | PASS | n/a | `rig init` with an MCP server declared, and without one | level 2 holds `mcp_health` and `oracles --due` with their waiver variables, then `oracles --due` only; `commit_msg.unit` is on | four-shard suite, 2026-12-09, 1077 passed, 0 failed: tests/test_release_runs.py (A3, with and without a server) |
| A4 | auto | PASS | n/a | `rig update` on a 0.13.0 project answering yes to one offer and no to the other; the same with no terminal | only the run answered yes is added; with no terminal nothing is added and the offers are printed; no `enforce` value changes | four-shard suite, 2026-12-09, 1077 passed, 0 failed: tests/test_release_runs.py (A4, answered and with no terminal) |
| A5 | auto | PASS | n/a | a release with an oracle finding past its deadline; the same with its waiver variable | refused naming the finding; allowed, the waiver named | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_self_eval.py (H-17, A5) |
| A6 | auto | PASS | n/a | a commit staging the harness log, with an MCP server that does not answer | the harness level runs and fails on `mcp_health`, naming the server | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_gates.py (H-17, A6) |
| A7 | auto | PASS | n/a | a release with no scan record; with a record for another tag; an audit with a tool marked unavailable and no `proceed (owner)`; settings changed with no probe row; a helper in `release.shared_helpers` moved with no parallel-paths row | each refused, naming what is missing | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_release_artifacts.py (A7) |
| A8 | auto | PASS | n/a | two open plans and a commit naming the older one's unit; a commit naming no unit | judged against the older; judged against the newest, and the gate says so | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_plan_gate.py (H-17, A8) |
| A9 | auto | PASS | n/a | a commit that removes a gate's line from the manifest | that gate still runs for that commit, and the commit is refused without a log entry naming the manifest change | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_gates.py (H-17, A9) |
| A10 | auto | PASS | n/a | health check 6 on a fixture transcript holding the 2026-12-09 git-status record; on one holding a real notice that the instruction file arrived cut | the first passes; the second fails naming the session's date | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_recall.py (H-17 A10, D-H-16-3) |
| A11 | auto | PASS | n/a | this repository's release run with a seeded health FAIL, then with only a WARN | refused naming the check; allowed | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_recall.py (H-17, A11) |
| A12 | auto | PASS | n/a | the instruction section `rig init` writes | it says to present every plan and stop | four-shard suite, 2026-12-09, 1077 passed, 0 failed: tests/test_release_runs.py (H-17, A12) |
| A13 | auto | PASS | n/a | a project declaring a code-graph server with a stale index; one declaring none | the release run fails naming the stale files; `rig verify` says no code-graph server is declared | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_release_artifacts.py (H-17, A13) |
| A14 | auto | PASS | n/a | the AST test over the package; a test that writes a committed store; the instruction file grown past its ratchet without a log entry | every subprocess sets `stdin`; the session fails naming the store; refused naming the ratchet | four-shard suite, 2026-12-09, 1077 passed, 0 failed: core/tests/test_package_checks.py (A14: stdin, store guard, ratchet) |
| A15 | auto | PASS | n/a | the guard on a plan-narration message, a live-system probe, and an agent publish tool call with no request from the owner in the turn | warn; warn; refuse | four-shard suite, 2026-12-09, 1077 passed, 0 failed: adapters/claude-code/tests/test_h17_entries.py (A15) |
| L1 | local | PASS | this repo | the release run with the new level-2 runs, change log staged | every gate and shard passes | 2026-12-09: suite 1077 passed; release run in this repository: tests shards 1-3 ok, shard 4 and plan_gate fail only on L1-L3 open; each level-1 gate and the new level-2 runs ok with the hook's path (audit findings 24, 25) |
| L2 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, `rig gates` | every gate passes | 2026-12-09: clone of c8bae62 with the staged change applied, rig join, rig gates: 14 of 15 level-1 gates ok, tests shards 1-3 ok, shard 4 and plan_gate fail only on L1-L3 open; its first run found audit finding 26, fixed |
| L3 | local | PASS | this repo | after the last change and the last manual step: `python core/intellirig status` and `memory --health` | every check passes, or each failure is a finding in the audit, fixed or deferred by the owner | owner, 2026-12-09T19:17:25Z: "L3 accepted with those items left outside H-17". Status and memory --health from source after the last change: health 9 PASS, check 5 WARN; status 15 of 16 gates passed, tests failing only on L1's plan-gate refusal; the rest not this unit's (audit, L3) |

## Post-implementation audit

Record at `docs/records/audits/H-17-audit.md`, from
`seeds/templates/audit-record.md`, with its "Tools used" table:
- the lookup over the files actually changed, each rule surfaced and
  answered;
- the standard passes;
- the release run (L1), the clone (L2), status and health after the last
  change (L3).

## Release runbook

1. `rig regen`; stage the index, the manifest and the graph.
2. In a project: `pip install -U intellirig`, then `rig update`, and answer
   its offers.

## Rollout: NONE

## Deliberately not built

- A container-image staleness check: the originating harness's is specific
  to its images; `requires` and `runtime_cmd` already let a project halt.
- Memory health in other projects' release runs: the owner ruled it for this
  repository only (decision 4).

## Recall refresh

Written by `rig memory --refresh` after approval, before code.

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-09T16:48:47Z: rules for the plan's work, and every rule tied to one of the 14 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 6d54133e399b6e2e3149094eec29b366dc807ea83d3163799cbdbf90d1084685 |
| the-rig-checks-itself-before-green | task (rules_for_task over the plan's work) | b45012797f09ef396b5c8fadcef43b7a14a0542dfde73dc126062de83801805b |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | bc73593d96a9944c9014a7082d4a6d97196b83f179f750a4314df92ebb54f466 |
| write-escapes-with-the-file-tool-not-a-heredoc | task (rules_for_task over the plan's work) | c7ec1262b0582112898f7696fecc32a6b1b42a3cd3d46350c5e3cae15b49b396 |
| what-is-worth-remembering-goes-in-the-repository | task (rules_for_task over the plan's work) | 4ee48b81159d9d91881927d566a860ed91ec9814aabd2676dc56c2c4cb1791d8 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | ac7c439a3955a23708e346979ce4dbf9f61b801ee317cf2d47732e3a1a1f11d7 |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | e84e9609ffb77b3c204c511d0cc28235071aa8d91954132e16dc0462cb4a9ad0 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| look-up-a-record-by-the-name-its-writer-gave-it | task (rules_for_task over the plan's work) | 278fdb3c60c8180898d43d009e2f3382f35c28b81053e675c9d9a9ee1272e705 |
| never-bypass-a-gate | task (rules_for_task over the plan's work) | 61f53604159a819e2a8d079946c331717fbc2c4f3d641f86fa98f5e7deacef6d |
| two-strike-compile | task (rules_for_task over the plan's work) | 6f9e59e6dd4f18c887ab74ec19eb1af9550468b01aa7f0dd8a7aae5acc268451 |
<!-- refresh:auto:end -->

## Deferred

- None yet.

## Appendix: decision history

- 2026-12-08: the comparison with the originating harness found these gaps
  (register section 4, row C7). The owner ruled "yes, go ahead with that
  order and renumber the drafts", making release gates H-17, and asked for
  the draft.
- 2026-12-09: after H-16's release the owner ruled that D-H-16-3 joins H-17
  and that H-17 is worked next, and recorded `plans-progress-in-sequence`.
  The owner's answers to the draft's questions: the unit at the start of the
  subject; every commit names its unit, merges and reverts excepted;
  `rig update` offers the new runs and adds each only on yes; memory health
  in this repository's release run, a FAIL blocking and a WARN not. The
  owner had the plan take D-H-4-13, D-H-4-12, D-H-5-1 and D-H-16-3.
- 2026-12-09: the pickup duty was checked at the owner's request: a plan
  owes at least `plan.pickup_max` (3) eligible deferrals, and may take more.
