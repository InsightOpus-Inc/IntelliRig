# Plans and acceptance

No code changes without a plan the owner approved, and no code is committed
before the person accountable has verified it. Reference:
`core/rig/plan_gate.py`, `core/rig/acceptance_table.py`, and the templates in
`templates/`.

## Contract

1. **Size is never weighed.** "Small" is the judgement that failed each time
   this rule was broken. Every change to code needs a plan.
2. **Code is everything not listed as not-code.** Config `code.not_code` holds
   globs for documents and records. An unknown file is code.
3. **A plan is open until the change log cites it.** An entry's annotation
   names the plan it carried out (`plan:<path>`). Citations are read from the
   change log as committed, so the commit that closes a plan still counts as
   under it.
4. **An approval is a record, in the plan's frontmatter:** who (`by`, the
   repository's git identity), when (`at`, UTC to the second) and the approving
   message, verbatim.
5. **A plan deferral is the only exemption.** The owner may defer the plan for
   one change. That is recorded the same way, with `kind: plan_deferral` and the
   deferral under which the full plan is owed.
6. **A plan has every required section.** A section may answer with a verdict
   in its heading; it may not be absent.
7. **Acceptance cases are enumerated** in one table with a fixed header, and
   the status cell holds the verdict alone.
8. **Approval to build is not approval to commit.** A commit that stages code
   is held while an acceptance row of a blocking kind is unsettled. The escape
   is an environment variable, and the gate prints that it was used.

## Two tiers

| Tier | Sees | Checks |
|---|---|---|
| Commit gate (`python -m rig.plan_gate`) | the staged files | An open plan exists; its record is complete and names the git identity; sections and table are well formed; blocking acceptance rows are settled |
| Session guard (an agent adapter) | the tool call and the session transcript | Before an edit to code: an open plan exists, and its approving message is in a user turn at the recorded time |

Only the session tier can show that the approving words were typed by a
person. A project without an adapter has the commit tier alone.

## What varies

Whether the gate is enforced (`plan.enforce`, off by default), the not-code
globs, the required sections, which acceptance kinds block a commit, and where
plans live.

## Closing a unit

A unit of work is closed by its log entry: the entry cites the plan inside
its annotation (`plan:<path>`), in the change log for the product or the
harness log for a change to the harness. Until then the plan is open.

1. **Naming the plan in the sentence does not close it.** The lint refuses an
   entry that names a plan file without citing it.
2. **A finished unit is closed before the next is committed.** A commit of
   code is refused while another plan is approved, has its acceptance
   settled, and is cited by no entry. An unclosed unit is never scored, and
   an approved plan with nothing left to verify would go on allowing code.
3. **A unit still being verified blocks nothing.**
4. **The status page lists every open plan** as awaiting approval, in
   progress, or not closed.

## The pickup duty

Deferred work is debt, and a ledger that only records debt lets it grow. So
every plan pays some of it down.

- The **eligible** deferrals for a change are the open ones, of a category
  listed in `grammar.defer_eligible`, that name a file the change touches.
- A plan **owes** the smaller of that number and `plan.pickup_max` (3).
- Each owed deferral is **taken**, by naming it under `## Deferrals taken`,
  or **left by the owner**, in a row under `## Deferrals on the path` that
  reads `leave (<owner role>)` with the reason. An agent cannot leave one on
  its own say-so.
- A deferral the plan took is settled by the change-log entry that closes the
  plan: the entry's `resolves:` must name it.

The commit gate refuses a commit that falls short, and names the deferrals.
The scorecard scores the same duty for every unit (`plan.deferrals_picked_up`),
so a missed pickup is also an oracle finding.

Ideas are a separate ledger. `[R-<slug>-<n>]` in a `**Roadmap:**` block is an
idea: nothing schedules it and nothing scores it; the owner picks. An idea
declared in the Deferred block, or a deferral declared in the Roadmap block,
fails the change-log lint.

## Pending

A lint that every released unit has all of its artifacts, a commit-message
check that a code commit names its unit, the tool that writes the do-not-repeat
lookup into the audit record, and writing what the plan's scope recalls into
the plan after approval.
