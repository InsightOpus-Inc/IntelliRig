---
name: write-escapes-with-the-file-tool-not-a-heredoc
description: "Text that carries escape sequences (a `\\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell between can turn the escape into the character it stands for"
transfer: craft
origin: induced
enforcement:
  kind: prose
  ref: "prose until a check can see what a shell command will write before it runs"
  planned: D-H-11-4
trigger:
  - "editing a source file with a script piped through a shell heredoc"
  - "a replacement string that holds a backslash escape"
relates:
  - {to: read-back-what-a-tool-wrote, kind: sibling}
occurrences:
  - "2026-12-03"
  - "2026-12-03"
  - "2026-12-03"
  - "2026-12-04"
  - "2026-12-04"
  - "2026-12-04"
  - "2026-12-04"
  - "2026-12-07"
  - "2026-12-09"
  - "2026-12-09"
  - "2026-12-09"
  - "2026-12-09"
  - "2026-12-09"
index: {section: "Tests and verification", order: 606}
---

**The rule.** When the text being written holds escape sequences, write it with the file-writing tool, or write the editing script to a file with that tool and run the file. Do not inline it in a shell heredoc.

**Why.** Three times in one session (H-11), twice in a test file and once in `core/intellirig/__main__.py` while the rule was already written, a Python edit script sent through a Git Bash heredoc wrote a file whose `"\n"` had become a real line break, so the file no longer parsed. Each time the next test run caught it, but only because the break was a syntax error. An escape that changes meaning without breaking syntax, such as `\b` in a regular expression or `\t` in data, would pass quietly. The quoting that should keep a heredoc literal does not hold across every shell and tool layer between the agent and the file.

**How to apply.**

- A one-line edit goes through the edit tool. A many-line edit goes into a script file written with the write tool, which the shell then runs.
- After any scripted edit, run the file through its parser (import it, or run its tests) before the next edit.
