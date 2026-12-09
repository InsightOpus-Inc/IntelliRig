---
name: record-what-was-asked-not-what-answered
description: "The record of a lookup lists every input that was queried, including those that returned nothing; an empty result is a result, and pasting tool output silently drops it"
transfer: practice
origin: adopted
evidence: "Four strikes in the originating practice; pasted output listed only the files with hits, which is also exactly what a skipped lookup produces"
enforcement:
  kind: prose
  ref: "prose until the lookup tool that writes its own record is ported"
trigger:
  - "recording the result of a search or lookup in an artifact"
relates:
  - {to: empty-result-verify-the-names-first, kind: see-also}
occurrences: []
index: {section: "Memory, records and documents", order: 305}
---

**The rule.** When a duty says "record the lookup", record coverage of the inputs, not a transcript of the outputs.

**Why.** Most tools print only the rows that matched. "Nothing recorded touches this file" is often what a reader most needs before editing it. Left out, it cannot be told from "we never looked".

**How to apply.**

- List every input queried, with its result, including "none".
- Have the tool write the record where possible, from the same list it ran.
