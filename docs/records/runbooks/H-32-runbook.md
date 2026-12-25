---
librarian:
  class: record
  as_of: "2026-12-22"
---
# Release runbook: H-32

| | |
|---|---|
| Unit | `H-32` |
| Plan | `docs/records/plans/H-32-plan.md` |
| Commit | the H-32 commit on branch `h32-fork-login` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-22, when the code was complete |
| Run by, on | |

## What ships

- **Tier 2 names the fork account:** `tests/live/settings.json` `fork_account`, so the fork scenario (g05) can be
  played against the private demo repositories of `intellirig-e2e`.
- **The owner's ruling `demo-repositories-stay-private`** in `rig/records/rulings.json`.
- Nothing a project installs changes; the version stays 0.25.0.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing, turns on no workflow and starts no run.

## Steps

1. **The pull request.**
   - Preconditions: the H-32 commit made as a tested commit; the owner's word for the push.
   - Then: the agent pushes `h32-fork-login` and opens the pull request. Tier 1 runs on it (A2).
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request.
   - Then: the owner merges it.
3. **Tier 2 turned on.**
   - Preconditions: the merge is on `main`; the four secrets are set (H-31 audit, "Step 5"); `intellirig-e2e`
     holds no repository; it has a free seat.
   - Then: `gh workflow enable live.yml -R InsightOpus-Inc/IntelliRig`. From here the nightly schedule runs too.
4. **Tier 2's first run (P1).**
   - Preconditions: step 3.
   - Then: `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads the run and its
     report, and records it with `python tests/live/run_log.py tier2 <run id>`.

**Stop conditions.** A failed run: read the whole log and the report before anything else. Repositories from a
failed run are kept for `keep_days` and are deleted by the next run's sweep. The fork scenario refused an
invitation: the seat is not free; see what holds it in the organization's people. A token refused: the secret has
expired or lacks a permission H-13 Amendment 1 names; the owner makes a new one and sets it again.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The first run of `live.yml` on `main` after the merge | every scenario that runs today passes, g05 included; the waiting ones reported as waiting; nothing left in `intellirig-e2e` | run 51187403679 on `8e39e8b`, 2026-12-22T22:32:52Z to 22:38:51Z: failed, 0 of 15 passed, g11 to g15 reported as waiting; ten demo repositories kept as a failed run's are (H-31 audit, step 5) |
| P2 | probe | The next nightly run | the same | the nightly `live.yml` run 51334291357 on `cb109d0`, 2026-12-23T12:39:01Z: failed, as run 51250579229 had (H-31 audit, step 5) |
