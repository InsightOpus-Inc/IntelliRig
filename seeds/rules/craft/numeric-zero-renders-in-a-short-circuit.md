---
name: numeric-zero-renders-in-a-short-circuit
description: "In JSX, a short-circuit of the form value && element renders a literal 0 when the value is the number zero; coerce to a boolean first"
transfer: craft
origin: adopted
evidence: "Three strikes in the originating practice; flags typed as boolean arrived from the server as 0 and 1"
enforcement:
  kind: prose
  ref: "checked at review; a lint rule for the pattern is available in common toolchains"
trigger:
  - "conditional rendering in JSX"
applies_to: [react]
relates: []
occurrences: []
index: {section: "Code craft", order: 713}
---

**The rule.** Write `{!!value && <Element/>}` or `{value ? <Element/> : null}`.

**Why.** `false`, `null` and `undefined` render nothing; the number `0` renders as text. The declared type may say boolean while the wire value is a number, so nothing warns.

**How to apply.**

- Coerce at the boundary where data enters the client, as well as at the render site.
- On the server, do not convert booleans to numbers when serializing.
