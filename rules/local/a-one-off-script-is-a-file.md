---
name: a-one-off-script-is-a-file
description: "A script written for one use is held to the standard of a script in the codebase: it is written to a file with the file-writing tool and then run, never passed inline to an interpreter and never written through a shell heredoc, because the script written with less care is the one nothing reads before it runs"
transfer: practice
origin: induced
enforcement:
  kind: prose
  ref: judgment
  planned: D-H-29-4
trigger:
  - "about to pass code to an interpreter on the command line (python -c, node -e, a one-line shell loop)"
  - "about to write a helper, an edit script or a probe into a scratch folder"
  - "a quick command to look something up or to change a few lines"
relates:
  - {to: write-escapes-with-the-file-tool-not-a-heredoc, kind: sibling}
  - {to: a-script-is-checked-before-it-runs, kind: see-also}
occurrences:
  - "2026-12-19"
  - "2026-12-19"
  - "2026-12-19"
  - "2026-12-20"
index: {section: "Safety, secrets and publishing", order: 413, hook: "A one-off script is written with the file tool, then run"}
---

**The rule.** A script written for one use gets the same treatment as a
script that is kept. It is written to a file with the file-writing tool, and
the file is then run. Code is not passed inline to an interpreter
(`python -c`, `node -e`), and a script is not written through a shell
heredoc, wherever the file would land. When the change is a few lines of a
file, the editing tool makes it and no script is written at all.

**Why.** The owner ruled on 2026-12-18 that there is one standard for every
script, throwaway or not (ruling `one-standard-throwaway-or-not`): the script
that gets less care because it is a one-off is the one that does the damage.
A script in a file can be read back, linted and run again as it was written.
An inline script exists only in the command that ran it, and a heredoc puts
a shell between the text and the file, which can change the text on the way.

Three times in one unit (H-29) the agent did otherwise with the ruling
already standing. Early in the session that wrote the plan it ran two read-only
`python -c` one-liners before writing its helpers to files (finding 3). Late
in the build it wrote three one-line `sed` scripts into a scratch folder
through heredocs to change four lines of three tests, then made the change
with the editing tool and ran none of them (finding 17). A third time, with
both already ruled strikes and this rule not yet written, it sent an empty
heredoc to an interpreter by habit, which ran nothing (finding 19). Nothing
was harmed any of the three times. The session guard let each through: its
heredoc check reads only a heredoc that carries an escape and writes inside
the repository (D-H-29-4).

**How to apply.**

- To look something up, use the search and read tools. To change a few
  lines, use the editing tool.
- When a script is the right tool, write it to a file with the file-writing
  tool, in the scratch folder if it is not kept, then run the file.
- A script that deletes, moves or overwrites is linted before it runs, as
  any script is (`a-script-is-checked-before-it-runs`).
- A scratch folder is no exception. Where the file lands changes nothing
  about how it is written.
