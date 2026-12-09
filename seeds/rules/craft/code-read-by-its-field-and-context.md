---
name: code-read-by-its-field-and-context
description: "A short code is read by the field it came from and the context it sits in, then compared as a resolved value; the same letters mean different things in different fields"
transfer: craft
origin: adopted
evidence: "Two strikes in the originating practice; a two-letter code was read as a region in one table and a country in another, and a lookup table that guessed was copied four times"
enforcement:
  kind: prose
  ref: "checked at review; tests pin the resolver with codes that collide"
trigger:
  - "comparing or expanding country, region, currency or similar codes"
  - "two sources describe the same thing in different vocabularies"
relates:
  - {to: identifier-parser-accepts-the-full-grammar, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 703}
---

**The rule.** Resolve each value using the field it came from and the parent it belongs to (a region code within its country), then compare the resolved values.

**Why.** Comparing raw strings calls a code and its full name two different things. Looking up a bare code in a table that does not know its field turns one place into another.

**How to apply.**

- One resolver, used everywhere.
- Never expand a code without knowing its field.
- Test with codes that are valid in more than one vocabulary.
