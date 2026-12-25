---
librarian:
  class: record
  as_of: "2026-12-23"
---
# Release runbook: H-35

| | |
|---|---|
| Unit | `H-35` |
| Plan | `docs/records/plans/H-35-plan.md` |
| Commit | the H-35 commit on branch `h35-stop-hook-and-history` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-23, when the code was complete |
| Run by, on | |

## What ships

- **A session ends when IntelliRig is not installed (0.25.3).** Claude Code's `Stop` hook has its own command,
  which exits 0 when the guard cannot start. `rig update` writes it into a project's settings and surface.
- **Tier 3 lets an agent run `rig`.** Its allowed tools include `Bash(rig *)` and `PowerShell(rig *)`.
- **The commit hook judges what a commit holds.** Level 1 runs in a worktree of the staged snapshot. `surface` and
  `enforcers` also run in the checkout.
- **History before a first push.** A commit made before adoption is listed as not judged, and a ruled starting
  point, `ci.judged_after`, opens a person's own branch. `rig verify` gains two advisories.
- The first PyPI publication becomes 0.25.3: H-31's M4 and M5 publish this version, and M5's tag is `v0.25.3`.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing and starts no run.

## Steps

1. **The pull request.**
   - Preconditions: the H-35 commit made as a tested commit; the owner's word for the push.
   - Then: the agent pushes `h35-stop-hook-and-history` and opens the pull request. Tier 1 runs on it (A16).
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request.
   - Then: the owner merges it.
3. **Tier 2's run (P1).**
   - Preconditions: the merge is on `main`; `live.yml` is enabled.
   - Then: `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads the run, its report
     and the demo repositories' Actions runs, and records it with `python tests/live/run_log.py tier2 <run id>`.
4. **Tier 3's run (P2).**
   - Preconditions: tier 2 passed on the merge commit; a clean worktree at the merge commit, made by the agent; a
     PowerShell terminal signed in to Claude (`claude auth status`), with `ANTHROPIC_API_KEY` removed from it.
   - Then, in that terminal, from that worktree: `python tests/live/agent.py`. About USD 8 to 9 as tier 3 last
     reported. The agent reads the report and carries its line into the main tree's test-run log.
5. **The handoff to the reporting project.**
   - Preconditions: the first PyPI publication (H-31 M5) is done.
   - Then: the agent writes a handoff document in this repository saying what shipped. It edits nothing there.

**Stop conditions.** A failed run: read the whole log and the report before anything else, and bring what the plan
did not reach to the owner as a new finding. Tier 3 refusing to start: a credential variable is set in that terminal.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The first run of `live.yml` on `main` after the merge | g01 to g10 pass; g11 to g15 reported as waiting; nothing left in `intellirig-e2e` | run 51616533996 on `e34d564`, started 2026-12-24T15:38:07Z, 770 s: passed, g01 to g10 passed, g11 to g15 reported as waiting; `intellirig-e2e` held no repository after it |
| P2 | probe | Tier 3 on the merge commit | 39 of 39 plays pass | the owner's run at `e34d564`, 2026-12-24T15:40:06Z: failed, 35 of 39 plays; a11 1 of 3, a13 1 of 3 (`tier3-e34d56401ef0-20261224T154006Z`; H-36 audit) |
