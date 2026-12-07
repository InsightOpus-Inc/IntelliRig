# The acceptance table

Every plan carries one acceptance table, in exactly this shape. The plan gate
reads it through `core/intellirig/acceptance_table.py`; a departure fails the commit.

## The header (copy it as is)

```
| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
```

Seven columns, in this order. A `|` inside a cell splits it into two cells:
reword it.

## Columns

| column | holds |
|---|---|
| id | a letter and a number: `A1`, `L2`, `P1`, `M14` (a lower-case suffix is allowed: `A6b`) |
| kind | one of `auto`, `auto-post-release`, `local`, `probe`, `manual`, `manual-post-release`, `prod` |
| status | **the verdict ALONE**: one of `PASS`, `FAIL`, `OPEN`, `N/A`, `SKIP`, `WAIVED` |
| workspace | the account and environment, or `n/a` for `auto` |
| steps | what is done: the screen and the gesture, the command, or the test |
| expected | what must be seen, exactly: quoted wording, counts |
| evidence | everything else: when, by whom, what was seen, the fix a case found, why it was reopened |

**The status cell is the verdict alone.** `PASS (owner, 2026-03-14)` is wrong:
write `PASS`, and put `owner, 2026-03-14` in evidence. The gate compares the
whole cell. A reader that searched the cell would take `OPEN (first half PASS)`
for a pass.

- `PASS`, `N/A`, `SKIP` and `WAIVED` are settled. `OPEN` and `FAIL` are not.
- A case that half passed stays `OPEN`; the half that passed goes in evidence.

## Kinds

| kind | who runs it | what it is |
|---|---|---|
| auto | the test suite | a test; steps names the test file |
| local | the agent | a command against the local stack; expected is its output |
| probe | the agent | a read-only query; expected is the row it must return |
| manual | the owner | on screen: the screen and the gesture |
| auto-post-release | CI or a live run | an automated check only possible once the commit leaves the machine: a CI run, a live run against the code as pushed |
| manual-post-release | the owner | a manual check only possible after release |
| prod | the operator | a check in production after release, read-only |

By default the plan gate holds a code commit while a `manual` row is unsettled
(config `plan.blocking_kinds`). At a release it holds the commit while any row
is unsettled, whatever its kind, except the kinds that can only be checked
after the commit leaves the machine: `auto-post-release`,
`manual-post-release` and `prod` (config `plan.post_release_kinds`). Every
commit that reaches the shared branch is a tested commit.

## Order

Ids are grouped by letter in the order A, L, P, M (any other letter after,
alphabetically), with numbers ascending inside a letter and no duplicates. A
row added late goes in its place, not at the end.

## Example

```
| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/test_export.py` | the new cases pass | 12 passed |
| L1 | local | PASS | repo | `tool export --dry-run` | 0 rows changed | 2026-03-14, 0 rows |
| P1 | probe | OPEN | production, read-only | count of jobs in state X | 0 | |
| M1 | manual | PASS | a test account (local) | Reports, Export, CSV | a file downloads with 3 rows | owner, 2026-03-14 |
| M2 | manual | OPEN | a member account (local) | Reports, Export | "Ask an admin" | admin half seen; member half pending |
```

## Editing rows: use the tool

```
python -m intellirig.acceptance_table <plan> --check
python -m intellirig.acceptance_table <plan> --set M2 PASS --evidence "owner, 2026-03-15: member sees the message"
python -m intellirig.acceptance_table <plan> --add M3 manual --workspace "..." --steps "..." --expected "..."
```

`--set` writes the verdict and appends the evidence. `--add` inserts the row in
its place as `OPEN`. Both refuse a status outside the list and a `|` in a cell.
