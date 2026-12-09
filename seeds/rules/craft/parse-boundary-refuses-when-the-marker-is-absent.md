---
name: parse-boundary-refuses-when-the-marker-is-absent
description: "Rebuilding a composed string by splitting on a marker must refuse when the marker is absent; a split then returns the whole input and re-appending duplicates the part meant to be replaced"
transfer: craft
origin: adopted
evidence: "In the originating practice a rebuilt prompt carried two contradictory copies of one section within minutes of release"
enforcement:
  kind: prose
  ref: "checked at review; a test with marker-free input pins each site"
trigger:
  - "code that replaces one section of a composed string or document"
relates:
  - {to: identifier-parser-accepts-the-full-grammar, kind: sibling}
  - {to: or-fallback-defeats-a-deliberate-null, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 716}
---

**The rule.** `text.split(MARKER)[0]` is the entire text when the marker is missing. Code that rebuilds `base + fresh_section` then emits the old section and the new one.

**How to apply.**

- Check that the marker is present, exactly as many times as expected, before splitting.
- When it is absent, raise or leave the value unchanged and report it. Never proceed.
- Better: store the parts separately and compose them on read.
