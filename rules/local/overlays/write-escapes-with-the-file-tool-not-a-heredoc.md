---
extends: intellirig/write-escapes-with-the-file-tool-not-a-heredoc@0.16.0
enforcement:
  kind: hook
  ref: guard:heredoc_escape
occurrences:
- '2026-12-03'
- '2026-12-03'
- '2026-12-03'
- '2026-12-04'
- '2026-12-04'
- '2026-12-04'
- '2026-12-04'
- '2026-12-07'
- '2026-12-09'
- '2026-12-09'
- '2026-12-09'
- '2026-12-09'
- '2026-12-09'
- '2026-12-10'
- '2026-12-10'
- '2026-12-10'
- '2026-12-10'
- '2026-12-16'
- '2026-12-18'
- '2026-12-19'
- '2026-12-20'
- '2026-12-20'
refused:
- '2026-12-16'
- '2026-12-18'
- '2026-12-19'
- '2026-12-20'
- '2026-12-20'
---

Why this repository holds it: Three times in one session (H-11), twice in a test file and once in `core/intellirig/__main__.py` while the rule was already written, a Python edit script sent through a Git Bash heredoc wrote a file whose `"\n"` had become a real line break, so the file no longer parsed. Each time the next test run caught it, but only because the break was a syntax error. An escape that changes meaning without breaking syntax, such as `\b` in a regular expression or `\t` in data, would pass quietly. The quoting that should keep a heredoc literal does not hold across every shell and tool layer between the agent and the file.
