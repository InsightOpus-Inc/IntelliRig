---
name: a-mode-variable-never-reaches-the-suite
description: "A variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed before a test suite starts, because the suite's fixtures inherit it and behave as if they ran in that mode"
transfer: codebase
origin: induced
enforcement:
  kind: test
  ref: "core/tests/test_gates.py::test_a1_a_suite_starts_without_the_mode_variables_and_an_intellirig_tool_keeps_them"
trigger:
  - "adding an environment variable that changes how an IntelliRig tool behaves"
  - "starting a test suite from a gate, a hook or `rig gates --ci`"
  - "a test passes alone and fails when the suite is started by a gate or with a variable set in the shell"
relates:
  - {to: test-on-the-inputs-production-passes, kind: see-also}
  - {to: never-truncate-a-gate, kind: see-also}
occurrences:
  - "2026-12-11"
  - "2026-12-11"
index: {section: "Tests and verification", order: 312, hook: "Here, a variable that tells IntelliRig's tools how they run (RIG_CI, RIG_FULL, ...) is removed before a test suite starts; its fixtures would inherit it"}
---

**The rule.** In this repository, a variable one IntelliRig process sets to
tell its own tools how they run never reaches a test suite. The gates start a
level-2 run that is not an IntelliRig tool without `RIG_CI`,
`RIG_JUDGED_AUTHOR`, the release's force variable and `RIG_JUDGE_COMMITTED`,
and the suite's root `conftest.py` clears every `RIG_` variable but
`RIG_SHARD` when it starts. A new mode variable is added to both, named by
the constant its writer uses.

**Why.** The suite's tests build temporary projects from the environment they
were started with. On 2026-12-11 (H-20, finding 54) `RIG_FULL`, set in the
agent's shell for a release run, reached them and three tests that expect a
commit not to be a release failed. The same day the pre-push check refused
the push of H-20: `rig gates --ci` sets `RIG_CI` for the gates it judges a
commit with, the gates started the suite, and eight tests behaved as if they
ran on the server. The commit's own release run had passed every test both
times. `RIG_JUDGE_COMMITTED` had been stripped from level-2 runs for the same
reason since H-17; the variables added after it were not put beside it.

**How to apply.**

- A new `RIG_` variable that changes how a tool behaves is added to
  `Runner.mode_variables` in `gates.py`, unless every test should see it.
- A test that needs a mode variable sets it itself, with `monkeypatch` or an
  explicit environment, never by inheriting it.
- A failure that appears only when the suite is started by a gate, a hook or
  `rig gates --ci` is first checked for an inherited variable.
