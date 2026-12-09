---
name: two-strike-compile
description: "The second occurrence of a failure shape compiles a rule before the entry recording it is finished; a rule that then keeps striking is promoted to a check or explicitly decided to stay prose"
transfer: practice
origin: adopted
evidence: "Judgment Compiler paper, section 10.1: in the originating practice record, every third occurrence of a failure shape had reached production when the threshold was adopted"
rule_kind: behavioural
enforcement:
  kind: gate
  ref: "python -m intellirig.compiler --check"
trigger:
  - "writing a change-log entry or commit message with a pattern: tag"
  - "a failure that looks like one already recorded"
relates: []
occurrences: []
index: {section: "Memory, records and documents", order: 303}
---

**The rule.** When a failure shape occurs a second time, writing its rule is
mandatory before the entry that records the second occurrence is finished. The
rule is one file with typed frontmatter, and the entry's `pattern:` tag names
it.

**Why.** The second occurrence is the last moment the lesson is certainly
cheap. A first occurrence may be an accident, and rules written before any
occurrence are guesses that dilute the rules that were earned. By the third
occurrence the failure has often reached users.

**How to apply.**

- At the second occurrence, write the rule in the same change as the entry,
  with both dates in `occurrences`.
- Add a date to `occurrences` every time the shape strikes again or a human
  has to restate the rule, not only when it is first compiled. A counter that
  is not fed under-reports the rules that need promotion most.
- A first occurrence may compile a rule when the shape is obviously general.
- A compiled rule that keeps striking has stopped being a writing problem. Promote it
  to a gate, hook, oracle or test, or record the owner's decision that it
  stays prose and why.

**How it is enforced.** `intellirig.compiler --check` fails a commit when a prose
rule at the strike threshold takes a new strike with no promotion, plan or
recorded decision.
