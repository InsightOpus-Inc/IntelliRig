---
extends: intellirig/derive-conventions-from-the-corpus@0.21.0
occurrences:
- '2026-12-16'
---

Why this repository holds it: H-27's plan gave the new seed rule `a-script-is-checked-before-it-runs` the enforcement `hook`, naming a guard entry. No other seed rule states a hook: each states `prose`, and `rig init` records the hook in the project's own overlay where the entry is in force, because `guard lint` fails a project whose rule names an entry it does not hold. The plan was written, and approved, without looking at how the thirteen seed rules a guard entry already held state it. The first release run found it: two projects set up without the entry, or without the rule, could not commit. It took an amendment and a repeat of the release run (H-27, finding 27).
