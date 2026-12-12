---
extends: intellirig/the-documents-are-swept-at-the-end-of-every-unit@0.17.0
occurrences:
- '2026-12-11'
---

Why this repository holds it: in H-21 the agent listed `README.md` as `current` in the sweep, though `release.docs_describe` maps it to `rules/local/*` and the unit added a local rule and an overlay. The README's counts of this repository's own rules and overlays were stale; A57 caught it in the release run. H-20's finding 56 was the same count, missed the same way (H-21 audit, finding 5).
