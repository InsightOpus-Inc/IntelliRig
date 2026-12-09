---
name: side-effects-split-across-parallel-paths
description: "When one operation has several side effects and is reached by several paths, a side effect added to one path leaves the others silently doing half the work; keep all of an operation's effects in one place"
transfer: craft
origin: adopted
evidence: "Twenty strikes in the originating practice, the most of any rule ported here; deletion, event handling and status changes each had paths that disagreed about what the operation meant"
enforcement:
  kind: prose
  ref: "checked at review; the originating practice promoted individual cases to gates and tests"
trigger:
  - "adding a side effect to an operation"
  - "a helper that already lives in a shared module"
relates:
  - {to: or-fallback-defeats-a-deliberate-null, kind: see-also}
  - {to: verify-at-the-destination, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 718}
---

**The rule.** Find every path that performs the operation before adding to one of them, and put the new effect where all of them get it.

**Why.** Nothing errors. The paths quietly disagree, and the difference appears much later as data that one route cleaned up and another did not.

**How to apply.**

- A helper already in a shared module is the tell: it is there because more than one path calls it. Its sibling effects belong beside it.
- Give the operation one function that performs all of its effects, and make every path call it.
- When listing what an operation does (for deletion especially), list by effect, then check each path against the list.
