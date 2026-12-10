---
extends: intellirig/normalise-before-converting-a-fixture@0.16.0
occurrences:
- '2026-11-28'
enforcement:
  kind: prose
  ref: prose until a second occurrence; the one known case is fixed in core/tests/test_librarian.py
---

Why this repository holds it: A test checked that the document catalogue is the same under Windows line endings by replacing every line feed with a carriage return and line feed. On Windows the fixture had already been written that way, so the conversion produced doubled carriage returns and the test failed on the one platform it was written for.
