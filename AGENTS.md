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
| Set up a clone of a repository that already carries the harness | [`BOOTSTRAP.md`](BOOTSTRAP.md), section "Joining: every other member, once per clone" |
| Update a harness that was bootstrapped earlier | [`BOOTSTRAP.md`](BOOTSTRAP.md), section "Updating" |
| Try IntelliRig on a team's repository on their own, propose it to the team, or remove it | [`BOOTSTRAP.md`](BOOTSTRAP.md), section "A member of a team: trying it, proposing it, removing it" |
| Contribute to **this** repository | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Explain what the harness does | [`principles/README.md`](principles/README.md), then [`spec/README.md`](spec/README.md) |

If the request fits none of these, say what this repository offers and ask.

## What to ignore when bootstrapping another project

This repository also runs its own harness. `rig.config.json`, `rig/`, `docs/`,
`rules/local/`, `tests/`, `CLAUDE.md`, `.claude/`, `.github/`, `.mcp.json`,
`conftest.py`, `rig_store_guard.py` and `requirements-harness.txt` belong to
that, not to the product. Do not copy them, and do not read them as examples
of what a project should contain. `product.json` lists every path of each
kind: the `intellirig` package carries only the shipped ones, and `rig init`
writes only their data into a project.

## When the task is in this repository

Follow [`CONTRIBUTING.md`](CONTRIBUTING.md), the sections "The boundary" and
"Working under the harness". What the gates here require:

- Once per clone, `python -m pip install -r requirements-harness.txt`, then
  `python core/intellirig join`. Here a tool runs from the source, as
  `python core/intellirig <tool>`, never as `rig <tool>`.
- Before a commit, after the last edit to any document it carries,
  `python core/intellirig regen`: it rebuilds every generated store, the
  document catalog last. Stage what it wrote.
- A commit that stages code is refused without an open plan the owner
  approved.
- A commit's subject starts with its unit of work, `H-<n>: `, and its message
  carries `Signed-off-by:` naming the committer (`git commit -s`).
- A commit that changes code or tests runs the tests that cover it, and a
  changed code file no test covers is refused by name.
- A shell or PowerShell script is linted before it runs and at a commit; fix
  what the check names.
- A failing gate is fixed, or waived by the owner in words. Never
  `--no-verify`.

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
5. **Never commit or push on your own.** Show the person what is ready and
   wait for their word, each time. Where the session guard is installed, it
   puts every `git commit` and `git push` to the person; in Codex, which
   cannot ask, it refuses the call until the person runs it or confirms it
   in words.
6. **Report what you did not do.** A step you skipped or could not finish is
   named in your final report.

## Map of the repository

| Path | Holds |
|---|---|
| `BOOTSTRAP.md` | The bootstrap protocol: inspect, ask, propose, approve, apply, verify, record |
| `CONTRIBUTING.md` | How a change is made in this repository: the boundary, the commit steps, the test tiers |
| `principles/` | The invariant core and what is expected to vary |
| `spec/` | One normative file per harness component; `spec/README.md` is the map of components, with each one's status and the configuration's keys |
| `core/` | The source of the `intellirig` package (Python): a project installs the package and receives none of this code in its tree |
| `seeds/` | What a project starts from, under CC0: rules (`rules/practice/`, `rules/craft/`), templates, guard entries |
| `rules/local/` | This repository's own rules, and in `overlays/` its strikes on rules it ships; not shipped |
| `layouts/` | Directory structure for a new project; reorganization guidance for an existing one |
| `adapters/` | Wiring for a specific coding agent's session hooks |
| `packs/` | Optional additions for a language, platform or toolchain |
| `skills/` | The bootstrap skill, `intellirig-bootstrap`, which `rig init --install-skill` adds to a machine |
| `paper/` | The Judgment Compiler paper and the working group's process |
| `preflight.py`, `prerequisites.json` | The check of a machine before a bootstrap, and what it looks for |
| `rig.config.example.json` | An example of a project's configuration. It shows some of the keys; `spec/README.md` lists every one |
| `product.json` | Which paths are shipped, which are guides and which are this repository's own |
| `tests/`, `docs/`, `rig/`, `rig.config.json` | This repository's own harness: its tests, its records and change log, its generated stores, its settings; not shipped |
