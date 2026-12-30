# Rule format

A rule is one markdown file: YAML frontmatter that tools read, and a prose
body that the agent reasons over. Reference: `core/intellirig/rules.py`.

```yaml
---
name: two-strike-compile            # the file stem, which is what a pattern: tag names
description: "One line that decides whether the rule is recalled"
transfer: practice                  # practice | craft | ecosystem | codebase
origin: adopted                     # induced | ruled | adopted | contained
evidence: "Where the rule was earned"   # required when origin is adopted
rule_kind: behavioural              # free text for a reader; no tool reads it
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
occurrences: []                     # one date per strike, each written YYYY-MM-DD; another kind of item is refused
refused: []                         # optional: the strikes the rule's check refused; each date also in occurrences
index: {section: "Gates and commits", order: 201, hook: "One line for the memory index"}
                                    # optional: where the rule sits in rig/memory.md; hook defaults to description
roles: [marketing]                  # optional: the roles the rule concerns (spec/roles.md); each one declared
# formerly: [an-older-name]         # written by rig seeds rename-local: the names the rule had
# retired: "why, and when"          # the rule is no longer in force; its file stays as history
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
5. **Rule names are unique** across the rules directory, at any depth. A
   rule's name is its file's stem: that is what the tools read, and what a
   `pattern:` tag names. Nothing checks that the `name` field agrees with it.
6. **Frontmatter that does not parse is an error**, never a skipped file.
7. The metadata may sit under a `metadata:` key instead of at the top level,
   for agent runtimes that own the top-level keys.
8. **A rule may declare how it is recalled** with an optional `recall:` field.
   A rule that declares nothing is resident. See [memory.md](memory.md).
9. **A rule may declare its line in the memory index** with an optional
   `index:` field (H-16): `section` (a heading of the index), `order` (an
   integer) and `hook` (the line shown; without it, the description). The
   hook is one line of at most 240 characters, and `index` holds no other
   key.
10. **A strike the rule's check refused is marked** with an optional
    `refused:` field (H-28): a list of dates, each also in `occurrences`. It
    names the strikes the check refused before anything was written or run. A
    refused strike is a strike, listed in both; a date that `refused` holds
    more often than `occurrences` does is malformed metadata, which fails the
    commit ([judgment-compiler.md](judgment-compiler.md)). Each item of
    `occurrences` and of `refused` is a date (H-40): a YAML date or
    timestamp, or text that starts `YYYY-MM-DD`. Another kind of item, such
    as a mapping, a number or other text, is malformed metadata too, and the
    check names the rule, the field and the item. One function,
    `rules.dates`, gives a reader a list's days and leaves out an item that
    is not a date.
11. **A renamed rule keeps its former names** in `formerly:`, a list that
    `rig seeds rename-local <name> <new>` writes when it renames a rule of
    the project's own. A `pattern:` tag that names a former name reaches the
    rule under its name now.
12. **A retired rule is not in force.** A rule whose own file, or whose
    overlay, sets `retired:` to a reason is left out of the rules in force;
    its file stays as history.
13. **`rule_kind` is read by no tool.** It is a note for a reader.

## In a bootstrapped project

```
rig/seeds/intellirig/rules/   seeds: imported as published (CC0 1.0), never edited
rig/rules/<name>.md           an overlay: what this project recorded on a seed rule
rig/rules/local/              compiled by this project; never overwritten by an update
```

An overlay holds `extends: intellirig/<name>@<version>` and only the
project's fields: `occurrences`, `refused`, `enforcement` (with `decided`),
added `trigger` and `relates`, `retired`, `index` and `roles`, with an
optional body of its own additions. The rules tools read one rule: the seed's
fields with the overlay's on top and the overlay's body under "In this
project". The overlay's `occurrences` and `refused` are added to the seed's,
its `trigger` and `relates` are joined to the seed's without repeating an
item, and the `enforcement` keys it sets replace the seed's. A strike on a
seed rule is written to its overlay; the seed file is never touched. A seed
rule the project's record shows does not hold there is declined
(`rig seeds decline <name> --reason "..."`), or detached and restated as its
own (`rig seeds detach <name>`).

A project rule that a seed rule now covers is adopted into it:
`rig seeds adopt <local> <seed>` writes the seed's overlay with the project
rule's `occurrences` and `refused`, its `enforcement` where that names a check
or records a decision, and its `relates`, and, where the two names differ,
marks the project's rule `retired: "adopted into the seed rule <seed>, <date>"`
and records the retirement as a ruling.
`rig seeds rename-local <name> <new>` renames a rule of the project's own and
writes its `name` and `formerly`.
