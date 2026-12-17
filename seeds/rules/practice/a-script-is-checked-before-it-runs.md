---
name: a-script-is-checked-before-it-runs
description: "A shell or PowerShell script is linted when it is written, before it runs and before it is committed; a finding that can destroy data stops it, and a finding is fixed, never suppressed with a directive"
transfer: practice
origin: adopted
evidence: "Reported to the project that built this harness: a person ran a script an AI assistant had written to convert a folder of documents, and it began deleting from the root of the disk, because the three variables in the path given to its recursive delete were empty; nothing had read the script between its writing and its run"
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard reads a script before it runs; the Claude Code adapter ships that check (shell_script, powershell_script), and `rig script_check --check` is the commit gate"
trigger:
  - "writing or editing a shell or PowerShell script"
  - "running a script, or a command that deletes recursively"
  - "committing a script"
relates:
  - {to: a-deleted-path-is-proven-non-empty, kind: see-also}
  - {to: a-script-fails-closed, kind: see-also}
  - {to: a-delete-is-confined-to-a-root-the-script-made, kind: see-also}
  - {to: a-script-handed-over-names-what-it-deletes, kind: see-also}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 411, hook: "A script is linted when written, before it runs and at commit; a finding that can destroy data stops it"}
---

**The rule.** Code is written, linted, fixed and only then run. A shell or PowerShell script is read by a linter at three points: when it is written, before it runs, and before it is committed. A finding that can destroy data stops the run. A finding is fixed in the script; it is never switched off with a `shellcheck disable` directive.

**Why.** The shell fails open. An unset or empty variable expands to nothing, a failed `cd` does not stop the script, a recursive delete trusts its path, and a script with a syntax error runs every line above the error. `rm -rf "$A/$B"` with both variables empty is `rm -rf /`. PowerShell fails the same way: `Remove-Item` with `-Recurse` on a path made of two empty variables is the root of the drive. A linter reads this in a fraction of a second; a person reading a long script usually does not see it.

**How to apply.**

- Two session guard entries hold the rule, `shell_script` and `powershell_script`. Both read the command a session is about to run, each script file it runs directly and each heredoc it feeds to a shell. Shell code goes to ShellCheck; PowerShell code goes to PowerShell's own parser. Neither runs what it reads.
- What the guard finds falls in three tiers:
  1. Refused: a recursive delete whose path can come out empty or as the root, a `cd` with no exit on failure in code that deletes, a `find` that deletes from a start path made only of variables, a deleting script with a variable in a deleted path and no fail-closed header, a parse error, a directive that suppresses one of these.
  2. Refused once, so the agent fixes it; if the same finding comes back, the person is asked: a warning, or an unquoted variable, on a line that deletes, moves or overwrites.
  3. Reported, and the script runs: every other warning.
- The same check runs at commit, `python -m intellirig.script_check --check`, over the scripts the commit stages. It reports until the project sets `scripts.enforce` in `rig.config.json`, and then refuses the first tier.
- A project moves a code to another tier in `scripts.tiers`. A script it cannot change (a vendored one) is accepted, by path and hash with a reason, in `scripts.accepted`; the entry stops holding the moment the file changes.
- ShellCheck is a prerequisite: `pip install "intellirig[shellcheck]"`, or the system's package. While it is absent, a script run or a recursive delete is refused with the install line, and other commands are not touched.
- What this does not see: a script reached through `make`, `npm run` or another script; code an interpreter runs (`python -c`, `node -e`); a batch file; a script pasted into a terminal outside a session. For those, the rules beside this one are the only guard.
