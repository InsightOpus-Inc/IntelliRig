---
name: scan-what-ships-at-the-start
description: "Run dependency and vulnerability scans at the start of each unit of work, against the artifacts the previous one actually built, so the list of findings is current and describes what ships"
transfer: practice
origin: adopted
evidence: "Three strikes in the originating practice; a plan made from a stale sweep budgeted for findings that were already gone and missed new ones"
enforcement:
  kind: prose
  ref: "the supply-chain pack provides the scan and the liveness report; running them at the start of a unit is a habit until a plan lint requires their record"
trigger:
  - "starting a new unit of work"
  - "planning dependency upgrades"
relates:
  - {to: dependency-governed-where-declared-and-resolved, kind: see-also}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 407}
---

**The rule.** Before planning, scan the built artifacts from the last release, not the repository's manifests and not last month's report.

**Why.** A sweep ages from the moment it is taken. And a manifest says what is declared, while the built image says what ships; the two disagree more often than expected.

**How to apply.**

- Scan the image or package that was actually built.
- For each finding, check whether the flagged copy is reachable at run time.
- A scanner that judges a release runs by pinned digest. The pin moves only to a vendor release that verifies. A broken pin means not scanned, never a fall back to a tag.
