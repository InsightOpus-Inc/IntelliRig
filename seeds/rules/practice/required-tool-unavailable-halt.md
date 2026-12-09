---
name: required-tool-unavailable-halt
description: "When the harness needs a tool and the tool is missing, erroring or reporting broken, it halts and says so; it never works around the tool and continues"
transfer: practice
origin: adopted
evidence: "Five strikes in the originating practice; every workaround produced a confident result from the wrong evidence, and a guard written to fail open let every call through"
enforcement:
  kind: prose
  ref: "the gate runner and config loader fail closed; other tools declare their requirements as they are ported"
trigger:
  - "a required tool or server is unavailable"
  - "tempted to fall back to a simpler method"
relates:
  - {to: check-freshness-before-trusting-a-derived-store, kind: see-also}
occurrences: []
index: {section: "Gates and commits", order: 207}
---

**The rule.** Name the tool, report what it said, and wait for it to be restored.

**Why.** A structural query replaced by a text search answers a different question with the same confidence. A check that crashes and lets the work continue is no check.

**How to apply.**

- Each tool declares what it requires and the exact message it prints when that is missing.
- A missing container engine is a notification, never a reason to run on the host.
- The one thing a broken guard still allows is its own repair.
