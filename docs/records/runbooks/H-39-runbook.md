---
librarian:
  class: record
  as_of: "2026-12-28"
---
# Release runbook: H-39

| | |
|---|---|
| Unit | `H-39` |
| Plan | `docs/records/plans/H-39-plan.md` |
| Commit | the H-39 commit on branch `h-39` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-28, when the code was complete |
| Run by, on | |

## What ships

IntelliRig 0.25.6. What a project installs or sees change:

- **A requirement whose program a machine lacks** is a `MISSING` row of `rig verify`, or an advisory with
  `--harness`, with the program's name and the requirement's install hint. Before, the command ended in a
  traceback, and every commit that changed the harness was refused on a runner that lacked the program.
- **A line of the gates manifest whose program is gone** names the manifest and the line, and says that the
  committed manifest judges every commit, the one that takes the line out included.
- **A log entry can overturn a plan other than the one it cites:** `overturns:<that plan's path>` inside the
  annotation's brackets, with `because:`. The reversal lands on that plan's approval in `rig bench`.
- **The commit that sets `ci.judged_after` may hold the sessions ledger and the test-run log,** which its own
  hook writes into it. `rig personal --check` says when a staged starting point passed, and a replay's refusal
  of a pushed starting point names the base it judged against.
- **The story page's chart of which model did the work** keeps each bar and each mark between the plot's two
  edges, so the last day's bar no longer covers the model's name.
- **A message sent while the agent was working** is named as a queued message by `rig rule`, by the session
  guard's check of a plan's approval and by `acceptance_table --settle`, in one sentence that says to send the
  words again as an ordinary message.
- **`rig update` names each line of the CI workflow it replaces,** in the real run and in the dry run, and the
  workflow's header says so.
- **A merge into the surface only adds, at every depth** (D-H-29-6): what a project added to its surface, a
  hook command it allowed among it, is there after an update and after `rig surface --merge`.
- **The package's page** links to the site: Homepage `https://intellirig.dev/`, Documentation
  `https://intellirig.dev/docs/`. The README names the site under its headline.

No migration: nothing a project holds moves or changes shape. The cost of the merge that only adds, as the plan
states it: an entry IntelliRig stops shipping stays in a project's surface until a migration takes it out. The
case the suite found (Amendment 1): a project that updates from 0.20.0 to 0.22.0 goes on allowing `PreCompact`
in its surface, with nothing registered under it; `rig surface` passes. That nothing takes such an entry out
is D-H-39-8.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing, starts no run of `live.yml`, of tier 3
or of `publish.yml`, pushes no tag, opens no issue, and changes no setting on GitHub, TestPyPI or PyPI.

## Steps

1. **The pull request.**
   - Preconditions: the H-39 commit made as a tested commit, on the owner's word; the owner's word for the push.
   - Then: the agent pushes `h-39` and opens the pull request. Tier 1 runs on it. The agent records the run with
     `python tests/live/run_log.py tier1 <run id>`, which prints any job past two thirds of its limit (P1).
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request, and P1 names no job past the mark. A job past the mark
     in this unit's own change is fixed on the branch first, by an amendment the owner approves.
   - Then: the owner merges it.
3. **Tier 2's run (P2).**
   - Preconditions: the merge is on `main`; `live.yml` is enabled.
   - Then: `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`. The agent reads the run, its
     report and the demo repositories' Actions runs, and records it with
     `python tests/live/run_log.py tier2 <run id>`.
4. **Tier 3's run (P3).**
   - Preconditions: a clean worktree at the merge commit, made by the agent; a PowerShell terminal signed in to
     Claude (`claude auth status`), with `ANTHROPIC_API_KEY` removed from it
     (`Remove-Item Env:ANTHROPIC_API_KEY`).
   - Then, in that terminal, from that worktree: `python tests/live/agent.py`. The agent reads the report and
     records it in the main tree's test-run log with `python tests/live/run_log.py tier3 <report>`. A play that
     fails is put to the owner before any tag.
5. **The publish check, read-only (P4).**
   - Preconditions: tier 1 passed on the push of the merge commit to `main`; the main tree is at the merge commit.
   - Then: the agent runs the check's own `check()` for a run started by hand at the merge commit, with the real
     runs read through `gh`. It changes nothing. It must name no problem before the rehearsal.
6. **The rehearsal on TestPyPI (M2).**
   - Preconditions: P1 to P4 passed; the trusted publisher on TestPyPI is the one 0.25.5 used.
   - Then: the owner starts `publish.yml` by hand on `main`, approves the `testpypi` deployment, and opens the
     project's page on TestPyPI. Must see: the Homepage and Documentation links open the site. 0.25.6 is then
     spent on TestPyPI.
   - If a link does not open the site: nothing is published to PyPI, and the finding goes to the owner with what
     the page shows.
7. **The publication (M3).**
   - Preconditions: M2 as the owner saw it; the owner's consent in words, for 0.25.6 by name. The two consents
     on record each name one earlier version and cover neither this one.
   - Then: the owner tags the merge commit `v0.25.6`, pushes the tag, approves the `pypi` deployment, and opens
     the project's page on PyPI. The agent reads PyPI's record of the version and verifies the wheel's
     attestation, as at the publications of 0.25.4 and 0.25.5.
8. **The records commit.**
   - Preconditions: M3 as the owner saw it.
   - Then: the agent prepares the publication's rows and a handoff document here, in `docs/records/`, that
     tells the reporting project what shipped and what it runs: `rig update --to 0.25.6`, then its own three
     acceptance lists. The other project's repository is not edited from here
     (`never-edit-a-repository-another-agent-holds`). The commit is made on the owner's word, as a tested
     commit (`a-records-commit-is-a-tested-commit`).
9. **The repository page on GitHub.** Only the owner sets these: the website address, `https://intellirig.dev/`,
   and the social preview.

**Stop conditions.** A failed run: read the whole log and the report before anything else. A tier-1 failure on a
known flake is re-run. A fault the pull request's run shows in this unit's own change is fixed on the branch before
the merge, by an amendment the owner approves; a fault found after the merge is reported and becomes a unit of its
own. Tier 3 refusing to start: a credential variable is set in that terminal. P4 naming a problem: the rehearsal
is not started. Either address of the site not answering before the tag: put to the owner before anything is
published, since a published version's links cannot be changed.

## Rollback

A version on PyPI is never replaced. A fault found after the publication is fixed in the next patch version;
0.25.6 can be yanked on PyPI by the owner, which leaves it installable by its exact pin and hides it from a
plain install. Before the tag, the merge is reverted by a pull request like any other change.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The pull request's tier-1 run, recorded with `run_log.py tier1` | `tier 1` passes; no job past two thirds of its limit | run 52359089611 on pull request #11 at `bca8316`, 2026-12-28T18:33Z to 18:52Z: passed, 37 of 37 jobs, no job past the mark, the slowest a macOS shard at 18m33s (`tier1-52359089611`); again on the push of the merge `a782626`, run 52368274326: 37 of 37, the slowest 16m27s |
| P2 | probe | The first run of `live.yml` on `main` after the merge | every scenario that runs today passes; nothing left in `intellirig-e2e` | run 52368583049 on `a782626`, 2026-12-28T19:27:18Z to 19:42:03Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; `intellirig-e2e` held no repository after it |
| P3 | probe | Tier 3 on the merge commit | 39 of 39 plays pass; no session is over its limit | the owner's run at `a782626`, 2026-12-28T19:27:55Z: passed, 39 of 39 plays, 42 sessions, none over its limit (`tier3-a7826264ed72-20261228T192755Z`) |
| P4 | probe | The publish check run locally at the merge commit, read-only | no problem named | 2026-12-28T19:43:32Z: no problem named; "may be published" for a run by hand on `refs/heads/main` and for a tag push of `refs/tags/v0.25.6`, exit 0 each (H-39 audit) |
| M2 | probe | The project's page on TestPyPI after the rehearsal | the Homepage and Documentation links open the site | run 52375297903 on `a782626`, 2026-12-28T20:06Z to 20:10Z: 0.25.6 on TestPyPI; the owner, 20:13:04Z: "verified home page and documentation links on testpypi for 0.25.6" (H-39 audit) |
| M3 | probe | The project's page on PyPI after the tag | 0.25.6, and its links open the site | run 52376740411 on the tag `v0.25.6` at `a782626`, 2026-12-28T20:14Z to 20:16Z: 0.25.6 on PyPI; the owner, 20:16:38Z: "pypi lists 0.25.6 now and verified documentation and homepage links that lead to intellirig.dev" (H-39 audit) |
