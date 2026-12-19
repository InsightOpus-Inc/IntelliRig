---
extends: intellirig/derive-conventions-from-the-corpus@0.21.0
occurrences:
- '2026-12-16'
- '2026-12-19'
enforcement:
  planned: D-H-29-10
---

Why this repository holds it: H-27's plan gave the new seed rule `a-script-is-checked-before-it-runs` the enforcement `hook`, naming a guard entry. No other seed rule states a hook: each states `prose`, and `rig init` records the hook in the project's own overlay where the entry is in force, because `guard lint` fails a project whose rule names an entry it does not hold. The plan was written, and approved, without looking at how the thirteen seed rules a guard entry already held state it. The first release run found it: two projects set up without the entry, or without the rule, could not commit. It took an amendment and a repeat of the release run (H-27, finding 27).

In H-29 the agent marked a manual acceptance row as passed with `acceptance_table --set`, from the owner's picture of the page and an answer to a question. A manual row is settled with `--settle`, by the person's own words proven against the session transcript and recorded in the test-run log, as the manual row of the unit before had been; that unit's audit also records that a message sent while the agent is working cannot be the proof. The agent read the earlier record only afterwards. The row was put back to open before anything was committed, and the owner settled it in an ordinary message (H-29, finding 18).
