# Contributing

Each folder is one kind of contribution. Find the row for what you have.

| You have | It goes in | The bar |
|---|---|---|
| A rule that would hold in other projects | `rules/practice/` or `rules/craft/` | See "Rules" below |
| A check, tool or fix to the reference core | `core/` | Tests in `core/tests/`; no dependency beyond the standard library and PyYAML without discussion; every setting a project could vary read from config |
| Wiring for a coding agent's session hooks | `adapters/<agent>/` | A README stating which agent versions it was tested with, and what the agent's hook contract can and cannot enforce |
| Rules or checks for one language, platform or toolchain | `packs/<name>/` | Self-contained; a README stating when bootstrap should offer it |
| A plan, audit or acceptance template | `templates/` | Used in at least one real project |
| A directory layout or reorganization pattern | `layouts/` | States which kind of project it suits |
| A change to a component's contract | `spec/` | An issue first; the spec and the core change together |
| A comment on or change to the paper | `paper/` | See `paper/README.md` |

## Rules

A rule shipped from this repository is **adopted** by the projects that take
it: written in advance, on evidence from elsewhere. That sets the bar.

1. **Transfer scope is `practice` or `craft`.** A practice rule is about how
   work is done; a craft rule is about how software is built. Rules about one
   codebase or one vendor's product cannot be adopted, because nobody outside
   holds the evidence for them.
2. **It records its evidence.** The `evidence` field says where the rule was
   earned: what kept happening, in what kind of system. No names.
3. **It is generic.** No company, product, customer, vendor, person, internal
   path or ticket number. Describe the incident by its shape.
4. **One fact per rule.** The rule, why it exists, and how to apply it.
5. **`occurrences` is empty.** Strikes belong to the project that took them.
6. **It says how it is enforced**, or why it can only be prose.

The format is in [`spec/rule-format.md`](spec/rule-format.md), and
`core/tests/test_compiler.py` checks every shipped rule against it.

## Before you open a pull request

```
python -m pytest core/tests -q
python -m pytest packs/supply-chain/tests -q
python -m pytest adapters/claude-code/tests -q
```

Read your change once for anything that identifies an organization or a
person. Maintainers will ask you to remove it.

## Governance

Not yet written. The working group decides how changes to the invariant core
in `principles/` are approved; until then the repository owner approves them.
