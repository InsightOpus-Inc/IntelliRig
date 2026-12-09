---
name: one-authority-per-topic
description: "Every document is classified as living, record, generated or template, and each topic has exactly one authority; runtime state is answered by a probe, never by prose, and a record is cited with the date it was true"
transfer: practice
origin: adopted
evidence: "Adopted in the originating practice after sessions troubleshooting production found conflicting documents: release state and feature status had been copied by hand into dozens of files, and nothing noticed when they drifted apart"
enforcement:
  kind: prose
  ref: "python -m intellirig.librarian --check at commit, once a project sets librarian.enforce"
trigger:
  - "writing or editing a document"
  - "two documents disagree"
  - "answering whether something is deployed, enabled or current"
  - "citing an old plan or audit as fact"
relates:
  - {to: check-freshness-before-trusting-a-derived-store, kind: see-also}
  - {to: read-the-documentation-before-concluding, kind: see-also}
  - {to: local-state-is-not-evidence, kind: see-also}
occurrences: []
index: {section: "Memory, records and documents", order: 306}
---

**The rule.** Classify every document, name one authority for each topic, and answer questions from the authority.

**Why.** A fact copied into three documents is correct in at most one of them a month later, and nothing on the page says which. A reader who cannot tell current truth from history will act on history.

**How to apply.**

- A living document is kept current. A record states what was true on its `as_of` date and is never updated; cite it with that date.
- A topic's authority is a living or generated document, a code file, or a probe. A second document that restates it links to the authority instead.
- Whether something is deployed, enabled or healthy is runtime state. Answer it with a probe and the age of its latest snapshot, never from a document.
- A new or edited document carries its class, and the catalogue is regenerated in the same commit.
- When two documents disagree, the one that is not the authority is history or a defect. Record the ruling that settles it.
