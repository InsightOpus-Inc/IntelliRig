---
name: a-records-commit-is-a-tested-commit
description: "Here, a records-only commit made after a unit's release is made as the ones before it were: as a tested commit with `RIG_FULL=1`, with any oracle finding past its deadline waived by the owner in words before the run starts, because a commit without a release run is a checkpoint that a push to the shared branch refuses, and finding that out costs a release run of half an hour"
transfer: codebase
origin: induced
enforcement:
  kind: prose
  ref: judgment
  decided: "owner, 2026-12-21"
trigger:
  - "about to commit records only (an audit, a register, rulings, test-run or session lines) after a unit's release commit"
  - "about to start a release run, forced with RIG_FULL=1 or by a staged change log"
  - "a commit-msg hook wrote `Rig-Tested: no (checkpoint)` into a commit's message"
relates:
  - {to: derive-conventions-from-the-corpus, kind: sibling}
  - {to: the-catalog-is-rebuilt-after-the-last-edit, kind: sibling}
  - {to: never-bypass-a-gate, kind: see-also}
occurrences:
  - "2026-12-19"
  - "2026-12-21"
index: {section: "Gates and commits", order: 214, hook: "Here, a records commit is tested: read the last one's message, waive due oracles first, commit with RIG_FULL=1"}
---

**The rule.** In this repository a records-only commit that follows a unit's
release is a tested commit, made as the records commits before it were, and
an oracle waiver it needs is asked for before its release run starts, not
after the run fails.

**How to apply.** Before making the commit:

1. Read the message of the last records commit in full, trailers included
   (`git log -1 --format=%B <commit>`), and make this one the same way: what
   it staged, `RIG_FULL=1`, and any waiver it carried.
2. Run `python core/intellirig oracles --due` (seconds), or read the
   `oracles due` line of the last release run. Any finding past its
   deadline is put to the owner, and their waiver is in the message, in
   their words, before the release run starts.
3. Run `python core/intellirig regen` after the last edit and stage what it
   wrote (`the-catalog-is-rebuilt-after-the-last-edit`).
4. Commit with `RIG_FULL=1`, and `RIG_ALLOW_STALE_ORACLES=1` only with the
   owner's words in the message.

**Why.** A commit made without a release run is a checkpoint. The commit-msg
hook writes `Rig-Tested: no (checkpoint)` into it, and a push to `main`
refuses it (`CONTRIBUTING.md`, "To commit", step 6). The commit then has to
be made again over a full run of about half an hour.

After H-29's commit, the agent made the unit's records commit as an ordinary
commit. It became a checkpoint and waited on the machine to be folded into a
tested one (H-29, finding 21, a strike on `derive-conventions-from-the-corpus`
on 2026-12-19).

On 2026-12-21 a session recording a paper sweep after H-30 did the same. It
had read the last records commit's message (`04b818d`) for its wording, but
not that it was a tested commit or that it carried an oracle waiver. The
commit became a checkpoint and was undone before it left the machine. It was
then made again with `RIG_FULL=1` and no waiver, and its release run failed
on the oracle deadline after 35 minutes, with every test passing. The third
run, waived in the owner's words, passed. Two release runs were spent on a
commit of records only. The owner: "you have to stop making the mistakes on
commits as each takes nearly half hour to run all tests."

**What would hold it.** No check holds it yet. The commit-msg hook could
refuse, in seconds, a commit that stages only records and runs no release run
after a unit's release commit, and name this rule. That is a code change and
needs a plan. The owner decided on 2026-12-21T03:43:51Z: "keep it prose for
now, propose the check in H-33". The check is proposed in the H-33 draft's
"Deferred" section; when it becomes a deferral, this rule names it as
`planned:`.
