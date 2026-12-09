---
name: record-the-first-occurrence-where-the-second-will-find-it
description: "A failure seen once is recorded in a log entry that names the files and the shape of what went wrong, so that when it happens again the lookup finds it and the second occurrence is recognised as a second"
transfer: practice
origin: adopted
evidence: "In a project bootstrapped from this harness, a first-time mistake was written only in the appendix of the plan it happened under. The plan closed. A repeat would have been looked up by file, found nothing, and been treated as a first occurrence again, so the rule owed at the second occurrence would never have been written"
enforcement:
  kind: prose
  ref: "prose: whether a note is findable later is a judgment about where it was put"
trigger:
  - "something went wrong for the first time and no rule covers it"
  - "about to note a miss in a plan's appendix, a commit message or a chat reply only"
relates:
  - {to: two-strike-compile, kind: specializes}
  - {to: what-is-worth-remembering-goes-in-the-repository, kind: sibling}
occurrences: []
index: {section: "Memory, records and documents", order: 302}
---

**The rule.** The first time a failure happens, record it where a later lookup will find it: in the log entry for the work, with `cause:incident` where that fits, the files it touched, and a sentence naming the shape of the failure in words someone would search for.

**Why.** A rule is compiled at the second occurrence. That only works if the second occurrence is recognised. An agent about to edit a file looks up that file's history; it does not read the appendices of closed plans. A first occurrence written only there, or only in a commit message, is invisible at the moment it matters, and every repeat looks like the first.

**How to apply.**

- Put the miss in the log entry that closes the unit, not only in the plan.
- Name the files involved in the entry's annotation, so the file lookup returns it.
- Describe the shape, not the instance: "a probe wrote to a real record", not "A5 was set to PASS".
- If the shape is obviously general, or the owner says so, write the rule at the first occurrence. The two-strike rule allows it.
- When a failure does repeat, search the log for the first one and put both dates on the new rule.
