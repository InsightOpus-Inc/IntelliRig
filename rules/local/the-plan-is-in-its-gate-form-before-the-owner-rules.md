---
name: the-plan-is-in-its-gate-form-before-the-owner-rules
description: "Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment adds marked `(Amendment N)`), and check it with `plan_gate --status` and `acceptance_table --check`, because an approval seals what the file holds at that moment, not what its prose describes"
transfer: craft
origin: induced
enforcement:
  kind: prose
  ref: "prose until `rig approve` refuses an amendment whose text names an acceptance row the table lacks"
  planned: D-H-12-3
trigger:
  - "asking the owner to approve a plan or an amendment"
  - "an amendment that adds or changes an acceptance row or a deferral"
relates:
  - {to: read-back-what-a-tool-wrote, kind: sibling}
occurrences:
  - "2026-12-04"
  - "2026-12-04"
  - "2026-12-07"
index: {section: "Rulings, approvals and plans", order: 105}
---

**The rule.** An approval seals the file as it stands. Before asking for one, make every part the plan gate reads match what the plan says, then run `python core/intellirig acceptance_table <plan> --check` and `python core/intellirig plan_gate --status` and read them. Only then ask.

**Why.** Twice on H-12, on the same day, an approval recorded less than the owner ruled:

- The plan approval recorded `left: []`. The deferral rows still read "owner: leave (recommended)", with several ids to a row, and the gate reads only `leave (owner)`, one id per row. Amendment 1 had to exist only to record what the owner had already left.
- Amendment 2 described a new acceptance row, A20, in its prose. The row was added to the table only after the approval, so the gate refused it as a requirement nobody had ruled on.

Each time, the owner had to rule a second time on something already decided.

**How to apply.**

- Deferral rows read `take (owner)` or `leave (owner)`, one id per row.
- An acceptance row an amendment adds goes in with `acceptance_table --add` before the approval is asked for, with its steps starting `(Amendment N)`.
- A sealed row's text is not edited afterwards. The amendment says how the row now reads, and the row's evidence cites the amendment.
