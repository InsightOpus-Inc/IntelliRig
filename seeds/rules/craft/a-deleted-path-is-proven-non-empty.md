---
name: a-deleted-path-is-proven-non-empty
description: "Every variable in a path given to a recursive delete is checked non-empty before the delete, because an empty variable turns the path into its parent, and several empty ones into the root"
transfer: craft
origin: adopted
evidence: "Reported to the project that built this harness: a script cleared old output with a recursive delete of a path built from three variables; in one run all three were empty, the path became the root, and the delete walked the disk"
enforcement:
  kind: prose
  ref: "prose; the session guard and the commit gate of a-script-is-checked-before-it-runs refuse the forms a linter can see"
trigger:
  - "writing a recursive delete, move or overwrite whose path holds a variable"
  - "building a path from arguments, the environment or another command's output"
relates:
  - {to: a-script-is-checked-before-it-runs, kind: sibling}
  - {to: a-script-fails-closed, kind: sibling}
occurrences: []
index: {section: "Code craft", order: 735, hook: "Check every variable in a deleted path is non-empty before the delete; an empty one makes it the root"}
---

**The rule.** Before a recursive delete, every variable in its path is proven non-empty, in the same statement or immediately before it.

**Why.** An empty variable does not fail; it vanishes. `"$OUT/$NAME"` with `NAME` empty is the whole of `$OUT`, and with both empty it is `/`. The delete then does exactly what it was told. Quoting the path does not help: quotes keep spaces together, they do not make an empty value an error.

**How to apply.**

- Shell: write the expansion as `"${OUT:?}/${NAME:?}"`. The shell stops with a message when either is unset or empty, before `rm` starts.
- PowerShell: declare the value as a parameter with `[ValidateNotNullOrEmpty()]`, or test it and `throw` before the delete. `Set-StrictMode` catches a variable that was never assigned, not one assigned an empty string.
- Give the path a fixed part that is not a separator (`"${OUT:?}/build"`), so that the worst case is a named folder.
- Check the value where it is computed too: a command substitution that failed returns an empty string.
- The same goes for `mv`, `cp -r` onto a target, `rsync --delete`, `find ... -delete` and `chmod -R`.
