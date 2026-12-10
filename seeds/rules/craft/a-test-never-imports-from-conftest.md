---
name: a-test-never-imports-from-conftest
description: A test file never imports from conftest; a name it needs is defined in the file or in an importable module, because with several conftest files in one run the module called conftest is whichever loaded first
transfer: craft
origin: adopted
evidence: 'Recorded twice in IntelliRig''s own development: a test importing a name from conftest passed with its own folder and failed in the full suite, where another package''s conftest had loaded first'
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test that scans its test files for the import'
trigger:
- writing a test that needs a helper or constant a conftest defines
- importing a class or fixture helper into a test file
applies_to:
- python
relates:
- to: check-the-environment-the-person-runs
  kind: sibling
occurrences: []
index:
  section: Tests and verification
  order: 604
---

**The rule.** A test file never writes `from conftest import ...` or `import conftest`. What it needs is defined in the file itself, or in a module with a name of its own.

**Why.** A conftest is loaded by pytest for its fixtures, not as a module to import. With several conftest files in one run, `conftest` in `sys.modules` is whichever was loaded first, so the import finds another package's file, and the test passes alone and fails in the full suite.

**How to apply.**

- Use fixtures from a conftest as fixtures, by argument name. Never import them.
- A constant or small class a test needs is computed or defined in the test file.
- A helper shared by many files goes in a module with its own name, imported as that name.
- A test is not passing until it has passed in the full suite, not only with its own folder.
