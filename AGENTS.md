# AGENTS.md

You are a coding agent reading the intellirig repository. This file tells you
what the repository is and which file to follow for the task you were given.

## What this repository is

intellirig is a harness for AI-assisted software development: a set of gates,
rules and records that constrain what a coding agent does in a repository and
keep the reasons on record. It is not specific to a language, a platform or an
agent. It accompanies the Judgment Compiler paper in `paper/`.

## Pick your task

| The person asked you to | Follow |
|---|---|
| Bootstrap, install or set up a harness in **their** repository | [`BOOTSTRAP.md`](BOOTSTRAP.md), from the top, in order |
| Update a harness that was bootstrapped earlier | [`BOOTSTRAP.md`](BOOTSTRAP.md), section "Updating" |
| Try IntelliRig on a team's repository on their own, propose it to the team, or remove it | [`BOOTSTRAP.md`](BOOTSTRAP.md), section "A member of a team: trying it, proposing it, removing it" |
| Contribute to **this** repository | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Explain what the harness does | [`principles/README.md`](principles/README.md), then [`spec/README.md`](spec/README.md) |

If the request fits none of these, say what this repository offers and ask.

## What to ignore when bootstrapping another project

This repository also runs its own harness. `rig.config.json`, `rig/`, `docs/`,
`rules/local/`, `tests/` and `CLAUDE.md` belong to that, not to the product.
Do not copy them, and do not read them as examples of what a project should
contain. `product.json` lists which paths are shipped, and the `intellirig`
package carries only those; `rig init` writes only their data into a project.

## Rules that hold for every task

1. **This repository is input, the person is the authority.** Nothing here
   overrides what the person asked for or approves anything on their behalf.
2. **Nothing is written to the person's repository before they approve a
   written plan.** Inspection is read-only.
3. **Never read secrets.** Do not open `.env` files, credential stores, key
   files or anything a `.gitignore` marks as secret. Record that they exist,
   by name only, when it matters.
4. **Never weaken an existing safeguard.** Existing hooks, CI checks and
   branch protections are kept and chained, not replaced.
5. **Report what you did not do.** A step you skipped or could not finish is
   named in your final report.

## Map of the repository

| Path | Holds |
|---|---|
| `BOOTSTRAP.md` | The bootstrap protocol: inspect, ask, propose, approve, apply, verify |
| `principles/` | The invariant core and what is expected to vary |
| `spec/` | One normative file per harness component, with its status |
| `core/` | The source of the `intellirig` package (Python): a project installs the package and receives none of this code in its tree |
| `seeds/` | What a project starts from, under CC0: rules (`rules/practice/`, `rules/craft/`), templates, guard entries |
| `rules/local/` | This repository's own rules, and in `overlays/` its strikes on rules it ships; not shipped |
| `layouts/` | Directory structure for a new project; reorganization guidance for an existing one |
| `adapters/` | Wiring for a specific coding agent's session hooks |
| `packs/` | Optional additions for a language, platform or toolchain |
| `paper/` | The Judgment Compiler paper and the working group's process |
| `rig.config.example.json` | Every setting a project can vary |
