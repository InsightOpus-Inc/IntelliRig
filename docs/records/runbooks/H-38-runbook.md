---
librarian:
  class: record
  as_of: "2026-12-25"
---
# Release runbook: H-38

| | |
|---|---|
| Unit | `H-38` |
| Plan | `docs/records/plans/H-38-plan.md` |
| Commit | the H-38 commit on branch `h38-fixture-rule-pypi-shards-oracle` (the one the full gates passed on), merged to `main` by pull request |
| Written by, on | the agent, 2026-12-25, when the code was complete |
| Run by, on | |

## What ships

IntelliRig 0.25.5. Two things a project installs or sees change:

- **The missed-pickup oracle reads a file's whole path** in a deferral's words. A longer path that ends in a
  changed file's name (`adapters/README.md` for `README.md`) is no longer reported as naming it. A finding the old
  match made leaves a project's oracle ledger at its next sweep, with nothing to acknowledge.
- **The package's page on PyPI** shows the logo, linked by its full address, and lists Python 3.10 to 3.15. Both
  show only with this version: PyPI keeps a description and classifiers per release.

No migration: nothing a project holds moves or changes shape.

Things of this repository's own:

- **Tier 3's fixture plan states the change its unit makes** (a04 and a11), so a session has no reason to decline
  the work the plan allows. The scenario lint refuses a `write_plan` step with no `change`.
- **The rule `a-scenario-counts-every-right-outcome`,** held by a test.
- **Windows runs the suite in sixteen shards,** and `python tests/live/run_log.py tier1 <run id>` writes each
  job's seconds into the run's line and prints every job past two thirds of its limit (D-H-35-4).
- **Linux runs it in eight, and macOS in four in a job of its own** (Amendment 2). The pull request's first run,
  51904847284 over `c5a0d64`, passed with a Linux shard of four at 20m06s; H-38 is folded into one commit, which
  is force-pushed to the branch on the owner's word, and P1 is read from the run on that commit: 37 jobs.
- **`CONTRIBUTING.md`, `README.md` and `spec/distribution.md`** say what the publication of 2026-12-25 and the
  public repository made true.

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent merges nothing, starts no run of `live.yml`, of tier 3
or of `publish.yml`, pushes no tag, and changes no setting on GitHub, TestPyPI or PyPI.

## Steps

1. **The pull request.**
   - Preconditions: the H-38 commit made as a tested commit; the owner's word for the push.
   - Then: the agent pushes `h38-fixture-rule-pypi-shards-oracle` and opens the pull request. Tier 1 runs on it,
     with sixteen Windows shards. The agent records the run with `python tests/live/run_log.py tier1 <run id>`,
     which prints any job past two thirds of its limit (P1).
   - As run: pull request #9, opened 2026-12-26 on `c5a0d64`. After Amendment 2 the folded commit is
     force-pushed to the same branch on the owner's word, and tier 1 runs on it again.
2. **The merge.**
   - Preconditions: `tier 1` passed on the pull request, and P1 names no job past the mark. A job past the mark
     in this unit's own change is fixed on the branch first, by an amendment the owner approves (plan, decision
     13).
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
   - Then, in that terminal, from that worktree: `python tests/live/agent.py`. The last four runs reported
     USD 8.54 to 8.90 each. The agent reads the report and records it in the main tree's test-run log with
     `python tests/live/run_log.py tier3 <report>`. A play that fails is put to the owner before any tag.
5. **The publish check, read-only (P4).**
   - Preconditions: tier 1 passed on the push of the merge commit to `main`; the main tree is at the merge commit.
   - Then: the agent runs the check's own `check()` for a run started by hand at the merge commit, with the real
     runs read through `gh`. It changes nothing. It must name no problem before the rehearsal.
6. **The rehearsal on TestPyPI (M1).**
   - Preconditions: P1 to P4 passed; the trusted publisher on TestPyPI is the one 0.25.4 used.
   - Then: the owner starts `publish.yml` by hand on `main`, approves the `testpypi` deployment, and opens the
     project's page on TestPyPI. Must see: the logo at the top of the page, and Python 3.10 to 3.15 listed.
     0.25.5 is then spent on TestPyPI.
   - If the logo does not show: nothing is published to PyPI, and the finding goes to the owner with what the page
     shows. A version spent on TestPyPI alone costs a patch number there, nothing on PyPI.
7. **The publication (M2).**
   - Preconditions: M1 as the owner saw it; the owner's consent in words.
   - Then: the owner tags the merge commit `v0.25.5`, pushes the tag, approves the `pypi` deployment, and opens the
     project's page on PyPI. The agent reads PyPI's record of the version and verifies the wheel's attestation, as
     at the publication of 0.25.4.
8. **The site, once it answers.** Only the owner sets these: the website address and the topics of the
   repository's page on GitHub. The link in `pyproject.toml` and the README is written only once
   `https://intellirig.dev/` answers; the audit records what it answered when the code was complete.

**Stop conditions.** A failed run: read the whole log and the report before anything else. A tier-1 failure on a
known flake is re-run. A fault the pull request's run shows in this unit's own change is fixed on the branch before
the merge, by an amendment the owner approves; a fault found after the merge is reported and becomes a unit of its
own. Tier 3 refusing to start: a credential variable is set in that terminal. P4 naming a problem: the rehearsal
is not started.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | The pull request's tier-1 run, recorded with `run_log.py tier1` | `tier 1` passes with sixteen Windows shards; the line holds each job's seconds; no job past two thirds of its limit | run 51958676992 on pull request #9 at `aad397b`, 2026-12-26T14:06Z to 14:24Z: passed, 37 of 37 jobs, sixteen Windows shards, no job past the mark, the slowest a macOS shard at 17m26s (`tier1-51958676992`). The run on the first commit `c5a0d64`, 51904847284, had a Linux job at 20m06s, which Amendment 2 answered |
| P2 | probe | The first run of `live.yml` on `main` after the merge | every scenario that runs today passes; the waiting ones are reported as waiting; nothing left in `intellirig-e2e` | run 51961518466 on `5504cab`, 2026-12-26T14:30:53Z to 14:43:44Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; `intellirig-e2e` held no repository after it |
| P3 | probe | Tier 3 on the merge commit | 39 of 39 plays pass; no session is over its limit | the owner's run at `5504cab`, 2026-12-26T14:31:06Z: passed, 39 of 39 plays, no session over its limit (`tier3-5504cab4fa33-20261226T143106Z`) |
| P4 | probe | The publish check run locally at the merge commit, read-only | no problem named | 2026-12-26T15:05:18Z: no problem named; "may be published" for a run by hand on `refs/heads/main` and for a tag push of `refs/tags/v0.25.5`, exit 0 each (H-38 audit) |
| M1 | probe | The project's page on TestPyPI after the rehearsal | the logo at the top; Python 3.10 to 3.15 listed | run 52034129281 on `5504cab`, 2026-12-27T00:51Z to 00:54Z: 0.25.5 on TestPyPI; the owner, 00:56:45Z: "M1 passes, logo shows and Python 3.10 to 3.15 listed." (H-38 audit) |
| M2 | probe | The project's page on PyPI after the tag | 0.25.5, with the logo and the Python versions | run 52034992479 on the tag `v0.25.5` at `5504cab`, 2026-12-27T00:59Z to 01:02Z: 0.25.5 on PyPI; the owner, 01:04:16Z: "M2 passes, logo shows and Python 3.10 to 3.15 listed." (H-38 audit) |
