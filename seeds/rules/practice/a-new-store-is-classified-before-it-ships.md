---
name: a-new-store-is-classified-before-it-ships
description: "A new store of data is put in a bin before it ships: whose it is, what happens when a person leaves, and whether any consent can make it transferable; a store nobody can classify is the owner's call, never a default"
transfer: practice
origin: adopted
evidence: 'The originating harness classifies every store of data in a bin before it ships, escalates one nobody can classify to the product owner, and tests the bins in CI; the paper (section 9) makes classification a term of what an agent may do'
enforcement:
  kind: gate
  ref: "python -m intellirig.classification --check"
trigger:
  - "adding a table, collection, bucket or file that holds data"
  - "storing something learned about how a person decides"
  - "moving data from one store to another"
relates:
  - {to: no-personal-data-in-committed-artifacts, kind: see-also}
  - {to: verify-erasure-by-identifier-strings, kind: see-also}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 410, hook: "Classify a new store before it ships; an unclassified store is the owner's call, never a default bin"}
---

**The rule.** Every store a project keeps is in exactly one bin of its
classification: whose the data is, what happens to it when a person leaves,
and whether any consent can make it transferable. A store nobody can classify
is the owner's to decide before it ships. It is never put in the
institution's bin because nothing else fitted. A store moves between bins only
by the owner's ruling.

**Why.** An agent decides what to read, copy and keep from what the data is
permitted to be used for, as much as from what the rules say. Data with no
class has no limits, so the first agent to touch it decides for everyone. What
a system learns about how a person decides is the case that matters most: it
looks like the institution's output and it is not.

**How to apply.**

- In a project that has taken the template (`rig classify --adopt`), add a
  new store to `rig/classification.json` in the same change that creates it,
  in `unclassified` until the owner decides. The gate refuses the commit until
  they do.
- Decide the bin with the guide in `rig/data-ownership.md`.
- A store changing bin names the owner's ruling in its `ruled` field.
- In a project that has not taken it, the gate is inert and this rule is
  prose: ask the owner when a new store's owner is unclear.
