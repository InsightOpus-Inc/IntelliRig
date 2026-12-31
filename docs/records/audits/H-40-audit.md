---
librarian:
  class: record
  as_of: "2026-12-30"
---
# H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cache stays out of the project, a seed's check a project does not run is not its backlog, the suite runs on the Python that started it, `temp/` is scratch, a commit made again with `git commit --amend` finds its release run, and the oracle tells two units of one day apart: audit

**Date:** 2026-12-30
**Scope:** `docs/records/plans/H-40-plan.md`, approved 2026-12-30T00:03:20Z, its Amendment 1, approved
2026-12-30T01:11:57Z, and its Amendment 2, approved 2026-12-30T02:19:27Z.
**Verdict:** code complete: sections A to H and Amendments 1 and 2 are built, and A1 to A13, L2, L3 and L4
pass. One deferral is taken, D-H-24-1. L1 passes: it is marked from release run 1, in which nothing failed
but the gate that read the row as open and the test of that gate (section I's steps, below). The rows after
the merge, P1 to P4, M1 and M2, are open. At this writing nothing is committed or pushed.

## The owner's rulings during the unit

- 2026-12-28T21:53:19Z: the owner attached the site's handoff of that day and asked for a plan, saying the
  report files were copied to a temp folder that git should ignore. 2026-12-28T21:54:57Z, in a message queued
  while the handoff was being read: the goal of the next phase is to test with coding agents other than
  Claude, Codex first, then Grok Build; the bugs the tests found are to be shortlisted and planned in one unit
  or several (the plan's decision 20). Three drafts were written: the fixes, Codex, Grok Build.
- 2026-12-29T02:40:59Z: "ok resequence h-42 fixes that tests found to go next and bring it up for approval".
  The draft became `docs/records/plans/H-40-plan.md`, brought to `22530d1`; the two older drafts moved up one,
  each with a note in those words (decision 21). The drafts are untracked.
- Before the question of approval was put, the rulings store was read (`rig rule --list`): no question
  waiting, two standing rulings, and none that settles any of O1 to O9. The three consents to publish on
  record each name one version, the last 0.25.6. `acceptance_table --check` read "19 row(s), 0 problem(s)" and
  `plan_gate --status` named only the empty approval block
  (`the-plan-is-in-its-gate-form-before-the-owner-rules`).
- 2026-12-30T00:03:20Z: "yes I approve H-40 as written with recommended options for O1-O9." Sealed to
  `517374ae5092`; no deferral taken, 46 left. The recall refresh wrote 23 rules into the plan at 00:03:44Z.
- After Amendment 1 was written into the plan, the owner's next message was "continue". It names no amendment
  and was not read as a ruling on one (`never-assume-an-approval`). The work that does not depend on the
  ruling went on: the records, the reproductions on the final tree, the sweep.
- 2026-12-30T01:11:57Z, after the amendment was put with its two items, its one row and the course it does
  not take: "ok i approve amendment 1". The whole suite was running then, so the words were recorded once it
  had finished and nothing was edited under it. Before the recording, `acceptance_table --check` read "20
  row(s), 0 problem(s)" and `plan_gate --status` named the missing ruling and row A11 alone; sealed to
  `088a16c7d4f1`, after which `plan_gate --status` reads "approved".
- With the unit code complete, the owner was asked for two things in one question: a waiver of the one oracle
  finding past its deadline, as given at H-39's commit, and the word to commit. The owner asked first "what is
  D-H-24-1", and was told the deferral, the finding, why H-23's plan cannot be given a row now, and the two
  ways past it: a waiver in words at each commit, or `oracles --acknowledge` once.
- 2026-12-30T02:06:54Z: "lets not waive D-H-24-1. lets include it in this plan as a deferral pickup". No
  waiver was given and no commit was made. The requirement arrived after approval, so it was written as
  Amendment 2 and nothing was built for it (`a-requirement-added-after-approval-is-an-amendment`).
- 2026-12-30T02:19:27Z, after Amendment 2 was put with its two decisions, O10 and O11, and the courses it does
  not take: "I approve Amendment 2 of H-40 as written, with the recommended answers to O10 and O11". Before
  the recording, `acceptance_table --check` read "23 row(s), 0 problem(s)" and `plan_gate --status` named the
  missing ruling and the rows A12, A13 and L4 alone; sealed to `d145ddb6d94d`, after which it reads
  "approved". The ruling records D-H-24-1 as taken and D-H-19-4, D-H-19-8 and D-H-19-9 as left.

- 2026-12-30T03:27:58Z: "proceed with commit." The commit was `edabc9d`, by release run 2 (L1, steps 9 to
  11). 2026-12-30T05:49:52Z, asked whether to push the branch and open the pull request: "go ahead". Pull
  request #13 was opened against `main`.
- The pull request's tier-1 run passed with one macOS shard past two thirds of its limit (L1, step 13). The
  owner was given three courses: an amendment splitting macOS into five shards, fewer tests on macOS, or the
  merge as it stood with the finding recorded. 2026-12-30T07:28:21Z: "yes split macos to more shards". It
  arrived after approval and after the commit, so it was written as Amendment 3 and nothing was built for it.
- 2026-12-30T15:20:13Z, after Amendment 3 was put with its three decisions, O12 to O14, and the question of
  setting the branch back: "yes I approve Amendment 3 of H-40 as written, with the recommended answers to
  O12, O13 and O14, and to set  branch h-40 back to commit 22530d1 with all of H-40 kept staged so it can be
  built". Before the recording, `acceptance_table --check` read "25 row(s), 0 problem(s)" and
  `approve --show` named the missing ruling and the rows A14 and A15 alone; `plan_gate --status` read "0
  open plan(s)", the plan being closed by `edabc9d`. Sealed to `50c24c7e80b5`. The ruling records D-H-38-3
  as taken and D-H-30-4, D-H-31-3 and D-H-38-1 as left.

Three rulings were asked for during the unit: Amendments 1, 2 and 3, below. Nothing was committed or pushed
without the owner's word.

## Amendment 1, as put to the owner and as built

Two statements of the approved plan do not match the code. Both were found on 2026-12-30 while section C was
built, by the search `signature-sweep-resolves-aliases` asks for: every read of `occurrences` and of
`refused` in the shipped code, and every caller of the rule check, by import.

- **An eleventh reader.** Section C and decision 6 count ten places that take a date from a rule's strikes.
  `core/intellirig/causal_graph.py:146` is an eleventh: it gives the causal graph's rule node its `refused`
  list with `str(d)[:10]`, on the line after `:144`, which the plan lists. Four other places read the lists
  and take no date from an item: `oracles.py:90` counts, `scorecard.py:559` reads the graph's node,
  `rules.merge` and `seeds.py:698-711` move the lists whole.
- **Which check refuses.** Section C says `rig memory --write`, `rig memory --check` and the compiler's lint
  refuse a rule whose strike is not a date. `rules.check` is called by `compiler.check` (`compiler.py:290`),
  `verify.py:109` and `contribute.py:213`, and by no line of `memory.py`, at `22530d1` or after. Row L3
  expects "the rule refused" of a case whose steps name `rig memory --write`.

Nothing was changed for either. The amendment was written into the plan in its gate form (the section, row
A11 marked `(Amendment 1)`), `acceptance_table --check` read "20 row(s), 0 problem(s)", and
`plan_gate --status` names the missing ruling and row A11 as added after the last ruling. It asks that line
146 call the function, that the refusing check be read as `rig compiler --check` with `rig verify` and
`rig contribute`, that L3's "the rule refused" be read so, and for one row. It names two courses it does not
take: `rig memory` asking the rule check too, and line 146 left as it is.

Until the ruling, ten readers called `rules.dates`, line 146 was as at `22530d1`, and `memory.py` was
unchanged. The whole suite was run in that state (L1, step 8).

Built after the owner's approval, and not before:

- `core/intellirig/causal_graph.py`: the rule node's `refused` is `rules.dates` of the rule's list, sorted, as
  its `strikes` are. The key is there only when a day is left, as the comment above it and
  `spec/causal-grammar.md`, item 15a, already say: a rule whose only refused item is no date gets no key, where
  the old line gave it the item's first ten characters.
- `core/tests/test_compiler.py`: one test, A11, over four rules: one whose `refused` holds a date, a quoted
  date, a timestamp and a mapping; one of dates alone, whose node is compared with what the old reading of each
  item gives; one whose only refused item is a mapping; and one with no list.
- This repository's stored graph is the same under the new reader: `causal_graph --check` reads "current: 81
  entries" with the line changed and the store as it was built before.
- `memory.py` is not changed, by item 2. `BOOTSTRAP.md`'s note and the runbook already named
  `rig compiler --check` as the check that refuses.
- No document changed for it: `spec/rule-format.md` says "one function gives a reader a list's days", which
  now holds of every reader.

A11 was run on both trees on 2026-12-30: on the tree of `22530d1` with this test file over it, at 01:40:31Z, it
fails, the node's `refused` holding `{'date': '` as a fourth item; on the unit's tree it passes.

## Amendment 2, as put to the owner and as built

The owner's instruction was to take D-H-24-1 in this unit and not to waive the oracle finding that names it.
Read against the code on 2026-12-30, before anything was written, that is two things under one id.

- **The deferral** (2026-12-13, H-24, decision 7 of its plan). `test_runs.staged_change` reads the parent as
  `HEAD` and the change as what is staged over it. In `git commit --amend`, `HEAD` is the commit being
  replaced, and `test_runs.commit_change` reads the commit that is made by its real parent, so
  `test_runs.verdict` found no line for it.
- **What a hook can know.** Git's page on hooks, read from the copy installed with git 2.46.2 and not from
  memory or an experiment (`read-the-documentation-before-concluding`): `pre-commit` "takes no parameters";
  `prepare-commit-msg` is given `commit` and an object name for `-c`, `-C` and `--amend` alike; `post-rewrite`
  names an amend after the commit is made. Nothing tells the run the real parent, so the amendment does not
  try to learn it: the line names what was tested in a form that does not depend on the parent.
- **The oracle finding** (`f089dc2dfc188bba`). `oracles.missed_pickup` held D-H-24-1 against H-23 because it
  compared the day a deferral was declared with the day the unit closed. H-23 and H-24 are both dated
  2026-12-13; H-24 declares the deferral and is the later entry. The deferral did not exist when H-23 closed.
- **Tried on a copy before the amendment was written** (`never-test-a-tool-against-a-real-record`): a
  throwaway clone holding the unit's staged tree, its index the same tree as this repository's
  (`13d1a73694cf`). There, with `resolves:D-H-24-1` added to H-40's entry and nothing else, the finding stays;
  with the declaration read by the log's order it goes and no other finding changes; with the resolution read
  by the log's order as well, nothing changes further. So taking the deferral alone would have left the
  release check failing, which is why the amendment holds both.

The amendment was put in its gate form (`the-plan-is-in-its-gate-form-before-the-owner-rules`): the section,
D-H-24-1 under "Deferrals taken" and as a `take (owner)` row, three `leave (owner)` rows for the open
deferrals on `core/intellirig/oracles.py`, and three acceptance rows marked `(Amendment 2)`. The approval's
seal held: `rig approve --show` listed every approved section as sealed and Amendment 2 as "NO RULING", and
exited 1 for that, which is this unit's own section B at work.

Built after the owner's approval, and not before:

- `core/intellirig/test_runs.py`: `staged_content` and `commit_content`, one function behind both, give a hash
  of each file's mode, object and path, from `git ls-files -s -z` for what is staged and `git ls-tree -r -z`
  for a commit, with the test-run log left out. `release_line` writes it as `content`. `verdict` finds a line
  by the commit's hash, by its change and parent, or, for a release line that names one, by its content.
  `describe` names the content of a line that has one. `parent` and `change` are as they were.
- `core/intellirig/oracles.py`: `missed_pickup` reads the log's order, `(date, -line)`, as the graph's build
  and `_deferral_texts` of the same file already do, and skips a deferral whose declaring entry is later than
  the unit's. Where either entry is not found in the log it compares days, as before. The resolution's
  comparison is unchanged.
- `core/intellirig/gates.py` is not changed, so none of the seven open deferrals on it is on this unit's path.
- `tests/test_test_runs.py`, A12: through the installed commit hook in a throwaway project, a commit under a
  release run, made again with `git commit --amend` with a file added and then with the message alone; a
  commit no release run passed over; and a line with no `content`.
- `core/tests/test_self_eval.py`, A13: two units of one day in both orders, and a day apart in both orders.
- Documents: `spec/gates.md`, item 18; `spec/self-evaluation.md`, the oracle's row; `BOOTSTRAP.md`'s note on
  the version; the module's own description. The entry gains `resolves:D-H-24-1`, five files and its words;
  the runbook's "What ships" gains two items.

| row | the tests | before, at `22530d1` | after, on the unit's tree |
|---|---|---|---|
| A12 | `tests/test_test_runs.py`, one test | 2026-12-30, 02:22:13Z to 02:23:03Z, on the tree of `22530d1` with this test file over it: fails where the defect is, `test_runs.verdict` of the commit made again is `None` | 02:23:42Z to 02:25:03Z, the two tests alone: 2 passed; then the file whole, below |
| A13 | `core/tests/test_self_eval.py`, one test | the same run: fails, one finding, "D-8-1 was open on src/a.py when 2026-03-10 Unit 7 closed", for a deferral the later entry of that day declared | the same runs |

A12's first form asserted the line's `content` before it asked for the verdict, so on the old tree it failed
on a missing key and showed nothing of the defect (02:21:11Z). One assertion was moved, and the run above is
of the test as it stands (finding 13).

After, the files that cover the two modules and the readers of the log, each run whole in one process,
02:26:19Z to 02:38:54Z, exit 0: `tests/test_test_runs.py`, `core/tests/test_self_eval.py`,
`tests/test_release_runs.py`, `core/tests/test_surface_registry.py`, `core/tests/test_story.py` and
`core/tests/test_status.py`, 131 passed in 754.44s. `rig testmap --check` after it: 95 code files, none
without a test or an exemption.

**L4, the first half,** 2026-12-30T02:39:30Z: a second throwaway clone, holding the fifty-two staged files of
the built tree (its index the same tree as this repository's, `fe6d04973dd5`), and `python core/intellirig
oracles` there, compared line for line with the list taken in the first clone before the build. Before: five
findings, the fifth "D-H-24-1 was open [...] when 2026-12-13 H-23 [...] closed". After: four, the same four,
and no finding that names D-H-24-1. The four are three of `duty_vs_artifact`, from 2026-11-30, and one of
`missed_pickup`, D-H-11-2 against H-19; in this repository each is acknowledged or inside its deadline, and
none is this unit's. The second half, the deadline check in this repository, is under L1, step 8.

## Amendment 3, as put to the owner and as built

Written into the plan on 2026-12-30 after the pull request's tier-1 run, and put to the owner before anything
of it was built. The plan's section holds the finding, the measure and the twelve items; this is what was
read to write it and what was built.

**What was read.**

- **Run 52695531213** over `edabc9d`, 2026-12-30, 06:33:02Z to 06:54:10Z: passed, 37 of 37 jobs. Recorded
  with `python tests/live/run_log.py tier1 52695531213`, which printed: "past two thirds of its limit:
  macos-latest py3.x shard 1/4 took 20m53s, and the mark is 20m00s of 30 minutes". The four macOS shards took
  20m53s, 16m00s, 19m36s and 16m42s; on H-39's pull request, over `bca8316`, 18.3, 14.9, 18.6 and 15.2
  minutes; on `aad397b`, the slowest 17.4.
- **The lookup on the files the amendment changes** (`causal_graph --query-files`, each path asked): the
  workflow file holds four open deferrals, D-H-30-4, D-H-31-3, D-H-38-1 and D-H-38-3; `CONTRIBUTING.md` holds
  D-H-29-8, which has its row; `tests/test_publish.py`, `tests/live/test_release_check_offline.py`, the rule's
  file and `adapters/claude-code/tests/test_plan_check.py` returned none.
- **GitHub's limits page** (`docs.github.com/en/actions/reference/limits`), through a fetch agent, so at
  second hand: Team, 60 jobs at once and 5 on macOS; a job at a limit is cancelled unless stated otherwise;
  nothing on whether a macOS job past the five waits. H-38 read the same on 2026-12-26.
- **How H-35 and H-38 met an amendment after the commit:** each plan was closed by its commit, and each was
  folded into one commit and force-pushed on the owner's word (H-38's audit, steps 15 and 16, as of
  2026-12-26). Read before anything was tried.

**The measure,** as H-38's section D: a script, a file, linted before it ran, makes a throwaway clone at
`edabc9d` and runs the whole suite there once in four shards with every test's seconds printed, 2026-12-30,
07:29:48Z to 08:12:47Z: 948 passed; 887 passed and 1 failed; 932 passed and 1 skipped; 923 passed. A second
script, a file, sums the seconds by `conftest.shard_of`'s one line: 3,328 tests with a line, 157m06s in all.

| shards | each | heaviest | of the heaviest of four |
|---|---|---|---|
| 4 | 42m48s, 34m25s, 42m33s, 37m18s | 42m48s | 1.000 |
| 5 | 30m05s, 29m27s, 32m04s, 35m03s, 30m26s | 35m03s | 0.819 |
| 6 | 23m33s, 25m40s, 28m12s, 23m54s, 33m35s, 22m09s | 33m35s | 0.785 |
| 8 | 17m35s, 15m23s, 19m10s, 17m08s, 25m13s, 19m02s, 23m23s, 20m10s | 25m13s | 0.589 |

The twenty slowest, in seconds, with the shard of four and of five each falls in: 176.6
`tests/live/test_agent_offline.py::test_the_unprompted_fixtures_stand_in_a_project_set_up_from_source` (1/4,
4/5); 162.4, 126.5, 108.0, 101.7, 99.5, 98.8, 96.9, 90.3, 89.9, 85.3, 82.5, 82.1, 81.2 and 81.0, fourteen
tests of `tests/test_ci.py`; 129.5 `core/tests/test_story.py::test_a3_the_story_here_counts_what_the_history_holds`;
125.4 `tests/test_seeds.py::test_adopt_keep_and_decline_answer_a_repeat`; 100.4
`tests/test_sessions_commit.py::test_h29_a12_a_commit_that_closes_a_unit_says_so_once_and_marks_the_session`;
94.8 `tests/live/test_agent_offline.py::test_h38_the_plan_a_fixture_writes_states_its_change_and_a04_counts_the_edit_alone`;
and 88.8, this unit's own test of row A12 (1/4, 2/5). The ratio is of two sums on one machine; what five
shards take on GitHub's macOS runners is P1's to read.

**The test that failed once in the measure:**
`test_h39_a6_an_approval_sent_while_the_agent_worked_is_named_as_a_queued_message[attachment]`, the guard
allowing where a refusal is expected. Read from the code and not reproduced: the fixture named the session
`s1`, the process id and the folder name; the guard caches an approval it has proven under the session's name
in the machine's temporary folder; the test ends by proving one. The folder held thirty-eight cache files
whose names begin as this test's do, among 95,745 (finding 15).

**As built, 2026-12-30,** after the owner's word of 15:20:13Z. `git reset --soft` set `h-40` to `22530d1`;
the index then held the tree of `edabc9d`, compared with `git diff --cached edabc9d`: no difference; and
`plan_gate --status` read "1 open plan(s)".

- `.github/workflows/tests.yml`: `suite-macos` has `shard: [1, 2, 3, 4, 5]`, `RIG_SHARD` and the job's name
  divided by 5, and the opening comment says five and why. No other line of the file changes.
- `tests/test_publish.py`: the count asserted for macOS is five.
- `CONTRIBUTING.md`: tier 1's row and the paragraph on how CI starts the suite name macOS's five.
- The rule's file: `occurrences` gains 2026-12-30 and its Why the occurrence. A sentence first added under
  How to apply was taken out again before anything ran: the amendment names the occurrence and the Why alone
  (finding 16).
- `adapters/claude-code/tests/test_plan_check.py`: a function, `session_mark`, gives what a test's session
  names end in, with a part that is new at every call; the fixture asks it once, so a session keeps one name
  through a test.

| row | the tests | before | after |
|---|---|---|---|
| A14 | `tests/test_publish.py`, the test of the wiring | 15:21:38Z to 15:22:22Z, the assertion changed and the workflow as it was: fails, `assert 4 == 5` | 15:23:09Z to 15:23:55Z, the three files whole, exit 0, 74 passed; the test of `tests/live/test_release_check_offline.py` that the workflow as it stands gives every job a limit passes over 38 names |
| A15 | `adapters/claude-code/tests/test_plan_check.py`, one test | the same run, the fixture as it was: fails where the defect is, the name sent equal to the session, the process id and the folder name | the same run of the three files |

A15's test replaces the program the fixture starts with one that records the session name it was sent, so it
reads what the guard would have been given; on the old fixture it fails on the name and not on a missing
function.

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| the `rig-graph` server (`check_freshness`, `query_files`, `rules_for_task`) | current at the plan-time lookup, 2026-12-28 and 2026-12-29, generation `e507ef470491`, canary read back; stale once this unit's entry was written, rebuilt by `rig regen` (L1) | the plan-time do-not-repeat lookup over 48 paths | |
| `rig lookup --write` | ran | the lookup at code complete, below | |
| the dependency sweep (OSV) | available | the pinned lines, below | |
| Docker 29.10.1 on this machine | available | L2: five images made from built wheels, named `intellirig-h40-l2:<label>`, left for a person to remove | |
| a reader sent to the vendor's documentation | one page read at second hand on 2026-12-28 (Grok Build's hooks, for O1); uv's pages could not confirm how an environment made by `uv venv` is given `pip` | what O1's cost says of another agent's field names; `CONTRIBUTING.md`'s row for `pip` | |
| ShellCheck on this machine | available | `rig script_check` on the three scripts of L2 and L3, each "no finding" before it ran | |

No session of Codex, Grok Build or any other agent was started. No run was started on GitHub, and no setting
of the repository, of PyPI or of TestPyPI was changed. The site's repository was not read or edited from
here. Neither report archive was unpacked inside this repository: both were read in the session's scratch
folder, with Python started isolated.

### The dependency scan

`docs/records/supply-chain/sweep-2026-12-30.json`, 2026-12-30T00:03:57Z, by the built-in lookup (the OSV API)
over the pinned lines of `requirements-harness.txt` and `core/requirements.txt`: 2 lockfiles, 3 package
versions, no finding. One line of `core/requirements.txt` is a range and has no version to look up, as
before. Run after the approval and before any code changed (`scan-what-ships-at-the-start`).

### Do-not-repeat lookup: every file this unit changed

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-30T15:27:46Z, over 68 paths changed since `bca831696de9`, the last commit that changed a log.

```
.github/workflows/tests.yml:
  [OPEN ] D-H-30-4 blocked_by:owner cat:harness (declared 2026-12-20)
  [OPEN ] D-H-31-3 blocked_by:owner cat:harness (declared 2026-12-21)
  [OPEN ] D-H-38-1 blocked_by:owner cat:harness (declared 2026-12-25)
  [OPEN ] D-H-40-3 blocked_by:owner cat:harness (declared 2026-12-30)
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
.gitignore:
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
BOOTSTRAP.md:
  [OPEN ] D-H-39-5 blocked_by:owner cat:harness (declared 2026-12-28)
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
CONTRIBUTING.md:
  [OPEN ] D-H-29-8 blocked_by:owner cat:harness (declared 2026-12-19)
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-24 incident: H-36: Tier 3 calls a session over its limit only when Claude Code stopped it, a11, a10 and a04 get the turns their right paths take, a13's late step has a unit 
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
README.md:
  [OPEN ] D-H-39-5 blocked_by:owner cat:harness (declared 2026-12-28)
  [OPEN ] D-H-39-7 blocked_by:owner cat:harness (declared 2026-12-28)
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/README.md:
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [OPEN ] D-H-29-4 blocked_by:owner cat:harness (declared 2026-12-19)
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/tests/test_guard.py:
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-10 owner: H-19: The originating harness's generic lessons ship as seed rules, this repository's generic rules ship with them, a project may take a data-classification tem
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/claude-code/tests/test_plan_check.py:
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/codex/README.md:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/codex/codex_guard.py:
  [OPEN ] D-H-10-10 blocked_by:owner cat:harness (declared 2026-12-01)
  [OPEN ] D-H-16-2 blocked_by:owner cat:harness (declared 2026-12-09)
  [OPEN ] D-H-17-1 blocked_by:vendor cat:harness (declared 2026-12-09)
  [OPEN ] D-H-20-1 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-26-2 blocked_by:owner cat:harness (declared 2026-12-15)
  [OPEN ] D-H-27-6 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-4-21 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-9 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/codex/tests/test_codex_guard.py:
  [ENTRY] 2026-11-29 incident: The suite runs under older pytest
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/cursor/cursor_guard.py:
  [OPEN ] D-H-10-10 blocked_by:owner cat:harness (declared 2026-12-01)
  [OPEN ] D-H-13-2 blocked_by:vendor cat:harness (declared 2026-12-07)
  [OPEN ] D-H-16-2 blocked_by:owner cat:harness (declared 2026-12-09)
  [OPEN ] D-H-17-1 blocked_by:vendor cat:harness (declared 2026-12-09)
  [OPEN ] D-H-20-1 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-26-3 blocked_by:vendor cat:harness (declared 2026-12-15)
  [OPEN ] D-H-27-6 blocked_by:owner cat:harness (declared 2026-12-16)
  [OPEN ] D-H-4-21 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-22 blocked_by:vendor cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-9 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
adapters/cursor/tests/test_cursor_guard.py:
  [ENTRY] 2026-11-29 incident: The suite runs under older pytest
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
conftest.py:
  [OPEN ] D-H-40-4 blocked_by:owner cat:harness (declared 2026-12-30)
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/approve.py:
  [OPEN ] D-H-10-2 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/approve.py)
  [OPEN ] D-H-10-9 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/approve.py)
  [OPEN ] D-H-12-4 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-20-3 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-20-4 blocked_by:owner cat:harness (declared 2026-12-11)
  [OPEN ] D-H-22-2 blocked_by:owner cat:harness (declared 2026-12-12)
  [OPEN ] D-H-30-3 blocked_by:owner cat:harness (declared 2026-12-20)
  [OPEN ] D-H-31-5 blocked_by:owner cat:harness (declared 2026-12-21)
  [OPEN ] D-H-35-3 blocked_by:owner cat:sensitive (declared 2026-12-23)
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling (as core/rig/approve.py)
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say (as core/rig/approve.py)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent (as core/rig/approve.py)
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it (as core/rig/approve.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/causal_graph.py:
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/causal_graph.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/causal_lint.py:
  [ENTRY] 2026-11-29 incident: A plan named in prose is not closed, and the lint now says so (as core/rig/causal_lint.py)
  [ENTRY] 2026-11-30 audit: A rule retired by ruling may still be named by the entries that struck it (as core/rig/causal_lint.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/commit_msg.py:
  [OPEN ] D-H-24-2 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as core/rig/commit_msg.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/compiler.py:
  [OPEN ] D-H-10-6 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/compiler.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/guard.py:
  [OPEN ] D-H-40-2 blocked_by:owner cat:harness (declared 2026-12-30)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/oracles.py:
  [OPEN ] D-H-19-4 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-19-8 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-19-9 blocked_by:owner cat:harness (declared 2026-12-10)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/receipts.py:
  [ENTRY] 2026-11-29 incident: A finished unit of work is closed before the next is committed (as core/rig/receipts.py)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent (as core/rig/receipts.py)
  [ENTRY] 2026-11-30 owner: Receipts show every recorded mistake, not only the owner's corrections (as core/rig/receipts.py)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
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
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/seeds.py:
  [OPEN ] D-H-28-21 blocked_by:owner cat:fix_tested (declared 2026-12-18)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/skills.py:
  [OPEN ] D-H-25-1 blocked_by:owner cat:harness (declared 2026-12-14)
  [OPEN ] D-H-25-2 blocked_by:owner cat:harness (declared 2026-12-14)
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
core/intellirig/story.py:
  [OPEN ] D-H-12-5 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-29-1 blocked_by:owner cat:harness (declared 2026-12-19)
  [OPEN ] D-H-29-7 blocked_by:owner cat:harness (declared 2026-12-19)
  [OPEN ] D-H-39-4 blocked_by:owner cat:harness (declared 2026-12-28)
  [OPEN ] D-H-4-1 blocked_by:owner cat:fix_visual (declared 2026-11-30) (as core/rig/story.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as core/rig/story.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/test_runs.py:
  [OPEN ] D-H-24-2 blocked_by:owner cat:harness (declared 2026-12-13)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_approve.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_compiler.py:
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
core/tests/test_resolve_refs.py:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_seed_rules.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-16 incident: H-27: Every shell and PowerShell script is checked before it runs and before it is committed: a delete an empty variable could aim at the root of the disk is re
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_self_eval.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_skills.py:
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_story.py:
  [ENTRY] 2026-12-13 owner: H-24: The story counts every rule this project learned and every one it turned into a check, the sweep gate stops loading the network for a check, the Windows c
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-39-audit.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-40-audit.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/handoff-2026-12-28-0.25.6-published.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/handoff-2026-12-28-outside-test-reports.md (created):
  [OPEN ] D-H-40-1 blocked_by:owner cat:decision (declared 2026-12-30)
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
docs/records/plans/H-39-plan.md: none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-40-plan.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-41-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-42-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-43-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/plans/drafts/H-44-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-39-runbook.md: none (no entry, open deferral or rule has touched this file)
docs/records/runbooks/H-40-runbook.md (created): none (no entry, open deferral or rule has touched this file)
docs/records/supply-chain/sweep-2026-12-30.json (created):
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rig/records/rulings.json:
  [ENTRY] 2026-12-22 owner: H-32: Tier 2 names the fork account, so its fork scenario can run against private demo repositories
rig/records/sessions.jsonl: none (no entry, open deferral or rule has touched this file)
rig/records/test-runs.jsonl:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/a-ci-job-keeps-a-margin-under-its-limit.md:
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-23 incident: H-34: The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed, and tier 2's runner plays the fork, the App, the direct push and t
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] consult-the-operations-manual-first (1 strikes, prose): Before improvising an operational command, read the project's operations manual; do not reverse-engineer the invocation from a script
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/judgment-compiler.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-22 owner: H-33: Tier 2's runner keeps up with the gates it plays, and `rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1)
  [ENTRY] 2026-12-28 incident: H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/rule-format.md:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/self-evaluation.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: Receipts show every recorded mistake, not only the owner's corrections
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-15 owner: H-26: The rig records which model did the work and charts what each one costs in judgment, and the guard's fallback reads a personal setup with the shell alone 
  [ENTRY] 2026-12-18 owner: H-28: The documents say what IntelliRig ships, a release that changes code no document describes is refused, and the guard refuses a person-only rig command how
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_publish.py:
  [ENTRY] 2026-12-21 owner: H-31: A version tag the owner pushes and approves puts IntelliRig on PyPI with its provenance, and nothing reaches main except through a pull request that passe
  [ENTRY] 2026-12-23 incident: H-35: A session ends when IntelliRig is not installed, tier 3 lets an agent run `rig`, the commit hook judges what a commit holds, and a repository bootstrapped
  [ENTRY] 2026-12-24 incident: H-37: The dependency sweep pins only the lockfiles git tracks and names any other it finds, the publish check reads a change-log title whole and past an entry w
  [ENTRY] 2026-12-25 incident: H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-records-commit-is-a-tested-commit (2 strikes, prose): Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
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
  [ENTRY] 2026-12-19 owner: H-29: The story page folds a rule's refused attempts into one step, a commit that closes a unit says to start a new session, and the next plan in that session i
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-change-the-guard-judges-by-leaves-every-repair-open (3 strikes, hook): Before changing anything the session guard reads to decide (its own code, the config, the surface, a plan's approval), check that the change leaves at least one tool able to repair it, or the session 
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-destructive-fixture-runs-first-where-nothing-can-be-lost (1 strikes, prose): Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] a-requirement-added-after-approval-is-an-amendment (1 strikes, gate): A requirement that arrives while an approved plan is being built is written as a numbered amendment and approved or deferred by the owner before it is built; the approved text is never edited to fit i
  [RULE ] a-test-never-imports-from-conftest (2 strikes, test): A test file never imports from conftest; a name it needs is defined in the file or in an importable module, because with several conftest files in one run the module called conftest is whichever loade
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] derive-conventions-from-the-corpus (4 strikes, prose): An artifact's location, class, name and internal format are facts about the existing corpus, never choices made fresh; look at the previous instances before writing a new one
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
  [RULE ] look-up-a-record-by-the-name-its-writer-gave-it (2 strikes, test): Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] scan-what-ships-at-the-start (1 strikes, prose): Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (5 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_suite_environment.py:
  [OPEN ] D-H-25-7 blocked_by:owner cat:harness (declared 2026-12-14)
  [ENTRY] 2026-12-11 incident: H-21: IntelliRig's own mode variables never reach a test suite, so a commit judged by `rig gates --ci` or with `RIG_FULL` set is judged as its own release run j
  [ENTRY] 2026-12-12 incident: H-22: The test suite runs git with a neutral global configuration, so a developer's own settings never hide a failure CI finds, and a failing gate names how its
  [ENTRY] 2026-12-14 owner: H-25: People in every role ask the codebase through Claude in Slack, each answer leads with what that role acts on, and their rulings, given as GitHub reviews, 
  [ENTRY] 2026-12-20 incident: H-30: The script check's time is the project's to set, and an update checks before it writes, sets work in progress aside only when asked, can be undone, and ma
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] a-mode-variable-never-reaches-the-suite (3 strikes, test): Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, R
  [RULE ] a-one-off-script-is-a-file (4 strikes, prose): A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never writt
  [RULE ] an-asserted-line-moves-with-its-test (5 strikes, prose): A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
  [RULE ] never-truncate-a-gate (5 strikes, prose): Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report
  [RULE ] normalise-before-converting-a-fixture (2 strikes, prose): A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
  [RULE ] plan-vetted-against-the-codebase (4 strikes, prose): Every implementation plan is checked against the actual code before review: real file and line references, real signatures, existing patterns reused instead of new ones invented
  [RULE ] the-catalog-is-rebuilt-after-the-last-edit (4 strikes, gate): Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a c
  [RULE ] the-documents-are-swept-at-the-end-of-every-unit (2 strikes, gate): At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (22 strikes, hook): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_test_runs.py:
  [ENTRY] 2026-12-11 incident: H-20: One member can use IntelliRig in their own clone without touching the team's repository, an agent never commits or pushes on its own, once adopted the har
  [ENTRY] 2026-12-30 incident: H-40: A hook call that names no tool is refused, `rig approve --show` fails when it names a problem, a strike is a date or the rule is refused, the guard's cach
  [RULE ] a-ci-job-keeps-a-margin-under-its-limit (4 strikes, test): Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on
  [RULE ] harness-surface-is-declared (1 strikes, prose): The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only wi
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `a-ci-job-keeps-a-margin-under-its-limit` | The pull request's tier-1 run was recorded with the tool that reads every job's time, and it named one macOS shard of four at 20m53s. The unit that saw it splits the job before it merges: Amendment 3, macOS in five shards, chosen from a measure of every test's seconds on one machine, with the limit left at 30 minutes. The rule's file gains the occurrence (finding 16); what five shards take is P1's to read |
| `a-records-commit-is-a-tested-commit` | Not reached: the records commit follows the publication. The runbook's step 8 names it |
| `derive-conventions-from-the-corpus` | The audit, the runbook and the entry follow H-39's, section for section; the handoff sits beside the eleven others in `docs/records/`; the scan's record is named as the earlier ones are |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | Before the approval: 19 rows, no problem, and `plan_gate --status` naming only the empty approval block. Before Amendment 1 is put: 20 rows, no problem, row A11 marked `(Amendment 1)`, and `plan_gate --status` naming the missing ruling and that row. Before Amendments 2 and 3 were put, the same: 23 rows and then 25, no problem, each new row marked with its amendment, each deferral row one id with `take (owner)` or `leave (owner)`, and the missing ruling and its rows the only thing named |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Test code and rule text that hold escapes were written with the file tool. Twice an inline form was tried and the guard refused it, and once, before the approval, a script with escapes went to the scratchpad through a heredoc: finding 9 |
| `a-change-the-guard-judges-by-leaves-every-repair-open` | The guard of this repository runs from source, so each edit of `rig_guard.py` left it importable and the session's next call was the proof. A halt on input with no tool cannot lock this session, whose calls always name one. The repair if it had: `git checkout` of the file in a terminal, which no guard judges. One departure, under "Standard passes" and finding 9: three edits were held back while their callers' edits ran |
| `a-destructive-fixture-runs-first-where-nothing-can-be-lost` | No test of this unit writes a destructive script and `script_check.py` is not changed. The scripts of L2 and L3 delete nothing: each makes one new folder and refuses a label whose folder is there. L2's guard runs in a container |
| `a-layout-change-ships-its-migration` | Nothing a project holds moves or changes shape, so no migration (decision 15). The cache folder is the guard's own and may be deleted at any time. What a project may newly be refused is said in `BOOTSTRAP.md`'s note on the version |
| `a-one-off-script-is-a-file` | The scripts of L2 and L3 and the read-only helpers are files in the scratchpad. Not held twice: finding 9 |
| `a-requirement-added-after-approval-is-an-amendment` | The two statements of the plan that the code contradicts were written as Amendment 1, in its gate form, before anything was built for either, and built after the owner approved it; the approved text is not edited. The owner's instruction to take D-H-24-1, given when the unit was code complete, was written as Amendment 2 in the same way, with its deferral rows and its three acceptance rows, and built after its approval. The owner's word to split the macOS shards, given after the commit and the pull request, was written as Amendment 3 with its four deferral rows and two acceptance rows, and built after its approval and the branch set back on the same word. One document edit outside the plan's list was taken back out, because its file carries an open deferral the plan has no row for (L1, step 6) |
| `an-asserted-line-moves-with-its-test` | Every sentence this unit changes or adds was searched for in `core`, `adapters`, `packs` and `tests`: "Standard passes". No test of an earlier unit asserts a line that changed, until Amendment 3: the count of macOS shards is asserted by `tests/test_publish.py`, and the assertion moved with the workflow in the same commit (A14) |
| `harness-surface-is-declared` | No file of this repository's own surface changes: no agent setting, hook, git hook or server registration. `rig surface` is among L1's checks |
| `never-truncate-a-gate` | Each gate, check and test run recorded here was read whole. Runs whose output is long were written to a file in the scratchpad with the exit code appended, and the file read whole |
| `normalise-before-converting-a-fixture` | The cache's test resolves the temporary folder and the folder it expects before comparing them, as the guard resolves both; A9's probe compares the two folders with `os.path.samefile`, since PATH may hold a folder under another spelling |
| `plan-vetted-against-the-codebase` | Held at the plan's writing for every line it cites, and missed three times: finding 5. Two of the three are Amendment 1 |
| `scan-what-ships-at-the-start` | `rig sweep` at 2026-12-30T00:03:57Z, after the approval and before any code changed: no finding. Above |
| `the-rig-checks-itself-before-green` | `status` and `memory --health` are run after the last change and before the commit is asked for: L1, step 8 |
| `a-mode-variable-never-reaches-the-suite` | Decision 10 is this rule applied to PATH: the root `conftest.py` puts the running Python's folder first after it removes the `RIG_` variables. A9 starts the suite with a PATH that would otherwise reach a hook. The limit on Windows is finding 6 |
| `consult-the-operations-manual-first` | The suite was run by the command `rig.config.json` gives a release run, and the tools by the forms `CONTRIBUTING.md` gives; no invocation was worked out from a script |
| `the-catalog-is-rebuilt-after-the-last-edit` | `rig regen` after the last edit to this audit, and what it wrote staged: L1, step 7. A background run of part of the suite was stopped before any store was rebuilt, so that nothing was edited under a run |
| `the-documents-are-swept-at-the-end-of-every-unit` | Twenty-two documents read, ten updated, in the table below with what was read in each |
| `a-test-never-imports-from-conftest` | No new test imports from conftest. A9 starts a second run of pytest on the root `conftest.py` as a program; the probe it runs is a test in `tests/test_suite_environment.py`, and the helper it shares is defined in that file |
| `look-up-a-record-by-the-name-its-writer-gave-it` | One function, `_seen_dir`, says where the cache is, and every writer and reader of it goes through `_seen_file`. The folder under the project is the one the session log's writer uses (`rig/reports/`), not a name taken from the config |
<!-- lookup:auto:end -->


## Where the unit was built

In the main tree, on the branch `h-40` made from `main` at `22530d1`, as H-39 was. The plan's row L1 says "the
unit's worktree": here that is the main tree on the unit's branch. The four drafts under
`docs/records/plans/drafts/` and the folder `temp/` are in this tree; the drafts are untracked and not staged,
and git ignores `temp/`.

## The reproduction of F4 (L2), and what decision 7 came to

Two scripts, files in the session's scratchpad, each linted before it ran ("no finding"). The outer one
builds the wheel of a tree with `python -m pip wheel`, makes an image from `python:3.12-slim` with that wheel
installed and a project set up by `rig init` (Claude Code alone, no plan enforced), and starts a container
whose root is read-only and whose only writable folder is the project, `/proj`. The inner one, inside the
container, runs `rig guard claude-code` on one `PreToolUse` call of `Bash` (`git status`) and prints the
temporary folder as Python gives it, every folder named `rig-guard` or `guard-cache` on the machine, and
every line of `git status` the call added.

| | the wheel of `22530d1` (0.25.6) | the unit's wheel (0.25.7) |
|---|---|---|
| run | 2026-12-30T00:42:13Z | 2026-12-30T00:42:34Z |
| the temporary folder, as Python gives it | `/proj` | `/proj` |
| the guard's answer | no output, exit 0: the call is allowed | the same |
| where the cache is | `/proj/rig-guard/surface-79903f0c2002.json` | `/proj/rig/reports/guard-cache/surface-79903f0c2002.json` |
| lines of `git status` before and after the call | 149 and 150 | 149 and 149 |
| what the call added to `git status` | `?? rig-guard/surface-79903f0c2002.json` | nothing |

**Decision 7.** The cause is reproduced: with no temporary folder it can write, Python gives the working
directory, and the released guard makes `rig-guard/` there, untracked, which is what the outside report saw.
Decision 8 was therefore built. The report does not record its sandbox's temporary folder, so that this is
what happened there stays an inference; that it happens on such a machine is observed.

The first run, at 2026-12-30T00:06:34Z on the wheel of `22530d1`, was made before section D was written and
showed the same folder. A run of the unit's wheel at 00:32:43Z was of a tree whose version still read 0.25.6
and with an inner script that named only the two folders in `git status`; the runs in the table are of the
tree as it stood before Amendment 1, which changes one line of the causal graph and nothing of where the cache
goes, with the whole of `git status` compared. The project is set up at `/proj` in the image and kept as
`/seed`, because the first form set it up elsewhere and the guard refused the call for a surface that named
another path: the fixture's fault, corrected before any run recorded here.

## Each report's case, before and after (L3)

One script, a file in the scratchpad, linted before it ran ("no finding"). It sets up one throwaway project
with `rig init` from a tree's source (three agents, no requirement) and runs each report's case there as its
log shows it. Run against the tree of `22530d1` exported into the scratchpad (2026-12-30T00:45:06Z to
00:45:24Z, exit 0) and against the unit's tree exported the same way: first as it stood before Amendment 1
(00:45:24Z to 00:45:44Z, exit 0), then the final tree, with the amendment built (01:47:30Z to 01:47:48Z, exit
0). The two runs of the unit's tree print the same lines; the table gives them once.

| the report's case | what is run | before, at `22530d1` | after, on the unit's tree |
|---|---|---|---|
| both reports: a new project's backlog | `rig compiler --check` after `rig init` | `backlog: the-documents-are-swept-at-the-end-of-every-unit: enforcement.ref names the gate ...`; `0 failing, 1 in backlog`; exit 0 | the same sentence under `seed:`, ending "To run it here, name it as a run in `release.level2` of rig.config.json; until then nothing is owed for it"; `0 failing, 0 in backlog, 1 seed check(s) not run here`; exit 0 |
| T14: empty input | `rig guard claude-code` given nothing | no output, exit 0: allowed | the halt, "the hook payload could not be read (JSONDecodeError: Expecting value: line 1 column 1 (char 0))", exit 0 |
| the same as an object | `rig guard claude-code` given `{}` | no output, exit 0: allowed | the halt, "the hook payload names no tool in `tool_name`, so there is no call to judge (it holds: no fields)", exit 0 |
| T14, Codex's guard | `rig guard codex` given nothing | no output, exit 0: allowed | the halt, in the words of the first row, exit 0 |
| T14: malformed input | `rig guard claude-code` given `{not-valid-json` | the halt, "the hook payload could not be read (JSONDecodeError: Expecting property name ...)" | the same words |
| a documented call | `rig guard claude-code` given a `Read` | no output, exit 0: allowed | the same |
| T06: an approval typed by hand | `rig approve <plan> --show` | "NOT sealed" and one `PROBLEM:` line; exit 0 | the same lines; exit 1 |
| T07: a rule whose strikes are mappings | `rig memory --write` | the rule's row written, exit 0 | the same: Amendment 1, item 2 |
| T07, the next step of the report's case | `rig compiler --check` | `FAIL: timestamps-are-utc: 2 strikes and still prose with no decision ...`; `1 failing, 1 in backlog`; exit 1: the two mappings are counted as two strikes | two lines, `FAIL: timestamps-are-utc: occurrences holds {'date': '2026-12-26', ...` and the same for the second item, each ending "which is not a date: each item is the date of one strike, written YYYY-MM-DD"; `2 failing, 0 in backlog, 1 seed check(s) not run here`; exit 1 |
| T13: the story with that rule | `rig story --no-open` | "2026-12-30 to {'date': '"; "2 recorded mistake(s)"; the mapping is printed | "2026-12-30 to 2026-12-30"; "0 recorded mistake(s)"; no mapping |

Read against the row's expectation: allowed, exit 0, the mapping printed and the rule written, `1 in backlog`
before; refused, exit 1, `0 in backlog` after. "The rule refused" holds of `rig compiler --check` and not of
`rig memory --write`, which is what Amendment 1 put to the owner. The row was marked after the amendment was
approved and the final tree run.

One line of the halt reads "Only a Write or Edit to a file in claude-code/ is allowed" in Codex's guard too.
That is `rig_guard.halt`'s sentence as it was, and this unit did not change it.

## A1 to A11

Each new test was also run against the code as it was: `git archive 22530d1` into a folder of the scratchpad,
this unit's test files put over it, and the tests named `h40` run there ("before"), 2026-12-30, finished
00:38:34Z: 25 failed, 3 passed, 1684 deselected in 18.84s. The three that pass are ones the plan expects to
pass on the old code: A2 (the four events), A3's guard behind the project's requirement, and A7's case of a
temporary folder outside the project.

| row | the tests | before, at `22530d1` |
|---|---|---|
| A1 | `adapters/claude-code/tests/test_guard.py` (two) and `adapters/codex/tests/test_codex_guard.py` (one) | fail: nothing, `{}` and an object with `toolName` are allowed (`'allow' == 'deny'`; Codex prints nothing). The test of many fields fails only because `rig_guard.no_call` is not there |
| A2 | `adapters/claude-code/tests/test_guard.py`: `SessionStart`, `PostCompact`, `PreCompact`, `Stop` | passes |
| A3 | `adapters/cursor/tests/test_cursor_guard.py`; `adapters/claude-code/tests/test_guard.py`, a guard behind the project's requirement | the second passes. The first fails on a sentence, not on the answer: Cursor's guard refuses nothing and `{}` on both trees, and the test asserts the words empty input now gets ("could not decide"), where the old code read it as `{}` and said "an event it does not handle: none named" |
| A4 | `core/tests/test_approve.py` | fails: the plan approved by hand exits 0 (`0 == 1`) |
| A5 | `core/tests/test_seed_rules.py` (three, eleven cases) | the five refusals fail: nothing is refused. The five accepted forms and the gate's test fail only because `rules.dates` is not there |
| A6 | `core/tests/test_compiler.py`, `core/tests/test_story.py`, `core/tests/test_skills.py` | the story's fails on `{'date': '`; the role record's fails on a timestamp given whole and a mapping given as text; the compiler's fails only because `rules.dates` is not there |
| A7 | `adapters/claude-code/tests/test_guard.py`, three cases | the two inside the project fail: no `guard-cache`; the one outside passes |
| A8 | `core/tests/test_resolve_refs.py`, `core/tests/test_seed_rules.py` | the second fails on `0 failing, 1 in backlog`; the first fails only because `compiler.judged` is not there |
| A9 | `tests/test_suite_environment.py` | fails: the first Python on PATH is the one the test planted |
| A10 | `tests/test_self_hosted.py` | fails, and by the fixture: the test reads `.gitignore` of the tree it runs in, which at `22530d1` has no line for `temp/` |
| A11 | (Amendment 1) `core/tests/test_compiler.py`, one test, run there on its own at 01:40:31Z, after the amendment was built | fails: the node's `refused` holds `{'date': '` as a fourth item |

Seven of the twenty-five fail there for an absent name or for the fixture, and prove nothing about the old
behaviour by themselves. For each, the old behaviour is shown elsewhere: by a sibling test of the same row
that fails on the answer, or by L3.

"After" is two runs on the unit's tree, each read whole.

- **The whole suite, before Amendment 1 was built,** as a release run starts it, in four shards at once, with
  the records written, the unit's files staged and the stores rebuilt, and nothing edited while it ran:
  2026-12-30, 00:58:18Z to 01:38:17Z. 3,687 passed, 1 skipped, 1 failed, as 946, 888, 931 with the skip, and
  922 with the failure. The failure is `test_every_commit_gate_passes_on_this_repository[plan_gate]`: the
  gate's two sentences on Amendment 1, which had no ruling then. Every test of A1 to A10 passes in it, the
  boundary test with `temp/` on disk among them.
- **The files the rows name, after Amendment 1 was built,** each group run whole, three groups at once,
  01:40:53Z to 01:47:01Z, each exit 0: the three guards' test files, 1,561 passed in 316.52s (A1, A2, A3, A7);
  `core/tests/test_approve.py`, `test_seed_rules.py`, `test_compiler.py`, `test_story.py`, `test_skills.py`,
  `test_resolve_refs.py`, and with them `test_causal_graph.py` and `test_self_eval.py`, which read the graph's
  rule nodes, 184 passed in 366.85s (A4, A5, A6, A8, A11); `tests/test_suite_environment.py`, 6 passed (A9).
  A10's file, `tests/test_self_hosted.py`, is run whole under L1, step 8.

Nothing passes on the old code that a row expects to fail there. One test fails there that its row expects to
pass, A3's of Cursor's guard, on its sentence and not on the answer, as the table says. Nothing fails on the
new code.

## L1: section I's steps

Section I's steps, in order, and what each found. L1 is open in the plan until the release run the commit hook
starts: it is marked from that run, as at H-37 to H-39.

1. **The scan:** 2026-12-30T00:03:57Z, after the approval and before any code changed (above).
2. **The reproduction of F4:** 2026-12-30T00:06:34Z on the wheel of `22530d1`, before section D was written;
   run again on the final tree (L2, above).
3. **Code and tests:** sections A to G, section A first, each section's tests passing before the next
   started; Amendment 1 after the owner's approval of it. A1 to A11, above.
4. **The records:** this audit, `docs/records/runbooks/H-40-runbook.md`, the change-log entry, the handoff as
   it came, the scan's record and the documentation sweep below.
5. **Staged:** fifty-two files, the unit's only, listed below and read against the plan: forty-seven before
   Amendment 2, and five that it adds.
6. **The lookup:** `rig lookup --write`, last at the time its block gives, over the paths it counts there: the
   unit's, the four drafts, which are untracked, and what H-39's records commit changed, since the tool counts
   from the last commit that changed a log. Twenty-two rules, each answered above.
   - Open deferrals on the changed files: fifty, at the block's last writing, 2026-12-30T02:39:41Z, over
     sixty-three paths. Forty-eight are ones the plan leaves, each with its `leave (owner)` row: the
     forty-five of the approval, and D-H-19-4, D-H-19-8 and D-H-19-9, on `core/intellirig/oracles.py`, which
     Amendment 2's ruling records. Two are declared by this unit's own entry: D-H-40-1 and D-H-40-2. D-H-37-2,
     which the plan also leaves, is on `core/intellirig/init.py`, which this unit does not change. D-H-24-1 is
     not among the fifty: the entry resolves it, and the plan takes it. Before Amendment 2 the block named
     forty-seven.
   - The first writing of the block named a forty-eighth: D-H-28-18, on `adapters/README.md`. That document is
     outside the plan's list, and the sweep had added one sentence to it. The plan has no row for the
     deferral, and a row is an amendment's to add. The sentence was taken out, the file is as committed, and
     the block no longer names the deferral. No amendment is owed for a row.
7. **`rig regen`:** the causal graph and the document catalogue rebuilt and staged. The rule manifest has no
   new version and the memory index is unchanged: the unit writes no rule.
8. **The checks, 2026-12-30T01:50:05Z to 01:57:38Z, each run whole, after Amendment 1 was built, the rows A1
   to A11, L2 and L3 marked and the stores rebuilt, and with nothing edited while the tests ran:**
   - `causal_lint`: 0 failing, 0 legacy. `compiler --check`: 0 failing, 0 in backlog, 0 seed check(s) not run
     here. `release_artifacts`: every artifact is on record. `testmap --check`: 95 code files, none without a
     test or an exemption. `librarian --check`: 168 documents, every one classified. `causal_graph --check`:
     current, 81 entries. `memory --check`: 123 rules, every one hashed, every route resolves.
     `acceptance_table --check`: 20 rows, 0 problems. `lookup --check`: ok. `plan_gate --status`: approved.
     `surface`: the settings, hooks, git hooks and servers match. The guard lint: 28 entries, each naming a
     rule.
   - `plan_gate`, as a commit runs it: "this is a release, and acceptance is still open for L1 (local, OPEN)",
     and nothing else. Its note "pickup: owed 3, took 0, left by the owner 39" is the duty met by the rows left.
   - `oracles --due`: one finding past its deadline, D-H-24-1's (`f089dc2dfc188bba`, 17 days), exit 1 without
     the owner's waiver, as on `main` and at H-39's commit. None for this unit, once D-H-40-2's sentence no
     longer named a path (finding 11).
   - `status`: 0 failing, 8 for attention. One is this unit's ("H-40-plan.md is not closed", which the entry
     in this commit settles); seven are the repository's own as it stands: five oracle findings, D-H-24-1's
     among them, and two of the bench. `memory --health`: WARN on check 5 alone (no canaries named), as on
     `main`.
   - `tests/test_self_hosted.py`, `tests/test_docs_sweep.py`, `tests/test_publish.py`,
     `tests/test_migrations.py`, `tests/test_package.py` and `core/tests/test_mark.py`, in three groups at
     once, 01:51:45Z to 01:57:38Z: 121 passed, 1 failed. The failure is
     `test_every_commit_gate_passes_on_this_repository[plan_gate]`, the gate's sentence above: L1 alone. A10's
     file passes but for that test.
   - After this audit's last edit: `rig regen`, its stores staged, and the tools of the first three bullets
     once more.
   - **Earlier runs, and what each is worth.** The whole suite in four shards, 00:58:18Z to 01:38:17Z, before
     Amendment 1 was built: 3,687 passed, 1 skipped, 1 failed, the plan gate's test naming the amendment then
     unruled (under "A1 to A11"). It has not been run whole since: what changed after it is one line of
     `causal_graph.py`, one test, the rows' marks, documents and records. Ten files of A1 to A11 with two
     that read the graph, and the six above, A10's among them, were run whole after it, 1,872 passed and 1 failed between
     them; the release run is the next run of the whole. A run of `core/tests`, `adapters` and `packs` in one
     process, started while the code was being finished, was stopped at about a quarter, with no failure so
     far, before any store was rebuilt, so that nothing was edited under a run; it is cited for nothing. The
     first pass of these checks, at 00:53:20Z, showed the two oracle findings of finding 11 and a lookup that
     did not yet cover the rebuilt graph; the second, at 00:56:35Z, showed neither.

8a. **The same checks after Amendment 2 was built,** 2026-12-30. What step 8 says is true of 01:50:05Z to
   01:57:38Z; this is what replaced it.
   - **The whole suite, as a release run starts it, in four shards at once,** with the fifty-two files staged,
     the rows A12, A13 and L4 marked, the stores rebuilt, and nothing edited while it ran: 02:42:38Z to
     03:22:59Z. 3,690 passed, 1 skipped, 1 failed, as 948, 888, 932 with the skip, and 922 with the failure.
     The failure is `test_every_commit_gate_passes_on_this_repository[plan_gate]`: "this is a release, and
     acceptance is still open for L1 (local, OPEN)", and nothing else. Three more tests pass than in the run
     before Amendment 1: A11's, A12's and A13's.
   - **The tools, each run whole, 03:23:14Z to 03:24:31Z:** `causal_lint`: 0 failing, 0 legacy. `compiler
     --check`: 0 failing, 0 in backlog, 0 seed check(s) not run here. `release_artifacts`: every artifact is on
     record. `testmap --check`: 95 code files, none without a test or an exemption. `librarian --check`: 168
     documents. `causal_graph --check`: current, 81 entries, 188 deferrals, 123 rules, 417 edges, one edge
     more than before: the entry resolves D-H-24-1. `memory --check`: 123 rules. `acceptance_table --check`:
     23 rows, 0 problems. `lookup --check`: ok. `plan_gate --status`: approved. `surface`: matches. The guard
     lint: 28 entries.
   - `plan_gate`, as a commit runs it: L1 alone, as above. Its note now reads "pickup: owed 3, took 0, left by
     the owner 42". "took 0" is the gate's count of deferrals still open on the staged change, and the staged
     entry already resolves D-H-24-1; the gate reads it as taken where it checks that the entry resolves what
     the plan took, and names nothing there.
   - **`oracles --due`: "no oracle finding older than 7d (4 recorded)", exit 0, with the waiver variable not
     set** (L4's second half; first at 02:41:53Z). The four are the ones the second clone listed. No waiver is
     asked of the owner for this commit.
   - `status`: 0 failing, 7 for attention, one fewer than in step 8: the finding that named D-H-24-1 is gone.
     One is this unit's ("H-40-plan.md is not closed", which the entry in this commit settles); six are the
     repository's own: four oracle findings and two of the bench. `memory --health`: WARN on check 5 alone, as
     on `main`.
   - After this audit's last edit: `rig regen`, its stores staged, and the tools of the second bullet once
     more.

9. **The owner's word,** 2026-12-30T03:27:58Z, after the unit was put to them with what a commit would do, the
   two release runs included, and with no waiver asked: "proceed with commit."
10. **Release run 1,** `release-1fe00853be6c-20261230T032835Z`, 2026-12-30, 03:28Z to 04:10Z, 31 checks: 29
    passed. The two that did not are the plan gate, "this is a release, and acceptance is still open for L1
    (local, OPEN)", and `tests [4/4]`, 922 passed and 1 failed, the self-hosted test that runs that gate.
    Shards 1 to 3 passed; the librarian, the memory check and its health, the causal lint, the surface, the
    script check, the release artifacts and the oracles passed, the oracle deadline with no waiver variable
    set. Its line is the first this repository's log holds with a `content`, `e200bf81609f`. Nothing was
    committed, and nothing was edited while it ran. L1 is marked from this run, as H-37's to H-39's were from
    their own; the stores are rebuilt after the mark, the checks run once more, and the commit is made again.
11. **Release run 2 and the commit,** `release-8f7cc358d6e8-20261230T044411Z`, 2026-12-30, 04:44Z to 05:26Z,
    31 checks, all passed. The commit was `edabc9d`, 54 files: the unit's fifty-two and the two ledgers the
    hook writes, with the owner's word in its message and no waiver. `rig test-runs verdict` found the run
    for it and named its content, `190a23077e12`.
12. **The push,** 2026-12-30, on the owner's word of 05:49:52Z: the pre-push check judged `edabc9d` and passed
    it. Pull request #13 was opened against `main`.
13. **The pull request's tier-1 run,** 52695531213 over `edabc9d`, 06:33:02Z to 06:54:10Z: passed, 37 of 37
    jobs, and the shard check named `macos-latest py3.x shard 1/4` at 20m53s of a 20m00s mark. P1 stays open.
    Amendment 3, above.
14. **The branch set back and Amendment 3 built,** 2026-12-30, 15:20Z to 15:24Z, on the owner's word (above).
    `edabc9d` then belongs to no local branch; the pull request's branch holds it until the force-push. Then
    steps 5 to 8 again over the whole change:
    - staged: the fifty-two files, the four Amendment 3 adds, and the test-run log, which holds the lines of
      the two release runs made for `edabc9d` and of its tier-1 run;
    - `rig regen` (the rule's new version in the manifest), `memory --refresh` on the plan, `rig lookup
      --write` over the staged paths, and `rig regen` again, its stores staged;
    - the checks a release run would refuse on, each run whole; then the whole suite as a release run starts
      it, in four shards at once, with nothing edited while it ran; then `status` and `memory --health`. Their
      results are in step 15.
15. **What step 14's checks read,** 2026-12-30.
    - `rig regen`: one new version in the rule manifest, the rule of the margin, and none at the second
      rebuild. `memory --refresh`: 23 rules written into the plan. `rig lookup --write`, 15:27:46Z: 68 paths,
      23 rules to answer; the one new among them is `a-ci-job-keeps-a-margin-under-its-limit`, answered above,
      and three answers gained what Amendment 3 did.
    - **The tools, each run whole, 15:28:20Z to 15:29:43Z, every one exit 0:** `causal_lint`: 0 failing, 0
      legacy. `compiler --check`: 0 failing, 0 in backlog, 0 seed check(s) not run here. `release_artifacts`:
      every artifact is on record. `testmap --check`: 95 code files, none without a test or an exemption.
      `librarian --check`: 168 documents. `causal_graph --check`: current, 81 entries, 190 deferrals, 123
      rules, 421 edges: two deferrals and four edges more than in step 8a. `memory --check`: 123 rules.
      `acceptance_table --check`: 25 rows, 0 problems. `lookup --check`: ok. `plan_gate --status`: approved,
      1 open plan. `plan_gate`, as a commit runs it: passes, "pickup: owed 3, took 0, left by the owner 45";
      L1 was marked from release run 1 and stays so, as H-38's did when its commit was made again.
      `surface`: matches. The guard lint: 28 entries. `oracles --due`: "no oracle finding older than 7d (4
      recorded)", with no waiver variable set.
    - `status`: 0 failing, 7 for attention: the plan not closed, which the entry in this commit settles, and
      the repository's own six. `memory --health`: WARN on check 5 alone, as on `main`.
    - **The whole suite, in four shards at once,** 15:29:54Z to 16:13:03Z, with the fifty-nine files staged
      and nothing edited while it ran: 3,692 passed, 1 skipped, none failed, as 948, 888, 932 with the skip,
      and 924; each shard exit 0. Two more pass than in step 8a: A15's test, and the plan gate's own test now
      that no row a commit waits for is open.
    - After this step was written: `rig regen`, its stores staged, and the tools once more.

## Staged files

Fifty-two, all this unit's, read against the plan one by one: the forty-seven below, and five that Amendment 2
adds, which are `core/intellirig/test_runs.py` and `core/intellirig/oracles.py` (code that ships),
`tests/test_test_runs.py` and `core/tests/test_self_eval.py` (tests), and `spec/self-evaluation.md` (a
document). The counts in the list are of the forty-seven. The four drafts under
`docs/records/plans/drafts/` are untracked and not staged, and nothing under `temp/` is. The commit hook adds
the sessions ledger, `rig/records/sessions.jsonl`, as it does for every commit.

- code that ships (14): `adapters/claude-code/rig_guard.py`, `adapters/codex/codex_guard.py`,
  `adapters/cursor/cursor_guard.py`, and under `core/intellirig/`: `guard.py`, `approve.py`, `rules.py`,
  `compiler.py`, `story.py`, `causal_graph.py`, `causal_lint.py`, `commit_msg.py`, `receipts.py`, `seeds.py`,
  `skills.py`;
- the version (4): `core/intellirig/__init__.py`, `seeds/seed.json`, `rig.config.example.json`, `README.md`;
- this repository's own (2): `conftest.py`, `.gitignore`;
- tests (11): `adapters/claude-code/tests/test_guard.py`, `adapters/codex/tests/test_codex_guard.py`,
  `adapters/cursor/tests/test_cursor_guard.py`, `core/tests/test_approve.py`, `core/tests/test_seed_rules.py`,
  `core/tests/test_compiler.py`, `core/tests/test_story.py`, `core/tests/test_skills.py`,
  `core/tests/test_resolve_refs.py`, `tests/test_self_hosted.py`, `tests/test_suite_environment.py`;
- documents (8, `README.md` counted above): `BOOTSTRAP.md`, `CONTRIBUTING.md`,
  `adapters/claude-code/README.md`, `adapters/codex/README.md`, `spec/plans.md`, `spec/rule-format.md`,
  `spec/judgment-compiler.md`, `spec/gates.md`;
- the unit's records (6): the plan, this audit, the runbook, the change log, the handoff
  `docs/records/handoff-2026-12-28-outside-test-reports.md` and the scan,
  `docs/records/supply-chain/sweep-2026-12-30.json`;
- stores (2): `rig/records/causal-graph.json` and `rig/records/doc-catalog.json`, which `rig regen` rebuilt.

`rig/memory.md` and the rule manifest were not among the fifty-two: the unit wrote no rule.

**After Amendment 3,** fifty-nine, read against the plan again: the fifty-two; four the amendment adds, which
are `.github/workflows/tests.yml` (this repository's own), `tests/test_publish.py` and
`adapters/claude-code/tests/test_plan_check.py` (tests) and
`rules/local/a-ci-job-keeps-a-margin-under-its-limit.md` (a rule); the rule manifest,
`rig/records/rules-manifest.json`, into which `rig regen` wrote the rule's new version; and the two ledgers
as `edabc9d` held them, `rig/records/test-runs.jsonl`, with the line of that commit's tier-1 run added, and
`rig/records/sessions.jsonl`, which the commit hook writes again. `CONTRIBUTING.md`, the plan, this audit, the
runbook and the change log were among the fifty-two. `rig/memory.md` does not change, since the rule's index
line stays.

## Documentation sweep

| document | result |
|---|---|
| README.md | updated |
| BOOTSTRAP.md | updated |
| CONTRIBUTING.md | updated |
| adapters/claude-code/README.md | updated |
| adapters/codex/README.md | updated |
| spec/plans.md | updated |
| spec/rule-format.md | updated |
| spec/judgment-compiler.md | updated |
| spec/gates.md | updated |
| docs/history/change-log.md | updated |
| adapters/README.md | current |
| adapters/cursor/README.md | current |
| spec/README.md | current |
| spec/distribution.md | current |
| spec/causal-grammar.md | current |
| spec/roles.md | current |
| spec/self-evaluation.md | updated |
| spec/threat-model.md | current |
| spec/memory.md | current |
| skills/intellirig-bootstrap/SKILL.md | current |
| CLAUDE.md | current |
| AGENTS.md | current |

Result: 11 updated, 0 deferred

Notes: each document was read against the change on 2026-12-30, and against Amendment 2 after it was built.

- `README.md`: "Project status" names 0.25.7. Nothing else it says is changed by the unit.
- `BOOTSTRAP.md`: the list of versions gains 0.25.7: no migration, what the guard now refuses and what that
  costs an agent that speaks another contract, the exit code of `--show`, where the cache goes, the `seed:`
  line, and the one thing a project may newly be refused, a rule whose strike is not a date, with how to
  write it. It names `rig compiler --check` as the check that refuses, which is what the code does.
- `CONTRIBUTING.md`: "The boundary" says what `temp/` is for; "What your machine needs" gains a row for
  `pip`, and a paragraph that the suite may be started without activating its environment, with the one case
  where that is not enough (below, finding 6).
- `adapters/README.md`: not in the plan's list; `release.docs_describe` ties it to the three guards. Its
  "Fail closed" says a guard that raises or cannot start blocks the call, which is so and says nothing the
  change makes untrue: current. A sentence on unreadable input was written there and taken out again: the
  file carries the open deferral D-H-28-18, for which the plan has no row, and each adapter's own guide says
  it (L1, step 6).
- `adapters/claude-code/README.md`: two entries, "Input it cannot read is refused" and "It keeps a small
  cache outside the project".
- `adapters/codex/README.md`: one entry, "Input the guard cannot read is refused".
- `spec/plans.md`: `--show` prints a `PROBLEM:` line for each thing wrong and exits 1 when it printed one.
- `spec/rule-format.md`: the comment on `occurrences`, and item 10: each item is a date, another kind is
  malformed metadata, and `rules.dates` gives a reader the days.
- `spec/judgment-compiler.md`: item 9, the `seed:` line and the three numbers of the last line.
- `spec/gates.md`: the row for `compiler --check` says a seed's gate the project does not run is printed
  under `seed:` and counted apart.
- `adapters/cursor/README.md`: says nothing of input the guard cannot read, and its guard refused such input
  before and after: current. The renaming is D-H-39-5.
- `spec/README.md`: holds no version, so the plan's line that lists it among the carriers of 0.25.7 has
  nothing to change there (finding 5); its row for `compiler` names the three settings, unchanged: current.
- `spec/distribution.md`: its examples of a version to pin stay; nothing it says of `rig seeds` is changed:
  current.
- `spec/causal-grammar.md`: item 15a says a rule's node carries its strikes and its `refused`, which is so
  before and after: current.
- `spec/roles.md`: does not describe the fields of a role's record: current.
- `spec/self-evaluation.md`: describes strikes as dates throughout. Its row for `missed_pickup` gains how the
  oracle reads whether a deferral was open when a unit closed: by the log's order, not by the day alone
  (Amendment 2): updated.
- For Amendment 2, in documents already counted above: `spec/gates.md`, item 18, says the parent and the
  change are what the run saw, why an amend makes them another commit's, and that the line names its
  `content`, by which a verdict is also found; `BOOTSTRAP.md`'s note on 0.25.7 gains both changes.
  `CONTRIBUTING.md` says the release run writes its line and that `test-runs verdict <commit>` gives a
  commit's verdict, which is so before and after; it lists what the line holds in general words and named
  neither the parent nor the change before: nothing to change there.
  `rules/local/a-records-commit-is-a-tested-commit.md` tells the agent to run `oracles --due` before a records
  commit and to ask for a waiver of what is past its deadline; that holds whatever the list holds: current.
- For Amendment 3, searched over every living document for the count of macOS shards ("four on macOS",
  "macOS in four", "four shards"): `CONTRIBUTING.md`, counted above, in two places, tier 1's row and the
  paragraph on how CI starts the suite: updated. The workflow's opening comment and the rule's Why say five.
  `core/tests/test_status.py` and the overlay of `look-up-a-record-by-the-name-its-writer-gave-it` say four
  shards of the release run on this machine, which stays four: current. `spec/` names no count of CI's
  shards: current.
- `spec/threat-model.md`: "hooks that fail closed" is truer than it was and needs no word: current.
- `spec/memory.md`: says the manifest records a rule's text and does not say it judges metadata, which is
  what the code does (Amendment 1, item 2): current.
- `skills/intellirig-bootstrap/SKILL.md`, `CLAUDE.md`, `AGENTS.md`: none names a command, a sentence or a
  version this unit changes: current.

Not swept, and why: `packs/README.md` and the pack's guide describe no file this change touches.
`SECURITY.md` and `CODE_OF_CONDUCT.md` name the site's mail addresses only.

## Standard passes

- **Every test that asserts a changed sentence** (`an-asserted-line-moves-with-its-test`), searched over
  `core`, `adapters`, `packs` and `tests`.
  - "the hook payload could not be read": `adapters/claude-code/tests/test_guard.py:393` asserted it before
    and passes unchanged; the sentence is the same, and empty input now gets it too.
  - The compiler's last line, `<n> failing, <m> in backlog`: no test asserted it before; five of this unit's
    assert the new one. No document quoted it but `spec/judgment-compiler.md`, which this unit changes.
  - `backlog:` as a line's first word: asserted by no test before.
  - Cursor's "an event it does not handle: none named": `adapters/cursor/tests/test_cursor_guard.py:80`
    asserts the sentence for a named event, unchanged. Empty input no longer reaches it, and this unit's test
    says which sentence each input gets.
  - What `rig approve --show` prints is unchanged; three tests read `approve.show`'s text and none read the
    command's exit code.
  - `tests/test_seeds.py:748` asserts `strikes: 2026-12-01` in `rig seeds show`, which holds: a date gives
    the same day through the new function.
  - Amendment 2: the line `rig test-runs` prints for a release run, "release run passed over change", gains
    ", content" and twelve characters for a line that names one. Searched for "over change", "release run
    passed" and "release run failed": no test asserted the line, and the three other places that hold such
    words are sentences of `ci.py` and `commit_msg.py` and a comment, unchanged. The oracle's sentence, "was
    open on [...] when [...] closed", is unchanged, and the tests that assert it pass.
- **Every reader of a rule's strikes and every caller of the changed functions, found by import**
  (`signature-sweep-resolves-aliases`). Twenty-four shipped modules import `rules`, each as `rig_rules`, and
  nine test files import it under one name or the other; the search was for both names.
  - Readers of `occurrences` or `refused` that take a date from an item: eleven. Each calls `rules.dates`,
    the eleventh by Amendment 1.
  - `rules.check` (the plan calls it `rules.problems`, a name the code does not have): `compiler.check`,
    `verify.py:109`, `contribute.py:213`.
  - `compiler.check`: tests only, thirteen calls in three files, each reading two lists, which it still
    returns. `compiler.judged` is new and is called by `check` and `main`. `contribute.py` and `status.py`
    import the compiler for `Compiler.strikes`, whose answer for a rule of dates is unchanged.
  - `approve.show`: three tests. `approve.shown_problems` is new, called by `show` and `main`.
  - `rig_guard._seen_file`: four callers in `rig_guard.py`, unchanged; `_seen_dir` is new.
    `rig_guard.no_call`: `answer` and `codex_guard.main`.
  - Amendment 2. `test_runs.release_line`: one caller in shipped code, the gate runner's `log_release`, which
    passes the line on whole. `test_runs.verdict`: the module's own `show` and `verdict` commands, and no
    other module. Readers of a line's fields elsewhere, the story page and the status page, read keys that
    are unchanged; a new key is read by none of them. `oracles.missed_pickup` is called by the sweep alone.
    Every place that compares when a deferral was declared was read: the oracle's line is the only one that
    asks whether it was open when a unit closed.
- **Amendment 2's tests against what production feeds.** A12 makes each commit with `git commit` through the
  hook `rig join` installs, so the sessions ledger and the log are staged in the order a person's commit
  stages them, and the content the run names is compared with the commit git made. A13 writes a change log
  and reads it through the oracle. Neither was tried against this repository's log or its test-run log: the
  oracle was run in clones.
- **Each new test against what production feeds** (`test-on-the-inputs-production-passes`). The guards are
  given bytes on standard input through `rig guard <agent>`, as a hook gives them, with the payload each
  agent documents and with nothing. The rule's strikes are written as YAML in a rule file and parsed by
  `rules.parse`, so a YAML date, a timestamp and quoted text each arrive as the type production sees. The
  compiler's test of a new project runs `rig init` with default answers and then the command. The cache's
  test sets the temporary folder through the environment, as a machine does; that Python then gives the
  working directory when none can be written is shown by L2 and not by the test. A9 starts a second run of
  the suite's own `conftest.py` with a PATH whose first `python3` is a program that cannot import PyYAML,
  which is what the outside run's machine had.
- **Every test that passes the starting PATH on** (decision 10): `core/tests/test_command.py`,
  `core/tests/test_script_check.py`, `core/tests/test_testmap.py`, `tests/test_package.py`,
  `tests/test_remove.py`, `tests/test_update_journal.py`, `tests/live/test_agent_offline.py` and
  `core/tests/test_commit_msg.py:93`. Each that needs a particular program builds its own PATH or starts the
  program by path; none relies on the first Python being another than the one running the suite. The suite
  is the proof, under L1.
- **A change the guard judges by leaves every repair open**
  (`a-change-the-guard-judges-by-leaves-every-repair-open`): the guard of this repository runs from source,
  so each edit of `rig_guard.py` was judged by the guard it produced at the next call. Three edits were held
  back by the session's own permission check while two others ran, which left `codex_guard.py` calling a
  function `rig_guard.py` did not yet have; the Claude Code guard, the one this session runs, stayed
  importable throughout, and the three were made one at a time before any Codex test ran (finding 9).

## After the commit: the pull request, the merge and the tiers (P1 to P4)

Written on 2026-12-31 for the records commit. Every time is UTC.

- **The folded commit.** The owner, 2026-12-30T17:17:50Z: "go ahead with commit". Release run 3,
  `release-4f4a5c6c4ff5-20261230T171834Z`, 17:18Z to 18:00Z, 31 checks, all passed in one run, L1 being marked
  already. The commit is `6fd157d`, one commit on `22530d1`, 59 files, with the owner's word in its message
  and no waiver. `rig test-runs verdict` found the run for it by its content, `925507bcff29`. After it,
  `plan_gate --status` read "0 open plan(s)", `status` 0 failing and 6 for attention, the repository's own,
  and `memory --health` WARN on check 5 alone.
- **The force-push,** on the owner's word of 19:12:20Z ("go ahead", asked whether to force-push `6fd157d` over
  `edabc9d` and update the pull request's description), 19:13:39Z to 19:52:19Z, with a lease on `edabc9d`: the
  pre-push check judged `6fd157d` as its commit hook would have and passed it. The description of pull
  request #13 was replaced from a file and read back.
- **P1.** The pull request's tier-1 run, 52827670058 over `6fd157d`, was created at 19:52:25Z and every one of
  its jobs waited for a runner until 23:43:58Z, almost four hours, with no other run unfinished in the
  organization and GitHub's status page reading operational throughout (finding 19). It then ran to
  2026-12-31T00:00:16Z: passed, 38 of 38 jobs. `run_log.py tier1` named no job past two thirds of its limit and
  none it could not judge; each job's seconds are from its real start, checked against its first step's
  time. The five macOS shards took 9m59s, 13m01s, 14m49s, 16m06s and 12m54s, where the slowest of four had
  taken 20m53s; the measure had given near 17 minutes. The slowest Windows shard took 13m16s, the slowest
  Linux shard 11m23s.
- **The merge.** The owner merged pull request #13 as `1b6e077` at 2026-12-31T00:04:30Z, with the review still
  required and none given, as for #11. The merge's tree is the tree of `6fd157d`.
- **Tier 1 on `main`,** run 52867267804 on the push of the merge, 00:04:32Z to 00:20:38Z, its first job
  started within seconds: passed, 38 of 38, no job past the mark, the slowest a macOS shard at 15m56s (the
  five: 11m03s, 15m30s, 13m37s, 15m56s, 14m41s). Read without a line in the log, as at H-39.
- **P2.** Tier 2, started by the owner, run 52868172373 on `1b6e077`.
  - Attempt 1, 00:10:51Z to 00:24:40Z, 799 seconds: failed. g01 to g06 and g08 to g10 passed; g07 failed at
    its third step, where GitHub answered `PUT /repos/intellirig-e2e/<the scenario's repository>/branches/main/protection: 500`,
    and its direct push was never tried; g11 to g15 waiting. The same step passed in seven other scenarios of
    the run. The whole log and the report were read first; nothing of tier 2's code differs between `22530d1`
    and the merge. Recorded with `run_log.py tier2` as `tier2-52868172373`, a failure, as the two failed runs
    of 2026-12-22 and 2026-12-23 are. The run kept g07's repository, to expire 2027-01-07.
  - The owner restarted the same run. Attempt 2, 00:27:56Z to 00:42:05Z, 843 seconds: passed. g01 to g10
    passed, g11 to g15 waiting, the same five as at H-39; its inventory found the kept repository at the
    start and `intellirig-e2e` held no repository at the end, read again through the API. The report's
    artifact digest is `sha256:4f5d3423e37714c8e15668dae403bee1e2fd62506d3e382797428cf969f7301b`.
  - The tool names a tier-2 line by the run's id and the log refuses a second line of one name, so attempt 2
    has no line; the tool was read and not run again (finding 18). The rulings store was read, and nothing
    in it settled which record stands. The owner, 00:45:24Z: "accept attempt 2." Recorded as the ruling
    `a-restarted-tier-2-runs-passing-attempt-is-its-evidence`.
- **P3.** Tier 3, run by the owner from a new clean worktree at `1b6e077`, 00:10:56Z, 1916 seconds: passed, 39
  of 39 plays, each of a01 to a13 3 of 3; 42 sessions, each ended with success, exit 0 and none over its cap;
  no credential variable in the environment; the report holds no refusal that names no tool, which this
  unit's section A could have caused; USD 8.5158 as the run reports it
  (`tier3-1b6e077fbd73-20261231T001056Z`; the report's sha256 is in the line). The report was read from the
  file before the owner's summary of it arrived, and the two agree. The run's line was carried from that
  worktree's log into the main tree's byte for byte, by a script that appends the one line and changes no
  other byte, as H-39's was. The report itself is in the tier-3 worktree alone.
- **P4.** 00:44:34Z, in the main tree at `1b6e077`, after tier 1 had passed on its push:
  `.github/publish/check.py` answered "may be published", exit 0, for a run by hand on `refs/heads/main` and
  for a tag push of `refs/tags/v0.25.7`, and changed nothing in the tree. No such tag existed then.

## M1: the rehearsal on TestPyPI

Runbook step 6, from the merge `1b6e077`, version 0.25.7.

- The owner started `publish.yml` by hand on `main`: run 52873181413, 00:46:19Z to 00:48:11Z. `verify`,
  `build`, `attest` and `publish-testpypi` passed, the last after the owner's approval; `publish-pypi` and
  `release` were skipped.
- The owner, 00:48:23Z: "https://test.pypi.org/project/intellirig/0.25.7/ is ready". Recorded by
  `acceptance_table --settle` as `manual-H-40-plan-M1-20261231T004823Z`.
- TestPyPI's record, read at 00:49:19Z: version 0.25.7, one file, `intellirig-0.25.7-py3-none-any.whl`, a wheel
  of 770430 bytes, uploaded 00:48:07Z, not yanked, sha256
  `1526737d04ba021f31d23ef59c4af7439bcb33a290ec700298f06563b4eb9895`; the five links as at 0.25.6. The
  provenance TestPyPI holds for the file (its integrity API, 200): one bundle, one attestation, the publisher
  GitHub, this repository, `publish.yml`, environment `testpypi`.
- The wheel downloaded into a new empty folder, the same sha256. `gh attestation verify <wheel> -R
  InsightOpus-Inc/IntelliRig`: exit 0, SLSA provenance v1, its subject the wheel with that sha256; the
  certificate names the signer `.github/workflows/publish.yml@refs/heads/main`, the commit `1b6e077fbd73…`,
  the trigger `workflow_dispatch`, a GitHub-hosted runner, and the run 52873181413, attempt 1. Installed into
  a new virtual environment in the scratch folder, `rig --version` answered `intellirig 0.25.7`.

## M2: the publication to PyPI

Runbook step 7.

- **The consent and the tag, in the order they came.** The rulings store's three consents name 0.25.4, 0.25.5
  and 0.25.6. The owner was asked for consent for 0.25.7 by name and given the tag's commands in the same
  message. The owner tagged `1b6e077` as `v0.25.7` and pushed it, run 52873817689 created 00:51:00Z, and said
  at 00:51:42Z: "ok tagged and pushed. i consent to publishing intellirig 0.25.7 from 1b6e077 to PyPI."
  Recorded as the ruling `2026-12-31-publish-release`. The words came 42 seconds after the tag, where the
  runbook puts them before it; the upload waited on the owner's approval of the `pypi` deployment, given after
  both (finding 20).
- **The run,** 00:51:00Z to 00:53:16Z: `verify`, `build`, `attest`, `publish-pypi` (after the owner's
  approval) and `release` passed; `publish-testpypi` was skipped.
- **The owner,** 00:53:39Z: "ok approved. pypi. deployed." Recorded by `acceptance_table --settle` as
  `manual-H-40-plan-M2-20261231T005339Z`. The words say the deployment and name PyPI; that the page shows
  0.25.7 is read from PyPI's own record, below.
- **PyPI's record,** read at 00:53:51Z: version 0.25.7, one file, the wheel, 770430 bytes, uploaded 00:52:56Z,
  not yanked, sha256 `9a0ab561bbbae8000cafccac0bbec357b630571e180183a77299521b8819b625`; the same five links;
  `requires_python` `>=3.10`. The provenance PyPI holds: one bundle, one attestation, the publisher GitHub,
  this repository, `publish.yml`, environment `pypi`.
- **The wheel,** downloaded into a new empty folder with the same sha256: `gh attestation verify`, exit 0,
  SLSA provenance v1; the certificate names the signer `.github/workflows/publish.yml@refs/tags/v0.25.7`, the
  commit `1b6e077fbd73…`, the trigger `push`, a GitHub-hosted runner, and the run 52873817689, attempt 1.
- **The GitHub release** `v0.25.7`: published 00:53:14Z, not a draft, immutable, with the wheel and
  `SHA256SUMS`. `gh release verify v0.25.7`: verified, the tag resolved to `1b6e077`, the wheel's sha256 the
  one PyPI holds.
- **An install from PyPI** into a new virtual environment, `intellirig==0.25.7` from PyPI's index alone: at
  00:53:51Z the index's list of versions did not yet hold 0.25.7 and the install found none; at 00:54:16Z it
  installed, and `rig --version` answered `intellirig 0.25.7`.

## The records commit

- **The rows.** P1 to P4 set with the acceptance-table tool from the runs above, four PASS; M1 and M2 settled
  by the owner's words. Every row of the plan's table is settled, twenty-five of twenty-five.
- **The runbook's probe rows** carry the same results.
- **`CONTRIBUTING.md`:** one sentence says 0.25.7 was published on 2026-12-31 from a commit both tiers passed
  on, tier 2 on the second attempt of its run. Swept again for this commit: `README.md` and `BOOTSTRAP.md`
  name 0.25.7 since the unit's commit: current.
- **The handoff,** `docs/records/handoff-2026-12-31-0.25.7-published.md`: what shipped, what each of the
  reports' seven findings came to, the two costs a project should know before it updates, and what is not in
  0.25.7. The site's repository was not read or edited from here.
- **The lookup block above is the unit's and is not rewritten here** (H-39's audit, finding 19). `rig lookup
  --check` on this audit therefore names the new handoff as a path the block does not cover, exit 1; no gate
  reads that. This commit's files were looked up read-only instead, with `causal_graph --query-files`.
- **Two rulings** are in the store with this commit: the publication's consent and the tier-2 attempt.
- **Left on this machine:** the tier-3 worktree `IntelliRig-tier3-h40` with its report, five Docker images
  named `intellirig-h40-l2:*`, and the session's scratch folders.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | Claude Code's guard and Codex's turned empty input into an empty object and then found nothing to judge, so a call that arrived as nothing, as `{}`, or in another agent's field names was allowed with no check run. Malformed input was refused. Reported by an outside tester at 0.25.5 for empty input; the other two forms were found reading the code | defect in a shipped tool: a guard that fails open on input it cannot read. The first occurrence on record of this shape | fixed: A1 to A3. The cost, as O1 states it: an agent that speaks another contract to these two guards is refused on every call |
| 2 | A rule's `occurrences` and `refused` were read in eleven places, each taking `str(item)[:10]` or `str(item)`, and the rule check asked only that the field be a list. A mapping was counted as a strike and printed as `{'date': '` | defect in a shipped tool: a list read in many places with no check on its items. Reported by an outside tester | fixed for the check and ten readers: A5, A6; and for the eleventh reader by Amendment 1: A11 |
| 3 | `rig approve --show` printed `PROBLEM:` and exited 0 | defect in a shipped tool, reported by an outside tester | fixed: A4 |
| 4 | A folder on disk at the top of this repository that is in no list of `product.json` fails the boundary test, which only the whole suite runs. `temp/` was made on 2026-12-28 on the owner's word and would have failed the next release run | a check that only the full suite makes, met the day the folder appeared | fixed for `temp/`: A10. The first occurrence on record; the test's message names the folder and the lists |
| 5 | Three references of the approved plan are wrong against the code: the readers are eleven and not ten; `rig memory` does not ask the rule check; and `spec/README.md` is listed among the carriers of the version and holds none. The plan also calls the rule check `rules.problems`, a name the code does not have | references of the plan wrong against the code (`plan-vetted-against-the-codebase`) | the first two are Amendment 1, put to the owner before anything was built for them, approved 2026-12-30T01:11:57Z and built: A11. The third changes nothing: the sweep records the document as current. The fourth is a name only |
| 6 | Decision 10, as approved, puts the folder of the running Python first on PATH. On Windows that folder holds `python.exe` and no `python3`, and the commit hook tries `python3` first, so a working `python3` elsewhere on PATH that lacks PyYAML is still the one a hook under test starts. On Linux and macOS, where the outside run was made, an environment's folder holds all the names | a limit of the decision as approved, found while A9 was written | built as approved; the limit is said in `conftest.py` and in `CONTRIBUTING.md`, and A9's probe compares the first folder on PATH that holds any Python with the running one. For the owner: whether the limit is worth a deferral |
| 7 | An impossible date written without quotes in a rule's YAML (`2026-13-45`) makes the YAML reader raise `ValueError`, which `rules.parse` does not catch, so the rule check never sees the item | defect met while A5 was written, in code this unit does not change; as old as the reader | not fixed: outside the plan. The test gives the quoted form, which the check refuses. For the owner: a unit or a deferral, since no deferral names it |
| 8 | `CONTRIBUTING.md`'s row for `pip` was first written with how to give `pip` to an environment made by `uv venv`. The vendor's documentation, read through a reader, did not confirm either way named | a claim about a third-party tool with no source (`read-the-documentation-before-concluding`) | the specifics were taken out before the row was kept: it says what an outside run saw, how to check, and to use the tool's own means |
| 9 | Scripts and the rules for them. A script that edited the plan before approval went to the scratchpad through a shell heredoc that held escapes (told to the owner then). During the build a second file was written through a heredoc, noticed and never run; an inline script and an appended test, each holding escapes, were each refused by the guard, and nothing was written. The two scripts of L2 were run once before they were linted, and the lint then showed no finding. Three edits of `rig_guard.py` were sent together with edits of its callers | process: `write-escapes-with-the-file-tool-not-a-heredoc`, `a-one-off-script-is-a-file`, `a-script-is-checked-before-it-runs`, each once more; the fifth unit running to record the first two | recorded here, as at H-35 to H-39. Every script that wrote or ran anything after the refusals is a file, linted first. The guard refused the two inside the repository; the check for a heredoc to a file outside it is D-H-29-4, open |
| 10 | Four checks were wrong at their first writing and were corrected against the code: one test counted commas in a sentence that has one of its own; one asserted a count that `receipts` keeps only for configured origins; A11's looked for a brace in the whole of a node, which is itself written with braces; and L3's script read a key a new project's config does not hold and dated its hand-written approval before the day the project seals from | process | each corrected before its section was called done; A11's failed for its own assertion on the new code and for the old behaviour on the old, and was corrected to look in the node's `refused` |
| 11 | With the entry written, the missed-pickup oracle read the unit as touching Claude Code's settings file: the text of D-H-40-2 named that file's path where it says what another vendor's tool is said to read. The oracle asked for a ruling on D-H-35-2, which is open on that file, and proposed the path for D-H-40-2's `files:`. The unit changes no settings file | a path named in prose read as a file touched: the shape `guard-string-in-prose` names, here in how an entry's files are read | the deferral's sentence says "Claude Code's settings file" where it named the path, in the plan, whose "Deferred" section the approval leaves free, and in the entry. Both findings are gone and the deferral asks what it asked. Told to the owner with the amendment; whether it is a strike against the rule is the owner's to say |
| 12 | The missed-pickup oracle decided whether a deferral was open when a unit closed by comparing days. Two units of one day, the later declaring a deferral on the earlier one's files, gave a finding against the earlier unit for a deferral that did not exist when it closed: D-H-24-1 against H-23, both of 2026-12-13. It passed its deadline and failed `oracles --due` at each release run until waived in words, at H-39's commit among them | defect in a shipped tool: an order read at the grain of a day where the log holds a finer one. Found when the owner asked what the finding was and declined to waive it | fixed: A13, L4 (Amendment 2). No record of either unit changed and nothing was acknowledged |
| 13 | A12 as first written asserted the new key before it asked for the verdict, so on the old tree it failed for an absent key and showed nothing of D-H-24-1's defect | a before-run that proves less than its row needs, the kind the table of A1 to A11 notes seven times | one assertion moved; on the old tree the test now fails on the verdict being `None` |
| 14 | During Amendment 2's reading, one inline script, holding escapes, was passed to an interpreter from the shell to print git's hooks page; it failed on the console's encoding and was written as a file and run from there. Two help texts were read through `head`, which the guard's note named; neither is a gate, and each tool's answer after it was read whole. The clone script calls `git write-tree` in this repository to compare trees, which writes tree objects the commit would write anyway and changes no file or ref | the script rules, a third time in this unit (`a-one-off-script-is-a-file`, `write-escapes-with-the-file-tool-not-a-heredoc`); a note of the guard, not a refusal | the helpers of Amendment 2 are files in the scratchpad, the clone script linted before it ran; recorded here, with finding 9 |
| 15 | One test of the guard's plan check failed once, in the measuring run, and passed in every other run of the unit and on GitHub. Its fixture named the guard's session by a process id and a folder name; the guard caches a proven approval under the session's name in the machine's temporary folder, which outlives a run; the test ends by proving one. The cause is read from the code and was not reproduced | a test decided by a file an earlier run left: H-39's test, not this unit's change. The first occurrence on record of a test failing so | fixed for this fixture: A15. The cache files the guard's tests leave are D-H-40-4 |
| 16 | The pull request's tier-1 run showed a macOS shard of four past two thirds of its limit, 20m53s, after 17.4 and 18.6 minutes on the two units before. D-H-38-3 had left macOS at four until a run showed that | the fourth occurrence of `a-ci-job-keeps-a-margin-under-its-limit`, which is enforced by a test that reads a run and by the reading at P1; the reading named it | fixed: macOS in five shards, A14, and P1 reads the next run. Five is the documented ceiling: D-H-40-3. While the rule's file was edited, a sentence was added under How to apply that the amendment does not name; it was taken out before anything ran |
| 17 | An amendment approved after the unit's commit could not land as a second commit: the plan was closed by the commit of the entry that cites it. The third time the condition was met, after H-35's Amendment 3 and H-38's Amendment 2 | process gap in how a plan closes. No attempt failed here: H-38's record was read before anything was tried | H-40 is folded into one commit on the owner's word, as H-35 and H-38 were; the force-push waits for the owner's word after it. For the owner, as H-38's audit left it: whether a third meeting with no failed attempt owes a rule (`two-strike-compile`) |
| 18 | A tier-2 run restarted on GitHub keeps its id. `tests/live/run_log.py` names a line by that id and the log refuses a second line of one name, so a passing second attempt cannot be recorded once the first is; and `tests/live/release_check.py` asks only that the latest run's id is in the log, so it is satisfied by a line that reads failure. Met when the agent recorded attempt 1 before the owner restarted the run | a tool's edge in code this unit does not change: the first occurrence on record | not fixed: outside the plan. The owner accepted attempt 2 as P2's evidence, in a ruling; the failed line stays. For the owner: a unit or a deferral for a line that names its attempt |
| 19 | The pull request's second tier-1 run waited 3h51m for runners, every job of it, and a tier-2 scenario then failed on a 500 from GitHub's API, while GitHub's status page read operational each time it was asked. The owner named an outage of GitHub's runners | outside this repository. The wait did not count against any job's limit | nothing to fix here. Recorded so that a status page that reads operational is not taken as evidence when a run does not start (`failed-call-is-not-an-answer`) |
| 20 | The tag `v0.25.7` was pushed 42 seconds before the owner's consent in words reached the session, where the runbook's step 7 puts the consent first. The agent had asked for the consent and given the tag's commands in one message | process: the agent handed over an instruction whose precondition, the consent, was not yet met (`state-the-precondition-with-the-instruction`). Nothing was published before the consent: the upload waited on the owner's approval of the deployment | recorded as it happened. The next runbook's step gives the tag's commands only after the consent is on record |
| 21 | `python tests/live/run_log.py show <commit>` ends in a traceback on a line that holds no commit, which every release run's line is. H-38's audit and H-39's each met the same command failing on another field, a line with no scenarios (finding 18 in both) | defect in this repository's own tool, in code this unit does not change; the third time on record that the command is met failing, and `CONTRIBUTING.md` names it | not fixed: outside the plan. The lines were read another way. For the owner: a unit, with H-38's and H-39's findings |
| 22 | While the tier-3 report was read, one script was passed inline to an interpreter and the guard refused it; it was written as a file and run from there. After the commit, two times of the owner's messages were read through `tail`, which is no gate | the script rules, a fourth time in this unit (`a-one-off-script-is-a-file`) | the readers of the report and the script that carries the line are files in the scratchpad, the shell one linted before it ran; recorded here, with findings 9 and 14 |

## What surprised us

- Two outside testers with no access to a session found, between them, a guard that fails open. Every test of
  the guard here gave it a call; none gave it nothing.
- The cache in the project was the finding least believed and the one a container showed in one run: Python
  falls back to the working directory, and the guard had the only call of that function in shipped code.
- The plan was read against the code twice before approval and still counted ten readers. The eleventh is on
  the line after one of the ten.
- The fix for a suite started outside its environment works where it was reported and not on the machine it
  was written on.
- The story page of a project with a badly formed rule now says "0 recorded mistake(s)" where it said 2. The
  two were never dates; the compiler says so on the next commit.
- The finding that had been waived at a commit was not a miss at all. Asked what it was, the answer took one
  reading of the oracle: two entries share a day, and the later one declared the deferral.
- Taking the deferral would not have cleared the check that named it. That was found on a clone in a minute
  and would otherwise have been found by a release run of forty.
- The unit's own test of an amended commit, at 88.8 seconds, sits in the macOS shard that went past the mark.
  A unit that fixes how a run is recorded was the one whose run was too slow.
- Six shards buy almost nothing over five, and five almost a fifth: the hash puts the heavy tests where it
  puts them, and only the measure says where.
- The run that was to show whether five shards were enough waited four hours to start, and then showed it in
  sixteen minutes.
- A run restarted is, to the log, the run that failed. The record of a pass exists on GitHub and in a ruling,
  and not in the line.
