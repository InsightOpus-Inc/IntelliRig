# Layouts

Where things live in a repository that carries a harness. Bootstrap proposes
the first tree for a new project, and uses the second section for an
established one.

## A new project

```
AGENTS.md                    bounded entry context for the agent: what to read first
rig.config.json              the harness's settings, and the lock of the imported seeds
.githooks/
  fast-gates.txt             level-1 gates, one command per line (rig join writes the hooks)
rig/
  constitution.md            what the project holds whatever a task says
  seeds/intellirig/          seeds as published (CC0 1.0): rules, templates, guard entries; never edited
  seed-choices.json          which seeds are proposed, declined or held
  guard-rules.json           the session guard's entries of the project's own
  rules/<name>.md            overlays: what this project recorded on a seed rule
  rules/local/               rules this project compiles
  records/                   rulings and triage files the gates read
  reports/                   run log (gitignored)
docs/
  architecture/              living documents: what is true now
  history/change-log.md      one annotated entry per release
  records/plans/             one plan per unit of work, open until the change log cites it
  records/                   other point-in-time records: audits, runbooks
  templates/                 the project's own templates, replacing the seeds' of the same name
src/ (or the language's own convention)
tests/
  harness/                   tests of the harness itself; run on the host
  ...                        the product's tests; run where the product ships
```

Three distinctions carry the layout:

- **Living documents and records are separate.** A living document is current
  truth and is edited. A record is dated history and is never used as current
  truth.
- **The harness and the product are separate.** The harness's tools and tests
  do not import the product, so a harness environment cannot misreport it.
- **Generated files are marked and never edited by hand.** Each has a command
  that regenerates it and a gate that fails when it is stale.

The source tree itself follows the language's own conventions. The harness
has no opinion about it.

## An established project

Install the harness around the existing layout. Config `paths` exists so that
nothing has to move.

Propose a move only when it removes a real ambiguity, and name the ambiguity:

| Signal | Proposed move |
|---|---|
| Dated plans, audits and post-mortems mixed in with current documentation | Move the dated ones under `docs/records/`, keeping their names |
| One instruction file that has grown to hold history, decisions and rules | Split history into `docs/history/`; lift each rule into `rig/rules/local/` |
| Two documents that both claim to describe the same thing | Pick one authority; make the other a pointer |
| Generated files that are edited by hand | Mark them, add the regeneration command, add a drift gate |
| Harness scripts scattered among product scripts | Gather them under one directory |

Every proposed move is a row in a manifest (from, to, why), applied with
`git mv` in its own commit so history follows the file. The person can decline
the reorganization without declining the harness.
