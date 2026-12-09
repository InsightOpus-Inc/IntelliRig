---
name: never-truncate-a-gate
description: "Piping a gate or check through tail, head or a success-only filter discards the failure lines and keeps the summary, which turns a red gate into a green report"
transfer: practice
origin: adopted
evidence: "Observed in the originating practice: a gate was reported green for hours from its last output line while it was failing; the commit hook caught it, the reporting did not"
rule_kind: behavioural
enforcement:
  kind: prose
  ref: "behavioural: the truncation happens in an ad hoc command, before any gate sees it; a session guard that inspects shell commands could promote this"
trigger:
  - "running a gate, lint, test suite or drift check by hand"
  - "reporting that a check passed"
relates: []
occurrences: []
index: {section: "Gates and commits", order: 202}
---

**The rule.** Run gates bare. Never report a check as passing from a truncated
read of its output.

**Why.** Most checks print their findings first and a status line last. The
last line is therefore the one slice that keeps the reassurance and drops the
evidence. The tool answers, the answer looks fine, and the failure is invisible
instead of loud.

**How to apply.**

1. No `| tail`, no `| head`, no filter that matches only success. If the
   output is long, that is the price of knowing.
2. When output must be filtered, check the exit code as well:
   `cmd; echo "EXIT=$?"`. A status line can mislead by omission; an exit code
   cannot.
3. Filter *for* failures (`grep -E "FAIL|ERROR|DRIFT"`), never for the tail.
4. A claim that "the gates pass" rests on the whole output or the exit code,
   and on nothing less.
