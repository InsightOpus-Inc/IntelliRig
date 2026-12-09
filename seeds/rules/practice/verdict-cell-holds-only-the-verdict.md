---
name: verdict-cell-holds-only-the-verdict
description: "A field that a machine reads as a verdict holds only the verdict; notes, dates and quotes go in a separate evidence field, or an open case containing the word PASS reads as settled"
transfer: practice
origin: adopted
evidence: "In the originating practice an acceptance gate matched a verdict word inside a status cell that also carried prose, and passed an open case silently"
enforcement:
  kind: prose
  ref: "intellirig.acceptance_table compares the whole status cell and refuses anything but a verdict"
trigger:
  - "filling in an acceptance or status table"
relates:
  - {to: guard-string-in-prose, kind: specializes}
occurrences: []
index: {section: "Memory, records and documents", order: 311}
---

**The rule.** A status cell is exactly one of the allowed verdicts. Everything else goes in the evidence column.

**Why.** A gate that decides "settled" by finding a verdict word cannot tell `OPEN (the first half PASS, the second failed)` from a pass.

**How to apply.**

- Status: one word from the closed list, no parentheses.
- Evidence: date, who checked, what was seen, why it was reopened.
- A case that half passed stays open, with the half that passed described in the evidence.
