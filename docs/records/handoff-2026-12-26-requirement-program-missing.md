---
librarian:
  class: record
  as_of: "2026-12-26"
---
# Handoff, 2026-12-26: a requirement whose program the machine lacks ends `rig verify` in a traceback

True as of 2026-12-26 and IntelliRig 0.25.4, the version the reporting project ran. A downstream project that
takes IntelliRig as a development requirement reported it in a handoff of its own. This record keeps what H-39
needed from that handoff, restated in this repository's terms. H-39 is the unit that answers it.

## What happened

The project declares a machine requirement in `rig.config.json` (`requires`), whose check starts a program of
its own choosing, and gives the requirement an `install` hint.

1. On a member's machine that has the program, `rig verify` ran the check and printed its row.
2. GitHub's runner does not carry the program. There `rig verify` ended in a Python traceback
   (`FileNotFoundError`) and exit 1. No row was printed, and the install hint was never shown.
3. The harness level runs `rig verify --harness` for every commit that stages the harness log, and
   `rig gates --ci` replays it. So every such commit was refused on the server, with the traceback as the
   reason.
4. The project added a step of its own to the CI workflow to install the program on the runner.

## The finding

`rig verify` started each requirement's check and caught nothing when the program could not be started. Every
other place that starts a command from the config already named that failure. The machine that lacks the
program was treated more harshly than the machine that has it and fails the check: with `--harness` a failed
check is an advisory, and a program that could not start was a crash.

A second finding came from the same project running beside another tool: a line of the gates manifest whose
program had been removed said `could not start: [Errno 2] ...` and named neither the manifest nor the line. The
manifest that judges a commit is the committed one, so the commit that deleted the line was refused too, and
nothing said so. H-39 read this in the code and reproduced it in a test; the project's own occurrence was not
rerun here.

## What H-39 decided

- **A program that cannot be started is a requirement not met.** `rig verify` writes the row it writes for a
  failed check: `MISSING`, or an advisory with `--harness`, with the program's name, why it could not start and
  the `install` hint. It never ends in a traceback for this.
- **A manifest line whose program cannot be started says where it is and what to do.** The failure names the
  program, the gates manifest and the line, and says that the committed manifest judges every commit, the one
  that takes the line out included: the program is installed first, then the line is changed.

## What the reporting project runs after the release

1. `rig update` to 0.25.6, and its commit.
2. `rig verify --harness` on a machine without the program: the row is an advisory and the command exits 0.
3. The step it added to the CI workflow is no longer needed for the harness level to pass. From 0.25.6 the
   update names each line of the workflow it replaces, that step's among them, so leaving it out is a choice the
   project sees and not a silent loss (`handoff-2026-12-23-product-links.md`, request 10).
