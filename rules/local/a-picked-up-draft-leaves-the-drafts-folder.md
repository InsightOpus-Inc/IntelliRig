---
name: a-picked-up-draft-leaves-the-drafts-folder
description: "Here, a draft picked up as a unit is first brought to the current code, then leaves `docs/records/plans/drafts/` before its plan is put to the owner: as a plan, as a plan and a new draft for the part left behind, or discarded on the owner's word; a draft kept beside its plan leaves two versions of one plan, one of them describing code as it was"
transfer: codebase
origin: induced
enforcement:
  kind: prose
  ref: judgment
  decided: "owner, 2026-12-20"
trigger:
  - "writing a plan from a draft"
  - "splitting a draft, or picking up only part of it"
  - "about to put a plan written from a draft to the owner"
relates:
  - {to: plan-vetted-against-the-codebase, kind: sibling}
  - {to: the-plan-is-in-its-gate-form-before-the-owner-rules, kind: see-also}
  - {to: never-assume-an-approval, kind: see-also}
occurrences:
  - "2026-12-18"
  - "2026-12-20"
index: {section: "Rulings, approvals and plans", order: 120, hook: "Here, a picked-up draft is brought to the current code, then leaves `drafts/` as a plan, a plan and a new draft, or discarded on the owner's word"}
---

**The rule.** In this repository a draft is a plan written ahead of its turn,
kept uncommitted under `docs/records/plans/drafts/`. Its number is
provisional: the owner may renumber drafts so that one is picked up first.
When a draft is picked up as a unit:

1. It is brought to the current state first. Every file, line and function
   it cites is read again at the current commit; the do-not-repeat lookup is
   run again, and every open deferral it names gets a row; the units,
   rulings and other drafts it mentions are read as they now stand. What
   changed goes in the plan's appendix, with the commit it was checked
   against.
2. It then leaves `drafts/` before the plan is put to the owner, in one of
   three ways: rewritten in gate form as `docs/records/plans/H-<n>-plan.md`
   with the draft removed; as that plan and a new draft, with a new number,
   for the part not picked up, saying which draft it came from and when; or
   discarded, only on the owner's word, recorded with `rig rule` in their
   words, after the agent has said what it found.

**Why.** Time passes between a draft and its plan, and the code moves under
it. The owner, 2026-12-20: "drafts always need to pull itself to current
state first before presenting for approval". A draft kept beside its plan is
a second version of the same plan, one that describes the code as it was.
On 2026-12-18 (H-29) the plan was presented and approved with its draft
kept, and the draft was deleted only after the unit's commit. On 2026-12-20
(H-30) the plan was presented with its draft still in `drafts/`, until the
owner asked for it to be moved.

**How to apply.**

- Before the plan goes to the owner, `drafts/` no longer holds the draft it
  came from. Check it with a listing of the folder.
- A part left behind is a new draft with a new number, not the old draft
  edited in place.
- A draft that is no longer relevant is put to the owner with what the scan
  found. Never discard one on your own reading.
- `rig units` does not read drafts, and the document catalog leaves the
  folder out here (`librarian.exclude`); nothing in a project that installs
  IntelliRig reads it.

**Why prose.** The owner approved this rule as prose, with both of its
occurrences, in H-30's plan (decision 33, "H-30 plan approved as written",
2026-12-20T18:48:22Z): no tool can tell a draft brought to the current code
from one that was not.
