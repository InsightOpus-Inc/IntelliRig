---
extends: intellirig/plan-vetted-against-the-codebase@0.22.0
occurrences:
- '2026-12-18'
- '2026-12-19'
- '2026-12-20'
enforcement:
  planned: D-H-29-9
---

Why this repository holds it: H-28's plan had the unit's own release run made with a draft plan left in the drafts folder, to show the new exclusion in `rig.config.json` at work. A commit that changes `rig.config.json` is judged by the committed config (`core/intellirig/gates.py`), which did not hold the exclusion yet, so the first release run failed the catalog gate. The plan was written, and approved, without reading how a release run takes its config. It cost one run of 19 seconds, an item of an amendment and a manual row (H-28, finding 26).

In H-29, Amendment 1 said that an update merges a project's surface and removes nothing from it. That was written from the docstring of `surface.merge` ("Nothing is ever removed") and not from its loop, which replaces a mapping inside a mapping whole. The amendment was approved with the sentence in it; the first run of the row's test found it, and a second amendment had to state what the code does (H-29, finding 4).

In H-30, decision 34 raised `memory.index_budget` in `rig.config.json` to fit the new rule's index line, written without reading again that a release run is judged by the committed config, the shape of H-28's strike: the first release run refused the index as over the committed budget, and the mapping of the new `update_journal.py` in `release.docs_describe` met the same. Row A28 of Amendment 3 named `rig rule --show` to show a rule, a command that reads rulings; `rig seeds show` is the one that shows a rule with its overlay (H-30, audit).
