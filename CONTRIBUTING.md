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

## The boundary

This repository is two things at once: a product that other projects
bootstrap from, and a project that runs that product on itself. The two are
kept apart, and `product.json` is the record of which is which.

| Kind | What it is | Where |
|---|---|---|
| Shipped | The product: what the `intellirig` package carries. `setup.py` puts the data among these into the wheel; `rig init` writes from it and from nowhere else. | `core/`, `rules/practice/`, `rules/craft/`, `templates/`, `adapters/`, `packs/`, `skills/`, `pyproject.toml`, `setup.py`, `preflight.py` |
| Guides | Read by agents and people; never copied. | `README.md`, `AGENTS.md`, `BOOTSTRAP.md`, this file, `principles/`, `spec/`, `layouts/`, `paper/` |
| Own | This repository's own harness: settings, records, change log, the rules it compiled from its own failures, its tests. | `rig.config.json`, `rig/`, `docs/`, `rules/local/`, `tests/`, `CLAUDE.md` |

Every top-level path is in exactly one of those lists. A test fails when a
path is in none, and when `rig init` would write a file that is not shipped,
or one that is code. A new top-level file or folder therefore needs a line in
`product.json`, which is the moment to decide which kind it is.

Nothing is installed to make the harness run here. This repository runs the
package from its source, in development mode (`registry.tools_dir` is `core`):
the live commit hook is `core/hooks/pre-commit`, which runs `core/intellirig`
directly, and the live gates manifest is `core/hooks/fast-gates.txt`, the
manifest a project receives. A change to a gate is checked by that same
change. A project runs the same code from the installed package, with the
hooks `rig join` writes into `.git/hooks/`.

## Working under the harness

Once per clone:

```
python -m pip install -r core/requirements.txt pytest
python core/intellirig join
```

`join` points git at `core/hooks`. Here a tool runs as `python
core/intellirig <tool>`. `rig` is the installed package's command, and a
`rig` on your PATH runs that version, not this source. `join` also removes the
personal `rig` launcher that joining a clone installed before H-11, which
shadowed the package's `rig` in every other project. Do not install the package into the Python that runs this
repository's gates: the gates here run the source, and an installed copy
would be a second version of the same code.

To commit:

1. Make the change. Harness tools run as `python core/intellirig <tool>`.
2. If the change ships, add an entry at the top of
   `docs/history/change-log.md`, with a `[cause:...]` annotation
   (`spec/causal-grammar.md`).
3. Regenerate what the change made stale, and stage it:
   - always: `python core/intellirig causal_graph --write`
   - after changing any rule: `python core/intellirig memory --write`
   - after adding or changing a file in `core/intellirig/`: `python core/intellirig registry --write`
4. Commit. The gates run. A commit that stages the change log is a release
   and also runs the whole test suite, which takes several minutes: it builds
   the wheel and installs it into temporary virtual environments.

To build the package: `python -m pip wheel --no-deps -w dist .` The wheel holds
`core/intellirig` and, under `intellirig/_shipped/`, every shipped path of
`product.json` that is data. Publishing it to an index is the owner's
decision.

A gate that fails is fixed. It is never skipped with `--no-verify`.

This repository runs in development mode: a change to a gate is checked by
that same change. IntelliRig currently defends at L0 and partly L1; see
[spec/threat-model.md](spec/threat-model.md) for what that covers and what it
doesn't.

## Contributing a rule from your project

A rule your project compiled from its own failure can be offered here, so
that other projects start with it. From the project that holds the rule:

```
rig contribute --list        # which of your rules qualify
rig contribute <rule>        # write the draft, and the steps
```

The tool checks the rule qualifies, rewrites it into the adopted form
(`origin: adopted`, no strikes, no routes into your project), and lists every
line that may identify your project. It writes to your gitignored reports
folder and sends nothing. You write the evidence line, clear the list, and
open a pull request that adds one file under `rules/practice/` or
`rules/craft/`. Your own rule is unchanged and keeps its strikes.

What maintainers look for, in order:

1. **It meets the bar in "Rules" below.** Generic, one fact, evidence stated.
2. **It is not already shipped.** If a shipped rule says the same thing, the
   contribution is your evidence: say in the pull request that the rule also
   struck in your project, and the shipped rule's `evidence` line is extended.
   A rule that several projects earned independently is the strongest kind.
3. **It says where it applies.** A craft rule about one language or one kind
   of system says so in its `description` and `trigger`, so projects it does
   not fit can leave it out.
4. **Its check ships with it, or it says it is prose.** A rule enforced in
   your project by a gate you are not contributing is offered as prose, with
   the check described.

## Promoting one of this repository's own rules

A rule in `rules/local/` was compiled from a failure here. When it would hold
in other projects, the team can ship it:

1. **Check that it qualifies.** Its transfer scope is `practice` or `craft`,
   and it has either a second strike or the owner's ruling that it ships.
2. **Write the shipped rule as a new file** in `rules/practice/` or
   `rules/craft/`, under a different name, to the bar in "Rules" below:
   generic, `origin: adopted`, `occurrences: []`, and an `evidence` line
   saying what kept happening and in what kind of system.
3. **Keep the local rule.** It holds this repository's strikes, and strikes
   stay with the project that took them. Add
   `relates: [{to: <the shipped rule>, kind: specializes}]` to it.
4. **Record it**: a change-log entry with `[cause:owner]` naming both rules,
   then `python core/intellirig memory --write` and `causal_graph --write`.

The local rule and the shipped rule never share a name; a test checks that.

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

## Signing off: the Developer Certificate of Origin

IntelliRig is licensed under the Apache License 2.0, and a contribution comes
in under the same license. Every commit is signed off by the person who makes
it, under the [Developer Certificate of Origin 1.1](https://developercertificate.org):
by adding the line, you certify that you have the right to submit the work
under the project's license. Commit with `git commit -s`, which adds

```
Signed-off-by: Your Name <you@example.com>
```

naming you as git knows you. The commit-msg gate refuses a commit without it,
or with a sign-off that names someone other than the committer.

Work an agent wrote is disclosed in the commit, with a `Co-Authored-By:` line
naming the agent. The person who signs off answers for it as if they had
written it: its correctness, and their right to contribute it.

A commit made under a waiver of the plan gate carries the owner's words in
its message, so the waiver is on the record:

```
Waived-by: Owner Name <owner@example.com>: "the words the owner used"
```

Everyone who takes part is held to the [code of conduct](CODE_OF_CONDUCT.md).
Report a vulnerability privately, as [SECURITY.md](SECURITY.md) says, never in
a public issue.

## Before you open a pull request

```
python -m pytest core adapters packs tests -q
```

The suite uses no pytest plugins. If pytest fails before it runs a test, a
plugin installed for some other project is broken; set
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` and run again.

Read your change once for anything that identifies an organization or a
person. Maintainers will ask you to remove it.

## Governance

Not yet written. The working group decides how changes to the invariant core
in `principles/` are approved; until then the repository owner approves them.
