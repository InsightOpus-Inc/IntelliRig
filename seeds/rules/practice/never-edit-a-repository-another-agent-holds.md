---
name: never-edit-a-repository-another-agent-holds
description: A change needed in a repository another agent owns is written as a complete handoff document here, never as a direct edit
transfer: practice
origin: adopted
evidence: In the originating practice the owner ruled that changes to repositories other agents were working in are handed off as documents, after edits crossed between them
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- a fix needed in another repository
- editing a file outside this repository
occurrences: []
index:
  section: Safety, secrets and publishing
  order: 409
  hook: A change another agent's repository needs is a handoff document here, never a direct edit there
---

**The rule.** When a change is needed in a repository another agent owns, write it here as a complete handoff
document: what to change, where, why, and how to verify it. Do not edit that repository.

**Why.** The other agent works from its own state and plan. An edit it did not make is one it cannot account for.

**How to apply.** A project can add a guard entry refusing writes under the paths of repositories it lists as held
by others.
