---
extends: intellirig/check-the-environment-the-person-runs@0.16.0
occurrences:
- '2026-11-28'
enforcement:
  kind: test
  ref: tests/test_bootstrap.py::test_preflight_reports_each_prerequisite_and_the_python_command
---

Why this repository holds it: The preflight reported that `python` was version 3.12. In the person's terminal `python` was 3.10. On Windows a program that starts another by bare name looks first in its own folder, so the check found the interpreter it was itself running under. The installer would have written the wrong answer into the files that start the servers.
