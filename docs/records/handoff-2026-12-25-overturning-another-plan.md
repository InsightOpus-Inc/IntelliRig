---
librarian:
  class: record
  as_of: "2026-12-25"
---
# Handoff, 2026-12-25: a log entry cannot overturn a plan other than the one it cites

True as of 2026-12-25 and IntelliRig 0.25.4, the version the reporting project ran. A downstream project that
takes IntelliRig as a development requirement reported it in a handoff of its own. This record keeps what H-39
needed from that handoff, restated in this repository's terms. H-39 is the unit that answers it.

## What happened

A unit of the project reversed a decision an earlier unit's plan had made. Its log entry cited its own plan
with `plan:` and named the earlier plan's path after `overturns:`, with `because:judgment`, as the grammar and
the log-entry template describe.

1. The grammar accepted the entry: a path after `overturns:` that is a file is a plan on the record.
2. `rig causal_lint` refused it: the entry "names <the earlier plan> in its text without citing it", with the
   advice to put `plan:` with that path inside the annotation's brackets.
3. Following the advice would have closed a plan the entry did not carry out. An entry cites one plan, so no
   entry could overturn another plan's approval at all.

## The finding

The lint looked for plan paths in the entry's whole text, the annotation included, and refused the first that
was not the value of `plan:`. The value of `overturns:` was read as prose that names a plan.

The handoff also read an overturning of a plan as landing on that plan's last amendment. The code does not do
that: an overturning lands on the latest ruling whose reference equals what `overturns:` names, a plan's
approval is referred to by the plan's path, and an amendment by `<path>#amendment-<n>`. So a plan's path lands
on the plan's approval. No entry in this repository's logs had used the form, and the lint's one test of a plan
named in prose did not reach it.

## A second sighting of D-H-16-1

On the same day, with Claude Code 2.1.358, the project's owner sent an instruction while the agent was working.
The transcript kept it as a `queue-operation` record and as an `attachment` of type `queued_command`, both with
the time it was typed, and not as a user turn. `rig rule` then refused the words in a general sentence that did
not say why. That is the limit D-H-16-1 describes, and the form is the one `acceptance_table --settle` already
read. D-H-16-1 stays open: the words still cannot be proven.

## What H-39 decided

- **An entry may overturn a plan it does not cite.** The lint does not read the value of an `overturns:` token,
  at its place inside the annotation's brackets, as prose that names a plan. A plan's path anywhere else in the
  entry, the sentence included, is refused as before.
- **The documents say where a plan's overturning lands:** on that plan's approval (`spec/causal-grammar.md`,
  `spec/bench.md`, the log-entry template).
- **An overturning that names one amendment, or a ruling of the rulings store, is not built.** It is the
  bench's design and is declared as D-H-39-1.
- **One reader names a queued message.** The transcript reader says so itself, so `rig rule`, the session
  guard's check of a plan's approval and `acceptance_table --settle` give one sentence, which says to send the
  words again as an ordinary message.

## What the reporting project runs after the release

1. `rig update` to 0.25.6, and its commit.
2. The entry as it first wrote it, with `plan:` for its own plan and `overturns:<the earlier plan's path>
   because:judgment`: `rig causal_lint` passes it, and `rig bench` lists the reversal against the earlier plan's
   approval.
