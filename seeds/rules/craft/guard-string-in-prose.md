---
name: guard-string-in-prose
description: "A guard, probe or parser that matches a literal string will also match the prose that explains it; match structure, never substrings, and test the quoted-in-prose case"
transfer: craft
origin: adopted
evidence: "Fifteen strikes in the originating practice; a docstring quoting an old pattern made a correct build fail a probe, and a commit message quoting an annotation created a duplicate record"
enforcement:
  kind: prose
  ref: "the causal grammar honours a commit-message annotation only on a line of its own; other guards are checked at review"
trigger:
  - "writing a check that searches for a string"
  - "a probe asserts that a pattern is absent from source"
relates:
  - {to: verdict-cell-holds-only-the-verdict, kind: see-also}
  - {to: identifier-parser-accepts-the-full-grammar, kind: sibling}
occurrences: []
index: {section: "Code craft", order: 709}
---

**The rule.** Good code explains the defect it fixed, so the wrong pattern is written right next to the right one. Anything that decides by substring cannot tell them apart.

**How to apply.**

- Match structure: parse the syntax tree, require the token on its own line, or read a fenced or typed field.
- A marker that tools act on is never also written inside a sentence.
- Give every guard a test in which its trigger string appears in a comment, a docstring or a message.
