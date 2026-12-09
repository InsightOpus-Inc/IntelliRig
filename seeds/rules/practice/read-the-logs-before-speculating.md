---
name: read-the-logs-before-speculating
description: "When an error is reported, read the actual server log or trace before proposing a cause; gateway-level symptoms are usually downstream of something else"
transfer: practice
origin: adopted
evidence: "In the originating practice several fixes were proposed from the symptom alone and were wrong; the log showed a different defect in one line"
enforcement:
  kind: prose
  ref: "behavioural"
trigger:
  - "a reported error"
  - "a browser or gateway error such as a cross-origin failure, 502 or 504"
relates:
  - {to: empty-result-verify-the-names-first, kind: see-also}
occurrences: []
index: {section: "Evidence before conclusions", order: 501}
---

**The rule.** Find or ask for the server-side log first. Propose a fix after reading it.

**Why.** A browser's cross-origin error usually masks an upstream failure whose error response lacked the headers. Theorizing from the symptom spends a round trip that the log would have saved.

**How to apply.**

- Treat network-level errors as "something failed upstream".
- Read the exception, not the status code.
- Hold architectural proposals until the log has been read.
