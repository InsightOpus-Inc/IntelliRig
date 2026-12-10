---
name: test-on-the-inputs-production-passes
description: A replay, backtest, dry run or test is fed the values, config, bytes and state production has at that step of the flow, never values corrected later or built by hand; a caveat explaining the gap deletes the check
transfer: practice
origin: adopted
evidence: 'In the originating practice this was recorded twelve times: tests, replays and backtests passed on inputs production never sees (values cleaned up afterwards, hand-built fixtures, a corrected config), and the defect shipped behind them'
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- writing a replay, backtest, dry run or fixture
- a test passes but the feature fails in use
occurrences: []
index:
  section: Tests and verification
  order: 608
  hook: A test feeds what production feeds at that step; a test sharing the bug's assumption proves nothing
---

**The rule.** A replay, backtest, dry run or test receives the values, configuration, bytes and state that
production has at that step of the flow. Never values corrected later, cleaned up by hand, or constructed to make
the step work.

**Why.** A test that shares the defect's assumption measures a rule that never ships. Each time in the source the
check passed and the defect reached people, because the input the test used was one production never receives.

**How to apply.**

- Before trusting a test of a step, name where its input comes from in production and capture that, or build the
  fixture from a capture.
- A plan's acceptance row for such a step names the probe that read the real input.
- If the real input cannot be had, say the check is not done. A caveat that explains the gap away deletes the check.
