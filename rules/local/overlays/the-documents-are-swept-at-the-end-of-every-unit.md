---
extends: intellirig/the-documents-are-swept-at-the-end-of-every-unit@0.17.0
occurrences:
- '2026-12-11'
- '2026-12-15'
---

Why this repository holds it: in H-21 the agent listed `README.md` as `current` in the sweep, though `release.docs_describe` maps it to `rules/local/*` and the unit added a local rule and an overlay. The README's counts of this repository's own rules and overlays were stale; A57 caught it in the release run. H-20's finding 56 was the same count, missed the same way (H-21 audit, finding 5).

On 2026-12-15 the agent's H-25 sweep listed the documents the change touched and left out four that `release.docs_describe` maps to touched files (`spec/distribution.md`, `spec/judgment-compiler.md`, `spec/self-evaluation.md`, `spec/threat-model.md`); `spec/self-evaluation.md` was stale. The release-artifacts gate refused the sweep in the second release run (H-25 audit, finding 12). The gate is this rule's check: run `python -m intellirig.release_artifacts` before starting a release run.
