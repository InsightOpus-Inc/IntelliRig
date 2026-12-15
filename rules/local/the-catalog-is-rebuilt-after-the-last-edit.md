---
name: the-catalog-is-rebuilt-after-the-last-edit
description: "Here, `librarian --write` runs, and its catalog is staged, after the last edit to any document a commit carries, marking a plan's acceptance rows and writing its audit included; a release run started on a catalog older than the documents fails the librarian gate and the tests built on it"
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
index: {section: "Gates and commits", order: 213, hook: "Here, run `librarian --write` and stage the catalog after the last document edit, row marks and audit lines included, before a release run"}
---

**The rule.** In this repository, the last step before a release run or a
fresh-clone run is `python core/intellirig regen`, then
`python -m intellirig.librarian --write` with `PYTHONPATH=core`, and staging
what they wrote. Any edit to a document after that step, marking an
acceptance row included, means running them again before the run starts.

**Why.** The document catalog records a hash of every document. On
2026-12-11 H-20's first release run failed the librarian gate and three
self-hosted tests because the agent edited the audit while the run was
going. The same day, H-21's second release run failed the same way: the agent
marked L4 in the plan after rebuilding the catalog and started the run. Each
cost a release run of about twenty minutes. On 2026-12-15 the M1 record of
H-25 failed the same gate another way: the catalog was rebuilt with the
drafts folder still in place, and the drafts were held out after, so the
catalog described documents the commit no longer had.

**How to apply.**

- Mark every acceptance row and write every audit line that can be written
  before the run; then rebuild and stage; then start the run.
- Nothing is edited while a run is going.
- Moving a document out of the tree counts as an edit: hold the drafts
  out first, then rebuild.
- A row marked after the run, from its result, is followed by the rebuild
  before the next run or the commit.
