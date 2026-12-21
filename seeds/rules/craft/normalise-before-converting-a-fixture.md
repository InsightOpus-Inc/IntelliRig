---
name: normalise-before-converting-a-fixture
description: A test brings data to one known form before converting or comparing it, because the platform or a tool may already have put it in another
transfer: craft
origin: adopted
evidence: 'Recorded in IntelliRig''s own development, twice: a test converting line endings doubled them on the one platform it was written for, because the fixture was already in that form; and tests comparing the bytes of files git had brought back failed where Git for Windows set core.autocrlf, which had written them with CRLF'
enforcement:
  kind: prose
  ref: 'prose: what form data arrives in depends on every tool that touched it, which no check can read off a test'
trigger:
- a test that rewrites line endings, encodings or path separators
- a test that passes on one operating system only
- a test that compares a file's bytes after git, a text-mode write or another tool produced it
applies_to:
- testing
occurrences: []
index:
  section: Tests and verification
  order: 605
---

**The rule.** Before converting test data to a platform's form, or comparing it with what a tool wrote, bring it to one known form.

**Why.** A fixture or a file may arrive already converted, by the platform (Python's text mode writes CRLF on Windows) or by a tool (Git brings a file back with CRLF where `core.autocrlf` is set at any level the test does not control, its system configuration included). Converting again doubles what the conversion adds, and comparing raw bytes fails on the platform that converted.

**How to apply.**

- Convert to the neutral form first, then to the target form.
- Normalise both sides before a comparison of content.
- Compare raw bytes only where the bytes are what is under test, and then set the form at the level that wrote them.
- A test about a platform's behaviour is only verified when it has run on that platform.
