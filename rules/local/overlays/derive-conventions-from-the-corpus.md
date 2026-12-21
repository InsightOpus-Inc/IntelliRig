---
extends: intellirig/derive-conventions-from-the-corpus@0.21.0
occurrences:
- '2026-12-16'
- '2026-12-19'
- '2026-12-19'
- '2026-12-21'
enforcement:
  planned: D-H-29-10
---

Why this repository holds it: H-27's plan gave the new seed rule `a-script-is-checked-before-it-runs` the enforcement `hook`, naming a guard entry. No other seed rule states a hook: each states `prose`, and `rig init` records the hook in the project's own overlay where the entry is in force, because `guard lint` fails a project whose rule names an entry it does not hold. The plan was written, and approved, without looking at how the thirteen seed rules a guard entry already held state it. The first release run found it: two projects set up without the entry, or without the rule, could not commit. It took an amendment and a repeat of the release run (H-27, finding 27).

In H-29 the agent marked a manual acceptance row as passed with `acceptance_table --set`, from the owner's picture of the page and an answer to a question. A manual row is settled with `--settle`, by the person's own words proven against the session transcript and recorded in the test-run log, as the manual row of the unit before had been; that unit's audit also records that a message sent while the agent is working cannot be the proof. The agent read the earlier record only afterwards. The row was put back to open before anything was committed, and the owner settled it in an ordinary message (H-29, finding 18).

After H-29's commit the agent made the unit's records-only commit as an ordinary commit. With no release run over it the commit-msg hook marked it a checkpoint, and a push to the shared branch refuses a checkpoint. The records-only commits of the units before were each made as a tested commit, a release run forced over them, with the owner's waiver for the oracle finding past its deadline; the agent read how they had been made only after making this one. Nothing refused was pushed: the release commit was pushed alone, and the records commit waited on the machine to be folded into a tested one (H-29, finding 21, ruled a strike after the commit; the entry is not changed).

On 2026-12-21 the same shape struck again. After H-30, a session recording a paper sweep read the last records commit's message (`04b818d`) for its wording only. It made the commit as an ordinary commit, which became a checkpoint and was undone before it left the machine. It then made the commit again with a release run but without the oracle waiver the earlier commit carried, and that run failed on the oracle deadline after 35 minutes. The commit landed on the third run, `817e035`, with the owner's waiver. The owner ruled it a strike: "count this as a strike. you should have known better". Being the second strike of this shape, it is compiled as the local rule `a-records-commit-is-a-tested-commit`.
