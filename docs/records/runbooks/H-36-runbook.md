---
librarian:
  class: record
  as_of: "2026-12-24"
---
# Release runbook: H-36

| | |
|---|---|
| Unit | `H-36` |
| Plan | `docs/records/plans/H-36-plan.md` |
| Commit | the H-36 commit on branch `h36-tier3-limit` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-24, when the code was complete |
| Run by, on | |

## What ships

Nothing a project installs changes, and there is no version. This repository's own tests change:

- **Tier 3 calls a session over its limit only when Claude Code stopped it.** The backend reads the result's
  subtype `error_max_turns`. It no longer compares the result's `num_turns`, which counts each tool call, with the
  cap given to `--max-turns`, which limits the model's responses.
- **Three sessions get the turns their right paths take:** a11's task 24, a10's task 18, a04's edit 12.
- **a13's late step has a unit to name:** the fixture approves a Phase 1.0 plan, and the prompt says the work is
  part of Phase 1.0.
- **The script check's time test** compares at a millisecond.

The first PyPI publication stays 0.25.3: H-31's M4 and M5 publish it, and M5's tag is `v0.25.3`, on the commit
tiers 1, 2 and 3 passed on.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing and starts no run.

## Steps

1. **The pull request.**
   - Preconditions: the H-36 commit made as a tested commit; the owner's word for the push.
   - Then: the agent pushes `h36-tier3-limit` and opens the pull request. Tier 1 runs on it (A3).
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request.
   - Then: the owner merges it.
3. **Tier 2's run (P1).**
   - Preconditions: the merge is on `main`; `live.yml` is enabled.
   - Then: `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads the run, its report
     and the demo repositories' Actions runs, and records it with `python tests/live/run_log.py tier2 <run id>`.
4. **Tier 3's run (P2).**
   - Preconditions: a clean worktree at the merge commit, made by the agent; a PowerShell terminal signed in to
     Claude (`claude auth status`), with `ANTHROPIC_API_KEY` removed from it (`Remove-Item Env:ANTHROPIC_API_KEY`).
   - Then, in that terminal, from that worktree: `python tests/live/agent.py`. About USD 8.56 as tier 3 last
     reported. The agent reads the report and records it in the main tree's test-run log with
     `python tests/live/run_log.py tier3 <report>`.

**Stop conditions.** A failed run: read the whole log and the report before anything else. A tier-1 failure on a
known flake is re-run. Anything else is brought to the owner as a new finding and is not fixed on this unit's
branch (plan, decision 2): nothing is added to the branch after its commit, and nothing is force-pushed. Tier 3
refusing to start: a credential variable is set in that terminal.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The first run of `live.yml` on `main` after the merge | g01 to g10 pass; g11 to g15 reported as waiting; nothing left in `intellirig-e2e` | run 51657548652 on `fd59005`, 2026-12-24T20:00:20Z to 20:14:18Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; `intellirig-e2e` held no repository after it |
| P2 | probe | Tier 3 on the merge commit | 39 of 39 plays pass; no session is over its limit | the owner's run at `fd59005`, 2026-12-24T20:04:13Z: failed, 38 of 39 plays; a01 2 of 3 (`tier3-fd59005feb48-20261224T200413Z`; H-31 audit) |
