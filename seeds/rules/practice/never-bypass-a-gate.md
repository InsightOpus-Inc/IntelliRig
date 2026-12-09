---
name: never-bypass-a-gate
description: "A failing gate is fixed, or waived by the owner in words recorded in the commit message; it is never skipped with a flag such as --no-verify"
transfer: practice
origin: adopted
evidence: "A standing rule in the originating practice from the day its commit gates were adopted: before that, every guard was armed and hand-fired, and none ran unattended"
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard refuses the bypass flag; the Claude Code adapter ships that check"
trigger:
  - "a commit was blocked by a gate"
  - "about to pass --no-verify or set a variable that skips checks"
relates:
  - {to: never-truncate-a-gate, kind: sibling}
  - {to: required-tool-unavailable-halt, kind: see-also}
occurrences: []
index: {section: "Gates and commits", order: 201}
---

**The rule.** When a gate is red, fix what it names. If the failure is a false positive, fix the gate, and pin the case in the gate's own tests.

**Why.** A gate that can be skipped by whoever it blocks is a suggestion. The skip leaves no record, so the next reader cannot tell a waived check from one that passed.

**How to apply.**

- Never use `--no-verify`, and never set a skip variable to get a commit through.
- A waiver is the owner's explicit decision. Record it, with the reason, in the commit message.
- Report a blocked commit as blocked. Do not report the work as committed.
