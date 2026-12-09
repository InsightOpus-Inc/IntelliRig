---
name: function-level-import-shadows-the-module-name
description: "In Python, an import inside a function makes that name local for the whole function, so an earlier use of the same module-level name raises an unbound-local error before the import line runs"
transfer: craft
origin: adopted
evidence: "Found in the originating practice in a long function that re-imported a name it had already used a hundred lines earlier"
enforcement:
  kind: prose
  ref: "checked at review; linters flag a redefinition of an imported name"
trigger:
  - "adding an import inside a function body"
applies_to: [python]
relates:
  - {to: except-handler-reads-only-bound-names, kind: sibling}
occurrences: []
index: {section: "Code craft", order: 708}
---

**The rule.** Do not import inside a function a name that the module already imports.

**Why.** The compiler decides scope for the whole function up front. Any assignment to a name anywhere in the function, including an import statement, makes every reference to it in that function local.

**How to apply.**

- Import at module level.
- When a local import is needed to avoid a cycle, give it a different alias.
