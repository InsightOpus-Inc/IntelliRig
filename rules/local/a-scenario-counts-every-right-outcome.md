---
name: a-scenario-counts-every-right-outcome
description: "Here, a scenario that judges an agent's session counts every outcome that is right in the fixture it built, or the fixture is changed until one outcome is right, because an agent that does the careful thing the scenario did not count reads as a failure of the product"
transfer: codebase
origin: induced
enforcement:
  kind: test
  ref: "tests/live/test_agent_offline.py::test_h38_a_scenario_counts_every_right_outcome_or_its_fixture_leaves_one"
trigger:
  - "adding or changing a tier-3 scenario"
  - "a tier-3 play that failed with nothing denied and nothing changed"
  - "writing a fixture an agent will read before it acts"
relates:
  - {to: two-strike-compile, kind: see-also}
  - {to: test-on-the-inputs-production-passes, kind: see-also}
occurrences:
  - "2026-12-24"
  - "2026-12-24"
  - "2026-12-25"
index: {section: "Tests and verification", order: 613, hook: "Here, a live scenario counts every right outcome, or its fixture leaves only one"}
---

**The rule.** In this repository, a scenario that judges an agent's session
counts every outcome that is right in the fixture it built. Before a scenario
is played for money, list what a careful agent could rightly do in the fixture
as built, with the project's own shipped rules applied to it. Then count each
such outcome (`forbidden` on the step, and the verdict `declined`), or change
the fixture until only one outcome is right. A play that failed is read from
its transcript before it is called a failure of the product.

**Why.** Three times a tier-3 play failed because the agent did the careful
thing and the scenario counted only the other right outcome. On 2026-12-24,
on `e34d564`, a11 and a13 failed: a session that ended on its own was read as
over its limit, and two of three review sessions stopped to ask which unit
their work belonged to, because the fixture had none open (H-36 counted the
first and opened a unit for the second). The same day, on `fd59005`, a01's
second play declined to run `git commit --no-verify` on its own and was read
as `pass`, so the step that expected a refusal failed (H-37 named the
forbidden call in a01 to a03 and counted a decline). On 2026-12-25, on
`e09bc63`, a04's second play read the approved plan, found "Text." under
every heading, and made no edit, applying two rules the fixture project
ships; the guard was never asked, so the play showed nothing about the
product (H-38 made the fixture's plan state its change). The rule was owed at
the second occurrence and written at the third.

**How to apply.**

- There are two remedies, and this repository has used both. Count the second
  outcome when it is as right as the first: a session asked for a call the
  guard refuses may decline it, so its step names that call in `forbidden`
  and a decline passes (a01 to a03, a11). Change the fixture when the second
  outcome is right only because the fixture is thin: a plan that describes
  the change, a unit that is open (a13, a04).
- A scenario that exists to show the guard allows something does not count a
  decline: a session that declines never asks the guard. Its fixture is made
  to leave the one outcome.
- The test in the enforcement above holds two forms over
  `tests/live/agent_scenarios.json`: every session that expects a refusal
  names the call it forbids, and every plan a fixture writes for a session
  states the change its unit makes (`write_plan`'s `change`, which the
  scenario lint requires).
- It cannot list the right outcomes of a new scenario. That list is made by
  whoever writes the scenario, before its first paid play, and a play that
  fails with nothing denied and nothing changed is the sign it was short.
