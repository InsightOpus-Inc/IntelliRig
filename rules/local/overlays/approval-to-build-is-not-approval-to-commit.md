---
extends: intellirig/approval-to-build-is-not-approval-to-commit@0.17.0
occurrences:
- '2026-12-07'
---

Why this repository holds it: On 2026-12-07, in a live project, an agent said "Committing now." straight after `rig init` and `rig join`, and the owner stopped it. It was following IntelliRig's own instructions: the bootstrap skill, `BOOTSTRAP.md` and `rig init`'s closing steps all said to commit after the install, with `git add -A`, which in a live repository stages the person's own work with the harness. The seed rule was in that project and lost to three direct instructions. H-20 changed all three and made the guard ask before an agent's commit and push.
