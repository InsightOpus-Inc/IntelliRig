---
extends: intellirig/a-test-never-imports-from-conftest@0.16.0
occurrences:
- '2026-11-29'
- '2026-12-08'
enforcement:
  kind: test
  ref: tests/test_self_hosted.py::test_no_test_imports_from_conftest
---

Why this repository holds it: A conftest is loaded by pytest for its fixtures, not as a module to import. With several conftest files in one run, `conftest` in `sys.modules` is whichever was loaded first, so the import finds another package's file. Twice it passed with its own folder and failed in the full suite: on 2026-11-29 two test files imported a constant, and under H-14 a test imported `Repo` and the run found `packs/supply-chain/tests/conftest.py` instead.
