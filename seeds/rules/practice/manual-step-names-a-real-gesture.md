---
name: manual-step-names-a-real-gesture
description: "A manual acceptance step names a screen and a gesture only after confirming in code that the element is mounted on that screen; an endpoint or an unplaced component is not a gesture"
transfer: practice
origin: adopted
evidence: "Four strikes in the originating practice; a tester was sent to find a button whose component no page had ever rendered"
enforcement:
  kind: prose
  ref: "behavioural: tracing a component to a rendered page is a reading task; a structural query could promote it"
trigger:
  - "writing a manual test step"
  - "describing how a user reaches a feature"
relates:
  - {to: capability-must-be-reachable, kind: specializes}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 116}
---

**The rule.** Before a manual step tells someone to do something on a screen, find the element that does it and trace it to a page that renders it.

**Why.** A step written from the API and the component file describes what should exist. The tester spends their time searching for something that is not there, and the acceptance run proves nothing.

**How to apply.**

1. Find the element (the label or handler).
2. Trace its component to a page that imports and renders it. A component with no importer is on no screen.
3. Write the step as the user sees it: screen, context, element label.
4. If the trace comes up empty, the capability is unreachable. Say so in the plan.
