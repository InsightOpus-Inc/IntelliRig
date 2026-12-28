# The bench

Status: implemented in `core/intellirig/bench.py`. Shadow rulings and scoring are
pending.

## The idea

When several people work in a repository under the harness, each of them
makes rulings, and the rulings are already on the record. The bench reads
that record and answers two questions: **who can rule on each class of
decision**, and **how often has each person's ruling been reversed**.

Nobody declares a role, a title or a seniority, at `join` or anywhere else.
Standing is what the record shows, one decision class at a time.

## Contract

1. **The decision classes are the deferral categories** (config
   `grammar.defer_cats`).
2. **A ruling is one of six things on the record:**

   | Ruling | Where it is | Class | Who |
   |---|---|---|---|
   | deferred | A deferral declared in a log entry | Its category | The entry's author |
   | settled | A log entry with `resolves:` | The deferral's category | The entry's author |
   | approved | A plan's approval record | `decision` | `approved.by` |
   | ruled | A rule ruled to stay prose (`decided:`) | `harness` | Whoever wrote the ruling |
   | delegated | An enforcer's delegation record (`spec/enforcers.md`) | The record's `class` | `delegated.by` |
   | ratified | A signature on the constitution (`spec/constitution.md`) | `decision` | The signer |

   A plan's amendment is a ruling of its own, in the `decision` class, for
   whoever ruled on it: approved when it was approved into the unit, deferred
   when it was deferred out of it.

3. **Attribution is read, never claimed.** An entry's author and a ruling's
   writer come from git (`git blame` on the line). A plan's approver comes
   from the approval record, which the session guard proves against the
   session transcript. A line not yet committed belongs to the clone's git
   identity. A ruling with no history behind it is counted as unattributed
   and shown as such.
4. **A person is an email address.** Config `bench.aliases` joins two
   addresses of one person.
5. **Bench depth** of a class is the number of people with at least
   `bench.qualifying_rulings` rulings in it (default 3).

   | Depth | State |
   |---|---|
   | 2 or more | ok |
   | 1 | concentration: every ruling in the class rests on one person |
   | 0, with deferrals owed in the class | critical |
   | 0, nothing owed | no bench |

6. **A reversal is declared.** A log entry carries `overturns:<what>` and
   `because:judgment` or `because:world`. It lands on the latest ruling about
   that thing. The lint refuses an overturning that names nothing on the
   record or gives no reason. An overturning that names a plan's path lands
   on that plan's approval, whichever plan the entry itself cites (H-39).
7. **Reversal rate** is the share of a person's rulings overturned
   `because:judgment`. A ruling overturned `because:world` is shown and not
   counted: without that separation the measure punishes ruling, and people
   learn to avoid it.
8. **The rate is never shown without its caveat.** A low rate is not proof of
   sound rulings; one nobody examined may hold an error nobody has found.
9. **`bench --check`** fails, when `bench.enforce` is on, on a critical class.
   It is not in the default gates.

`rig bench` prints the report; `--class <name>` lists that class's rulings;
`--json` is for programs. The status page carries the same tables and one
line of attention when any class rests on one person or none.

## What it cannot see

- **Independence.** Two people who always rule alike count as a depth of two.
  Agreement with an incumbent is not a second judgment.
- **Rewritten history.** A squash or a rebase gives every line to whoever did
  it. A team that squashes on merge attributes each merged change to its
  merger.
- **An agent's part.** A commit made by an agent carries the person's
  identity. The person is accountable for it, and is who the bench counts.
- **Difficulty and review coverage**, which the reversal rate should be read
  beside.

## Pending

- Shadow rulings: a newcomer rules first on an open decision, the ruling made
  later is the feedback, and a dissent later borne out is recorded.
- The privacy split: a person's shadow rulings stay with the person, and the
  project sees counts.
- Bench depth as a scored duty on the scorecard, and a shallow class as a
  deferral with a maturity condition.
- Gate waivers, oracle acknowledgements, and deferrals left in place by a
  plan, as rulings.
- Classes of a project's own that are not deferral categories.
