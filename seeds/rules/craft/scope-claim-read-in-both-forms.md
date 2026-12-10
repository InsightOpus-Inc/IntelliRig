---
name: scope-claim-read-in-both-forms
description: Code reading scopes from a token takes the union of the space-separated `scope` string and the `scp` array, because identity providers emit either
transfer: craft
origin: adopted
evidence: In the originating practice an authorisation check read only one form of the scope claim and refused valid tokens from a provider that emits the other
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its own, named in How to apply'
trigger:
- reading scopes or permissions from an access token
applies_to:
- api
occurrences: []
index:
  section: Code craft
  order: 727
  hook: Read token scopes from both the `scope` string and the `scp` array, and take their union
---

**The rule.** Code that extracts scopes from a token reads both the space-separated `scope` string and the
`scp` array, and takes their union.

**Why.** Identity providers emit either form. Reading one refuses valid tokens from the providers that emit the
other.

**How to apply.** Test the extraction with a token in each form.
