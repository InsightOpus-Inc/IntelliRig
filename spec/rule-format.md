# Rule format

A rule is one markdown file: YAML frontmatter that tools read, and a prose
body that the agent reasons over. Reference: `core/intellirig/rules.py`.

```yaml
---
name: two-strike-compile            # equals the file stem; what a pattern: tag names
description: "One line that decides whether the rule is recalled"
transfer: practice                  # practice | craft | ecosystem | codebase
origin: adopted                     # induced | ruled | adopted | contained
evidence: "Where the rule was earned"   # required when origin is adopted
rule_kind: behavioural              # free text; behavioural or structural are common
enforcement:
  kind: gate                        # prose | gate | hook | oracle | test
  ref: "python -m intellirig.compiler --check"   # the check, or why the rule is prose
  # decided: "owner, 2026-07-02"    # prose by recorded decision
  # planned: D-12-3                 # prose until this deferral builds the check
trigger:                            # situations in which the rule is relevant
  - "writing a change-log entry with a pattern: tag"
applies_to: []                      # optional: languages or platforms; empty = everywhere
relates:
  - {to: another-rule, kind: see-also}    # sibling | supersedes | specializes | see-also
occurrences: []                     # one date per strike
---

**The rule.** ...

**Why.** ...

**How to apply.** ...
```

## Contract

1. **One fact per rule:** the rule, why it exists, how to apply it.
2. **Transfer scope says how far the rule travels.** `practice`: how work is
   done. `craft`: how software is built. `ecosystem`: true of one language,
   framework or vendor. `codebase`: true of this repository only.
3. **Origin says where it came from**, and an adopted rule records its
   evidence so the provenance chain does not end in an unexplained assertion.
4. **Enforcement is always declared.** A prose rule says why it is prose.
5. **Rule names are unique** across the rules directory, at any depth.
6. **Frontmatter that does not parse is an error**, never a skipped file.
7. The metadata may sit under a `metadata:` key instead of at the top level,
   for agent runtimes that own the top-level keys.
8. **A rule may declare how it is recalled** with an optional `recall:` field.
   A rule that declares nothing is resident. See [memory.md](memory.md).

## In a bootstrapped project

```
rig/rules/practice/    adopted from intellirig
rig/rules/craft/       adopted from intellirig
rig/rules/local/       compiled by this project; never overwritten by an update
```

A project records its own strikes in `occurrences`, including on adopted
rules. An adopted rule that the project's record shows does not hold there is
restated or removed like any other.
