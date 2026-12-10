---
name: a-changed-return-shape-audits-every-consumer
description: When a function's response shape changes, find every consumer of the old key, renderers and prompt examples included, because a dictionary swallows a missing key
transfer: craft
origin: adopted
evidence: In the originating practice twice a renamed key in a function's response left consumers reading the old key; a renderer and a prompt example kept working on an empty value
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- renaming or moving a key in a returned dict or JSON
relates:
- to: signature-sweep-resolves-aliases
  kind: sibling
occurrences: []
index:
  section: Code craft
  order: 730
  hook: When a response shape changes, find every consumer of the old key, renderers and prompt examples included
---

**The rule.** When a function's response changes shape (a key renamed, moved or split), find every consumer of
the old key before the change is done, including consumers that are not code: templates, renderers and examples in
prompts.

**Why.** A dictionary lookup of a missing key returns nothing, quietly, so the consumer keeps running on an empty
value.

**How to apply.** Search for the old key's text everywhere, not only for callers of the function. A type check or a
code index helps where a project has one.
