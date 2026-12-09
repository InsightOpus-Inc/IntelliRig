---
name: state-the-precondition-with-the-instruction
description: "Before giving a person a command or step, list what must already be true for it to work; if any of it is not yet true, have the person complete that first and confirm, and only then give the instruction. Never give an instruction whose preconditions are known not to be met"
transfer: practice
origin: adopted
evidence: "Ruled by the owner of the originating practice after an agent told them to run an install command for a package not yet published; the one sentence saying so sat at the end of the README"
enforcement:
  kind: prose
  ref: "prose: what an instruction depends on is judgment, not a pattern a check can see"
trigger:
  - "telling the person a command to run"
  - "writing install or setup steps in a README, BOOTSTRAP, a skill or a Development setup section"
  - "describing how something will work after a step that has not happened yet"
relates:
  - {to: required-tool-unavailable-halt, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 117}
---

**The rule.** Before giving a person a command or a step, work out what must already be true for it to succeed, and list it. If any of it is not yet true, or you do not know, stop there: give the person the precondition to complete, wait until they confirm it is done, and only then give the instruction. Never give an instruction whose preconditions you know are not met.

**Why.** An instruction whose precondition is not met fails, and the person is left to work out why. Someone who knows the missing step can recover; someone new concludes the tool, or the advice, is broken. In the originating practice an agent told the owner to install a package by name before it was published to any index; the sentence saying so came at the end of the document, after the command. A precondition stated after the instruction is read after the failure.

**How to apply.**

- Before any command: what must be true on the person's machine now for it to succeed? Published, built, installed, on PATH, an environment active, a folder present, a prior step done.
- Name each precondition. Where you can check one yourself (a version, a file, a command on PATH), check it rather than assume.
- If a precondition is not met, the next message gives only how to meet it, and asks the person to say when it is done. The instruction that depends on it comes after that.
- A sequence of steps is given one stage at a time when a later stage depends on an earlier one succeeding.
- A document written for users (README, BOOTSTRAP, a skill, a setup section) cannot wait for a reply, so it states each precondition before the step that needs it, and gives the form that works today first (`--find-links <folder>` until publishing), with the later form labelled as later.
