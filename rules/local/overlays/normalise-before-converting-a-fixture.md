---
extends: intellirig/normalise-before-converting-a-fixture@0.16.0
occurrences:
- '2026-11-28'
- '2026-12-20'
enforcement:
  kind: prose
  ref: 'prose, widened by H-30 Amendment 3 to data that arrives already converted; the known cases are fixed in core/tests/test_librarian.py and tests/test_update_journal.py (body)'
  decided: owner, 2026-12-20
---

Why this repository holds it: A test checked that the document catalogue is the same under Windows line endings by replacing every line feed with a carriage return and line feed. On Windows the fixture had already been written that way, so the conversion produced doubled carriage returns and the test failed on the one platform it was written for.

The second occurrence (H-30) converted nothing. The undo and restore tests wrote files with line feeds, let git bring them back, and compared raw bytes; Git for Windows sets `core.autocrlf` in its system configuration, which the suite's neutral global configuration does not override, so git wrote them back with CRLF and ten tests failed in Windows Sandbox. The rule's words then covered only a test's own conversion, so nothing tied it to those tests while they were written; the owner widened it and kept it prose (2026-12-20).
