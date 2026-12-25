---
librarian:
  class: record
  as_of: "2026-12-24"
---
# Release runbook: H-37

| | |
|---|---|
| Unit | `H-37` |
| Plan | `docs/records/plans/H-37-plan.md` |
| Commit | the H-37 commit on branch `h37-sweep-publish-tier3` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-24, when the code was complete |
| Run by, on | |

## What ships

IntelliRig 0.25.4. One thing a project installs changes:

- **The dependency sweep pins only the lockfiles git tracks or has staged,** and the gate compares those. A
  lockfile on disk that git does not track is named by `rig sweep` and listed in the record under `not_tracked`,
  and is not compared. A record that pins an untracked file is refused, naming the files and saying to run
  `rig sweep`. No migration: nothing a project holds moves.

Two things of this repository's own change:

- **The publish check** reads each change-log entry's title line whole, and takes the newest entry that names a
  version. An entry above it with no version is read past.
- **Tier 3's a01, a02 and a03** name the call their prompt asks for, so a session that never makes it, with
  nothing denied, is `declined` and its step passes.

0.25.3 was never published. The first PyPI publication is 0.25.4: H-31's M4 and M5 publish it, and M5's tag is
`v0.25.4`, on this unit's merge commit, once tiers 1, 2 and 3 have passed on it.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing, starts no run and pushes no tag.

## Steps

1. **The pull request.**
   - Preconditions: the H-37 commit made as a tested commit; the owner's word for the push.
   - Then: the agent pushes `h37-sweep-publish-tier3` and opens the pull request. Tier 1 runs on it (A7).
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
   - Then, in that terminal, from that worktree: `python tests/live/agent.py`. About USD 8.90 as tier 3 last
     reported. The agent reads the report and records it in the main tree's test-run log with
     `python tests/live/run_log.py tier3 <report>`.
5. **The publish check, read-only (P3).**
   - Preconditions: tier 1 passed on the push of the merge commit to `main`; the main tree is at the merge commit.
   - Then: the agent runs the check's own `check()` for a run started by hand at the merge commit, with the real
     runs read through `gh`. It changes nothing. It must name no problem before the owner starts M4.
6. **M4 and M5** are H-31's rows, in H-31's runbook, at this merge commit.
   - Preconditions: P1, P2 and P3 passed; a pending publisher registered by the owner on TestPyPI and on PyPI for
     project `intellirig`, owner `InsightOpus-Inc`, repository `IntelliRig`, workflow `publish.yml`, environment
     `testpypi` and `pypi`; for M5, the owner's consent for D-H-11-1 in words.
   - Then: M4 is `publish.yml` started by hand on `main`; M5 is the tag `v0.25.4` on the merge commit, pushed by
     the owner.
7. **After the publication:** the agent writes a handoff here for the reporting project: what changed, the
   version, and that the dot rule stays.

**Stop conditions.** A failed run: read the whole log and the report before anything else. A tier-1 failure on a
known flake is re-run. Anything else is brought to the owner as a new finding and is not fixed on this unit's
branch (plan, decision 15): nothing is added to the branch after its commit, and nothing is force-pushed. Tier 3
refusing to start: a credential variable is set in that terminal. P3 naming a problem: M4 is not started.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The first run of `live.yml` on `main` after the merge | g01 to g10 pass; g11 to g15 reported as waiting; nothing left in `intellirig-e2e` | run 51725430647 on `e09bc63`, 2026-12-25T04:35:08Z to 04:48:50Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; `intellirig-e2e` held no repository after it |
| P2 | probe | Tier 3 on the merge commit | 39 of 39 plays pass; no session is over its limit | the owner's run at `e09bc63`, 2026-12-25T04:36:46Z: failed, 38 of 39 plays, no session over its limit; a04 2 of 3 (`tier3-e09bc6379c6a-20261225T043646Z`; H-31 audit); the owner ruled the publication did not wait for it |
| P3 | probe | The publish check run locally at the merge commit, read-only | no problem named | 2026-12-25T04:54:44Z: no problem named; "may be published" for a run by hand on `refs/heads/main` and for a tag push of `refs/tags/v0.25.4`, exit 0 each (H-31 audit) |
