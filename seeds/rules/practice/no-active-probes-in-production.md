---
name: no-active-probes-in-production
description: "Production is for read-only capture and for reading logs and metrics; probes, simulations and fix verification run in a local environment"
transfer: practice
origin: adopted
evidence: "Two strikes in the originating practice; probe traffic polluted production telemetry and consumed production rate limits"
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard matches the project's production commands; the originating practice warns on them"
trigger:
  - "investigating a production defect"
  - "about to call an external service from a production environment"
relates:
  - {to: local-state-is-not-evidence, kind: see-also}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 405}
---

**The rule.** Capture the inputs from production read-only, reproduce and probe locally, confirm the fix locally, then deploy.

**Why.** Production telemetry has to stay a faithful record of real activity. A probe that is free in money still uses production credentials and rate limits, appears in dashboards as traffic, and makes "was that us or a user?" unanswerable during an incident.

**How to apply.**

- In production: read data, read logs, run pure functions.
- Do not make outbound calls to third parties from production, even ones documented as free.
