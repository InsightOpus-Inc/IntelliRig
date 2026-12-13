---
name: H-22-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-12T16:10:30Z'
  message: ok H-22 approved with changes. go ahead
  fingerprint: 725107cd44e1905b31f3b5f5170e50a3
  left:
  - D-H-13-6
  - D-H-19-10
  - D-H-20-6
  - D-H-20-7
  proposed: []
  acceptance:
    A1: 929260.a683c5.92cdc4.8be06c
    A2: 929260.a683c5.5cf8fd.fa1737
    A3: 929260.a683c5.5b6c76.542c45
    A4: 929260.a683c5.3f449a.50a76d
    L1: 25bf8e.6a32ab.892a4b.be8ec8
    L2: 25bf8e.cdc6b1.cf775f.762d25
    L3: 25bf8e.6a32ab.68af1a.88bf0d
    M1: a823b9.6a32ab.89c517.f53028
---
# H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its process ended (0.17.2)

## Deferrals taken: 0

## Context

On 2026-12-12 H-20 and H-21 reached GitHub (`e35b0a5..5dbc8e1`); the pre-push
check passed both commits. Tier 1 (run 48923476985) failed in three of eight
jobs, with two different failures; neither had failed on this machine.

1. **`tests/test_remove.py::test_remove_in_personal_mode_asks_what_to_do_with_the_records_and_leaves_a_clean_clone`**
   (H-20's acceptance row 26) failed on Linux and Windows, shard 4, and again on the
   re-run of the failed jobs. After `rig remove` in personal mode,
   `git status --porcelain` shows `?? .claude/settings.local.json`; the test
   expects nothing (`tests/test_remove.py:115`).

   Read in the code, `rig remove` is right and the test is wrong. The
   fixture writes the person's own `.claude/settings.local.json` before the
   install (`tests/test_remove.py:86-87`): untracked, so `git status` shows
   it. Personal mode then hides it in `.git/info/exclude`
   (`personal.EXCLUDED`, `core/intellirig/personal.py:32`); `rig remove`
   takes the harness's keys out of it and keeps the person's own
   (`personal.unmerge_settings`, `:149`), takes the exclude block away
   (`remove.remove_personal`, `core/intellirig/remove.py:179-182`), and the
   clone is back as it was: the person's file untracked, as before. The test
   took "clean" to mean "nothing untracked".

   It passed here because this machine's global git ignore file
   (`~/.config/git/ignore`, git's default `core.excludesFile`) lists
   `**/.claude/settings.local.json`, so git never showed the file. GitHub's
   machines have no such file. The tests start git with whatever global
   configuration the developer's machine holds; CI sets only a name and an
   email (`.github/workflows/tests.yml:59-60`).

2. **`tests/test_bootstrap.py::test_the_chosen_method_binds_every_member_and_a_machine_without_it_is_told_at_joining`**
   failed once on Windows (shard 2) and passed on the re-run with the same
   code: flaky. The test's own first commit was refused by the dependency
   sweep gate, whose only output was the line
   `packs/supply_chain/sweep.py:475` prints just before `return 0`. The
   process ended with a non-zero code after it, with nothing on stderr. The
   gate runner keeps a failing gate's output but not its exit code
   (`gates.Runner.gate`, `core/intellirig/gates.py:231-262`), so the record
   cannot say how the process ended, and the cause cannot be read from it.

The H-21 entry's rule `a-mode-variable-never-reaches-the-suite` covers
IntelliRig's own variables reaching the suite (twice on 2026-12-11). This is
the same shape from the other side: something from the machine that starts
the suite, here the developer's git configuration, reaches the projects its
tests build and changes what they see. This time it hid a failure instead of
causing one.

The owner placed this fix as H-22 on 2026-12-12 ("yes go ahead");
D-H-13-6 is now H-23, and the drafts once numbered H-23 and H-24 are H-24
and H-25.

## Locked decisions

1. **The personal-mode remove test compares with the clone as it was.** The `personal` fixture in
   `tests/test_remove.py` records `git status --porcelain` before the
   install; `_clean` asserts the status after `rig remove` equals it, instead
   of asserting it is empty. Every other assertion in `_clean` stays: the
   person's own keys kept, their exclude line kept, no IntelliRig line left,
   no hook left. No code in `remove.py` or `personal.py` changes.
2. **The suite runs git with a neutral global configuration.** The root
   `conftest.py`, when the session starts, writes a global git configuration
   into a temporary folder holding only a name, an email, and
   `core.excludesFile` and `core.attributesFile` pointing at empty files in
   the same folder, and sets `GIT_CONFIG_GLOBAL` to it. The developer's
   `~/.gitconfig`, its `~/.config/git/ignore` and `~/.config/git/attributes`
   are no longer read by any test or by anything a test starts. The system
   configuration is left alone (on Windows it carries `core.autocrlf`, as on
   GitHub's Windows machines). A test that needs its own global
   configuration sets `GIT_CONFIG_GLOBAL` itself, as
   `tests/test_ci.py:325` does now. The folder is removed when the session
   ends.
3. **A failing gate names its exit code.** `gates.Runner._execute` returns
   the process's exit code with its output; when a gate fails, the runner
   prints `exit <code>` after its output, and the detail it records in the
   test-run log and in status starts with `exit <code>: `. A run that cannot
   start keeps its "could not start" message. The next time the Windows
   sweep failure happens, its record says how the process ended.
4. **The rule is widened.** `a-mode-variable-never-reaches-the-suite`
   keeps its name and is widened in text: nothing from the machine that starts
   the suite, IntelliRig's own variables or the person's own git
   configuration, reaches the projects its tests build. Its third occurrence
   is 2026-12-12 (this failure); its enforcement gains A2's test beside
   A1's of H-21.
5. **H-21's M1 is marked.** The push landed and the pre-push check passed
   both commits, but tier 1 failed: H-21's M1 is marked FAIL with that
   evidence, in this unit, and this unit's M1 is the green tier 1.
6. **0.17.2, no migration.** Nothing a project holds moves.

## Do-not-repeat lookup

Run 2026-12-12 with `rig causal_graph --query-files` on `tests/test_remove.py`,
`conftest.py`, `core/intellirig/gates.py`, `tests/test_suite_environment.py`,
`core/tests/test_gates.py`, `core/intellirig/__init__.py`, `seeds/seed.json`,
`rig.config.example.json`, `spec/gates.md`, `CONTRIBUTING.md`,
`docs/records/plans/H-21-plan.md`, `core/intellirig/remove.py`,
`core/intellirig/personal.py`. It runs again over the files actually changed,
written by `rig lookup --write` into the audit record at code complete, and
every deferral it names gets a row before L1
(`the-path-table-is-checked-against-what-changed`).

Rules returned:
- `a-mode-variable-never-reaches-the-suite`: decision 4 widens it.
- `harness-surface-is-declared`: no file on the surface changes.
- `an-asserted-line-moves-with-its-test`: every test asserting a failing
  gate's printed lines or its recorded detail is searched for and changed
  with decision 3.
- `never-truncate-a-gate`: every gate, run and push in this unit keeps its
  whole output.
- `the-catalog-is-rebuilt-after-the-last-edit`: the catalog is rebuilt after
  the last document edit, row marks included.
- `the-documents-are-swept-at-the-end-of-every-unit`: the sweep reads
  `CONTRIBUTING.md` and `spec/gates.md`.
- `the-rig-checks-itself-before-green`: L3.
- `write-escapes-with-the-file-tool-not-a-heredoc`: code, tests and the
  rule are written with the file tools.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-13-6 | harness | leave (owner) | Test selection by changed files is H-23, as the owner placed it |
| D-H-19-10 | harness | leave (owner) | The check for `an-asserted-line-moves-with-its-test` is not this fix |
| D-H-20-6 | harness | leave (owner) | GitLab and Bitbucket are not this fix |
| D-H-20-7 | harness | leave (owner) | Repository shapes are not this fix |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- No `--no-verify`, and no switching the pre-push hook off:
  `never-bypass-a-gate`.
- No gate, run or push piped through `tail`, `head` or a filter:
  `never-truncate-a-gate`.
- `rig remove` is not changed to hide the person's own file: it was right.
- No commit and no push without the owner's word.

## Release

0.17.2: `core/intellirig/__init__.py`, `seeds/seed.json`,
`rig.config.example.json`; the change-log entry; `rig regen`.

## Standing rulings

- `plans-progress-in-sequence`: "plans progress in sequence" (2026-12-09).
  This unit is next in sequence after H-21, placed there by the owner.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | The personal-mode remove test in `tests/test_remove.py` with decision 1, in a suite whose global git configuration has no ignore file (decision 2) | it passes; it fails when `rig remove` leaves a file the clone did not have before the install | tests/test_remove.py::test_remove_in_personal_mode_asks_what_to_do_with_the_records_and_leaves_a_clean_clone passes 2026-12-12 under the neutral configuration (tests/test_remove.py, 12 with test_suite_environment.py); fails when rig remove leaves the exclude block, and the old test fails here as on CI (audit, findings 4, 5) |
| A2 | auto | PASS | n/a | pytest started on a probe test with `GIT_CONFIG_GLOBAL` and `HOME`/`XDG_CONFIG_HOME` pointing at a configuration whose ignore file lists a file the probe creates in a fresh repository | the probe sees the file untracked, and its global configuration holds only the neutral keys | tests/test_suite_environment.py::test_a2_the_suite_runs_git_without_the_persons_global_configuration passes 2026-12-12; fails without GIT_CONFIG_GLOBAL set by the conftest (audit, finding 5) |
| A3 | auto | PASS | n/a | the gate runner on a gate that prints a line and exits 3, and on one that cannot start | the first prints `exit 3` after its output and records a detail starting `exit 3: `; the second keeps its "could not start" message | core/tests/test_gates.py::test_a3_a_failing_gate_names_how_its_process_ended and ::test_a_missing_binary_is_a_named_failure pass 2026-12-12 (test_gates.py 28 passed); A3 and test_every_gate_runs_even_after_a_failure fail without decision 3 (audit, finding 5) |
| A4 | auto | PASS | n/a | `compiler --check` and `causal_lint` with the widened rule, its third occurrence and the entry's `pattern:` tag | both pass; the rule's enforcement names a test that exists | compiler --check 0 failing and causal_lint 0 failing 2026-12-12 with the widened rule, its third occurrence and the entry's pattern: tag; the rule's ref names A1's test of H-21, which exists (audit, finding 3) |
| L1 | local | PASS | this repo | `rig lookup --write` on this unit's audit record over the staged change, every deferral it names having a row, then the release run with the change log staged | every gate and shard passes | release runs over the staged change, drafts held out: 2026-12-12T16:19:56Z failed nine tests on the identity the judgment and the suite disagreed on and A2's probe deselected by an inherited shard (findings 7, 9, fixed); 2026-12-12T16:57:50Z every gate ok but the plan gate (L1 to L3 open) and test_self_hosted's run of it; shards 1 to 3 whole (audit, L1) |
| L2 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, `rig gates` | every gate passes | 2026-12-12T17:21:42Z fresh clone of 5dbc8e1 with the staged change (21 files): rig join exit 0, two known advisories; every gate ok but the plan gate (L2, L3 open) and test_self_hosted's run of it; shards 1 to 3 whole (audit, L2) |
| L3 | local | PASS | this repo | after the last change and the last manual step: `python core/intellirig status` and `memory --health` | every check passes, or each failure is a finding in the audit, fixed or deferred by the owner | accepted by the owner (2026-12-12T21:23:44Z) with D-H-10-5, the two advisories, the canary WARN and the bench left outside H-22 (audit, L3) |
| M1 | manual-post-release | PASS | this repo | after the commit, with the owner's word: `git push origin main`, then tier 1 on GitHub | the pre-push check passes, the push lands, and every tier-1 job passes | tier 1 run 49042290325 (#18) on eb02a72, 2026-12-12: all 8 jobs passed (Linux and Windows, four shards each) |

## Post-implementation audit

Record at `docs/records/audits/H-22-audit.md`, from
`seeds/templates/audit-record.md`: the lookup written by `rig lookup
--write`, every rule it surfaces answered; the standard passes; the "Tools
used" table; the documentation sweep (`CONTRIBUTING.md` on running the
suite, `spec/gates.md` on a gate's output; recorded even when nothing
changes); L1 to L3; H-21's M1 marked (decision 5).

## Release runbook

1. `rig regen`; stage the index, the manifest and the graph.
2. With the owner's word: `git push origin main`; the pre-push check judges
   H-22.

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes, the personal-mode remove test included | |

## Rollout: NONE

## Deliberately not built

- A cause for the Windows sweep failure: it is not reproduced here, and the
  run that showed it kept no exit code. Decision 3 makes the next one say
  how the process ended; the cause is recorded as a deferral on this unit's
  entry (D-H-22-1).
- Recording a test that is flaky only on GitHub in the flaky-test record:
  that record reads the gates' own runs.
- Any change to `rig remove` or personal mode.

## Deferred

- D-H-22-1: the dependency sweep gate exited non-zero on Windows in CI after
  printing the line that leads to `return 0` (run 48923476985, attempt 1,
  shard 2). Unblocked by a failure whose record carries its exit code.

## Recall refresh

Written by `rig memory --refresh` after approval, before code.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-12T21:24:27Z: rules for the plan's work, and every rule tied to one of the 17 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | 73e7e6c3ab6dffa1ae4abc0d06424cacc94dc8ea44eb66a43619a6491721233e |
| the-rig-checks-itself-before-green | task (rules_for_task over the plan's work) | b45012797f09ef396b5c8fadcef43b7a14a0542dfde73dc126062de83801805b |
| the-catalog-is-rebuilt-after-the-last-edit | task (rules_for_task over the plan's work) | f53c3335f57fc0044a37e035dba2bdeaff97dad58dcc328f5fe4659aa8ad25ee |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| never-truncate-a-gate | task (rules_for_task over the plan's work) | 9577b4ffd9cb90c4bcf9e1712f599ddcde300c0def44e18cb6eda6f5ce134b1c |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | 8bc891477eb1bf0f0efcfbaa5c50d79ae0a48ba19caa06821c32ccb76e4d06b6 |
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | 112d24f4940695662c2f5882b4abfdb8ff42b6eab09d35b9775493a0353a8d96 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 4cdaf16c171a9cd4fb63c12a30bf10e92418f10d179618bddeac391dfcf294bb |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | e84e9609ffb77b3c204c511d0cc28235071aa8d91954132e16dc0462cb4a9ad0 |
| look-up-a-record-by-the-name-its-writer-gave-it | task (rules_for_task over the plan's work) | 9a43b3b75a8f82213290c0dcf1176e488fa4cf7d6e1e9c3129c2bac83f11b696 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | b345fb96b9b36371b643460de6a0d654337bf1f127ba9778350f585ab431bec0 |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `conftest.py`) | c5507883ced835ac93423bb9893bb5ea0b8ebf314a6e3f18aa009dd14b1db4f7 |
<!-- refresh:auto:end -->
