---
name: a-script-fails-closed
description: "A shell script starts with set -euo pipefail and follows every cd with an exit on failure; a PowerShell script starts with strict mode and a stopping error preference, so the first failure ends the script"
transfer: craft
origin: adopted
evidence: "Reported to the project that built this harness: a generated script carried on after its variables came out empty and deleted from the root of the disk; with the unset-variable and exit-on-error settings on, it would have stopped at the first empty expansion"
enforcement:
  kind: prose
  ref: "prose; the session guard and the commit gate of a-script-is-checked-before-it-runs refuse a deleting script with a variable in a deleted path and no such header"
trigger:
  - "starting a new shell or PowerShell script"
  - "adding a cd, a delete or an overwrite to a script"
relates:
  - {to: a-script-is-checked-before-it-runs, kind: sibling}
  - {to: a-deleted-path-is-proven-non-empty, kind: sibling}
occurrences: []
index: {section: "Code craft", order: 736, hook: "A script starts fail-closed: set -euo pipefail, or strict mode and a stopping error preference"}
---

**The rule.** A script is written so that its first failure is its last line run.

**Why.** By default a shell script continues after a failed command, treats an unset variable as empty, and reports a pipeline's success from its last command alone. Each default turns a small failure into a later, larger one: the `cd` that failed is followed by a delete in the wrong folder. PowerShell continues after most errors in the same way.

**How to apply.**

- Shell: the first line after the shebang is `set -euo pipefail` (`set -eu` in plain `sh`). `-e` stops on a failed command, `-u` on an unset variable, `pipefail` on a failure anywhere in a pipeline.
- Follow every `cd` with an exit on failure, `cd "$dir" || exit 1`, also under `set -e`: the line then reads correctly on its own, and survives being copied into a script without the header.
- PowerShell: start with `Set-StrictMode -Version Latest` and `$ErrorActionPreference = 'Stop'`.
- Do not switch the settings off around a command that may fail; handle that one command (`cmd || true`, `try { } catch { }`).
- `set -u` does not catch a variable that is set but empty. A deleted path still needs `a-deleted-path-is-proven-non-empty`.
