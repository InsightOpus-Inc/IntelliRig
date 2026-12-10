---
name: a-new-surface-carries-the-label
description: A new read surface that serialises an internal id adds the human label beside it, built by the builder that already makes it, scoped as the entity is shared
transfer: craft
origin: adopted
evidence: In the originating practice six new surfaces (pages, exports, tool responses) shipped rows of internal ids that people and models then showed as-is or guessed at
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- adding an endpoint, export or tool response that returns rows
- a response field ending in _id
occurrences: []
index:
  section: Code craft
  order: 723
  hook: A surface serialising an id adds its human label, from the existing builder, scoped as the entity is shared
---

**The rule.** When a new read surface serialises a row holding an internal id, it adds the human label beside
the id. The label comes from the builder that already produces it elsewhere, and is scoped the way the entity is
shared, so it never shows what the reader may not see.

**Why.** A consumer, a person or a model, can only show what the row carries. Six times in the source a surface
shipped ids alone, and the next screen or the model's answer showed an id or invented a name.

**How to apply.**

- For each `*_id` the surface returns, add the label field next to it, from the existing builder.
- A project can add a lint that lists serialised `*_id` keys with no label beside them.
