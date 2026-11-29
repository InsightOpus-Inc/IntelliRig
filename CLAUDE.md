# Working on IntelliRig

This file is for an agent changing **this repository**. If you were sent here
to bootstrap a harness into another project, stop reading and follow
`AGENTS.md`.

IntelliRig runs under its own harness. Read these before changing anything:

1. `CONTRIBUTING.md`, the sections "The boundary" and "Working under the
   harness": which files are the product and which are this repository's own,
   and how a commit is made here.
2. `docs/records/handoff-2026-11-28.md`: the state of the work, what has and
   has not been verified, and what is open.

The short version:

- Set the hook once per clone: `git config core.hooksPath core/hooks`.
- Harness tools run as `python core/rig <tool>`.
- Before a commit: `python core/rig causal_graph --write`, and after changing
  a rule `python core/rig memory --write`, and after adding or changing a file
  in `core/rig/` `python core/rig registry --write`. Stage what they wrote.
- A change that ships gets an entry at the top of
  `docs/history/change-log.md` with a `[cause:...]` annotation. Staging the
  change log makes the commit a release, which also runs the full test suite.
- A failing gate is fixed or waived by the owner in words. Never `--no-verify`.
- The second time a failure of the same shape occurs, write a rule for it in
  `rules/local/`.
