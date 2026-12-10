---
name: a-style-rule-lints-every-copy-surface
description: A copy-style rule the owner sets is enforced by a lint whose surfaces cover every place user-facing copy is written, model-generated text included; each restatement by the owner is a strike
transfer: practice
origin: adopted
evidence: In the originating practice the owner restated one style rule five times; each time the copy had come from a place the lint did not read, model-generated text among them
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- the owner restates a style rule
- adding a place where user-facing text is written
occurrences: []
index:
  section: Gates and commits
  order: 211
  hook: A copy-style rule gets a lint covering every surface copy is written on; each restatement is a strike
---

**The rule.** When the owner sets a rule for how user-facing copy is written, it is enforced by a lint, and the
lint's list of surfaces covers every place that copy is written: templates, code strings, help content and
model-generated text.

**Why.** A lint that reads some surfaces passes while the copy that breaks the rule comes from another. Each time the
owner has to say it again, the rule has failed once more.

**How to apply.**

- The style itself is the project's. This rule is about how it is held.
- Record each restatement by the owner as a strike.
- A project can add a check that the lint's globs cover the folders holding copy.
