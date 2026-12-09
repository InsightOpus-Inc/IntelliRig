---
name: normalise-before-converting-a-fixture
description: "A test that converts data to one platform's form first brings it to a known form, because the fixture may already be in the target form"
transfer: craft
origin: induced
enforcement:
  kind: prose
  ref: "prose until a second occurrence; the one known case is fixed in core/tests/test_librarian.py"
trigger:
  - "a test that rewrites line endings, encodings or path separators"
  - "a test that passes on one operating system only"
applies_to: [testing]
occurrences:
  - "2026-11-28"
index: {section: "Tests and verification", order: 605}
---

**The rule.** Before converting test data to a platform's form, convert it to one known form.

**Why.** A test checked that the document catalogue is the same under Windows line endings by replacing every line feed with a carriage return and line feed. On Windows the fixture had already been written that way, so the conversion produced doubled carriage returns and the test failed on the one platform it was written for.

**How to apply.**

- Convert to the neutral form first, then to the target form.
- A test about a platform's behaviour is only verified when it has run on that platform.
