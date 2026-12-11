---
name: write-escapes-with-the-file-tool-not-a-heredoc
description: Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell between can turn the escape into the character it stands for
transfer: practice
origin: adopted
evidence: 'Recorded thirteen times in IntelliRig''s own development: an edit script or replacement text sent through a shell heredoc wrote a file whose escape had become the character it stands for'
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard refuses the heredoc; the Claude Code adapter ships that check (heredoc_escape), which a project may set to warn"
trigger:
- editing a source file with a script piped through a shell heredoc
- a replacement string that holds a backslash escape
relates:
- to: read-back-what-a-tool-wrote
  kind: sibling
occurrences: []
index:
  section: Tests and verification
  order: 606
---

**The rule.** When the text being written holds escape sequences, or quotes, newlines or other characters the shell treats specially, write it with the file-writing tool, or write it to a scratch file with that tool and run or pass the file. Do not inline it in a shell heredoc or a quoted argument.

**Why.** The quoting that should keep a heredoc literal does not hold across every shell and tool layer between an agent and the file: a `\n` in a Python string becomes a real line break, and the file no longer parses. That case is caught by the next test run. An escape that changes meaning without breaking syntax, such as `\b` in a regular expression or `\t` in data, passes quietly.

**How to apply.**

- A one-line edit goes through the edit tool. A many-line edit goes into a script file written with the write tool, which the shell then runs.
- Commit messages, inline code and JSON go through a scratch file too (`git commit -F <file>`).
- Spell command-line switches in full, so a shell layer cannot mistake them.
- After any scripted edit, run the file through its parser (import it, or run its tests) before the next edit.
