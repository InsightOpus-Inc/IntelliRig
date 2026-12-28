# Log entries

A project with a harness keeps two logs in the same format.

| Log | Records | Path (config) |
|---|---|---|
| Change log | what the product does differently | `paths.change_log` |
| Harness log | what changed in how the work is checked | `paths.harness_log` |

Newest entry first. One entry per unit of work. The annotation in square
brackets is data: the gates and the causal graph read it. The grammar is in
`spec/causal-grammar.md` in the harness's source; the closed vocabularies
(causes, constraints, categories) are in `rig.config.json`.

## An entry

```
- **<YYYY-MM-DD>** <Title: what changed, in a phrase>
  **Trigger:** [cause:<class> files:<path>,<path>] <Why this was done: what was seen or asked for.>
  **Change:** <What is different now, for the person who uses it.>
  **Verified:** <How it is known to work: the plan and its acceptance table.>
```

The first line and the cause annotation are required. The rest is
prose, as much as the next reader needs.

## What the annotation can carry

| Token | Meaning | Example |
|---|---|---|
| `cause:` | why the change happened, from the project's list | `cause:incident` |
| `files:` | where it lives; later work on these files finds this entry | `files:src/export.py` |
| `pattern:` | this was a recurrence of a rule: counts a strike | `pattern:assert-the-exact-thing` |
| `from:` | this work was caused by an open deferral | `from:D-export-1` |
| `resolves:` | this work settles a deferral | `resolves:D-export-1` |
| `overturns:` with `because:` | this reverses an earlier ruling: a deferral, a plan's path, or `rule:<name>`. The plan may be another than the one `plan:` cites, and the reversal lands on that plan's approval. `because:judgment` if it was wrong on the evidence it had; `because:world` if it was right and things changed | `overturns:D-export-2 because:judgment` |
| `plan:` | the plan this change carried out; citing it is what closes the plan | `plan:docs/records/plans/export-plan.md` |

## Deferring work

Work left undone is declared in the entry, once, with a stable id:

```
  **Deferred:** [D-<unit>-<n> blocked_by:<constraint> cat:<category> files:<path>] <what is owed>
```

- It names **what must change** before it can be done (`blocked_by:`), never a
  date.
- `files:` is what lets a later plan on those files pick it up. Every plan
  takes, or the owner leaves, the open deferrals on the files it changes.
- Refer to a deferral in prose **without** brackets. A bracketed id is a
  declaration.

An idea that is not owed is not a deferral. Record it on the roadmap ledger
with `[R-<slug>-<n>]`; it is never scored and never picked up.

## Examples

```
- **2026-03-15** Export handles an empty report
  **Trigger:** [cause:incident files:src/export.py pattern:assert-the-exact-thing resolves:D-export-1] An export of an empty report wrote no header, and the importer rejected the file.
  **Change:** An empty export is a header and no rows.
  **Verified:** plan export-empty, rows A1, A2 and M1.
  **Deferred:** [D-export-2 blocked_by:owner cat:decision files:src/export.py] Column order is still fixed; the owner has not ruled on a setting.
```

A harness-log entry is the same, and says what the check now catches:

```
- **2026-03-16** The export test now runs on every commit
  **Trigger:** [cause:incident files:.githooks/fast-gates.txt] The empty-export defect passed because its test ran only on release.
```
