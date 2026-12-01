---
name: H-9-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-11-30T23:48:59Z'
  message: H-9 approved.
  fingerprint: 1bc9a21dffcc1f8994cd9adbcb33288a
  left:
  - D-H-4-1
  - D-H-4-10
  - D-H-4-11
  - D-H-4-12
  - D-H-4-13
  - D-H-4-14
  - D-H-4-15
  - D-H-4-16
  - D-H-4-17
  - D-H-4-19
  - D-H-4-2
  - D-H-4-20
  - D-H-4-21
  - D-H-4-22
  - D-H-4-28
  - D-H-4-4
  - D-H-4-5
  - D-H-4-6
  - D-H-4-8
  - D-H-4-9
  - D-H-5-1
  acceptance:
    A1: 929260.a683c5.7fa82a.7a350c
    A2: 929260.a683c5.a748d7.35bdd6
    A3: 929260.a683c5.835159.e597b8
    L1: 25bf8e.044fb6.af7794.2fa9bd
    L2: 25bf8e.044fb6.02f5d8.eff048
    L3: 25bf8e.044fb6.a5ce3d.64efed
---
# H-9: The open-source foundation: the license, the contribution sign-off, and the community files

## Deferrals taken: 1 (1 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-4-30 | harness | owner | a commit made under a waiver of the plan gate must carry the owner's words in its message, so the waiver is on the record in the repository | `core/tests/test_commit_msg.py` | every waived commit, here and in a project that turns the check on |

## Context

The founder is opening IntelliRig as an open-source project. The draft
constitution (618e478) adds articles 10 to 17 for that. Four of them are
kept only by people today, because what would hold them does not exist:

- **Article 10**, open source under one license: there is no `LICENSE`, no
  `NOTICE`, and no file says what license it is under.
- **Article 11**, a person answers for every contribution: nothing checks a
  commit message. The `commit-msg` firing point is declared in the registry
  (`core/rig/registry.py`, `FIRES`) and has no hook.
- **Article 15**, vulnerabilities reported privately: there is no
  `SECURITY.md`.
- **Article 16**, contributors treated with respect: there is no code of
  conduct.

Articles 6 and 12 note a further gap: a waiver of the plan gate is kept only
in the local run log (D-H-4-30). The commit-msg hook this unit adds is where
that can be closed.

**What already exists, and is therefore not built here.**

- `product.json` sorts every top-level path into shipped, guides and own;
  `tests/test_self_hosted.py` fails when a path is unsorted or the installer
  would copy from outside `shipped`. The new top-level files are sorted there.
- `install.py` copies the core into `rig/tools/rig` (`Installer.tree`) and the
  hooks into `.githooks`; `update.py` brings an installed harness up to a
  newer source. Both gain the license files and the new hook.
- `core/hooks/pre-commit` is a shim that runs `rig.gates`; the commit-msg
  shim follows it.
- `rig.config.load` with `RIG_JUDGE_COMMITTED` (H-5) gives the config
  committed before the commit; the new gate judges by it, as every gate does.
- `gates.Runner.record` writes the run log; the new gate records through it.
- `rig/surface.json` and `core/surface.example.json` declare the harness's
  hooks; the surface gate fails on an undeclared one.

## Locked decisions

- 2026-11-30 The founder chose the Apache License 2.0 for everything
  IntelliRig ships.
- 2026-11-30 The copyright line is "The IntelliRig Authors"; contributors keep
  their copyright and license it under the DCO.
- 2026-11-30 Contributions are certified by the Developer Certificate of
  Origin 1.1: a `Signed-off-by:` line naming the committer. On commits the
  founder tells the agent to make, the agent adds the founder's sign-off.
- 2026-11-30 The code of conduct is the Contributor Covenant 2.1. Its
  reporting contact is decided by the founder before IntelliRig is published,
  and is held by a deferral until then.
- 2026-11-30 Vulnerabilities are reported through GitHub's private
  vulnerability reporting, turned on when the repository is public; until
  then a deferral holds it.
- 2026-11-30 A file whose format has comments carries an SPDX header:
  `# Copyright The IntelliRig Authors` and
  `# SPDX-License-Identifier: Apache-2.0` (95 Python files and the hook
  scripts). Markdown that starts with frontmatter, JSON, and templates that
  become a project's own documents carry none; they are covered by `LICENSE`
  and `NOTICE`, which the installer copies beside them. Article 10's wording
  is changed to say so, before it is ratified.
- 2026-11-30 The sign-off and waiver checks are switches in config, off by
  default: a project that installs IntelliRig chooses its own contribution
  policy (Article 8). This repository turns both on.
- 2026-11-30 The canonical texts (the Apache License 2.0, the Contributor
  Covenant 2.1) are taken from their publishers' sites at implementation,
  never written from memory, and a test pins each file's hash.

## Do-not-repeat lookup

```
python -m rig.causal_graph --query-files install.py update.py product.json core/hooks/pre-commit core/hooks/fast-gates.txt core/rig/gates.py core/rig/config.py core/surface.example.json rig/surface.json tests/test_self_hosted.py tests/test_bootstrap.py CONTRIBUTING.md README.md rig/constitution.md

install.py:
  [OPEN ] D-H-4-2 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-4 blocked_by:owner cat:fix_tested (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: Teams: join, regen, and harness changes kept apart from product changes
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member
  [ENTRY] 2026-11-29 owner: The rig command
  [ENTRY] 2026-11-29 incident: A plan named in prose is not closed, and the lint now says so
  [ENTRY] 2026-11-29 owner: Memory is never kept only where an agent can purge it
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source
  [ENTRY] 2026-11-29 incident: What the first real bootstrap showed
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness
  [ENTRY] 2026-11-29 owner: A constitution, for this repository and for every project that bootstraps
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice
  [ENTRY] 2026-11-30 audit: The installer dates its records in UTC, and knows a rule it promoted under either guard entry
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent
update.py:
  [OPEN ] D-H-4-2 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-3 blocked_by:owner cat:decision (declared 2026-11-30)
  [OPEN ] D-H-4-8 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness
  [ENTRY] 2026-11-29 incident: An update does not mistake a document class for a change to the document
  [ENTRY] 2026-11-30 audit: The installer dates its records in UTC, and knows a rule it promoted under either guard entry
  [ENTRY] 2026-11-30 owner: An update names shipped rules that resemble a local one, for the owner to decide
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it
product.json:
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
core/hooks/pre-commit:
  [OPEN ] D-H-4-28 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
core/hooks/fast-gates.txt:
  [OPEN ] D-H-5-1 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-29 owner: Leased enforcers: gates from an outside authority, under a recorded delegation
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
core/rig/gates.py:
  [OPEN ] D-H-4-13 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-30 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-5-1 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
core/rig/config.py:
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
core/surface.example.json: none (no entry, open deferral or rule has touched this file)
rig/surface.json:
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 incident: join registers the servers in this repository, and status says what would
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
tests/test_self_hosted.py:
  [ENTRY] 2026-11-30 incident: H-6: The status page reads a sharded release run as its shards, and the rule from its second occurrence
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [RULE ] look-up-a-record-by-the-name-its-writer-gave-it (2 strikes, test): Code that reads a record finds its entries under the names the writer gave them, worked out with the writer's own function; a name taken from config or memory finds nothing, or finds an old record
tests/test_bootstrap.py:
  [ENTRY] 2026-11-29 audit: A project with history can be bootstrapped in one commit
CONTRIBUTING.md:
  [ENTRY] 2026-11-29 owner: A project can offer its rules back
README.md: none (no entry, open deferral or rule has touched this file)
rig/constitution.md:
  [ENTRY] 2026-11-29 owner: A constitution, for this repository and for every project that bootstraps
  [ENTRY] 2026-11-29 owner: Ratifying removes the draft note
```

The other shipped Python files receive only the two header lines; the open
deferrals on them are listed under "Deferrals on the path".

"An installed harness can be brought up to a newer source" means a project
already bootstrapped gets the license files and the commit-msg hook from
`update.py`, not only a new install. "A policy choice made at bootstrap is
applied by the install" is why the new switches are off unless chosen. "H-5"
is why the new gate judges by the committed config. The rule
`look-up-a-record-by-the-name-its-writer-gave-it` applies to the run log: the
new gate's records are read back under the label it writes. Rules carried
into the forbidden actions: `measure-tests-the-words-of-the-claim`,
`read-back-what-a-tool-wrote`, `never-test-a-tool-against-a-real-record`,
`never-bypass-a-gate`, `commit-only-the-work-units-files`.

## Deferrals on the path

The headers put every shipped Python file on this unit's path, so 22
deferrals are eligible and the pickup duty owes 3. D-H-4-30 is taken above.
The owner's approval of this plan is the ruling on each `leave` below: each
is on a file this unit touches only with the two header lines, or in a way
the deferral is not about.

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-1 | fix_visual | leave (owner) | the story page's time axis; header only |
| D-H-4-2 | harness | leave (owner) | adding a pack to an installed project; the install and update changes here are the license and hook |
| D-H-4-4 | fix_tested | leave (owner) | the installer's agent default; not the license copy |
| D-H-4-5 | fix_tested | leave (owner) | two sweeps on one day; header only |
| D-H-4-6 | fix_tested | leave (owner) | deferred amendments; header only |
| D-H-4-8 | harness | leave (owner) | rule resemblance on update; not the license copy |
| D-H-4-9 | harness | leave (owner) | the memory-folder guard in Codex and Cursor; header only |
| D-H-4-10 | dependency | leave (owner) | the currency report without a container; header only |
| D-H-4-11 | harness | leave (owner) | shell writes to harness files; header only |
| D-H-4-12 | fix_tested | leave (owner) | choosing among open plans; header only |
| D-H-4-13 | harness | leave (owner) | a commit message naming its unit; this unit's commit-msg gate checks the sign-off and the waiver, and makes that check a later one-line addition |
| D-H-4-14 | harness | leave (owner) | leased enforcers' signatures; header only |
| D-H-4-15 | harness | leave (owner) | bench depth; header only |
| D-H-4-16 | harness | leave (owner) | recalled rules written into a plan; header only |
| D-H-4-17 | harness | leave (owner) | the memory index; header only |
| D-H-4-19 | harness | leave (owner) | a query server for scores; header only |
| D-H-4-20 | harness | leave (owner) | reporting a strike upstream; header only |
| D-H-4-21 | harness | leave (owner) | approvals proven outside Claude Code; header only |
| D-H-4-22 | harness | leave (owner) | Cursor's undocumented tool input; header only |
| D-H-4-28 | harness | leave (owner) | the supply-chain pack on the hook's path; the pre-commit shim gets only its header |
| D-H-5-1 | harness | leave (owner) | the gates manifest read from the working copy; not changed here |

## Forbidden actions

- Do not write the Apache License, the Contributor Covenant or the DCO from memory; take each from its publisher and read it back: `read-back-what-a-tool-wrote`
- Do not report a file as licensed unless a test checks it carries the identifier, or is covered by the copied license: `measure-tests-the-words-of-the-claim`
- Do not put IntelliRig's license header into a template that becomes a project's own document: `measure-tests-the-words-of-the-claim`
- Do not turn the sign-off or waiver check on for projects that install IntelliRig; they choose: `measure-tests-the-words-of-the-claim`
- Do not add a sign-off to a commit the founder has not told the agent to make: `never-bypass-a-gate`
- Do not test the new gate against this repository's history; the tests build their own: `never-test-a-tool-against-a-real-record`
- Do not commit with a gate failing or waived, unless the owner waives it in words: `never-bypass-a-gate`
- Do not stage a file another session is working on: `commit-only-the-work-units-files`

## A: The license

- `LICENSE`: the Apache License 2.0, the text from apache.org, read back.
- `NOTICE`: "IntelliRig" and "Copyright The IntelliRig Authors", and a line
  that the files installed under `rig/tools/` and `.githooks/` come from
  IntelliRig under the Apache License 2.0.
- The header, two comment lines, in every shipped Python file and hook
  script, after any shebang and before the docstring.
- `product.json`: `LICENSE` and `NOTICE` in `shipped`.
- `install.py` copies `LICENSE` and `NOTICE` into `rig/tools/`; `update.py`
  brings them to an installed project.
- `README.md`: a License section.

Tests: `tests/test_self_hosted.py`, every shipped `.py` file and hook script
carries the identifier, and `LICENSE` is the Apache License 2.0 by a pinned
hash; `tests/test_bootstrap.py`, an install and an update leave `LICENSE`
and `NOTICE` in `rig/tools/`, and no template the installer renders carries
the header.

## B: The commit-msg gate: sign-off and waiver

`core/rig/commit_msg.py`, a gate run by a new `core/hooks/commit-msg` shim
with the message file:

- With config `commit_msg.sign_off` on, the message must carry
  `Signed-off-by: <name> <email>` naming the committer
  (`git var GIT_COMMITTER_IDENT`). The failure says how: `git commit -s`.
- With config `commit_msg.waiver_words` on, a commit made with the plan
  gate's waiver variable set must carry a `Waived-by:` line with the owner's
  words. The failure quotes the form.
- It judges by the committed config (H-5), records one line in the run log
  under the label `commit-msg`, and fails closed when the config cannot be
  read.
- Both switches default to off. `rig.config.json` here turns both on, in its
  own commit after the gate exists.
- The hook is declared in `core/surface.example.json` and `rig/surface.json`;
  `install.py` and `update.py` install it with the pre-commit shim.

Tests: `core/tests/test_commit_msg.py`, in a temporary repository with the
hooks: a message without the sign-off is refused when the switch is on and
passes when it is off; a sign-off naming someone else is refused; a waived
commit without `Waived-by:` is refused and with it passes; an unreadable
config refuses. `tests/test_bootstrap.py`: the hook is installed, and off.

## C: The community files and the constitution's text

- `CODE_OF_CONDUCT.md`: the Contributor Covenant 2.1, from its publisher,
  read back. The contact is marked as not set, naming D-H-9-1.
- `SECURITY.md`: report through GitHub's private vulnerability reporting
  ("Report a vulnerability" on the Security tab), never in a public issue;
  until the repository is public, the channel is not open (D-H-9-2). Which
  versions are supported, and that fixes are disclosed with an advisory.
- `CONTRIBUTING.md`: the DCO, what `Signed-off-by` certifies, `git commit -s`,
  and that work an agent wrote is disclosed with `Co-Authored-By`.
- `product.json`: `CODE_OF_CONDUCT.md` and `SECURITY.md` in `guides`.
- `rig/constitution.md`, still a draft: Article 10 says each file carries the
  identifier where its format allows one, and the rest is covered by the
  license copied beside it; the `Held by` lines of Articles 6, 10, 11, 12,
  15 and 16 name what now holds them, and their judgment notes name what
  still does not (D-H-9-1, D-H-9-2).

## D: Closing

Commits, each shown before it is made, each carrying the founder's sign-off:
A; B; the config switch turning both checks on here; C with the closing
entry, resolving D-H-4-30 and declaring D-H-9-1 and D-H-9-2; the records
commit with this plan's verdicts and H-9's score. The founder then reviews
the constitution and ratifies it.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | the tests listed under A | pass; the identifier and license-copy cases fail before A | tests/test_self_hosted.py, test_bootstrap.py, test_update.py: the license, identifier and license-copy cases fail before A and pass after; full suite 622 passed; committed in 779d0c9 |
| A2 | auto | PASS | n/a | the tests listed under B | pass; the missing sign-off and missing waiver cases fail before B | core/tests/test_commit_msg.py 5 passed (missing sign-off, sign-off naming another, missing waiver words, both off by default, committed config decides, a real refused commit); the module did not exist before B; full suite 629 passed; committed in 0431b90 |
| A3 | auto | PASS | n/a | the release run at the closing commit | every gate, all four shards and the guard lint pass | release run at 0431b90: 12 level-1 gates, tests [1/4]-[4/4] and guard lint all ok; two earlier attempts at that commit were refused by the registry (see the entry, D-H-9-3) |
| L1 | local | PASS | this repository | after the config commit: a commit message without `Signed-off-by`, tried with `git commit` on a scratch branch and then deleted | refused by the commit-msg gate, which names `git commit -s`; the run log has a `commit-msg` record | after 0431b90, on a scratch branch since deleted: git commit --allow-empty without a sign-off was refused by the commit-msg gate naming git commit -s; run log: commit-msg fail at 2026-12-01T00:58:00Z; no commit was made |
| L2 | local | FAIL | this repository | `python core/rig constitution` after the closing commit | Articles 10, 11 and 16 no longer kept by people alone; 15 and 16 name D-H-9-1 and D-H-9-2; the check passes | rig constitution after 0431b90: Articles 10 and 11 enforced; 15 and 16 name D-H-9-2 and D-H-9-1; check passes; but Article 16 is still kept by people: its test citation was dropped because the test checks the document's text, not conduct. Not met as written |
| L3 | local | PASS | this repository | `LICENSE` and `CODE_OF_CONDUCT.md` read back against their publishers' texts | identical apart from the contact marked as not set | LICENSE sha256 cfc7749b...3d30, the apache.org text read back whole; CODE_OF_CONDUCT.md differs from contributor-covenant.org v2.1 only on line 40, the contact (D-H-9-1); both pinned by tests in tests/test_self_hosted.py |

## Post-implementation audit

Before the closing commit: the do-not-repeat lookup again on every changed
file; run the full suite; read back `LICENSE`, `NOTICE`,
`CODE_OF_CONDUCT.md` and `SECURITY.md` as written; confirm `git status`
shows nothing of another session's. The record goes in the closing
change-log entry.

## Release runbook

Publishing IntelliRig is not part of this unit. Before it is published, the
founder:

1. names the code of conduct's reporting contact (D-H-9-1);
2. turns on private vulnerability reporting in the repository's settings once
   it is public (D-H-9-2);
3. ratifies the constitution: `python core/rig constitution --ratify --reason "<why>"`.

## Rollout: NONE

## Deliberately not built

- **A header in Markdown and JSON files.** Rules and documents start with
  frontmatter, and JSON has no comments; `LICENSE` and `NOTICE` copied beside
  them cover them, and Article 10 says so.
- **A dependency-license check in the supply-chain sweep.** Article 10 says
  nothing shipped depends on code whose license cannot be combined with it;
  IntelliRig's runtime needs only PyYAML (MIT). A check is for when the
  dependencies grow.
- **The commit-msg gate on the status page.** It is recorded in the run log;
  showing it on the page is a later change to `status.py`.
- **A commit message naming its unit** (D-H-4-13), left above.

## Deferred

- [D-H-9-1 blocked_by:owner cat:decision files:CODE_OF_CONDUCT.md] The code of conduct names no reporting contact; the founder decides it before IntelliRig is published.
- [D-H-9-2 blocked_by:owner cat:close files:SECURITY.md] Private vulnerability reporting is not open until the repository is public and the founder turns it on in its settings.

## Appendix: decision history

- MIT OR Apache-2.0 was weighed for compatibility with GPLv2-only projects;
  the founder chose Apache-2.0 for its patent grant and its use across Linux
  Foundation projects.
- A CLA was set aside for the DCO: lighter for contributors, and the norm in
  Linux Foundation projects.
- Contributor Covenant 3.0 (July 2025) was set aside for 2.1, the version most
  projects use.
