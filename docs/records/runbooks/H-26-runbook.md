---
librarian:
  class: record
  as_of: "2026-12-15"
---
# Release runbook: H-26

| | |
|---|---|
| Unit | `H-26` |
| Plan | `docs/records/plans/H-26-plan.md` |
| Commit | the H-26 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-15, when the code was complete |
| Run by, on | |

## What ships

- The guard's fallback command reads a personal setup with the shell alone,
  so it needs only `git` and `sh`: the nightly's macOS job can pass.
- The guard is also called at `SessionStart` and `PreCompact`, where it only
  records, and every hook call leaves a line in a local log.
- The sessions ledger, `rig/records/sessions.jsonl`: one line per agent
  session per commit, written and staged by the commit hook, with the models
  that made the calls and, for Claude Code, tokens, the largest context and
  compactions. `rig sessions` reads it.
- The scorecard names each unit's models. `rig story` draws a band per model
  and adds "What each model cost in judgment"; `rig status` has a row per
  model.
- Tier 3: a `declined` verdict, four unprompted scenarios, a model matrix with
  repeats, a declared proxy, and the result message's tokens, duration and
  permission denials.
- The guard answers a defect in its own code by letting its repair through,
  and this repository's guard refuses an edit that would stop it loading
  (Amendment 1).
- Version 0.20.0, no migration: `rig update` brings the hooks and the
  surface.

## Before you start

| # | Check | How | Must see | Result |
|---|---|---|---|---|
| 1 | The full gates passed on this commit | the commit's own release run | level 2, every line `ok` | |
| 2 | Every blocking acceptance row is settled | `python core/intellirig acceptance_table docs/records/plans/H-26-plan.md --check` | `0 problem(s)`, no blocking `OPEN` row | |
| 3 | No credential variable is set in the shell that starts tier 3 | check each of `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `CLAUDE_CODE_OAUTH_TOKEN`, `ANTHROPIC_BASE_URL` by name, never printing a value | each unset | |

## Order of steps

| # | Step | Command or gesture | Must see | Result |
|---|---|---|---|---|
| 1 | Regenerate, hold the drafts out, rebuild the catalog | `python core/intellirig regen`; then `python -m intellirig.librarian --write` after the last document edit | the stores and the catalog staged | |
| 2 | Commit, with the owner's word | `git commit -s` | the release run passes; the hook prints the ledger's first line, staged into the commit | |
| 3 | Push, with the owner's word, after the secrets scan, the output kept whole | `git push origin main` | the pre-push check passes the commit; every tier-1 job on GitHub passes (M1) | |
| 4 | The next nightly on GitHub | `gh run list --workflow nightly.yml`, then `gh run view` | every job passes, macOS shard 4 included (M2); then H-23's M2 and H-24's M3 are recorded, each with the owner's word to commit | |
| 5 | Tier 3, with the owner's word: two models, three repeats | `python tests/live/agent.py --models <model 1>,<model 2> --repeats 3`, from a clean checkout of the commit | a line per model with each scenario's passes out of 3, `declined` counted apart from `refused`; the owner reads the report (M3) | |

**Stop conditions.** The pre-push check refuses the commit, or a tier-1 job
fails: stop, read the whole output, and treat it as a finding of H-26. Never
push past it. Step 5 is a paid run of 13 scenarios, three times each, with
two models: it starts only on the owner's word, and a scenario that fails
there is a result for the owner to read, not something to rerun until it
passes. Tier 3's scenarios run only on the default model unless the owner
names the two.

## Checks after release

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes | |
| P2 | probe | The next nightly run | every job passes, macOS shard 4 included | |
| P3 | probe | The H-26 commit's own files | `git show --stat` lists `rig/records/sessions.jsonl`, and `python core/intellirig sessions --check` passes | |
| P4 | probe | The tier 3 report of step 5 | `matrix.models` holds both models, each scenario with its passes out of its runs; the raw result message's key for tokens per model is `modelUsage` (the audit's finding on it) | |

## Rollback

| # | Step | Command or gesture | Must see |
|---|---|---|---|
| 1 | Revert the H-26 commit | `git revert <sha>` | the release run of the revert passes |

**What rollback does not undo:** a tier 3 run already made stays in the
test-run log and its report on the machine that ran it; a ledger line already
committed stays in the history. In this clone, the local log
`rig/reports/sessions.local.jsonl` stays until deleted; nothing reads it after
a revert.

## Afterwards

- [ ] The change-log entry is written, with its cause and anything deferred.
- [ ] P1 to P4 are `PASS`, or a recorded deferral.
- [ ] Anything that surprised you is a strike against a rule, or a new rule.
