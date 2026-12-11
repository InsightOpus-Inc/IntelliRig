# Templates and formats

The artifacts a unit of work leaves behind, in the order they are written.
A project imports these into `rig/seeds/intellirig/templates/`, kept as
published. A template of the project's own in `docs/templates/`, with the
same name, replaces the seed's.

| When | Artifact | Template | Checked by |
|---|---|---|---|
| Once, before anything | The constitution: what the project holds whatever a task says | [`constitution.md`](constitution.md) | the constitution gate, at commit; ratified by a person |
| Once, if the project chooses to classify its data | The data-ownership guide, the classification file and the constitution article that holds them (optional; `rig classify --adopt` writes all three) | [`data-ownership.md`](data-ownership.md), [`classification.json`](classification.json), [`classification-article.md`](classification-article.md) | the classification gate, at commit, once adopted; the article ratified by a person |
| Before any code | The implementation plan, with its approval record | [`plan.md`](plan.md) | the plan gate, at commit |
| With the plan | The acceptance table: every test case, one row each | [`acceptance-table.md`](acceptance-table.md) | the plan gate, at commit |
| With the plan | How to choose and write each kind of test case | [`test-cases.md`](test-cases.md) | review |
| Before commit | The audit record: what was checked and what it found, with the do-not-repeat lookup block `rig lookup --write` writes | [`audit-record.md`](audit-record.md) | the `audit:` token, when the project requires it; from `grammar.lookup_from`, the causal lint requires the lookup block, every rule it surfaces answered; its `Documentation sweep` section is recorded every unit, also when no document needed a change, and from `release.docs_sweep_from` the release check requires it |
| At code complete | The release runbook | [`runbook.md`](runbook.md) | the person who runs it |
| At commit | The log entry, in the change log or the harness log | [`log-entry.md`](log-entry.md) | the causal lint, at commit |
| When something went wrong | A rule | [`rule.md`](rule.md) | the compiler and the memory gate, at commit |

## How they connect

```
plan ──────────── acceptance table ───── runbook (post-release rows)
  │                     │                    │
  │ approved by owner   │ every row settled  │ run, filled, kept
  ▼                     ▼                    ▼
code ──────────── commit (gates) ─────── log entry ───── rule (on a failure)
                                            │
                                            └── deferrals: owed work, picked up by the next plan on those files
```

- The **plan** says what will be built and how it will be known to work. No
  code is written before the owner approves it.
- The **acceptance table** is the plan's test cases. Its `kind` column says
  who runs each case: the suite (`auto`), CI or a live run after the push
  (`auto-post-release`), the agent (`local`, `probe`), or a person (`manual`,
  `manual-post-release`, `prod`). A release is not committed while any case is
  open, except the ones that can only run after it. A manual case is settled
  only by the person, in their own words: `rig acceptance_table <plan>
  --settle <row> --message "<their words>" --at <time>` proves the words
  against the session transcript and records them as a line in the test-run
  log, which the row's evidence cites. A commit made without a passing
  release run carries `Rig-Tested: no (checkpoint)` in its message, and
  `rig gates --ci --landing` refuses one that would reach the shared branch
  without being squashed into a tested commit.
- The **runbook** is how the unit is released and rolled back. It carries the
  cases that can only run after release.
- The **log entry** records what changed and why, and declares anything
  deferred.
- A **rule** records what a failure taught, so the next unit starts with it.

## Three habits the formats enforce

1. **A section that does not apply is answered, not omitted.** Write `NONE`
   in the heading. An absent section looks the same as one nobody considered.
2. **A verdict stands alone.** `PASS`, not `PASS (mostly)`. Everything else is
   evidence.
3. **Expected results are written before the run.** A result written after is
   a description of what happened, not a test.

The plan gate (`spec/plans.md` in the harness's source) reads plans written
from `plan.md`, and a test in the harness keeps the template and the gate in
agreement.
