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
- Once per clone: `python -m pip install -r requirements-harness.txt` (the
  PyYAML, pytest and ShellCheck the gates and tests run on), then
  `python core/intellirig join`. `rig` is the installed package's command,
  so here a tool runs as `python core/intellirig <tool>`, never as
  `rig <tool>`: a `rig` on PATH runs an installed version, not this source.
- Harness tools run as `python core/intellirig <tool>`. `python core/intellirig status`
  shows the state of the rig in a browser.
- Before calling anything open, pending or undecided, look it up in the index
  and with `python core/intellirig rule --list`. A settled ruling is never
  raised again. When the owner decides something, record it in their words:
  `python core/intellirig rule <id> --question "..." --words "..." --at <UTC>`.
- A record under `docs/records/` (a handoff, an audit, a decision note) is
  true as of its date: cite it with that date, never as the current state.
- After compaction, read the open plan again before continuing.
- Before a commit, after the last edit to any document it carries:
  `python core/intellirig regen`. It rebuilds every generated store, the
  document catalog last. Stage what it wrote under `rig/records/` and
  `rig/memory.md`, and edit nothing while a release run is going.
- A commit's subject starts with its unit, `H-<n>: `, and its message carries
  `Signed-off-by:` naming the committer (`git commit -s`); the commit-msg gate
  refuses a commit without either.
- Never commit or push on your own. Present what is ready and wait for the
  owner's word; the guard puts each `git commit` and `git push` to them.
- A commit that changes code or tests runs the tests that cover it, and a
  changed code file no test covers is refused by name: map a test to it in
  `rig.config.json` `tests.map`, or exempt it there with a reason.
  `python core/intellirig testmap <path>` shows what covers a file.
- A shell or PowerShell script is linted before it runs and at a commit, and
  here the commit gate refuses. Fix what the check names in the script; never
  switch a finding off with a directive.
- A change that ships gets an entry at the top of
  `docs/history/change-log.md` with a `[cause:...]` annotation. Staging the
  change log makes the commit a release, which also runs the full test suite;
  with a stale document catalog the run stops before its tests.
- A failing gate is fixed or waived by the owner in words. Never `--no-verify`.
- The second time a failure of the same shape occurs, write a rule for it in
  `rules/local/`.

The memory index, loaded with this file:

@rig/memory.md
