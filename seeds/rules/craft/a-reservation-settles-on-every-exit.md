---
name: a-reservation-settles-on-every-exit
description: A workflow holding a reservation (credits, quota, a lock) settles or releases it on every terminal path, each driven by a test that nothing is left held
transfer: craft
origin: adopted
evidence: In the originating practice a cancelled workflow left credits reserved, because only the success path settled the reservation
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- reserving credits, quota or a lock for a workflow
occurrences: []
index:
  section: Code craft
  order: 731
  hook: A held reservation (credits, quota, a lock) is settled or released on every exit path, each tested
---

**The rule.** A workflow that holds a reservation settles or releases it on every terminal path: success,
cancel, abandonment, error and timeout.

**Why.** A path that does not settle leaves the reservation held, and nothing later notices.

**How to apply.**

- Quote the worst case when reserving, settle the actual when done.
- Write a test per terminal path that asserts nothing is left held.
