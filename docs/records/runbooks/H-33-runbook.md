---
librarian:
  class: record
  as_of: "2026-12-22"
---
# Release runbook: H-33

| | |
|---|---|
| Unit | `H-33` |
| Plan | `docs/records/plans/H-33-plan.md` |
| Commit | the H-33 commit on branch `h33-tier2-runner` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-22, when the code was complete |
| Run by, on | |

## What ships

- **`rig gates --ci` judges an approved plan on a machine with no git identity (0.25.1).** In CI, neither the
  approval nor an amendment's ruling is compared with the machine's git identity; the seals still are. Locally, a
  repository with no git identity is named as such.
- **Tier 2's runner keeps up with the gates.** The demo repositories carry the bot's git identity, every subject
  names a unit, the check is read from the workflow run with the failing job's log, and g09's commit made without
  hooks is pushed without them.
- **`CONTRIBUTING.md`** lists the admin token's permissions.
- The first PyPI publication becomes 0.25.1: H-31's M4 and M5 publish this version, and M5's tag is `v0.25.1`.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing and starts no run.

## Steps

1. **The pull request.**
   - Preconditions: the H-33 commit made as a tested commit; the owner's word for the push.
   - Then: the agent pushes `h33-tier2-runner` and opens the pull request. Tier 1 runs on it (A3).
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request.
   - Then: the owner merges it.
3. **Tier 2's run (P1).**
   - Preconditions: the merge is on `main`; `live.yml` is enabled (since H-32); the admin token has Variables read
     and write (H-31 audit, "Step 5").
   - Then: `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads the run and its
     report, and records it with `python tests/live/run_log.py tier2 <run id>`.

**Stop conditions.** A failed run: read the whole log and the report before anything else, and bring what the plan
did not reach to the owner as a new finding. A token refused: the secret has expired (the admin token on
2027-03-22) or lacks a permission `CONTRIBUTING.md` names; the owner makes a new one and sets it again.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The first run of `live.yml` on `main` after the merge | g01 to g10 pass, g05 included; g11 to g15 reported as waiting; nothing left in `intellirig-e2e` | run 51250579229 on `cb109d0`, 2026-12-23T04:50:30Z to 05:04:50Z: failed, 6 of 15 passed (H-31 audit, step 5) |
| P2 | probe | The next nightly run | the same | the nightly `live.yml` run 51334291357 on `cb109d0`, 2026-12-23T12:39:01Z: failed the same way, and kept four more demo repositories (H-31 audit, step 5) |
