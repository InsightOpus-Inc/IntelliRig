---
name: the-documents-are-swept-at-the-end-of-every-unit
description: "At the end of every unit, read each living document the change touches or describes against what now ships, bring what it says about the present up to date, and record the sweep in the audit even when nothing needed a change"
transfer: practice
origin: adopted
evidence: "In the project that built this harness, nineteen units shipped with each one's own documents in order, and a survey then found about a hundred and ten statements in twenty-four living documents that no longer matched the code: install steps, command lists, counts and pending lists the changes described but never opened"
enforcement:
  kind: gate
  ref: "python -m intellirig.release_artifacts"
trigger:
  - "closing out a unit of work, before the release run"
  - "a change to code that a README, a guide or a specification describes"
  - "a change to install steps, commands, configuration keys or defaults"
relates:
  - {to: every-released-unit-has-every-artifact, kind: see-also}
  - {to: feature-ships-with-its-support-content, kind: see-also}
  - {to: one-authority-per-topic, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 118, hook: "At the end of every unit, sweep the living documents the change touches or describes, and record the sweep even when nothing needed a change"}
---

**The rule.** At code complete, before the release run, read each living document the unit's change touches or describes against what now ships. Fix what is false about the present. Write what is missing where the document's own scope needs it. Defer, with an id, what the unit cannot do. Record the sweep in the audit every unit: each document read and its result, and a closing line, also when no document needed a change.

**Why.** Documentation falls behind because nothing makes anyone open it. Each change is reviewed on its own files, and the README, guide or specification that describes those files is not one of them, so it is never read until a person trips on it.

**How to apply.**

- In the audit's `Documentation sweep` section, one row per document read: `current`, `updated`, or `deferred D-<id>`. Close it with `Result: no document needed a change`, or `Result: <n> updated, <m> deferred`.
- Read every document the project maps to the code the change touches (`release.docs_describe`), and every living document the change touches. Add a document to the map when you find it describes code it does not yet name.
- A changed file that no document describes is answered in the same sweep, where the project lists the files a document must describe (`release.docs_cover`): add the file to a document's entry, and read that document; or list it in the sweep's second table, `| file | why no document describes it |`, with the reason. A new module, tool or setting is in no document's entry until someone puts it there.
- Bring documents current with the project; never rewrite history. A record, a dated decision, a status line naming the unit that built something and a design's reasoning stay as written; current state is added beside them.
- Where the project runs `release_artifacts`, a release without the sweep is refused, and the scorecard's `docs_swept` scores it either way.
