---
name: estimate-structure-from-code-and-volume-from-statistics
description: "An estimate takes which code path runs from the code and configuration, and how much that path consumes from measured statistics; a lifetime average spans a behaviour change and never sheds it"
transfer: practice
origin: adopted
evidence: "In the originating practice a cost estimate kept charging for an operation that a configuration change had turned off, because it read a cumulative average"
enforcement:
  kind: prose
  ref: "behavioural at design time; a test can pin an estimator to a configuration flag"
trigger:
  - "writing or reviewing an estimator"
  - "using a historical average as an input"
relates: []
occurrences: []
index: {section: "Evidence before conclusions", order: 508}
---

**The rule.** Split every estimate into two kinds of quantity.

- **Structure:** which path runs. The code can read this from flags and configuration. Never infer it from history.
- **Volume:** how much the path consumes. Take this from measurement.

**Why.** A cumulative average only dilutes after a behaviour change, in proportion to accumulated volume, which can be arbitrarily slow. And a mean is not a ceiling: an estimate used as a reservation needs a bound, not an average.

**How to apply.**

- Use rolling windows for measured quantities.
- Revisit hardcoded incidence constants on a schedule.
- Estimate for the worst case, and settle on the actual.
