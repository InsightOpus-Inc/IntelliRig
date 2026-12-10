---
name: the-owners-dev-loop-is-handed-to-them
description: When the owner runs a step of their own development loop (rebuilding or recreating a local service), the agent says what to run and waits for their confirmation
transfer: practice
origin: adopted
evidence: In the originating practice an agent rebuilt a local service the owner was running and working against; the owner ruled that those steps are theirs to run
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- rebuilding, recreating or restarting a local service
- a step the owner usually runs
occurrences: []
index:
  section: Rulings, approvals and plans
  order: 118
  hook: Steps of the owner's own dev loop (rebuild, recreate a local service) are handed to them; wait for their word
---

**The rule.** A step the owner runs in their own development loop, such as rebuilding or recreating a local
service, is handed to them: the agent says what to run and waits for their confirmation.

**Why.** The owner has state in that loop the agent cannot see: a session open, data loaded, a test half run.
Running the step for them destroys it.

**How to apply.**

- Give the command and what must be true first, then stop until the owner says it is done.
- A project can add a guard entry over the commands it lists as the owner's.
