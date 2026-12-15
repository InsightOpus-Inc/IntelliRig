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
index: {section: "Gates and commits", order: 201, hook: "One line for the memory index"}
                                    # optional: where the rule sits in rig/memory.md; hook defaults to description
roles: [marketing]                  # optional: the roles the rule concerns (spec/roles.md); each one declared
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
9. **A rule may declare its line in the memory index** with an optional
   `index:` field (H-16): `section` (a heading of the index), `order` (an
   integer) and `hook` (the line shown; without it, the description).

## In a bootstrapped project

```
rig/seeds/intellirig/rules/   seeds: imported as published (CC0 1.0), never edited
rig/rules/<name>.md           an overlay: what this project recorded on a seed rule
rig/rules/local/              compiled by this project; never overwritten by an update
```

An overlay holds `extends: intellirig/<name>@<version>` and only the
project's fields: `occurrences`, `enforcement` (with `decided`), added
`trigger` and `relates`, `retired`, `index` and `roles`, with an optional body of its own
additions. The rules tools read one rule: the seed's fields with the
overlay's on top, lists joined, and the overlay's body under "In this
project". A strike on a seed rule is written to its overlay; the seed file is
never touched. A seed rule the project's record shows does not hold there is
declined (`rig seeds decline <name> --reason "..."`), or detached and
restated as its own (`rig seeds detach <name>`).
