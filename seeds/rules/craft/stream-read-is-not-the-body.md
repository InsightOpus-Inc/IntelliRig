---
name: stream-read-is-not-the-body
description: "A single capped read from a network stream returns at most that many bytes of what has arrived, not the body; read to the end or to the cap, or the content is truncated at a random point"
transfer: craft
origin: adopted
evidence: "Two strikes in the originating practice; a truncated response failed to parse and was reported as \"not found\""
enforcement:
  kind: prose
  ref: "checked at review; a test with a chunked response pins each reader"
trigger:
  - "reading an HTTP response or socket with a size limit"
relates:
  - {to: failed-call-is-not-an-answer, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 720}
---

**The rule.** On a real network a body arrives in pieces. One `read(n)` returns the first piece.

**Why.** Nothing errors. The caller gets valid-looking bytes, a parse fails or a page is missing its tail, and the code concludes the thing is not there.

**How to apply.**

- Loop until end of stream or until the cap is reached.
- Treat reaching the cap as its own outcome, distinct from a complete body.
- Prefer the client library's full-body call under an overall size limit.
