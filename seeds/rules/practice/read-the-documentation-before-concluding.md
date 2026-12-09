---
name: read-the-documentation-before-concluding
description: "Never conclude how a third-party tool behaves from an experiment; read its documentation first, because a tool doing its job looks identical to a tool that is broken"
transfer: practice
origin: adopted
evidence: "Six strikes in the originating practice; a scanner's correct transitive findings were reported to the owner as invented noise"
enforcement:
  kind: prose
  ref: "behavioural"
trigger:
  - "adopting a third-party tool"
  - "a tool's output looks wrong"
relates:
  - {to: empty-result-verify-the-names-first, kind: sibling}
occurrences: []
index: {section: "Evidence before conclusions", order: 502}
---

**The rule.** Before drawing a conclusion about what a tool does, what it found or whether it works, read what its maker says it does.

**Why.** A tool behaving correctly in a way you did not anticipate produces output you cannot tell from a malfunction. The default reading is "it's broken", which throws away the signal the tool was adopted for.

**How to apply.**

- Read the documentation for the specific behaviour in question.
- Then run the experiment, to confirm what the documentation says.
- Report "I have not read how this works" as exactly that.
