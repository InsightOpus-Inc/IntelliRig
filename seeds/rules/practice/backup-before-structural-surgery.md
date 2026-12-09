---
name: backup-before-structural-surgery
description: "Before a structural cut-and-move on a core file, write the original to a tracked backup, and make the tool that performs the surgery take the backup itself"
transfer: practice
origin: adopted
evidence: "Two strikes in the originating practice; adopted before a large instruction file was split, so the original could be opened directly if anything looked wrong"
enforcement:
  kind: prose
  ref: "behavioural; enforced structurally when the surgery tool takes the backup in its apply path"
trigger:
  - "splitting, restructuring or migrating a core file in place"
relates: []
occurrences: []
index: {section: "Gates and commits", order: 210}
---

**The rule.** Keep the original as a named file before rewriting it, and pin its size and hash.

**Why.** Version control holds the earlier blob, but a named backup is what gets opened under pressure. Putting the backup inside the tool means a re-run cannot skip it.

**How to apply.**

1. Take the backup before the dry run is reviewed.
2. Print its size and hash.
3. Verify the move by comparing content, not by eye.
