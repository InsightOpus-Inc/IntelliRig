---
name: <unit>-plan
approved:
  by: null
  at: null
  message: null
---
# \<Unit of work>: \<title in a phrase>

> Copy to the project's plans folder (config `paths.plans`) as `<unit>-plan.md`.
> `rig units` gives the next number and the file name: `phase-3.2-plan.md` for
> product work (MAJOR.MINOR, with .PATCH for a fix to a shipped unit),
> `H-7-plan.md` for a change to the harness.
>
> Every `##` section named in config `plan.required_sections` must be present. A
> section may answer with a verdict in its heading (`## Rollout: NONE`); it may
> not be absent, because an absent section looks the same as one nobody
> considered. The work sections (`## A:`, `## B:`) are yours.
>
> The plan states the SETTLED end state. How it got there goes in the appendix.
>
> **No code before the owner approves this plan, whatever its size.** Present it
> and stop. When the owner approves, record it from their message:
> `rig approve <this file> --message "<their words, verbatim>" --at <that
> message's own UTC time>`. Without `--at` the record takes the time the
> command ran, which a session guard will refuse. That fills `approved:`
> above and seals it to the text they approved.
>
> **A requirement added after approval is an amendment.** Do not edit the
> approved sections. Add `## Amendment N: <title>` before `## Acceptance`,
> present it and stop. The owner approves it
> (`rig approve <this file> --amendment N --message "<their words>"`) or defers
> it to a later unit (`--defer D-<unit>-<n>`, with the deferral written under
> `## Deferred`). Nothing is committed under the plan while an amendment has no
> ruling. The acceptance table, the audit, the deferral sections and the
> appendix are filled in as the work goes and are outside the seal. An
> amendment's acceptance rows go in the one table under `## Acceptance`,
> marked with the amendment; the amendment names their ids and holds no table
> of its own.
>
> The only exemption is the owner's plan deferral: the same
> record plus `kind: plan_deferral` and `iou: D-<slug>-<n>`, and the full plan
> is still owed before the change-log entry.
>
> Delete these notes from the copy.

## Deferrals taken: NONE

> The first section, so deferred work is seen at review before anything else.
> The heading carries the verdict: `NONE`, or `3 (2 agent, 1 owner)`. When the
> unit takes any, replace this note with a table. Each row is change the feature
> did not need.
>
> | id | cat | taken by | what changes | tested by | regression surface |
> |---|---|---|---|---|---|

## Context

What is broken or missing, and why now. Then, explicitly:

**What already exists, and is therefore not built here.** Name the modules,
helpers and endpoints this unit reuses, with file and line. A plan that does
not say this tends to rebuild something.

## Locked decisions

The rulings this plan is built on, one per line, dated. A decision recorded
here is not re-argued later in the document.

## Do-not-repeat lookup

```
python -m intellirig.causal_graph --query-files <every path this unit touches>
```

Paste the output. It lists every path queried, including the ones with no
history: an empty result is a result. When the files do not exist yet, search
the rules by what you are about to do (`find_rules` on the graph server),
describing the action and not the feature.

Read each rule the lookup names, and carry it into "Forbidden actions".

## Deferrals on the path

The lookup also lists open deferrals on each path (`[OPEN ]` lines). Each one,
whatever its category, goes in this table with one id per row, or write
`## Deferrals on the path: NONE`. The disposition is the owner's: `take (owner)`,
`leave (owner)`, or `propose (owner)` for a deferral that gets a unit of its
own. `rig approve` refuses a row in any other form, and the plan gate refuses a
commit touching a file whose open deferral has no row.

| id | cat | take / leave / propose | reason |
|---|---|---|---|

## Forbidden actions

What must not happen in this unit. **Each entry names the rule it comes from.**
This section is the lookup made binding: the lookup produces evidence, and
without this nothing carries it into the work.

- Do not \<concrete action>: `<rule-name>`

Write actions, not principles. "Do not add a fallback downstream of the strip"
can be checked at review; "be careful with fallbacks" cannot.

## A: \<first piece of work>

The change, with file and line anchors. Repeat as `## B`, `## C` as needed.

## Acceptance

Enumerate the cases. A principle is not a test, and a green suite proves
nothing about a screen. The table is defined in `acceptance-table.md`; edit it
with `python -m intellirig.acceptance_table`.

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | OPEN | n/a | \<the test file> | \<the assertion> | |
| L1 | local | OPEN | \<where> | \<the command> | \<its expected output> | |
| P1 | probe | OPEN | \<local or production, read-only> | \<the query> | \<the row it must return> | |
| M1 | manual | OPEN | \<account> | \<the SCREEN and the GESTURE> | \<what must be seen> | |

Every capability a person can reach gets a `manual` row naming the screen and
the gesture, confirmed in code to be rendered there.

## Post-implementation audit

The passes to run before commit, which apply, and where the record goes (from
`audit-record.md`). Cite the record from the change-log entry as
`audit:<path>` when the project requires that token. The documentation sweep
is one of the passes in every unit: the living documents the change touches or
describes are read against what ships, and the audit records each one and the
result, also when no document needed a change.

## Release runbook

Where the runbook will be written, at code complete and not on release day. Or
`NONE` in this heading when the unit ships nothing.

## Rollout

Flags, order of deployment, what ships dark and what turns it on. Name the
component that reads each flag.

## Deliberately not built

Scope excluded on purpose, so a later reader does not take it for an oversight.

## Standing rulings

Each standing ruling the work touches (the memory index lists them; `rig rule
--list`), by id, with what it binds here. Or `NONE` in this heading. Required
for plans approved on or after config `plan.standing_from`.

## Recall refresh

Written by `rig memory --refresh <this file>` after the approval and before
any code: the rules the work needs, each with the hash of the text served.
Outside the seal. Run it again when a rule changes; the plan gate refuses code
while a hash is stale (config `memory.refresh_from`).

<!-- refresh:auto:start -->
<!-- refresh:auto:end -->

## Deferred

`[D-<unit>-1 blocked_by:<constraint> cat:<category> files:<path>,<path>] <what>`,
using the project's closed vocabularies (config `grammar`). A deferral never
names when it will be done. Or `NONE` in this heading.

## Appendix: decision history

How the plan evolved: superseded approaches and why they were dropped. Nothing
here is needed to carry out the body.
