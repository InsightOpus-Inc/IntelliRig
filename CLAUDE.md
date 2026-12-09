# Working on IntelliRig

This file is for an agent changing **this repository**. If you were sent here
to bootstrap a harness into another project, stop reading and follow
`AGENTS.md`.

IntelliRig runs under its own harness. Read these before changing anything:

1. `CONTRIBUTING.md`, the sections "The boundary" and "Working under the
   harness": which files are the product and which are this repository's own,
   and how a commit is made here.
2. The memory index, below: what the owner has ruled, what is still open, and
   one line per rule. What shipped is in `docs/history/change-log.md`; the
   open plan is under `docs/records/plans/`.

The short version:

- This repository runs IntelliRig from its source (`core/`), not from the
  installed package that projects use; `spec/distribution.md` says how the two
  differ. Do not install `intellirig` into the Python that runs the gates
  here; the package tests build it into temporary virtual environments.
- Once per clone: `python core/intellirig join`. `rig` is the installed
  package's command, so here a tool runs as `python core/intellirig <tool>`,
  never as `rig <tool>`: a `rig` on PATH runs an installed version, not this
  source.
- Harness tools run as `python core/intellirig <tool>`. `python core/intellirig status`
  shows the state of the rig in a browser.
- Before calling anything open, pending or undecided, look it up in the index
  and with `python core/intellirig rule --list`. A settled ruling is never
  raised again. When the owner decides something, record it in their words:
  `python core/intellirig rule <id> --question "..." --words "..." --at <UTC>`.
- A record under `docs/records/` (a handoff, an audit, a decision note) is
  true as of its date: cite it with that date, never as the current state.
- After compaction, read the open plan again before continuing.
- Before a commit: `python core/intellirig regen`. Stage what it wrote under
  `rig/records/` and `rig/memory.md`.
- A change that ships gets an entry at the top of
  `docs/history/change-log.md` with a `[cause:...]` annotation. Staging the
  change log makes the commit a release, which also runs the full test suite.
- A failing gate is fixed or waived by the owner in words. Never `--no-verify`.
- The second time a failure of the same shape occurs, write a rule for it in
  `rules/local/`.

The memory index, loaded with this file:

@rig/memory.md
