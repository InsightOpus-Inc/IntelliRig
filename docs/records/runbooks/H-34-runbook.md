---
librarian:
  class: record
  as_of: "2026-12-23"
---
# Release runbook: H-34

| | |
|---|---|
| Unit | `H-34` |
| Plan | `docs/records/plans/H-34-plan.md` |
| Commit | the H-34 commit on branch `h34-tier2-round2` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-23, when the code was complete |
| Run by, on | |

## What ships

- **The CI workflow `rig init` writes is valid YAML whichever way IntelliRig was installed (0.25.2).** The
  by-version install step, which an install from PyPI gets, is named without a colon. A project holding the broken
  file gets a valid one at its next `rig update`.
- **Tier 2's runner plays four scenarios as they run.** The identity step accepts the fork account (g05), the App's
  commit names a unit (g06), the direct push skips the local hooks (g07), and the demo check's judge step runs in
  bash on Windows (g08).
- The first PyPI publication becomes 0.25.2: H-31's M4 and M5 publish this version, and M5's tag is `v0.25.2`.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing and starts no run.

## Steps

1. **The pull request.**
   - Preconditions: the H-34 commit made as a tested commit; the owner's word for the push.
   - Then: the agent pushes `h34-tier2-round2` and opens the pull request. Tier 1 runs on it (A3).
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request.
   - Then: the owner merges it.
3. **Tier 2's run (P1).**
   - Preconditions: the merge is on `main`; `live.yml` is enabled.
   - Then: `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads the run, its report
     and the demo repositories' Actions runs, and records it with `python tests/live/run_log.py tier2 <run id>`.

**Stop conditions.** A failed run: read the whole log, the report and the kept repositories' Actions runs before
anything else, and bring what the plan did not reach to the owner as a new finding. A token refused: the secret has
expired (the admin token on 2027-03-22) or lacks a permission `CONTRIBUTING.md` names; the owner makes a new one
and sets it again.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The first run of `live.yml` on `main` after the merge | g01 to g10 pass; g11 to g15 reported as waiting; nothing left in `intellirig-e2e` | run 51394326979 on `8afb44f`, 2026-12-23T17:27:08Z to 17:41:16Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; the cleanup deleted 28 repositories and `intellirig-e2e` and the fork account held none after it |
| P2 | probe | The next nightly run | the same | the nightly `live.yml` run 51587859403 on `8afb44f`, 2026-12-24T12:45:40Z: success |
