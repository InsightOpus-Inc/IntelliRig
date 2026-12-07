# Test cases: which kind, and how to write each

A test case answers one question: **what would I see if this were broken?** A
case that cannot fail is not a case. Every case in a plan is one row of the
acceptance table (`acceptance-table.md`); this guide is how to choose the kind
and write the row.

## Choosing the kind

Ask the questions in order and take the first yes.

| Question | Kind | Run by | Settled when |
|---|---|---|---|
| Can a program decide the verdict, with nothing running but the test? | `auto` | the test suite, on every commit or release | before commit |
| Does it need the local stack running, and is the verdict in a command's output? | `local` | the agent | before commit |
| Is it a question about data, answered by a read-only query? | `probe` | the agent | before commit, or after release for production data |
| Does a person have to look at a screen? | `manual` | the owner | before commit (blocking by default) |
| Is it automated, but only possible once the commit is pushed (CI, a live run)? | `auto-post-release` | CI or the live run | after the push |
| Is it only observable once released? | `manual-post-release` | the owner | after release |
| Is it a read-only check of production? | `prod` | the operator | after release |

Prefer the earliest kind that can really decide the question. Do not choose
`auto` for something only a person can judge: a green suite proves nothing
about a screen.

## Coverage: what a unit owes

- Every behaviour the plan adds has a case that fails without it.
- Every defect the unit fixes has a case that reproduces it. Write it first
  and watch it fail.
- Every capability a person can reach has a `manual` row naming the screen
  and the gesture.
- Every "must not" in the plan's forbidden actions has a case, or a reason it
  cannot have one.
- The unhappy paths are named: empty, one, many; missing permission; the
  dependency is down; the same request twice.

## auto

A test in the suite. The row names the file; the test names the behaviour.

```
| A1 | auto | OPEN | n/a | `tests/test_export.py` | an export of 3 rows writes 3 lines and a header | |
```

Inside the test:

- **The name is the claim**, as a sentence:
  `test_an_export_with_no_rows_writes_only_the_header`. A reader of a failing
  run learns what broke from the name alone.
- **Arrange, act, assert**, in that order, one act per test.
- **Assert the exact thing.** The count, the wording, the row. "Is not empty"
  passes for the wrong result.
- **No test depends on another**, on the clock, on the network, or on the
  order the suite runs in. Pass time and randomness in.
- **A fake stands in for something you do not own**, and has the same
  interface as the real thing. Do not fake the thing under test.
- **A test of a refusal checks the message**, because the message is what the
  person will read.

## local

A command against the running local stack. The steps cell is the command,
copied exactly; expected is its output.

```
| L1 | local | OPEN | repo, local stack | `tool export --dry-run --account test-1` | prints `0 rows changed` and exits 0 | |
```

Evidence records when it ran and what was printed. If the command needs
setup, the setup is a step, not an assumption.

## probe

A read-only question about data. Steps is the query; expected is the row or
the count, stated before it is run.

```
| P1 | probe | OPEN | production, read-only | count of jobs in state `stuck` older than 1 hour | 0 | |
```

A probe never writes. If answering needs a write, it is a `local` case on a
copy.

## manual

A script a person can follow without the author in the room.

```
| M1 | manual | OPEN | a member account (local) | Reports, then Export, then CSV | a file downloads; it has 3 rows and the header `id,name,total` | |
```

- **Steps name the screen and the gesture**, from a stated starting point.
- **Expected quotes what is on screen**: the wording, the count.
- **Workspace names the account and environment**, because a screen differs
  by role. One row per role when the roles see different things.
- **One observation per row.** Two things to see are two rows, so that one
  can pass while the other stays open.
- Before writing the row, confirm in the code that the screen really renders
  the control. A row for a button that is not on the page costs a session.

For a session with many manual rows, group them by workspace so the person
signs in once per account, and hand them the rows in table order.

## auto-post-release, manual-post-release and prod

Written with the plan, run from the runbook (`runbook.md`), and recorded in
both. They are the only rows that may stay `OPEN` through a release commit:
the plan gate holds a release for any other open row, whatever its kind
(config `plan.post_release_kinds`). Choose them only for what really cannot
be checked before the commit leaves the machine.

## Recording a verdict

```
rig acceptance_table <plan> --set M1 PASS --evidence "owner, 2026-03-15: file has 3 rows"
```

- The status cell holds the verdict alone. Everything else is evidence.
- A case that half passed is `OPEN`; the half that passed goes in evidence.
- A case that found a defect records the defect and the fix in evidence, and
  is run again after the fix.
- `WAIVED` and `SKIP` name who decided and why. `N/A` says why it does not
  apply.
- A failing case is never deleted. Removing the row removes the evidence that
  the question was asked.
