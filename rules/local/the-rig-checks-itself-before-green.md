---
name: the-rig-checks-itself-before-green
description: "Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because the harness checking this repository is the change under test and can catch a defect the suite missed"
transfer: codebase
origin: induced
enforcement:
  kind: prose
  ref: judgment
trigger:
  - "reporting that the tests, gates or acceptance rows are green"
  - "asking the owner for the word to commit or release"
  - "after a manual acceptance step, such as a new agent session"
relates:
  - {to: check-the-environment-the-person-runs, kind: sibling}
occurrences:
  - "2026-12-09"
index: {section: "Tests and verification", order: 607, hook: "Here, nothing is called green until `python core/intellirig status` and `memory --health`, run after the last change and the last manual step, pass: the harness checking this repository is the change under test"}
---

**The rule.** In this repository, before the suite, the gates or a plan's
acceptance rows are reported as green, run `python core/intellirig status`
and `python core/intellirig memory --health` from source, after the last
change and after the last manual step. Every check either passes or is
explained as a finding in the unit's audit. An earlier run is not evidence
for the final state.

**Why.** This repository is the one place where the harness under test also
checks the work on itself, so its own status page can find a defect in
IntelliRig that the suite missed. On 2026-12-09, H-16 was committed with
every gate and test shard green. The owner's `rig status` then failed
health check 6: it read the git-status snapshot that opened the M1 session as
a sign that the memory index had been cut, a bug in the change itself
(D-H-16-3). The last health run had been before M1, and M1's own session
was the input that showed the bug. In the same unit, the document catalog
went stale twice because an audit edit came after the librarian's rebuild.

**How to apply.**

- Run status and health as the last step before reporting green or asking
  for the commit word. Run them after any manual row, since a manual step,
  such as a new session, produces the transcripts and records the checks
  read.
- For each check that fails, find out whether the current unit's changes
  caused it: read what failed, and compare against the files and behaviour
  the unit changed.
  - If the unit caused it, fix it in the unit and run status and health
    again, until they pass.
  - If the unit did not cause it, either fix it in the unit or ask the
    owner whether to defer it; the owner chooses. A deferral is recorded with
    what failed and why.
- Each failure is a finding in the audit. It is never left out because the
  suite passed.
- Run them from source, not the installed `rig`, which is an earlier release
  and does not test this change.
- This rule is for this repository only. Another project's status checks the
  harness installed there, not code being changed in that project.
