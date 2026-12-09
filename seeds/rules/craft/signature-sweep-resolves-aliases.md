---
name: signature-sweep-resolves-aliases
description: "When changing a function's signature, find call sites by resolving imports and aliases, never by searching for the function's name; a text search cannot see an aliased import"
transfer: craft
origin: adopted
evidence: "Three strikes in the originating practice; \"all call sites corrected\" missed two aliased callers and one whole feature failed for four days"
enforcement:
  kind: prose
  ref: "behavioural; a code index or syntax-tree query does the sweep correctly"
trigger:
  - "changing, adding or removing a function parameter"
relates:
  - {to: check-freshness-before-trusting-a-derived-store, kind: see-also}
occurrences: []
index: {section: "Code craft", order: 719}
---

**The rule.** A search for `name(` is not a search for callers. It misses `import name as other`, re-exports, and references passed as values.

**How to apply.**

- Use a tool that resolves references: a code index, the language server, or a syntax-tree walk.
- Refresh the index first.
- Let the type checker or a call with the old arguments fail loudly where the language allows it.
- State the number of call sites found and how they were found.
