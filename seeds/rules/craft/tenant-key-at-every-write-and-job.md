---
name: tenant-key-at-every-write-and-job
description: A tenant key is set at every constructor of a tenant-scoped record and passed at every job enqueue, enforced once in the shared dispatcher, never defaulted; a fix covers every path to the task
transfer: craft
origin: adopted
evidence: In the originating practice three times a record or job lost its tenant key on one path, a wrapper or a second constructor, after a fix had covered the others
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- creating a tenant-scoped record
- enqueuing a background job
relates:
- to: attribution-key-threaded-through-every-hop
  kind: specializes
occurrences: []
index:
  section: Code craft
  order: 734
  hook: Set the tenant key at every constructor and job enqueue, enforced in one dispatcher, never defaulted
---

**The rule.** Every constructor of a tenant-scoped record sets the tenant key, and every job enqueue passes it,
wrappers included. The shared dispatcher refuses a job without it. Nothing defaults it.

**Why.** A record or job with no tenant key is read by the wrong tenant or by none. Each time in the source a fix
covered the path it was found on and missed another path to the same task.

**How to apply.**

- Enforce the key once, in the dispatcher, not at each call.
- A project can add a syntax-tree test over every constructor and enqueue call.
