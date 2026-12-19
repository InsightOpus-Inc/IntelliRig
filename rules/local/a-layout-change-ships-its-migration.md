---
name: a-layout-change-ships-its-migration
description: "A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without one every project on the old version is stuck until a person moves files by hand"
transfer: craft
origin: induced
enforcement:
  kind: test
  ref: "tests/test_migrations.py::test_the_registry_holds_every_migration_in_order_with_a_summary_and_a_test"
trigger:
  - "changing where rig init writes a harness file, or the shape of a file it writes"
  - "a change that would make rig update refuse a project set up by the version before"
  - "removing or renaming a harness path a project holds"
relates:
  - {to: read-back-what-a-tool-wrote, kind: see-also}
occurrences:
  - "2026-12-04"
index: {section: "Gates and commits", order: 209, hook: "A release that moves a project's harness files, or changes what they hold, ships a migration from the version before"}
---

**The rule.** If a change moves, renames, splits or reshapes a file `rig init` writes into a project, write the migration in the same change. It goes in `core/intellirig/migrations/`, listed in `REGISTRY`, with a test that runs it on a project as the version before left one. `CONTRIBUTING.md`, "Writing a migration", says how.

**Why.** H-12 moved IntelliRig's rules and templates out of the project's own folders into `rig/seeds/`, and first shipped no migration (decision 11, R1). `rig update` refused every project set up by 0.11.0, and the way out was ten files moved by hand and `rig init` run again. The first real upgrade, BlueSky in the M2 sandbox, stopped at its first call: the guard refused everything, because the installed version and the required one differed and nothing could bring them together. Amendment 5 added the migration framework and the move. The cost of a layout change falls on every project that upgrades, so it is paid once, in the release, by the people who made the change.

**How to apply.**

- Before merging a change to `init.py`'s writes, to `config.py`'s paths, or to a file's shape, ask: would a project set up by the last release still read correctly? If not, write the migration.
- Plan every change through the `Tree` the migration is given. Never write to disk directly: the dry run and the all-or-nothing rule depend on it.
- Keep what the project changed. Where the migration cannot tell the project's change from the release's, it stops with a reason rather than guessing.
- Name the migration in the change-log entry.
