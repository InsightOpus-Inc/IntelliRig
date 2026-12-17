---
name: a-script-handed-over-names-what-it-deletes
description: "Before handing a person a script that deletes or overwrites, name the paths it touches and what must be true for them to be right, because a script run outside a session is checked by nothing but its reader"
transfer: practice
origin: adopted
evidence: "Reported to the project that built this harness: a person pasted a script from an AI assistant into a terminal and ran it; it deleted from the root of the disk, and nothing in the hand-over had said that the script deleted anything, or where"
enforcement:
  kind: prose
  ref: "prose: a script that goes from a conversation to a person's terminal passes no guard and no gate"
trigger:
  - "giving a person a script or a command to run themselves"
  - "a script that deletes, moves, overwrites or changes permissions"
relates:
  - {to: a-script-is-checked-before-it-runs, kind: see-also}
  - {to: state-the-precondition-with-the-instruction, kind: specializes}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 412, hook: "Before handing a person a script that deletes or overwrites, name the paths it touches"}
---

**The rule.** A script handed to a person to run says, before the script itself, what it deletes or overwrites: each path, where its parts come from, and what must be true for the path to be the intended one.

**Why.** The session guard and the commit gate see only what an agent runs and what a project commits. A script a person copies into their own terminal is read by nobody but them, and a person does not trace three variables through sixty lines before pressing Enter.

**How to apply.**

- Lint the script first, as `a-script-is-checked-before-it-runs` says, and write it to fail closed with every deleted path proven non-empty.
- Lead the hand-over with the destructive lines: "this deletes `<folder>/img/<name>` for each document; `<folder>` is the argument you give it."
- State the preconditions: the folder to run it from, the arguments, what must already exist.
- Offer the dry run and say how to read its output.
- When a script only reads and writes new files, say that too, so the absence of a warning means something.
