---
name: tamper-test-changes-the-decoded-value
description: "A negative test that tampers with encoded data must change the decoded value; flipping a character whose bits are padding leaves the data identical and the test passes or fails at random"
transfer: craft
origin: adopted
evidence: "In the originating practice a tampered-signature test intermittently reported success because it changed only the final character of an unpadded encoding"
enforcement:
  kind: prose
  ref: "checked at review; assert in the test that the decoded bytes differ"
trigger:
  - "writing a negative test that mutates a token, signature or encoded payload"
applies_to: [testing]
relates: []
occurrences: []
index: {section: "Tests and verification", order: 603}
---

**The rule.** In an unpadded base64 encoding the last character can carry bits the decoder ignores. Changing it may change nothing.

**How to apply.**

- Mutate a character in the middle, where every bit is data.
- Decode both versions in the test and assert that they differ.
- An intermittent negative test is a broken test until proven otherwise; check the mutation before the system under test.
