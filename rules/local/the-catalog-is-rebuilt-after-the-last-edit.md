---
name: the-catalog-is-rebuilt-after-the-last-edit
description: "Here, `rig regen` runs, and what it wrote is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a catalog older than the documents stops at the librarian gate, before its tests"
transfer: codebase
origin: induced
enforcement:
  kind: gate
  ref: "python -m intellirig.librarian --check"
trigger:
  - "about to start a release run (L1) or a fresh-clone run (L2)"
  - "marking an acceptance row, or editing an audit, plan or log entry, after the catalog was rebuilt"
relates:
  - {to: the-rig-checks-itself-before-green, kind: sibling}
  - {to: the-path-table-is-checked-against-what-changed, kind: sibling}
occurrences:
  - "2026-12-11"
  - "2026-12-11"
  - "2026-12-13"
  - "2026-12-15"
index: {section: "Gates and commits", order: 213, hook: "Here, run `rig regen` and stage what it wrote after the last document edit, row marks and audit lines included, before a release run"}
---

**The rule.** In this repository, the last step before a release run or a
fresh-clone run is `python core/intellirig regen`, and staging what it
wrote. It rebuilds the document catalog last, after everything else it
writes. Any edit to a document after that step, marking an acceptance row
included, means running it again before the run starts.

**Why.** The document catalog records a hash of every document. On
2026-12-11 H-20's first release run failed the librarian gate and three
self-hosted tests because the agent edited the audit while the run was
going. The same day, H-21's second release run failed the same way: the agent
marked L4 in the plan after rebuilding the catalog and started the run. Each
cost a release run of about twenty minutes. On 2026-12-15 the M1 record of
H-25 failed the same gate another way: the catalog was rebuilt with the
drafts folder still in place, and the drafts were held out after, so the
catalog described documents the commit no longer had.

Since H-28 three things changed. `rig regen` rebuilds the catalog itself,
so the step is one command where it was two. A release run whose librarian
gate fails stops before its tests, so a stale catalog costs seconds and no
longer a run. The drafts folder is left out of this repository's catalog
(`librarian.exclude`), so a draft is never moved out before a commit.

**How to apply.**

- Mark every acceptance row and write every audit line that can be written
  before the run; then `python core/intellirig regen` and stage; then start
  the run.
- Nothing is edited while a run is going. No check holds this part: a run
  that has passed its gates does not see a later edit, and the commit it
  judges would carry a stale catalog.
- A row marked after the run, from its result, is followed by
  `python core/intellirig regen` before the next run or the commit.
