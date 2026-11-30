---
name: what-is-worth-remembering-goes-in-the-repository
description: "A lesson, an instruction from the owner or a decision that must outlive the session is written into the repository as a rule, a log entry or a plan; the agent's own memory folder is never where it is kept, not even for a while"
transfer: practice
origin: adopted
evidence: "The originating practice lost agent memory to a retention setting that deleted it after thirty days. In a project bootstrapped from this harness, an agent saved the owner's standing instruction and a tool-safety lesson to its private memory to move later; one was moved, and the lesson was not, and was found only because the harness's memory check reported the folder"
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard refuses a write to the agent's memory folder; the Claude Code adapter ships that check, and memory health check 6 reports any note already there"
trigger:
  - "the owner gives a standing instruction ('from now on', 'always', 'never')"
  - "about to save something to the agent's own memory or notes for a later session"
  - "a lesson was learned that the next session will need"
relates:
  - {to: two-strike-compile, kind: see-also}
  - {to: record-the-first-occurrence-where-the-second-will-find-it, kind: sibling}
occurrences: []
---

**The rule.** If it is worth remembering, it goes in the repository now. A standing instruction from the owner becomes a local rule. A lesson becomes a rule or a dated occurrence on one. A decision goes in the plan or the log entry. The agent's own memory folder holds nothing the project relies on.

**Why.** That folder is outside the repository. Nobody else on the team sees it. No gate reads it. The agent can delete it, and so can a retention setting nobody remembers choosing. A note kept there "to move later" depends on the agent remembering to move it, and the notes that are not moved are lost without anyone noticing.

**How to apply.**

- When the owner says "from now on", write the rule under `rig/rules/local/` in the same session. Origin `ruled`.
- Do not use private memory as a staging area. Write the repository version first; then there is nothing to move.
- If a note already exists there, move what matters into the repository before deleting it, and say what you moved and what you dropped.
- `rig memory --health` reports any file in that folder. Treat a report as a task, not as noise to clear.
