---
name: the-plan-is-in-its-gate-form-before-the-owner-rules
description: Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment adds marked `(Amendment N)`), and check it with `plan_gate --status` and `acceptance_table --check`, because an approval seals what the file holds at that moment, not what its prose describes
transfer: craft
origin: adopted
evidence: 'Recorded three times in IntelliRig''s own development: an approval recorded less than the owner ruled, because the plan''s rows were not yet in the form the plan gate reads'
enforcement:
  kind: prose
  ref: 'prose: a project checks it with `rig approve`, which refuses what the gate cannot read'
trigger:
- asking the owner to approve a plan or an amendment
- an amendment that adds or changes an acceptance row or a deferral
relates:
- to: read-back-what-a-tool-wrote
  kind: sibling
occurrences: []
index:
  section: Rulings, approvals and plans
  order: 105
---

**The rule.** An approval seals the file as it stands. Before asking for one, make every part the plan gate reads match what the plan says, then run `rig acceptance_table <plan> --check` and `rig plan_gate --status` and read them. Only then ask.

**Why.** The gate reads rows in one exact form. An approval of a plan whose rows are in prose, or whose new rows were added after the approval, records less than the owner ruled, and the owner has to rule a second time on something already decided.

**How to apply.**

- Deferral rows read `take (owner)`, `leave (owner)` or `propose (owner)`, one id per row.
- An acceptance row an amendment adds goes in with `rig acceptance_table --add` before the approval is asked for, with its steps starting `(Amendment N)`.
- A sealed row's text is not edited afterwards. The amendment says how the row now reads, and the row's evidence cites the amendment.
- At code complete, and after every amendment that touches new files, rebuild the table of deferrals on the path from the files actually changed (`rig causal_graph --query-files`), one id per row: a plan-time lookup misses what the work later touched.
