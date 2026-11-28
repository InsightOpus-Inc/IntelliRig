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

## Pending

A lint that every released unit has all of its artifacts, a commit-message
check that a code commit names its unit, the tool that writes the do-not-repeat
lookup into the audit record, and picking up eligible deferrals on a plan's
path.
