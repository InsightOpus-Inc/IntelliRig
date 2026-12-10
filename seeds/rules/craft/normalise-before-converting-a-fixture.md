---
name: normalise-before-converting-a-fixture
description: A test that converts data to one platform's form first brings it to a known form, because the fixture may already be in the target form
transfer: craft
origin: adopted
evidence: 'Recorded in IntelliRig''s own development: a test converting line endings doubled them on the one platform it was written for, because the fixture was already in that form'
enforcement:
  kind: prose
  ref: 'prose: what form a fixture arrives in is the test''s own concern'
trigger:
- a test that rewrites line endings, encodings or path separators
- a test that passes on one operating system only
applies_to:
- testing
occurrences: []
index:
  section: Tests and verification
  order: 605
---

**The rule.** Before converting test data to a platform's form, convert it to one known form.

**Why.** A fixture may already be in the target form, for example written with Windows line endings on Windows. Converting it again doubles what the conversion adds, and the test fails on the one platform it was written for.

**How to apply.**

- Convert to the neutral form first, then to the target form.
- A test about a platform's behaviour is only verified when it has run on that platform.
