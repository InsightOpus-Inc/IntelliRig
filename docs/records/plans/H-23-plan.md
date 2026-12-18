---
name: H-23-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-13T02:51:22Z'
  message: H-23 plan approved as written
  fingerprint: b20953feda12418ceccc9a1b7e41a318
  left:
  - D-H-10-1
  - D-H-10-2
  - D-H-10-3
  - D-H-10-7
  - D-H-10-8
  - D-H-12-1
  - D-H-12-2
  - D-H-19-10
  - D-H-19-11
  - D-H-19-8
  - D-H-20-1
  - D-H-20-2
  - D-H-20-5
  - D-H-20-6
  - D-H-20-7
  - D-H-22-1
  - D-H-22-2
  - D-H-22-3
  - D-H-4-3
  - D-H-4-4
  proposed: []
  acceptance:
    A1: 929260.a683c5.19d538.4f9591
    A2: 929260.a683c5.840d22.e62e95
    A3: 929260.a683c5.456f90.9dd758
    A4: 929260.a683c5.e9aa8c.245d95
    A5: 929260.a683c5.6e137c.6e5c9c
    A6: 929260.a683c5.4980c5.60c43b
    A7: 929260.a683c5.96dc33.6f7bf9
    L1: 25bf8e.6a32ab.892a4b.be8ec8
    L2: 25bf8e.cdc6b1.cf775f.762d25
    L3: 25bf8e.6a32ab.68af1a.88bf0d
    L4: 25bf8e.6a32ab.fab81e.c25fa4
    M1: a823b9.6a32ab.89c517.f53028
    M2: a823b9.6a32ab.203f6f.ba6f2b
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-13T14:39:55Z'
    message: H-23 Amendment 1 approved as written
    fingerprint: ef6b805319432e3a0dfe5541aa0ad456
    left:
    - D-H-10-1
    - D-H-10-2
    - D-H-10-3
    - D-H-10-7
    - D-H-10-8
    - D-H-12-1
    - D-H-12-2
    - D-H-19-10
    - D-H-19-11
    - D-H-19-8
    - D-H-20-1
    - D-H-20-2
    - D-H-20-5
    - D-H-20-6
    - D-H-20-7
    - D-H-22-1
    - D-H-22-2
    - D-H-22-3
    - D-H-23-1
    - D-H-4-3
    - D-H-4-4
    proposed: []
    acceptance:
      A1: 929260.a683c5.19d538.4f9591
      A2: 929260.a683c5.840d22.e62e95
      A3: 929260.a683c5.456f90.9dd758
      A4: 929260.a683c5.e9aa8c.245d95
      A5: 929260.a683c5.6e137c.6e5c9c
      A6: 929260.a683c5.4980c5.60c43b
      A7: 929260.a683c5.96dc33.6f7bf9
      L1: 25bf8e.6a32ab.892a4b.be8ec8
      L2: 25bf8e.cdc6b1.cf775f.762d25
      L3: 25bf8e.6a32ab.68af1a.88bf0d
      L4: 25bf8e.6a32ab.fab81e.c25fa4
      M1: a823b9.6a32ab.89c517.f53028
      M2: a823b9.6a32ab.203f6f.ba6f2b
---
# H-23: An ordinary commit runs the tests that cover the code it changes, a code change no test covers is refused, and the commit hook reads a personal setup without grep (0.18.0)

## Deferrals taken: 1

- D-H-13-6 (harness): every commit runs the tests that cover the files it
  changes, with the full suite at a release; and changed code must carry a
  test. Taken whole: decisions 1 to 6.

## Context

Today an ordinary commit runs no tests: the level-1 gates
(`core/hooks/fast-gates.txt`) are record and harness checks, and the suite
runs only at a release (`release.level2`, `core/intellirig/gates.py:348-362`).
A code change between releases is tested by nothing until the next release
run, and a code change that no test touches is never refused. D-H-13-6
(H-13, Amendment 9) asks for both halves; the owner placed it next in
sequence on 2026-12-12 ("write Amendment 3 for the Held by line, plan
D-H-13-6 next"), as H-23 after the two fix units H-21 and H-22.

The owner chose the design on 2026-12-12:
- which tests cover a file: "Declared map + references": a project declares
  globs, and for Python IntelliRig also finds the tests that name a module;
- a changed code file no test covers: "Refused, naming the file";
- a time budget: "No budget, run them all", sharded as the release is.

Most of this suite runs IntelliRig in subprocesses (`rig(...)`,
`python -m intellirig ...`), which measured coverage cannot see; names in the
test text can. Read over the tree on 2026-12-12, 68 of the 77 code files
under `core/intellirig`, `adapters` and `packs` are named by at least one
test by dotted name, file name or `from <package> import <module>`. The 9
that are not are run as tools or loaded by path: `promote.py`, `remove.py`,
`requirement.py`, `workflow.py`, the three migrations, and
`adapters/claude-code/transcripts.py` and `adapters/cursor/cursor_guard.py`.
They get declared entries (decision 5).

The owner also folded in the macOS failure of the nightly run on
2026-12-12 ("yes, fold it into H-23"): run #17 (49033723248) on 5dbc8e1
failed `tests/test_remove.py::test_the_hook_and_the_guard_without_the_package[personal]`
on macOS only. The test runs the commit hook with a `PATH` holding only the
folders of `git` and `sh` (`_bare_path`, `tests/test_remove.py:237-243`), to
stand for a machine without IntelliRig. The hook decides "personal setup" with
`grep` (`core/intellirig/githooks.py:63`). On Linux and Windows `grep` sits
beside `sh` or `git`; on GitHub's macOS machines `git` is Homebrew's and
`grep` is in `/usr/bin`, so `grep` is not found, its error is discarded, and
the hook prints the team setup's message. The owner chose "Hook drops grep":
the hook uses only the shell's own matching, so it needs only what the test
gives it.

## Locked decisions

1. **The test map.** A new module, `core/intellirig/testmap.py`, answers
   which test files cover a path. A config block `tests` (defaults in
   `config.DEFAULTS`):
   - `select`: false. A project switches selection on; nothing is switched on
     by an update (D-H-4-3).
   - `cmd`: the command that runs a list of test files, the files appended
     at its end (here `python -m pytest -q -p no:cacheprovider`), with `set`
     for its environment and `shards` for how many runs share them, each
     with `RIG_SHARD=i/N` as a release's sharded run is.
   - `code`: globs of the files that are code (here
     `core/intellirig/**/*.py`, `adapters/**/*.py`, `packs/**/*.py`, minus
     test files).
   - `paths`: globs of the test files (here `core/tests/**/test_*.py`,
     `tests/**/test_*.py`, `adapters/*/tests/**/test_*.py`,
     `packs/**/test_*.py`).
   - `map`: a code glob -> the test files, folders or globs that cover it.
   - `exempt`: a code glob -> the reason no test covers it.
   - `references`: true. For a Python file, a test file covers it when its
     text names the module dotted (`<package>.<module>`), names the file
     (`<module>.py`), or imports it (`from <...package> import ... <module>`).
   A path's tests are the union of the declared map's and the references'.
   A changed test file covers itself. `validate` names a malformed block
   (a non-list `code` or `paths`, a map value that is not a list, an exempt
   reason that is empty, `select` on with no `cmd`).
2. **An ordinary commit runs its tests.** In `gates.Runner.main`, a commit
   that is not a release, with `tests.select` on, after the level-1 gates:
   the staged code files and test files are mapped; when any is staged, one
   run labelled `tests (selected)` runs every mapped test file, sharded by
   `tests.shards`, detached as a level-2 run is (no commit bindings, none of
   IntelliRig's mode variables). Its result is a gate's result: shown,
   recorded in the run log, and blocking on failure. A release runs the full
   suite as before and selects nothing. A commit that stages no code and no
   test file runs no tests.
3. **A code change no test covers is refused.** A staged code file (added or
   modified; a deletion is not checked) with no mapped test and no exemption
   is a failure of the gate `tests (selected)`, naming the file and the two
   ways out: map a test to it in `tests.map`, or exempt it in
   `tests.exempt` with a reason. It is checked at a release too, so a release
   cannot carry an uncovered file the ordinary commits never saw.
4. **A person can ask the map.** `rig testmap <path>...` prints each path's
   tests and where each came from (map or reference), or that none covers
   it; `rig testmap --check` lists every code file in the project with no
   test and no exemption, and exits 1 when there is one. The module declares
   itself in the registry (`role: tool`, `fires: commit-l1`).
5. **This repository selects.** `rig.config.json` switches `tests.select`
   on with the values above, `shards` 4, and declares the 9 files the
   references miss, each read against the tests on 2026-12-12:
   - `core/intellirig/remove.py` -> `tests/test_remove.py`;
   - `core/intellirig/promote.py` -> `tests/test_personal.py` (its promote
     tests);
   - `core/intellirig/requirement.py` -> `tests/test_update.py`,
     `tests/test_bootstrap.py`;
   - `core/intellirig/workflow.py` -> `tests/test_bootstrap.py`,
     `tests/test_ci.py`;
   - `core/intellirig/migrations/*` -> `tests/test_migrations.py`;
   - `adapters/claude-code/transcripts.py` -> `core/tests/test_rulings.py`,
     `adapters/claude-code/tests/test_plan_check.py` (`rulings.py` imports it);
   - `adapters/cursor/cursor_guard.py` ->
     `adapters/cursor/tests/test_cursor_guard.py`.
   An entry found not to exercise its file at build time is a finding: a
   test is written for it, or the owner rules an exemption. The root
   `conftest.py` maps to the whole suite. `testmap --check` passes on this
   repository.
6. **The commit hook needs no grep.** `githooks.render` writes the
   personal-setup check with the shell's own reading and matching (a
   `while read` over `rig.config.json` and a `case` on each line), so the
   hook starts nothing but `git` and the interpreter it was given. The
   message a person sees is unchanged. `tests/test_remove.py` is unchanged;
   a new test renders every hook and finds no external command but `git`,
   `rig` and the interpreter, and runs the personal check on a config whose
   `mode` is written with and without a space.
7. **0.18.0, no migration.** An absent `tests` block is `select: false`:
   nothing a project holds moves, and nothing it did not choose is switched
   on. `rig init` and `rig update` do not offer selection in this unit
   (Deliberately not built).

## Do-not-repeat lookup

Run 2026-12-12 with `rig causal_graph --query-files` on
`core/intellirig/gates.py`, `core/intellirig/config.py`,
`core/intellirig/init.py`, `core/intellirig/update.py`,
`core/intellirig/githooks.py`, `core/intellirig/registry.py`,
`rig.config.json`, `rig.config.example.json`, `spec/gates.md`,
`CONTRIBUTING.md`, `README.md`, `BOOTSTRAP.md`, `core/tests/test_gates.py`,
`tests/test_remove.py`, `core/intellirig/plan_gate.py`. It runs again over the
files actually changed, written by `rig lookup --write` into the audit
record at code complete, and every deferral it names gets a row before L1
(`the-path-table-is-checked-against-what-changed`).

Rules returned:
- `a-layout-change-ships-its-migration`: no file moves; an absent block is
  off (decision 7).
- `a-mode-variable-never-reaches-the-suite`: the selected run is detached as
  a release's is (decision 2), and a test proves it.
- `an-asserted-line-moves-with-its-test`: every test asserting the level-1
  output, the gates' list or the hook's text is searched for and changed with
  the code.
- `harness-surface-is-declared`: `core/hooks/fast-gates.txt` does not
  change; the selected run is in the runner, not the manifest.
- `never-truncate-a-gate`: every gate, run and push keeps its whole output.
- `the-catalog-is-rebuilt-after-the-last-edit`: the catalog is rebuilt after
  the last document edit, row marks included.
- `the-documents-are-swept-at-the-end-of-every-unit`: the sweep reads
  `spec/gates.md`, `CONTRIBUTING.md`, `BOOTSTRAP.md` and `README.md`.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`: checked with
  `plan_gate --status`, `acceptance_table --check` and the approval's
  acceptance-reference check before the owner rules.
- `the-rig-checks-itself-before-green`: L3.
- `write-escapes-with-the-file-tool-not-a-heredoc`: code, tests and the
  hook template are written with the file tools.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-13-6 | harness | take (owner) | This unit's subject |
| D-H-10-1 | harness | leave (owner) | Sealed mode is not this unit |
| D-H-10-2 | harness | leave (owner) | Owner-authority signatures are not this unit |
| D-H-10-3 | harness | leave (owner) | Seal commands are not this unit |
| D-H-10-7 | sensitive | leave (owner) | Secrets scanning is not this unit |
| D-H-10-8 | sensitive | leave (owner) | The secrets broker is not this unit |
| D-H-12-1 | harness | leave (owner) | Outside seed sources are not this unit |
| D-H-12-2 | harness | leave (owner) | Project-drafted seeds are not this unit |
| D-H-19-8 | harness | leave (owner) | The register's smaller items are not this unit |
| D-H-19-10 | harness | leave (owner) | The check for `an-asserted-line-moves-with-its-test` is its own work |
| D-H-19-11 | harness | leave (owner) | The plan gate's path comparison at code complete is its own work |
| D-H-20-1 | harness | leave (owner) | Personal mode for Codex and Cursor is not this unit |
| D-H-20-2 | harness | leave (owner) | Backing up a personal setup is not this unit |
| D-H-20-5 | harness | leave (owner) | Hosted coding agents are not this unit |
| D-H-20-6 | harness | leave (owner) | GitLab and Bitbucket are not this unit |
| D-H-20-7 | harness | leave (owner) | Repository shapes are not this unit |
| D-H-22-1 | harness | leave (owner) | Waits on a failure that carries its exit code |
| D-H-22-2 | harness | leave (owner) | Plan status running every approval check is its own fix |
| D-H-22-3 | harness | leave (owner) | The CI judgment's git variables are their own fix |
| D-H-4-3 | decision | leave (owner) | Kept: selection is off until a project sets it (decision 7) |
| D-H-4-4 | fix_tested | leave (owner) | The installer's agent default is not this unit |
| D-H-23-1 | harness | leave (owner) | (Amendment 1) The guard check that holds `never-truncate-a-gate` is its own work; this unit only records the rule's second strike and points it at the deferral |

## Forbidden actions

- No code before approval: `plan-approved-before-code`.
- No `--no-verify`, and no switching the pre-push hook off:
  `never-bypass-a-gate`.
- No gate, run or push piped through `tail`, `head` or a filter:
  `never-truncate-a-gate`.
- No test exemption written to make a commit pass without its reason checked
  in the code.
- No commit and no push without the owner's word.

## Release

0.18.0: `core/intellirig/__init__.py`, `seeds/seed.json`,
`rig.config.example.json` (with the `tests` block documented, `select`
false); the change-log entry; `rig regen`.

## Standing rulings

- `plans-progress-in-sequence`: "plans progress in sequence" (2026-12-09).
  This unit is next in sequence after H-22, placed there by the owner.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `testmap` over a fixture project: a module named dotted, by file name and by `from <package> import`, a declared map entry, an exempt file, a changed test file, a non-code file | each maps to exactly its tests with where each came from; the exempt file and the non-code file need none; an unmapped code file is named | core/tests/test_testmap.py::test_a1_each_file_maps_to_exactly_its_tests and ::test_a1_a_person_can_ask_the_map pass 2026-12-13 (test_testmap.py, 28 passed) |
| A2 | auto | PASS | n/a | in a temporary project with `tests.select` on, commits through the hook: one changing a mapped module whose test passes, while another test in the project fails; one changing an unmapped code file; one changing only a document | the first passes and its output shows `tests (selected)` running only the mapped test; the second is refused naming the file and both ways out; the third runs no tests | core/tests/test_testmap.py::test_a2_* pass 2026-12-13 (7 tests: selected run, failing selected test, uncovered file refused by name, document only, deletion, whole-file shards); the runner in-process, as test_gates does (audit, finding 4) |
| A3 | auto | PASS | n/a | the same project with `tests.select` absent; and a release commit with it on | the ordinary commit runs no tests, as before; the release runs the full suite and still refuses an unmapped code file | core/tests/test_testmap.py::test_a3_with_selection_off_an_ordinary_commit_runs_no_tests and ::test_a3_a_release_runs_no_selection_and_still_refuses_an_uncovered_file pass 2026-12-13 |
| A4 | auto | PASS | n/a | the selected run started with `RIG_CI`, `RIG_FULL` and a commit binding (`GIT_INDEX_FILE`) set | the test it runs sees none of them | core/tests/test_testmap.py::test_a4_the_selected_run_sees_no_mode_variable_and_no_commit_binding passes 2026-12-13 with RIG_CI, RIG_JUDGED_AUTHOR and GIT_INDEX_FILE set; fails when the runs are marked _judged (audit, findings 3, 6) |
| A5 | auto | PASS | n/a | `config.validate` on each malformed `tests` block of decision 1 | each problem is named | core/tests/test_testmap.py::test_a5_a_malformed_tests_block_is_named passes 2026-12-13, nine cases |
| A6 | auto | PASS | n/a | `python core/intellirig testmap --check` on this repository | exit 0: every code file maps to a test or carries an exemption | core/tests/test_testmap.py::test_a6_every_code_file_here_has_a_test_or_an_exemption passes 2026-12-13: testmap --check, 89 code files, none without a test (audit, finding 2) |
| A7 | auto | PASS | n/a | render each hook; run the personal check of the pre-commit hook under `sh` with `rig.config.json` holding `"mode": "personal"` and `"mode":"personal"`, and a team config | no external command but `git`, `rig` and the interpreter; the personal message for both personal configs, the team message for the team one | core/tests/test_testmap.py::test_a7_* pass 2026-12-13 for all three hooks and three configs; the static check fails on the committed hook with grep (audit, findings 5, 6) |
| L1 | local | PASS | this repo | `rig lookup --write` on this unit's audit record over the staged change, every deferral it names having a row, then the release run with the change log staged | every gate and shard passes | release runs over the staged change, drafts held out: 2026-12-13T03:13:08Z started without core on the gates' path (finding 12); 2026-12-13T03:37:12Z as the hook starts it: every gate ok but the plan gate (L1 to L4 open); no uncovered code file; shards 1 and 3 whole, the rest only the plan gate and a catalog staled mid-run (finding 13) (audit, L1) |
| L2 | local | PASS | a temporary clone | a fresh clone with the staged change applied, `rig join`, `rig gates` | every gate passes | 2026-12-13T04:02:16Z fresh clone of eb02a72 with the staged change (20 files): rig join exit 0, two known advisories; every gate ok but the plan gate (L rows open) and test_self_hosted's run of it; no uncovered code file; shards 1 to 3 whole (audit, L2) |
| L3 | local | PASS | this repo | after the last change and the last manual step: `python core/intellirig status` and `memory --health` | every check passes, or each failure is a finding in the audit, fixed or deferred by the owner | accepted by the owner (2026-12-13T14:33:15Z): "L3 accepted", with the canary WARN, D-H-10-5, the two advisories, the bench and the stored results left outside H-23 (audit, L3) |
| L4 | local | PASS | this repo | with the staged change, an ordinary commit's gates (`RIG_FULL` unset) on a change to one module, run as the hook runs them | `tests (selected)` runs that module's tests only, and passes | 2026-12-13 scratch clone with the staged change committed: an ordinary commit changing core/intellirig/units.py ran tests (selected) on core/tests/test_units.py only, which passed (40.1s); surface and plan gate refused for the scratch clone's own reasons (audit, L4) |
| M1 | manual-post-release | PASS | this repo | after the commit, with the owner's word: `git push origin main`, then tier 1 on GitHub | the pre-push check passes, the push lands, and every tier-1 job passes | tier 1 run #19 (49129597263) on 248287c: attempt 1 failed only windows-latest shard 2/4, the dependency sweep gate's process ending with exit 3221225477 (0xC0000005, D-H-22-1) after printing its passing line; the failed job re-run, attempt 2, passed, all 8 jobs green; the owner: "I am ok to accept it as a flaky test for this run" (2026-12-13) |
| M2 | manual-post-release | PASS | this repo | the next nightly run on GitHub after the push | every job passes, macOS included | nightly run 49857828855 on c7621a9, 2026-12-16T17:20:34Z: all 16 jobs passed, the four macos-latest shards among them. It is the first nightly to pass after this unit's push: in run 49168434448 all 16 jobs failed with no failing test in their logs, and runs 49442822127 and 49701459419 failed in macos-latest shard 4 alone, on the test of the guard without the package, which H-26 fixed |

## Post-implementation audit

Record at `docs/records/audits/H-23-audit.md`, from
`seeds/templates/audit-record.md`: the lookup written by `rig lookup
--write`, every rule it surfaces answered; the standard passes; the "Tools
used" table; the documentation sweep (`spec/gates.md` and `CONTRIBUTING.md`
on what an ordinary commit runs, `BOOTSTRAP.md` and `README.md` read; recorded
even when nothing changes); L1 to L4.

## Release runbook

1. `rig regen`; stage the index, the manifest and the graph.
2. With the owner's word: `git push origin main`; the pre-push check judges
   H-23.

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes | |
| P2 | probe | The next nightly run | every job passes, macOS's personal hook test included | |

## Rollout: NONE

## Deliberately not built

- `rig init` and `rig update` offering selection: a project sets the
  `tests` block by hand, as documented in `spec/gates.md` and the example
  config.
- Measured coverage: the owner chose declared and referenced tests.
- References for languages other than Python: a project in another language
  declares its map.
- A time budget: the owner chose none.
- A test for each of the 9 files the references miss, beyond mapping them to
  the tests that already run them.

## Deferred

None yet.

## Recall refresh

Written by `rig memory --refresh` after approval, before code.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-13T14:38:52Z: rules for the plan's work, and every rule tied to one of the 37 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-mode-variable-never-reaches-the-suite | task (rules_for_task over the plan's work) | 73e7e6c3ab6dffa1ae4abc0d06424cacc94dc8ea44eb66a43619a6491721233e |
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | f0289f2e75c931a1f1684b850f917251eccb22a119ee72c6c879edc93985ad74 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| the-rig-checks-itself-before-green | task (rules_for_task over the plan's work) | b45012797f09ef396b5c8fadcef43b7a14a0542dfde73dc126062de83801805b |
| never-truncate-a-gate | task (rules_for_task over the plan's work) | ce79d1fa83d7dc0acbfe8943f9138bb20a27af961cde04d6e0db5713fd1683bd |
| harness-surface-is-declared | task (rules_for_task over the plan's work) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | 112d24f4940695662c2f5882b4abfdb8ff42b6eab09d35b9775493a0353a8d96 |
| the-catalog-is-rebuilt-after-the-last-edit | task (rules_for_task over the plan's work) | 9b5aa3e1c8abf9d79459e14fd65e867ffd9ba79e494d1b4e11c592afe93a1c5b |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 4cdaf16c171a9cd4fb63c12a30bf10e92418f10d179618bddeac391dfcf294bb |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | 8bc891477eb1bf0f0efcfbaa5c50d79ae0a48ba19caa06821c32ccb76e4d06b6 |
| write-escapes-with-the-file-tool-not-a-heredoc | task (rules_for_task over the plan's work) | c5507883ced835ac93423bb9893bb5ea0b8ebf314a6e3f18aa009dd14b1db4f7 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | b345fb96b9b36371b643460de6a0d654337bf1f127ba9778350f585ab431bec0 |
| consult-the-operations-manual-first | file (the lookup, `core/intellirig/githooks.py`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
<!-- refresh:auto:end -->

## Amendment 1: the deferral the second strike plans gets a row

Found after L3, 2026-12-13. The owner ruled finding 10 a strike on
`never-truncate-a-gate`, its second. The rule compiler refuses a rule at its
second strike that is still prose with no check, no plan for one and no
decision. The owner ruled: "defer it as D-H-23-1; story fix is H-24"
(2026-12-13T14:37:49Z). D-H-23-1, recorded on this unit's change-log entry,
names a session-guard check that refuses a gate, a test run, a commit or a
push piped through `head`, `tail` or a success-only filter, and the rule's
overlay points at it with `planned: D-H-23-1`. Because the entry strikes the
rule, the deferral rides along with it, and the plan gate asks for a row.

1. **The row.** D-H-23-1 has a row under `## Deferrals on the path` reading
   `leave (owner)`, with its reason. It is not this unit's work.
2. **Nothing else changes.** No decision, acceptance row or file the product
   ships changes. The `rig story` fix, D-H-19-14, is the next unit, H-24, as
   the owner ruled.
