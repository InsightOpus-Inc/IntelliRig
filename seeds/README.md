# Seeds

This folder holds what IntelliRig offers a project to start from:

| folder | what it holds |
|---|---|
| `rules/practice/` | rules that hold in any project |
| `rules/craft/` | rules for a kind of code, each tagged with the stacks it applies to |
| `templates/` | the plan, audit and acceptance templates, and the constitution draft |
| `guard/rules.json` | the session guard's entries, each naming the rule it enforces |

## The license

The seeds are dedicated to the public domain under
[CC0 1.0 Universal](LICENSE). You may copy, change and build on them for any
purpose, with no attribution and no permission needed. A seed file carries no
license header.

IntelliRig's code is a different matter. Everything outside this folder is
under the Apache License 2.0 (the repository's `LICENSE` and `NOTICE`). The
two never mix: no code lives here, and no seed lives in the code.

## What is whose in a project

A project that uses IntelliRig has three kinds of files, and each belongs to
someone different:

- **The code** is the `intellirig` package. It is installed, never copied
  into the project.
- **The seeds** are copied whole into the project's `rig/seeds/intellirig/`,
  locked by version and hash, and never edited there. They stay under CC0.
- **What the project grows** stays in the project's own files outside
  `rig/seeds/` and belongs to the project. That includes its strikes on a
  seed rule, its rulings, its own rules and the documents it writes from a
  template.

A project can import some seeds, all of them, or none, and the harness works
the same with none.

`seed.json` names this folder's source, version and license.

## Contributing a seed

A contribution to this folder comes in under CC0 1.0. A contribution
anywhere else comes in under Apache 2.0. `CONTRIBUTING.md` sets the bar a
shipped rule must meet.
