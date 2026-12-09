---
name: missing-cell-is-decided-by-isna
description: "Whether a DataFrame cell is missing is decided with an explicit missing-value check, never by truthiness or by converting to a string first; NaN is truthy and becomes the text \"nan\""
transfer: craft
origin: adopted
evidence: "Two strikes in the originating practice; blank cells became records named \"nan\", and a later lookup attached a real, unrelated identity to one of them"
enforcement:
  kind: prose
  ref: "checked at review; one helper decides missing-ness and a test pins it"
trigger:
  - "reading a cell from a DataFrame"
  - "converting tabular values to strings"
applies_to: [python, pandas]
relates:
  - {to: or-fallback-defeats-a-deliberate-null, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 711}
---

**The rule.** Use `pd.isna(value)` to decide whether a cell has a value, before anything else touches it.

**Why.** A blank cell is a float `NaN`. `NaN` is truthy, so `str(x or "")` yields `"nan"`, and from then on the blank is indistinguishable from real input.

**How to apply.**

- One helper returns the cell as a string or as empty, and every reader uses it.
- Search for `str(` applied to row values when sweeping for this.
- Reproduce in the shipping runtime: behaviour here differs between library versions.
