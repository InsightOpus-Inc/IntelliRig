---
librarian:
  class: record
  as_of: "2026-12-31"
---
# Release runbook: H-41

| | |
|---|---|
| Unit | `H-41` |
| Plan | `docs/records/plans/H-41-plan.md` |
| Commit | the H-41 commit on branch `h-41` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-31, when the code was complete |
| Run by, on | |

## What ships

IntelliRig 0.25.8. What a project installs or sees change:

- **The session guard starts in Codex on Windows** (Amendment 1). Before, every call there ran unguarded. `rig update`
  brings the new hook line, and each member trusts the changed hook again with `/hooks`, on every system.
- **`rig surface` reads a hook's `commandWindows`** and refuses one the declared surface does not list.
- **`rig surface` refuses a guard's hook that is `async`,** which could block nothing.
- **A Codex session's tokens, largest context and version are in the sessions ledger,** and so on the status and story
  pages (Amendment 2). Lines written before stay as they are. A model with no tokens on record reads "not recorded".

A migration, `0.25.8-codex-windows`, changes no file and says the first item to a project that uses Codex.

For this repository only: tier 3 plays Codex, in Windows Sandbox and in a container, and its runs hold no publication.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing, starts no run of `live.yml`, of tier 3 for
Claude Code or of `publish.yml`, pushes no tag, and changes no setting on GitHub, TestPyPI or PyPI.

## Steps

1. **The pull request (P1).**
   - Preconditions: the H-41 commit made as a tested commit, on the owner's word; the owner's word for the push.
   - Then: the agent pushes `h-41`, opens the pull request, and records its tier-1 run with
     `python tests/live/run_log.py tier1 <run id>`, which prints any job past two thirds of its limit.
2. **The merge.**
   - Preconditions: `tier 1` passed, and P1 names no job past the mark.
   - Then: the owner merges it.
3. **Tier 2's run (P2).**
   - Preconditions: the merge is on `main`.
   - Then: the owner runs `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads it and
     records it.
4. **Tier 3 for Claude Code (P3).**
   - Preconditions: a clean worktree at the merge commit, made by the agent; a terminal signed in to Claude, with
     `ANTHROPIC_API_KEY` removed from it.
   - Then: the owner runs `python tests/live/agent.py` there. The agent records the report.
5. **Tier 3 for Codex (P4, P5).**
   - Preconditions: the same worktree; the owner at the machine to sign in twice; Docker running; at least 14 sessions
     left of the 40 (27 were used before the commit, so 13 are left: the owner is asked for one more first).
   - Then: the agent runs `python tests/live/codex_isolated.py sandbox`, then `container`, and records both.
6. **The publish check, read-only (P6).**
   - Preconditions: tier 1 passed on the push of the merge commit; the main tree is at it.
   - Then: the agent runs the check's own `check()`. It must name no problem before the rehearsal.
7. **The rehearsal on TestPyPI (M2).**
   - Preconditions: P1 to P6 passed.
   - Then: the owner starts `publish.yml` by hand on `main`, approves the `testpypi` deployment and opens the page. Must
     see: 0.25.8.
8. **The publication (M3).**
   - Preconditions: M2 as the owner saw it, and then, in a message of its own, the owner's consent in words for 0.25.8
     by name. The tag's commands are given only after it (H-40's finding 20).
   - Then: the owner tags the merge commit `v0.25.8`, pushes the tag, approves the `pypi` deployment and opens the page.
     The agent reads PyPI's record and verifies the wheel's attestation.
9. **The records commit.**
   - Preconditions: M3 as the owner saw it.
   - Then: the agent prepares the rows and the handoff that tells the site's agent what shipped. The commit is made on
     the owner's word, as a tested commit.

**Stop conditions.** A failed run: read the whole log and the report first. A tier-1 failure on a known flake is run
again. A fault in this unit's own change found on the pull request is fixed on the branch by an amendment the owner
approves; one found after the merge becomes a unit of its own. A Codex session past the 40: stop and ask.

## Rollback

A version on PyPI is never replaced: a fault found after the publication is fixed in the next patch version, and the
owner can yank 0.25.8. Before the tag, the merge is reverted by a pull request. A project that 0.25.8 refuses where
0.25.7 did not lists its `commandWindows` on its surface or takes `async` off the guard's hook; until then it can pin
0.25.7, under which Codex on Windows runs unguarded.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The pull request's tier-1 run | `tier 1` passes; no job past two thirds of its limit | 2027-01-01: run 53098140344 on `ad2741c`: 38 of 38, the slowest job 16m32s |
| P2 | probe | The first run of `live.yml` on `main` after the merge | it passes, and nothing is left in `intellirig-e2e` | 2027-01-01: run 53168457917 on `25c92e5`: passed, nothing left |
| P3 | probe | Tier 3 for Claude Code on the merge commit | 39 of 39 plays pass | 2027-01-01: 38 of 39 (a12, play 2), accepted by the owner for 0.25.8 (H-41 audit) |
| P4 | probe | Tier 3 for Codex in Windows Sandbox on the merge commit | c01 to c07 pass, from a clean tree | 2027-01-01: passed, 7 of 7 |
| P5 | probe | The same in a Linux container | the same | 2027-01-01: 6 of 7 in each of two runs (c01), accepted by the owner for 0.25.8 (H-41 audit) |
| P6 | probe | The publish check run locally at the merge commit, read-only | no problem named | 2027-01-01: "may be published" for a run by hand on `refs/heads/main` and for a tag push of `refs/tags/v0.25.8`, exit 0 each |
| M2 | probe | The project's page on TestPyPI after the rehearsal | 0.25.8 | run 53175952397 on `25c92e5`; the owner, 17:52:28Z: "testpypi page shows 0.25.8" |
| M3 | probe | The project's page on PyPI after the tag | 0.25.8 | run 53176372006 from `v0.25.8`; the owner, 17:55:28Z: "pypi page shows 0.25.8" |
