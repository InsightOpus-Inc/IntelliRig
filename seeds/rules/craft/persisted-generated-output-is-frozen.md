---
name: persisted-generated-output-is-frozen
description: Output stored when it was generated keeps the old behaviour after a fix, so a fix is verified with freshly generated output, never by replaying a stored item
transfer: craft
origin: adopted
evidence: In the originating practice a fix was declared verified by replaying a stored generated item, which still carried the parameters of the old code
enforcement:
  kind: prose
  ref: 'prose: which stored items predate a fix is not visible to a check'
trigger:
- verifying a fix to something that generates stored output
occurrences: []
index:
  section: Tests and verification
  order: 610
  hook: Verify a fix with freshly generated output, not a stored item generated before it
---

**The rule.** Output that was stored when it was generated (cards, prompts, embedded parameters) keeps the old
behaviour after a fix. A fix is verified by generating new output.

**Why.** A stored item replays what the old code produced, so it passes or fails for reasons that have nothing to do
with the fix.

**How to apply.** Generate a fresh item after the fix and check that. Decide separately whether stored items need
regenerating.
