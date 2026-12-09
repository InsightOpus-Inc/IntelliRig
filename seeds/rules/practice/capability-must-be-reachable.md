---
name: capability-must-be-reachable
description: "A capability that nothing a person can touch invokes is not shipped; tests at each layer verify the capability at that layer and nothing verifies the path a person takes to it"
transfer: practice
origin: adopted
evidence: "Thirteen strikes in the originating practice, seven inside one unit of work, every one found by a person using the product and none by a test"
enforcement:
  kind: prose
  ref: "behavioural until a reachability check exists for the project's interface framework"
trigger:
  - "declaring a feature complete"
  - "a backend change with a user-visible purpose"
relates:
  - {to: verify-at-the-destination, kind: see-also}
occurrences: []
index: {section: "Gates and commits", order: 208}
---

**The rule.** Before calling a capability done, follow the path a person would take to it, from a screen they can open to the code that runs.

**Why.** A capability can be complete at every layer that is tested (model, service, route) and still be unreachable. The green suite is not wrong; it answers a question nobody asked.

**How to apply.**

- For each user-visible outcome, name the screen and element that triggers it and confirm the element is rendered.
- A zero state that passes is not evidence: an unreachable feature also shows nothing.
- If the only path is an API or an agent tool, say so explicitly.
