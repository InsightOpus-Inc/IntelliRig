---
name: H-21-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-11T22:09:35Z'
  message: H-21 plan approved as written
  fingerprint: c85c5206a672b0372f221d031b9bb5f8
  left:
  - D-H-13-6
  - D-H-19-10
  - D-H-20-6
  - D-H-20-7
  - D-H-20-9
  proposed: []
  acceptance:
    A1: 929260.a683c5.db2a49.0fcea9
    A2: 929260.a683c5.303e0e.45e7f0
    A3: 929260.a683c5.6684d3.bf551c
    A4: 929260.a683c5.7e5200.f9a31c
    L1: 25bf8e.6a32ab.892a4b.be8ec8
    L2: 25bf8e.cdc6b1.cf775f.762d25
    L3: 25bf8e.6a32ab.68af1a.88bf0d
    L4: 25bf8e.6a32ab.d3acf6.d6f221
    M1: a823b9.6a32ab.ef6f8b.9593b6
---
# H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run judged it (0.17.1)

## Deferrals taken: 1 (1 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-20-12 | harness | owner | Widened from `RIG_FULL` to every IntelliRig mode variable: the gates start a test suite without them (decision 1), and the suite clears them itself (decision 2) | A1, A2, A3, L4 | every level-2 run; every test that builds a project |

## Context

On 2026-12-11 the push of H-20 (b895eea) was refused by the pre-push check
H-20 built: `rig gates --ci` judged the commit in a clean worktree at its
parent and eight tests failed, though the commit's own release run had passed
every test (audit H-20, the release run of 2026-12-11T19:32:28Z). The cause,
read in the code: to judge a commit, `ci.judge` sets `RIG_CI=1` and
`RIG_JUDGED_AUTHOR` for the gates it starts (`core/intellirig/ci.py:111`).
H-20 is a release, so the gates start the test suite; the suite's tests build
temporary projects from their own environment, the variables reach them, and
each test that branches on `RIG_CI` (`commit_msg.py:193`, `gates.py:313` and
`:335`, `mcp_health.py:100`, `verify.py:70`) behaves as if it ran on the
server.

It is the second time. H-20's finding 54 was the same shape with `RIG_FULL`:
set in the agent's shell, it reached the suite's temporary projects and three
tests failed (deferred by the owner as D-H-20-12). `gates._run` already
strips one mode variable, `RIG_JUDGE_COMMITTED`, from a level-2 run for this
very reason (`gates.py:77-81`, "the suite builds its own repositories"), and
`core/tests/test_gates.py::test_a_level2_run_does_not_read_the_committed_config`
holds it; the others were never added beside it.

The pre-push check judges every commit in its own tree, so the H-20 commit's
tests stay as they are; but the gates that start them run from the newest
source (`ci.py:112-114`, `PYTHONPATH` set to the running `core/`). A fix in the
gates therefore lets the H-20 commit pass as well as this one; a fix in the
tests alone would not.

The owner placed this as H-21 (2026-12-11, "yes, write the small H-21 plan");
D-H-13-6 is H-22, and the drafts once numbered H-21 and H-22 are now H-23 and
H-24.

## Locked decisions

1. **A level-2 run that is not an IntelliRig tool starts without IntelliRig's
   mode variables.** In `gates._run`, a detached run (level 2) already loses
   the commit's bindings and `RIG_JUDGE_COMMITTED`. It also loses
   `RIG_CI` and `RIG_JUDGED_AUTHOR` (named by `ci.CI_ENV` and
   `ci.JUDGED_AUTHOR_ENV`, the writer's own constants) and the release's
   force variable (`release.force_env`, `RIG_FULL` by default), unless the
   run is an IntelliRig tool: `python -m intellirig...` or `rig ...`. An
   IntelliRig tool keeps them, so `mcp_health`, `memory --health` and the
   others still know they run under `rig gates --ci`. A run's own `set:`
   values are applied after, as now.
2. **The suite clears them itself.** This repository's root `conftest.py`
   removes every variable whose name starts with `RIG_` from the test
   process's environment when the session starts, except `RIG_SHARD`, which
   it reads to shard. A person who runs the suite with `RIG_FULL` set in
   their shell (H-20 finding 54) sees what the release run sees. A test that
   needs one of them sets it itself, as the tests do now.
3. **The rule.** The second occurrence compiles a rule in `rules/local/`:
   `a-mode-variable-never-reaches-the-suite`. A variable one IntelliRig
   process sets to tell its own tools how to behave is removed before a test
   suite starts, because the suite's fixtures inherit it and behave as if
   they ran in that mode. Its occurrences are 2026-12-11 (H-20 finding 54)
   and 2026-12-11 (the refused push); its enforcement is A1's test.
4. **The truncation is a strike.** The agent piped the push through
   `tail -3`, which cut the lines naming the failure, and had to judge the
   commit again to read them: a strike on `never-truncate-a-gate`, recorded
   in an overlay and as `pattern:` on this unit's entry, with the new rule's
   own `pattern:`.
5. **0.17.1, no migration.** Nothing a project holds moves. The entry
   resolves D-H-20-12.

## Do-not-repeat lookup

Run 2026-12-11 with `rig causal_graph --query-files` on
`core/intellirig/gates.py`, `core/intellirig/ci.py`, `conftest.py`,
`core/tests/test_gates.py`, `tests/test_ci.py`, `core/intellirig/__init__.py`,
`seeds/seed.json`, `rig.config.example.json`, `CONTRIBUTING.md`. It runs again
over the files actually changed, written by `rig lookup --write` into the
audit record at code complete, and every deferral it names gets a row before
L1 (`the-path-table-is-checked-against-what-changed`).

Rules returned:
- `harness-surface-is-declared`: no file on the surface changes;
  `conftest.py` and `gates.py` are not on it.
- `the-rig-checks-itself-before-green`: L3.
- `write-escapes-with-the-file-tool-not-a-heredoc`: the code, tests and rule
  are written with the file tools.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: this plan was
  checked with `acceptance_table --check` and `plan_gate --status` before it
  was presented.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-20-12 | harness | take (owner) | Decisions 1 and 2 |
| D-H-13-6 | harness | leave (owner) | Test selection by changed files is H-22, as the owner placed it |
| D-H-19-10 | harness | leave (owner) | The check for `an-asserted-line-moves-with-its-test` is not this fix |
| D-H-20-6 | harness | leave (owner) | GitLab and Bitbucket are not this fix |
| D-H-20-7 | harness | leave (owner) | Repository shapes are not this fix |
| D-H-20-9 | harness | leave (owner) | The CI install source is not this fix |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- No `--no-verify`, and no switching the pre-push hook off to push H-20:
  `never-bypass-a-gate`. H-20 is pushed only when the check passes.
- No gate or push piped through `tail`, `head` or a filter:
  `never-truncate-a-gate`.
- The H-20 commit is not amended or squashed; it was released and its record
  stays as it is: `a-miss-stays-on-the-record`.
- No commit and no push without the owner's word.

## Release

0.17.1: `core/intellirig/__init__.py`, `seeds/seed.json`,
`rig.config.example.json`; the change-log entry; `rig regen`.

## Standing rulings

- `plans-progress-in-sequence`: "plans progress in sequence" (2026-12-09).
  This unit is next in sequence after H-20, placed there by the owner.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `gates._run` detached, with `RIG_CI`, `RIG_JUDGED_AUTHOR`, `RIG_FULL` and `RIG_JUDGE_COMMITTED` set: a plain command printing them; `python -m intellirig.<tool>` printing them; a run with `set:` naming one of them | the plain command sees none; the IntelliRig tool sees `RIG_CI`, `RIG_JUDGED_AUTHOR` and `RIG_FULL` and not `RIG_JUDGE_COMMITTED`; the run's own `set:` value is seen | core/tests/test_gates.py::test_a1_a_suite_starts_without_the_mode_variables_and_an_intellirig_tool_keeps_them and ::test_a1_a_release_suite_judged_for_ci_sees_no_mode_variable pass 2026-12-11; the first fails with the drop list emptied (audit, finding 4) |
| A2 | auto | PASS | n/a | `rig gates --ci` on a fixture project's release commit whose level-2 runs are a script that fails when `RIG_CI` is set and an IntelliRig tool that fails when it is not | the commit passes | tests/test_ci.py::test_a2_a_release_judged_by_ci_runs_its_suite_without_the_mode_variables passes 2026-12-11; fails with decision 1 removed (audit, findings 3 and 4) |
| A3 | auto | PASS | n/a | pytest started on a probe test in this repository with `RIG_CI`, `RIG_FULL`, `RIG_JUDGED_AUTHOR`, `RIG_JUDGE_COMMITTED` and `RIG_SHARD=1/1` set | the probe sees none of the first four, and it runs (the shard is read) | tests/test_suite_environment.py (2 tests) pass 2026-12-11; A3 fails with the conftest clearing removed (audit, finding 4) |
| A4 | auto | PASS | n/a | `compiler --check` and `causal_lint` with the new rule, the overlay and the entry's two `pattern:` tags | both pass; the rule's enforcement points at A1's test | compiler --check 0 failing and causal_lint 0 failing with the rule, two overlays and the entry's three pattern: tags, 2026-12-11; the rule's ref names A1's test |
| L1 | local | PASS | this repo | `rig lookup --write` on this unit's audit record over the staged change, every deferral it names having a row, then the release run with the change log staged | every gate and shard passes | release runs over the staged change, drafts held out: 2026-12-11T22:20:01Z failed A57 and the plan gate (findings 5, 6, fixed); 2026-12-11T23:19:09Z every gate ok but the plan gate (L1 to L3 open) and the librarian gate on a catalog the agent left stale (finding 7, rule compiled), with only the tests that read those two failing; shards 1 and 3 whole (audit, L1) |
| L2 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, `rig gates` | every gate passes | 2026-12-11T23:46:55Z fresh clone of b895eea with the staged change (23 files): rig join exit 0, two known advisories; every gate ok but the plan gate (L2, L3 open) and test_rule_tools (finding 9, fixed; the two counting test files then pass, 14 tests) (audit, L2) |
| L3 | local | PASS | this repo | after the last change and the last manual step: `python core/intellirig status` and `memory --health` | every check passes, or each failure is a finding in the audit, fixed or deferred by the owner | status and memory --health after the last change, 2026-12-12; accepted by the owner "accept findings. accept l3." (2026-12-12T01:08:00Z) with D-H-10-5, the two advisories, the canary WARN and the bench left outside (audit, L3) |
| L4 | local | PASS | this repo | with this change in the working tree: `PYTHONPATH=core python -m intellirig.gates --ci e35b0a5..b895eea`, its whole output kept | the H-20 commit passes | 2026-12-11, PYTHONPATH=core python -m intellirig.gates --ci e35b0a5..b895eea with this change in the working tree, its whole output kept: 'commit b895eeae2407 H-20: ... passes', 'every commit passes', exit 0 (audit, L4) |
| M1 | manual-post-release | FAIL | this repo | after the commit, with the owner's word: `git push origin main` | the pre-push check passes both commits, the push lands, and tier 1 passes on GitHub | 2026-12-12: git push origin main, the pre-push check passing H-20 and H-21 (e35b0a5..5dbc8e1); tier 1 run 48923476985 failed 3 of 8 jobs: the personal-mode remove test on Linux and Windows shard 4, a test the owner's global git ignore file hid (fixed in H-22), and a Windows-only flaky failure of the dependency sweep gate in a test's own project (D-H-22-1); the re-run of the failed jobs repeated the first and not the second (H-22 audit) |

## Post-implementation audit

Record at `docs/records/audits/H-21-audit.md`, from
`seeds/templates/audit-record.md`: the lookup written by `rig lookup
--write`, every rule it surfaces answered; the standard passes; the "Tools
used" table; the documentation sweep (`CONTRIBUTING.md` and `spec/gates.md`
describe the gates; the sweep reads them and records the result, even when
nothing changes); L1 to L4.

## Release runbook

1. `rig regen`; stage the index, the manifest and the graph.
2. With the owner's word: `git push origin main`; the pre-push check judges
   H-20 and H-21.

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The push of H-20 and H-21 | `rig gates --ci` passes both commits; tier 1 green on GitHub | |

## Rollout: NONE

## Deliberately not built

- Skipping the pre-push re-run of a change the local test-run log already
  records as passed: the owner left it on 2026-12-11 ("it is ok for now").
- Any change to the H-20 commit itself.

## Recall refresh

Written by `rig memory --refresh` after approval, before code.

## Deferred

- None yet.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-12T01:08:27Z: rules for the plan's work, and every rule tied to one of the 13 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | bdf2275dc60fae5bf474cf87e199d48c95f2baccf21d06b2ede006478ac4c346 |
| the-rig-checks-itself-before-green | task (rules_for_task over the plan's work) | b45012797f09ef396b5c8fadcef43b7a14a0542dfde73dc126062de83801805b |
| never-truncate-a-gate | task (rules_for_task over the plan's work) | 9577b4ffd9cb90c4bcf9e1712f599ddcde300c0def44e18cb6eda6f5ce134b1c |
| the-catalog-is-rebuilt-after-the-last-edit | task (rules_for_task over the plan's work) | f53c3335f57fc0044a37e035dba2bdeaff97dad58dcc328f5fe4659aa8ad25ee |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| write-escapes-with-the-file-tool-not-a-heredoc | task (rules_for_task over the plan's work) | c5507883ced835ac93423bb9893bb5ea0b8ebf314a6e3f18aa009dd14b1db4f7 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 4cdaf16c171a9cd4fb63c12a30bf10e92418f10d179618bddeac391dfcf294bb |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | 112d24f4940695662c2f5882b4abfdb8ff42b6eab09d35b9775493a0353a8d96 |
| two-strike-compile | task (rules_for_task over the plan's work) | 6f9e59e6dd4f18c887ab74ec19eb1af9550468b01aa7f0dd8a7aae5acc268451 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | b345fb96b9b36371b643460de6a0d654337bf1f127ba9778350f585ab431bec0 |
| what-is-worth-remembering-goes-in-the-repository | task (rules_for_task over the plan's work) | 4ee48b81159d9d91881927d566a860ed91ec9814aabd2676dc56c2c4cb1791d8 |
| an-asserted-line-moves-with-its-test | file (the lookup, `conftest.py`) | 8bc891477eb1bf0f0efcfbaa5c50d79ae0a48ba19caa06821c32ccb76e4d06b6 |
<!-- refresh:auto:end -->
