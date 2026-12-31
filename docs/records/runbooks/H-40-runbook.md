---
librarian:
  class: record
  as_of: "2026-12-30"
---
# Release runbook: H-40

| | |
|---|---|
| Unit | `H-40` |
| Plan | `docs/records/plans/H-40-plan.md` |
| Commit | the H-40 commit on branch `h-40` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-30, when the code was complete |
| Run by, on | |

## What ships

IntelliRig 0.25.7. What a project installs or sees change:

- **The session guard refuses a hook call it cannot read as a call.** Empty input, and an object that names no
  tool in `tool_name`, were each let through by `rig guard claude-code` and `rig guard codex` with nothing
  judged. Each is now refused with the halt, and the refusal of the second names the fields that arrived.
  What Claude Code and Codex send today is answered as before.
- **`rig approve <plan> --show` exits 1 when it prints a `PROBLEM:` line,** and 0 otherwise. What it prints
  is unchanged.
- **A rule's strike is a date.** `rig compiler --check`, and with it `rig verify` and `rig contribute`,
  refuses a rule whose `occurrences` or `refused` holds an item that is not one, naming the rule, the field
  and the item. Every reader of the lists gives each strike as its day and leaves out an item that is not a
  date, so the story page prints no mapping.
- **The guard's cache stays out of the project.** On a machine with no temporary folder it can write, the
  cache goes to `rig/reports/guard-cache/`, which git ignores, where it was written into the project's root
  as `rig-guard/`.
- **`rig compiler --check` prints a seed's check the project does not run under `seed:`,** with where to
  switch it on, and counts it apart: a project fresh from `rig init` reads `0 failing, 0 in backlog, 1 seed
  check(s) not run here`, where it read `1 in backlog`.
- **A commit made again with `git commit --amend` finds its release run** (Amendment 2, D-H-24-1). A release
  run's line in the test-run log gains `content`, and `rig test-runs verdict <commit>` finds a run by it,
  where it said no run was recorded. A line written before 0.25.7 is read as it was.
- **The missed-pickup oracle tells two units of one day apart** (Amendment 2). A deferral declared by a later
  entry of a unit's own day is no longer a finding against that unit. A project may see such a finding leave
  `rig oracles`; none is added.

No migration: nothing a project holds moves or changes shape. Two costs, as the plan states them:

- An agent that calls `rig guard claude-code` or `rig guard codex` with another contract's field names is
  refused on every call, where it was let through with nothing judged.
- A project that holds a rule whose strike is not a date has its next commit refused by the compiler's check
  until each strike is written as its date. `BOOTSTRAP.md`'s note on the version says how.

For this repository only: the suite puts the folder of the Python that runs it first on PATH, `temp/` is
scratch, and `CONTRIBUTING.md` names `pip` among what a machine needs.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its
preconditions (`state-the-precondition-with-the-instruction`). The agent merges nothing, starts no run of
`live.yml`, of tier 3 or of `publish.yml`, pushes no tag, and changes no setting on GitHub, TestPyPI or PyPI.

## Steps

1. **The pull request.**
   - Preconditions: the H-40 commit made as a tested commit, on the owner's word; the owner's word for the
     push.
   - Then: the agent pushes `h-40` and opens the pull request. Tier 1 runs on it. The agent records the run
     with `python tests/live/run_log.py tier1 <run id>`, which prints any job past two thirds of its limit
     (P1).
   - As it went, 2026-12-30: the first commit, `edabc9d`, was pushed and pull request #13 opened; its tier-1
     run, 52695531213, passed with one macOS shard of four past the mark. Amendment 3 put macOS in five
     shards and folded the unit into one commit. The run P1 reads is the one the force-push of that commit to
     the pull request's branch starts, on the owner's word; it has 38 jobs.
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request, and P1 names no job past the mark. A fault the run
     shows in this unit's own change is fixed on the branch first, by an amendment the owner approves.
   - Then: the owner merges it.
3. **Tier 2's run (P2).**
   - Preconditions: the merge is on `main`; `live.yml` is enabled.
   - Then: `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads the run, its
     report and the demo repositories' Actions runs, and records it with
     `python tests/live/run_log.py tier2 <run id>`.
4. **Tier 3's run (P3).**
   - Preconditions: a clean worktree at the merge commit, made by the agent; a PowerShell terminal signed in
     to Claude (`claude auth status`), with `ANTHROPIC_API_KEY` removed from it
     (`Remove-Item Env:ANTHROPIC_API_KEY`).
   - Then, in that terminal, from that worktree: `python tests/live/agent.py`. The agent reads the report and
     records it in the main tree's test-run log with `python tests/live/run_log.py tier3 <report>`. A play
     that fails is put to the owner before any tag. This is the first tier-3 run on a guard that refuses a
     payload with no tool: a play refused with "names no tool in `tool_name`" is this unit's fault and stops
     the release.
5. **The publish check, read-only (P4).**
   - Preconditions: tier 1 passed on the push of the merge commit to `main`; the main tree is at the merge
     commit.
   - Then: the agent runs the check's own `check()` for a run started by hand at the merge commit, with the
     real runs read through `gh`. It changes nothing. It must name no problem before the rehearsal.
6. **The rehearsal on TestPyPI (M1).**
   - Preconditions: P1 to P4 passed; the trusted publisher on TestPyPI is the one 0.25.6 used.
   - Then: the owner starts `publish.yml` by hand on `main`, approves the `testpypi` deployment, and opens the
     project's page on TestPyPI. Must see: the page shows 0.25.7. That version is then spent on TestPyPI.
7. **The publication (M2).**
   - Preconditions: M1 as the owner saw it; the owner's consent in words, for 0.25.7 by name. The three
     consents on record each name one earlier version and none covers this one.
   - Then: the owner tags the merge commit `v0.25.7`, pushes the tag, approves the `pypi` deployment, and
     opens the project's page on PyPI. The agent reads PyPI's record of the version and verifies the wheel's
     attestation, as at the three publications before.
8. **The records commit.**
   - Preconditions: M2 as the owner saw it.
   - Then: the agent prepares the publication's rows and a handoff document here, in `docs/records/`, that
     tells the site's agent what shipped and under which version, with what each finding of the two reports
     came to. The site's repository is not edited from here (`never-edit-a-repository-another-agent-holds`).
     The commit is made on the owner's word, as a tested commit (`a-records-commit-is-a-tested-commit`).

**Stop conditions.** A failed run: read the whole log and the report before anything else. A tier-1 failure
on a known flake is re-run. A fault the pull request's run shows in this unit's own change is fixed on the
branch before the merge, by an amendment the owner approves; a fault found after the merge is reported and
becomes a unit of its own. Tier 3 refusing to start: a credential variable is set in that terminal. P4 naming
a problem: the rehearsal is not started.

## Rollback

A version on PyPI is never replaced. A fault found after the publication is fixed in the next patch version;
0.25.7 can be yanked on PyPI by the owner, which leaves it installable by its exact pin and hides it from a
plain install. Before the tag, the merge is reverted by a pull request like any other change. A project that
0.25.7 refuses where 0.25.6 did not, by either cost above, can pin 0.25.6 until it has changed what is
refused.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The pull request's tier-1 run, recorded with `run_log.py tier1` | `tier 1` passes; no job past two thirds of its limit | run 52827670058 on pull request #13 at `6fd157d`, created 2026-12-30T19:52:25Z and run 23:43:58Z to 2026-12-31T00:00:16Z after a wait for runners: passed, 38 of 38 jobs, no job past the mark, the slowest a macOS shard of five at 16m06s (`tier1-52827670058`); again on the push of the merge `1b6e077`, run 52867267804: 38 of 38, the slowest 15m56s. The first run, 52695531213 on `edabc9d`, had a macOS shard of four at 20m53s (Amendment 3) |
| P2 | probe | The first run of `live.yml` on `main` after the merge | every scenario that runs today passes; nothing left in `intellirig-e2e` | run 52868172373 on `1b6e077`: attempt 1, 2026-12-31T00:10Z to 00:24Z, failed on g07 alone, GitHub answering 500 to one call; attempt 2, 00:27Z to 00:42Z, passed, g01 to g10 passed, g11 to g15 reported as waiting, and `intellirig-e2e` held no repository after it. The log's line for the run is attempt 1's; the owner accepted attempt 2 (H-40 audit) |
| P3 | probe | Tier 3 on the merge commit | 39 of 39 plays pass; no session is over its limit | the owner's run at `1b6e077`, 2026-12-31T00:10:56Z: passed, 39 of 39 plays, 42 sessions, none over its cap, no play refused for naming no tool (`tier3-1b6e077fbd73-20261231T001056Z`) |
| P4 | probe | The publish check run locally at the merge commit, read-only | no problem named | 2026-12-31T00:44:34Z: no problem named; "may be published" for a run by hand on `refs/heads/main` and for a tag push of `refs/tags/v0.25.7`, exit 0 each (H-40 audit) |
| M1 | probe | The project's page on TestPyPI after the rehearsal | 0.25.7 | run 52873181413 on `1b6e077`, 2026-12-31T00:46Z to 00:48Z: 0.25.7 on TestPyPI; the owner, 00:48:23Z: "https://test.pypi.org/project/intellirig/0.25.7/ is ready" (H-40 audit) |
| M2 | probe | The project's page on PyPI after the tag | 0.25.7 | run 52873817689 on the tag `v0.25.7` at `1b6e077`, 2026-12-31T00:51Z to 00:53Z: 0.25.7 on PyPI; the owner, 00:53:39Z: "ok approved. pypi. deployed." (H-40 audit) |
