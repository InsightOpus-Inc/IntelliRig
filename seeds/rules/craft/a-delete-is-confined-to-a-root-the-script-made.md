---
name: a-delete-is-confined-to-a-root-the-script-made
description: "A script deletes only inside a folder it created, resolving the real path of each target and refusing anything outside it; better, it writes to a fresh folder and deletes nothing"
transfer: craft
origin: adopted
evidence: "Reported to the project that built this harness: a conversion script deleted old output in place before writing the new, from a path it had built itself, and when that path came out wrong nothing stood between the delete and the rest of the disk"
enforcement:
  kind: prose
  ref: "prose: a linter cannot tell where a path points when the script runs; the script checks it, as How to apply says"
trigger:
  - "a script that cleans, replaces or rebuilds an output folder"
  - "a delete whose target comes from an argument or a configuration value"
relates:
  - {to: a-deleted-path-is-proven-non-empty, kind: sibling}
  - {to: a-script-is-checked-before-it-runs, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 737, hook: "Delete only inside a folder the script made, after resolving the target's real path; better, delete nothing"}
---

**The rule.** A script's deletes stay inside one folder the script itself created, and the script proves it for each target before deleting.

**Why.** A non-empty path can still be the wrong path: a typing slip in a configuration value, a `..`, a symbolic link that leads out, a relative path taken from another working folder. A check that the variable is non-empty passes all of these.

**How to apply.**

- Prefer to delete nothing. Write output to a new folder (`mktemp -d`, a timestamped name) and swap it in with one rename; old output is removed by a person or a separate, reviewed step.
- When a script must delete, it resolves the target's real path (`realpath`, `Resolve-Path`) and the root's, and refuses unless the target lies strictly inside the root.
- The root is a folder the script created in this run or one it marked on an earlier run with a file of its own; a root that is merely configured is not proof.
- Never accept `/`, a home folder, a drive root or the repository's top folder as a root.
- Say what will be deleted before deleting it, and offer a dry run.
