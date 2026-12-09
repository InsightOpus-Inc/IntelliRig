---
name: identifier-parser-accepts-the-full-grammar
description: "A parser that extracts an identifier must accept the identifier's full grammar; a pattern that matches a valid prefix succeeds with the wrong value and never errors"
transfer: craft
origin: adopted
evidence: "Five strikes in the originating practice; three parsers truncated multi-part identifiers, and one made a gate read another unit's records and report green"
enforcement:
  kind: prose
  ref: "the grammar's deferral-id parser is tested with hyphenated and multi-part slugs; other parsers are checked at review"
trigger:
  - "writing a regular expression that extracts a version, id or number"
  - "an identifier scheme gains a new part"
relates:
  - {to: guard-string-in-prose, kind: sibling}
  - {to: parse-boundary-refuses-when-the-marker-is-absent, kind: sibling}
occurrences: []
index: {section: "Code craft", order: 710}
---

**The rule.** A pattern written when every identifier had two parts keeps "working" when a third part appears: it returns the first two.

**Why.** The truncated value is well formed and plausible. Every consumer treats it as fact, and the failure shows up as one record overwriting another or a check reading the wrong file.

**How to apply.**

- Anchor the pattern so that trailing characters fail the match.
- Keep one parser per identifier and import it everywhere.
- Test with the longest form the scheme allows, and with the next form it might grow.
