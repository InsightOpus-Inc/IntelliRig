---
name: never-rebind-a-grant
description: A grant is never silently rebound to another resource than the one consented to; deny and ask the user to authorise again, because a fallback spends consent given for something else
transfer: craft
origin: adopted
evidence: In the originating practice a fallback reused a grant made for one resource on another; it worked, and left an audit trail recording consent that was never given
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- a grant, token or consent does not cover the resource asked for
occurrences: []
index:
  section: Safety, secrets and publishing
  order: 408
  hook: Never rebind a grant to a resource other than the one consented to; deny and ask again
---

**The rule.** A grant is used only for the resource it was given for. When it does not cover the resource
asked for, the request is denied and the user is asked to authorise again.

**Why.** A fallback that rebinds the grant spends consent given for something else, and the record then shows
consent that was never given.

**How to apply.** Test the deny path: a grant for one resource, a request for another.
