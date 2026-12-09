---
name: commit-only-the-work-units-files
description: "A commit stages only the files of the work it records; another unit's plan and unrelated work stay out, even when this work touched or renamed them"
transfer: practice
origin: adopted
evidence: "In the originating practice a commit was rejected for carrying another unit's unapproved plan and the owner's unrelated files"
enforcement:
  kind: prose
  ref: "behavioural: only the author knows which files belong to the work"
trigger:
  - "staging files for a commit"
relates:
  - {to: commit-names-its-work-unit, kind: sibling}
occurrences: []
index: {section: "Gates and commits", order: 204}
---

**The rule.** Stage by path. Leave out anything that is not this work's.

**Why.** A commit is the record of one unit of work. Mixing in another unit's unapproved plan makes it look approved, and sweeping in someone's unrelated files makes them part of a history they do not belong to.

**How to apply.**

- Never `git add -A` without excluding what is not yours.
- When a generated index counts an excluded file, regenerate without it.
- When unsure whether a file belongs, ask, and leave it out until answered.
