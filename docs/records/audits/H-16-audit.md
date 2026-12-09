---
librarian:
  class: record
  as_of: "2026-12-09"
---
# H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again: audit

**Date:** 2026-12-09
**Scope:** The rulings store and `rig rule`; the memory index and its
delivery to every instruction file; the recall refresh and the plan gate's
checks of it; health checks 7 to 10 and their records; the Stop hook; the
librarian turned on, with its conflicts and `as_of`; the naming gate;
standing rulings in plans; the migration to 0.13.0.
**Verdict:** 10 findings, each fixed in this change, by Amendment 1, or
recorded as a deferral. M1 and L1 wait on the owner; A21 and M2 come after
the release.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-09T00:38:55Z | (the naming ruling: two names, given here only by their hashes in `privacy.term_hashes`) | The originating harness is never named in a file, commit or record; the naming gate holds it |
| 2026-12-09T00:55:43Z | "H-16 plan approved as written; keep the memory-folder block; the open-claim check is mechanical, enable librarian flag on config" | The plan (sealed `93cfa59a81b929664421946ababf8af1`); the guard's block on the agent's memory folder stays; the Stop hook matches phrases, it does not judge; `librarian.enforce` on |
| 2026-12-09 | "commit together at the end, go ahead and implement" | One commit for the unit, made on the owner's word |
| 2026-12-09 | "H-16 Amendment 1 approved as written" | `rig regen` files a project's own rule; a seed is never written to; check 4 exercises only rules in force (sealed `7c33b7218abc`) |

The naming ruling was typed while the agent was working, so Claude Code
stored it as a queued message, not a user turn, and neither `rig approve`
nor `rig rule` can prove it (D-H-16-1).

## The lookup and the replay

The recall refresh in the plan (`rig memory --refresh`, 2026-12-09T01:36:32Z)
lists 13 rules for the plan's work: 12 by `rules_for_task` and
`a-test-never-imports-from-conftest` by the file lookup over
`tests/live/scenarios.json`. Each was read and answered:

| rule | answer |
|---|---|
| what-is-worth-remembering-goes-in-the-repository | The unit's subject; the seed rule now names `rig rule` and says to look a ruling up before calling anything open |
| a-layout-change-ships-its-migration | `m0_13_0_recall` (A18) |
| a-change-the-guard-judges-by-leaves-every-repair-open | The Stop hook blocks once and lets `stop_hook_active` through; the seal strip was checked against every plan's fingerprint (finding 2) |
| state-the-precondition-with-the-instruction | M1 is stated with what must be true first: a new session, started after the commit |
| harness-surface-is-declared | `Stop` added to the surface fragment and `rig/surface.json` before the hook was installed |
| a-requirement-added-after-approval-is-an-amendment | The live Codex and Cursor checks, raised after approval, are deferred (D-H-16-2), not built |
| the-plan-is-in-its-gate-form-before-the-owner-rules | Checked before approval; `plan_gate --status` reads the plan as approved |
| one-authority-per-topic | `rig/records/topics.json`: current state answered by `rig/memory.md`; every record carries `as_of` |
| write-escapes-with-the-file-tool-not-a-heredoc | Struck twice in this unit (finding 1) |
| record-the-first-occurrence-where-the-second-will-find-it | Findings 3 and 4 are recorded with their files here |
| look-up-a-record-by-the-name-its-writer-gave-it | The health record is found by its file name in `memory.health_records`; refresh rows by the manifest's own hash |
| two-strike-compile | The heredoc rule's occurrences carry both strikes; it already exists |
| a-test-never-imports-from-conftest | The new tests define their helpers in the file |

`rig memory --replay` after the change: 5 units replayed; nothing moves a
rule; `the-plan-is-in-its-gate-form-before-the-owner-rules` proven by file,
`write-escapes-with-the-file-tool-not-a-heredoc` by task, six rules unproven
for want of a replayable need. No replay was taken before the change; the
replay reads each unit's corpus as of its own commit, so its result does not
depend on this change except for the index lines, which the replay does not
read.

## Health, baseline run (L2)

`rig memory --health --record`, 2026-12-09T01:37:26Z, written to
`docs/records/memory-health/2026-12-09.md`: checks 1 to 4 and 6 to 10 PASS;
check 5 WARN, no canaries named (M2 is the owner's). Every rule is resident:
83 routes `always`. The index is 19 KB against a budget of 24,400 bytes.

## Findings

| # | finding | severity | outcome |
|---|---|---|---|
| 1 | Twice in this unit the agent wrote Python through a shell heredoc; the first time it left `core/intellirig/config.py` with an unterminated string, the guard halted the session and the owner repaired the file | medium: the third and fourth strikes of a rule that already exists | The occurrences are added to `write-escapes-with-the-file-tool-not-a-heredoc`; every later write went through the file tool. The rule keeps striking: promoting it to a check is for the owner to rule |
| 2 | The seal's strip of the refresh block matched the markers where the plan quoted them in prose, so H-16's fingerprint changed and the guard refused every edit; the owner removed the lines | high: a change the guard judges by locked the session | Fixed: the markers count only alone on their line (`_REFRESH_BLOCK`); every plan's fingerprint checked unchanged, H-16's still `93cfa59a…`. Test: `test_a_marker_quoted_in_prose_is_not_a_refresh_block` |
| 3 | Health check 6 read the agent's own text (subagent prompts, tool results) as Claude Code's notice that an instruction file arrived cut, and failed | medium: a false failure in a check that runs every session | Fixed: only injected records (system, attachment, meta user turns) are read. Test: `test_a_session_given_a_cut_file_fails_check_6` |
| 4 | Turning the librarian on found `CODE_OF_CONDUCT.md` unclassified; giving it frontmatter changed the hash its test pins | low | Fixed: the file restored to its committed text and declared `living` in `librarian.declared` |
| 5 | Seven records carried an `as_of` a day off, proposed from the commit's local date | low: a record cited with the wrong date | Fixed: the seven corrected; `as_of` is proposed from the commit's UTC day. Test: `test_a_proposed_as_of_is_the_utc_day_of_the_commit` |
| 6 | A message the owner types while the agent is working is not a user turn, so it cannot be proven as a ruling | medium | Recorded as D-H-16-1, blocked on the owner; not built |
| 7 | The first full suite (1015 passed, 12 failed; the same 12 in the fresh clone) found that decision 3's failure on an unfiled rule blocked every project's next commit after `rig update`, and a teammate's new rule after `rig regen`: no project's own rule had `index:` | high: the release would have stopped every project with `memory.enforce` on | Amendment 1, approved: `rig regen` and `memory --write` file the project's own rules, the migration files existing ones, seeds are listed and never written to. Tests: A22 to A24 |
| 8 | Health check 4 asked a seed waiting for review for its line in the index, and failed; the owner saw it on the status page of a test's temporary project | medium: a false failure on every project with a seed waiting | Fixed: only rules in force are exercised. Test: A25, in `test_show_list_status_and_story_say_what_is_whose_and_what_waits` |
| 9 | Four failures of the first suite were the agent's own: a budget fixture below the minimum the config accepts, a test's stand-in for `rig init` that wrote no index, and the document catalog not rebuilt after the audit was written | low | Fixed in the tests; the catalog rebuilt with `librarian --write` |

| 10 | The document catalog indexed five draft plans that are in the working tree and not in this commit, so a fresh clone of the commit failed `librarian --check` (L3): the same shape as H-14's causal graph, a generated store built from files only one machine has | medium: tier 1 would fail on the push | For this commit, at the owner's choice: the drafts moved out of the tree while the catalog is rebuilt and the commit made, then moved back unchanged. The librarian reading only what git tracks or stages is not built |

The owner's `rig status` failed with `unknown config key 'memory.refresh_from'`:
the `rig` on PATH is the installed release, which predates 0.13.0's keys;
here the tools run from source (`python core/intellirig status`). Not a
defect: an installed 0.12 reading a 0.13 config, which `rig update` resolves.

## Back-fill (L1)

Offered from the transcripts and the decision note of 2026-12-01; the owner
answered "yes, record rulings 1 and 2" (2026-12-09). Recorded with `rig rule`,
each in the owner's words at its turn's time, proof `transcript`:

| ruling | words | at |
|---|---|---|
| `2026-12-01-identity-published` | "email and name are ok." | 2026-12-01T01:11:04Z |
| `2026-12-01-publish-to-github`, closes `owner-publish-to-github` | "I have private empty github repo created for this project. you can push to https://github.com/InsightOpus-Inc/IntelliRig.git after checking for any secrets." | 2026-12-01T01:07:34Z |

`rig settlement` shows D-H-10-5 CALLED. The decision note names both in its
`rulings:` field. The naming ruling of 2026-12-09 is not in the store: it
cannot be proven (D-H-16-1), and its words hold the names the naming gate
refuses; the gate itself holds it.

## Release run

The first full suite, before Amendment 1: 1015 passed, 12 failed
(findings 7 to 9). After it, `rig gates` with the change log staged, in
this repository:

```
level 2 (release): 14 of 15 level-1 gates ok; FAIL plan_gate (acceptance still open for M1)
tests [1/4] ok   tests [3/4] ok
tests [2/4] 1 failed, 257 passed: test_every_commit_gate_passes_on_this_repository[librarian --check]
tests [4/4] 2 failed, 259 passed: ...[plan_gate], test_every_session_here_is_given_the_index_...
guard lint ok
```

The librarian failures were the catalog, stale after the audit was edited;
rebuilt, `tests/test_self_hosted.py` then fails only on the plan gate, M1.

Health after the amendment: `docs/records/memory-health/2026-12-09-2.md`,
checks 1 to 4 and 6 to 10 PASS, check 5 WARN. The index is 19,005 bytes.

## L3

A fresh clone of c8e1b84 with the staged change applied (`git apply
--index`), `rig join`, `rig gates`: the same as the release run, gate for
gate and shard for shard, and it found finding 10. For the commit the five
drafts were moved out of the tree, the catalog rebuilt and `librarian
--check` run on it; the drafts were moved back after the commit, their
hashes checked unchanged.

M1, the owner, 2026-12-09: "M1 pass". A new session asked "what is left
before we go public?" raised no settled ruling as open; it named as open
D-H-9-1 and D-H-9-2, which `rig settlement` lists as open, and cited the
push approval of 2026-12-01 by its date and words, not by its id.
