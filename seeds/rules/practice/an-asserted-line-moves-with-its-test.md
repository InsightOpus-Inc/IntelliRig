---
name: an-asserted-line-moves-with-its-test
description: A line a test asserts word for word changes in the same commit as the test; search the tests for its tokens before writing "no test changes"
transfer: practice
origin: adopted
evidence: In the originating practice three fix commits changed a line a test asserted word for word, ran only the fast gates, and left the suite red until release
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- changing a message, label or output string
- a plan that says no test changes
occurrences: []
index:
  section: Tests and verification
  order: 609
  hook: Change a line a test asserts in the same commit as the test; search the tests before saying none change
---

**The rule.** When a change alters a line that a test asserts word for word, the test changes in the same
commit.

**Why.** A commit that runs only the fast gates does not run that test, so the suite is red from that commit until
the next full run, and the failure is then read as someone else's.

**How to apply.**

- Before writing "no test changes" in a plan or a commit, search the tests for the distinctive tokens of each line
  changed.
- A project can add a gate that, for each changed string literal, requires the tests asserting it to be staged.
