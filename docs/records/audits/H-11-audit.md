---
librarian:
  class: record
  as_of: "2026-12-04"
---
# H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree: audit

**Date:** 2026-12-03
**Scope:** The rename of `core/rig` to `core/intellirig` and the packs into it;
the wheel (`pyproject.toml`, `setup.py`); `rig init`, `rig join`, `rig guard`,
`rig update` (migration from the copied layout) as package commands; the
requirement declared per ecosystem; the hooks written into `.git/hooks`; the
guard registry at `rig/guard-rules.json`; Amendments 1 and 2; every document
that described the copied layout.
**Verdict:** 6 findings fixed in this change, 1 open as a deferral. Manual
rows M1, M2 and M4 await the owner.

## Pass 0: freshness and lookups

### Store freshness, before any query

```
rig-graph check_freshness -> status=broken generation=code-stale
  drift: SERVER CODE OUTDATED: __init__.py, ... changed since this server started -- restart the server
  canary: ok=false reason="server code outdated"
```

The running rig-graph server was started from the code before the rename, so
it refuses to answer, as designed: a stale process would rewrite the store to
its old view. It was not used. The lookup below ran from the source with the
command line, which reads the records `rig regen` wrote. The server is
restarted when the session is.

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| rig-graph | code-stale, refused; not used | freshness only | restart after this unit |
| `python core/intellirig causal_graph --query-files` | ran | do-not-repeat lookup at plan time and at code complete | |
| research agents (packaging, enterprise distribution, agent hook contracts), 2026-12-02 | read | the plan's decisions; sources in the plan's appendix | |

### Do-not-repeat lookup: the unit's main files, at code complete

```
python core/intellirig causal_graph --query-files core/intellirig/init.py core/intellirig/update.py
  core/intellirig/join.py core/intellirig/guard.py core/intellirig/githooks.py core/intellirig/registry.py
  core/intellirig/separation.py core/intellirig/plan_gate.py core/intellirig/verify.py core/intellirig/config.py
  adapters/claude-code/rig_guard.py adapters/claude-code/guard-rules.json product.json README.md BOOTSTRAP.md
```

Open deferrals returned, each with its disposition:

| deferral | file | disposition |
|---|---|---|
| D-H-4-2 | init.py (as install.py), update.py | taken and resolved: `rig update --add-pack` (A10) |
| D-H-9-3 | registry.py | taken and resolved by Amendment 2 (A15, A16) |
| D-H-4-28 | (sweep) | taken and resolved: the pack is found as `intellirig.packs.supply_chain` (A9) |
| D-H-10-1, D-H-10-3, D-H-10-4, D-H-10-7, D-H-10-8, D-H-10-9 | sealing | left by the owner (plan: deliberately not built) |
| D-H-4-3, D-H-4-4, D-H-4-6, D-H-4-8, D-H-4-12, D-H-10-2 | update, init, plan_gate | left by the owner in the approval |
| D-H-4-24 | guard-rules.json | a decision; unchanged |
| D-H-10-5 | product.json | needs consent to publish; unchanged |

`core/intellirig/guard.py` and `githooks.py` are new and have no history.
History follows the moved files (Amendment 1): the query on `plan_gate.py`
returns D-H-4-12, D-H-4-6 and D-H-10-2 marked `(as core/rig/plan_gate.py)` (A14).

| rule | applied how |
|---|---|
| `never-bypass-a-gate` | No hook skipped. Bypass strings in test data were written with the editor, never through the shell |
| `harness-surface-is-declared` | The new hooks location, the registry path and the requirement files are declared in the surface and in separation's harness set |
| `plan-approved-before-code` | Code changed only after the approval and each amendment ruling were recorded |
| `no-outward-publish-without-asking` | The wheel was built locally only; nothing published (D-H-11-1) |
| `read-back-what-a-tool-wrote` | Every `rig init`, `rig update` and migration test reads the tree back and checks each written file (A4) |

## What goes into a project, checked

- **A4.** For every file `rig init` and `rig update` write, in the Python,
  Node, Go and requirement-ecosystem tests and in migration: no code suffix,
  no shebang, no executable bit, and every path on the decision 4 list
  (`tests/test_bootstrap.py::executables`, used by the init, update and
  migration tests).
- **The wheel against `product.json`.** `tests/test_package.py` A1 lists the
  wheel: `intellirig/` (the source, the packs inside it) and, under
  `intellirig/_shipped/`, only paths `product.json` lists as shipped; `LICENSE`
  and `NOTICE` present; console scripts `rig` and `intellirig`.
- **A5.** With the installed package made read-only, a full cycle (plan,
  approve, regen, compiler, scorecard, `sweep --ready`, status, commit) leaves
  the venv's snapshot unchanged and every artifact in the project's tree.

## The standard passes

| pass | applies? | result |
|---|---|---|
| Names consistent across layers | yes | `rig <tool>`, `python -m intellirig <tool>` and, here, `python core/intellirig <tool>` name the same modules; A2's grep finds `rig/tools` only in the migration code, the legacy finder of the Claude Code guard (old projects still run it by path), separation's legacy globs and the tests of those |
| Signatures match every call site | yes | `githooks.render`, `guard.prepare`, `init.write_keeping_endings` and `update`'s `record_shipped` call are each under test from every caller |
| Configuration declared everywhere | yes | `requires`, `registry.guard_rules` and the `{PYTHON}` / `{REPO}` server form are in `rig.config.example.json` and `spec/distribution.md` |
| No hardcoded thresholds or limits | yes | The registry path is read from config with a default |
| Data migration needed? | yes | `rig update` moves an old-layout project; refuses, changing nothing, when a copied file was changed or no source holds the commit it was set up from (A6) |
| Access and tenancy scoping | n/a | |
| Deletion and erasure paths cover the new data | yes | `rig leave` removes only the hooks carrying its mark |
| Lint and type checks | yes | guard lint: 15 entries, each naming a rule |

Full suite (`PYTHONPATH=core python -m pytest core adapters packs tests -q`):

```
3 failed, 834 passed, 231 warnings in 909.72s (0:15:09)
FAILED tests/test_self_hosted.py::test_every_commit_gate_passes_on_this_repository[compiler --check]
FAILED tests/test_self_hosted.py::test_every_commit_gate_passes_on_this_repository[plan_gate]
FAILED tests/test_self_hosted.py::test_its_own_rules_are_kept_apart_from_the_shipped_ones
```

That was the first run. On the final state, after Amendments 3 to 11 and the surface fix, run as the release runs it (plain `python -m pytest`, the machine's plugins loaded):

```
1 failed, 852 passed in 894.60s (0:14:54)
FAILED tests/test_self_hosted.py::test_every_commit_gate_passes_on_this_repository[plan_gate]
```

The plan gate waits on M2, the owner's row. In the first run, all three failures were expected before the close-out. The compiler and the kept-apart test
need the two new local rules and D-H-11-3 named in the change log, which this
unit's entry does. The plan gate waits on the manual rows M1, M2 and M4. The
warnings included an invalid escape, `\ `, in the hook template of
`githooks.py`. The rendered hook was right, since Python keeps an unknown
escape as written, but a later Python refuses it. It is now `\\ `, the rendered
hook is byte-identical, and the hook and package tests pass with
`-W error::DeprecationWarning` (32 passed).

Wheel built for the release: `intellirig-0.11.0-py3-none-any.whl`, sha256
`541435e9c0d8788e6f3020173986b1360eedbd1c23bf6dba13c418268018fdec`.

The owner's own wheel build showed setuptools' deprecation of `project.license`
as a table and of the licence classifier (unsupported from 2027-02-18).
`pyproject.toml` now gives `license = "Apache-2.0"` and `license-files`
(LICENSE and NOTICE, now also in the wheel's `dist-info/licenses/`), and requires
setuptools 77. With the owner's agreement, this machine's Python was upgraded
to setuptools 84.2.1 and packaging 24.2 so the offline package tests can build
it. The rebuild prints no warning, and the package and self-hosted tests pass,
apart from the plan gate waiting on M2.

### Amendment 3, after the first live run of the bootstrap skill

The owner ran the skill on a Next.js project (BlueSky). The agent offered a wheel folder, did not collect it, and came back for it later. The cause was in `--inspect`, not the agent: the folder was a `note` inside the requirement question, with no default. `find_links` is now its own question, asked right after the requirement, with the folder of the wheel the running package was installed from as its default (`installed_from`, reading pip's `direct_url.json` and opening no connection: the registry gate refused a first version that imported `urllib.request`). Tests: `test_init_knows_where_the_running_package_was_installed_from` (index, wheel, editable source, remote URL), the inspect test from source, and A17 through a real wheel install. Bootstrap tests 53 passed, package tests 10 passed.

### Amendment 4, from the same run

The bootstrap installed cleanly, and then the session guard refused every call: the agent's hook ran `rig guard claude-code`, and the `rig` on PATH was the personal launcher that `python core/intellirig join` installs in `~/.local/bin` for IntelliRig's own clone. In a package project it finds no tools in the tree and stops. The guard failed closed as designed, and the agent did not work around it. The package tests had stripped every other `rig` from PATH, so they could not see the collision. `command.py` no longer installs a launcher. It removes one carrying the mark (`retire`) and says which `rig` the shell finds (`found`: this version, another version, another program, none). `join` does both. Tests: `core/tests/test_command.py` (6) and A18 in the clone test of `tests/test_package.py`, which now joins with a marked launcher present. Core, bootstrap and self-hosted tests: 472 passed, with registry (stale until regen) and plan gate (M2) failing as expected.

The next try showed a gap in that report. The owner ran `rig join` with the project's environment active, so the `rig` it found was the environment's own, and it reported this version. The agent, started from VS Code, had no such environment and found no `rig`. When the `rig` found is the active environment's own, `join` now says that an agent started anywhere else will not see it, and gives the `uv tool install` line. The clone test asserts it.

### Amendment 5, from the same run

With the old launcher gone, the agent in VS Code still found no `rig`: it was installed in the project's virtual environment, as the README's quick start and the skill said, and an editor-started agent never sees that environment. `uv tool install` fixed it. The install for the person is now the one the documents lead with (README quick start, BOOTSTRAP's install step, joining and test-project sections, the skill's first step, `spec/distribution.md`). The text `rig init` writes (the Development setup section in each of the five cases, the harness section, the agents' fallback message) gives `uv tool install intellirig==<version>` first and names the project's own requirement install for CI and containers. Tests: `test_every_member_is_told_to_install_rig_for_their_user_whatever_pins_it` (5 cases) and `test_the_skill_and_the_quick_start_lead_with_the_install_for_the_user` (A19).

### Amendment 6, and a confusion it showed

`pyproject.toml` now carries `readme` (Markdown), keywords, classifiers and `[project.urls]`; the wheel's METADATA has them (A20, `test_the_wheel_carries_what_its_index_page_shows`). Reading the README as an index page would show it turned up two faults. Its opening block still told a person to install into the project's dev environment, against Amendment 5. And the README, BOOTSTRAP and the skill gave `uv tool install intellirig` as if it worked today, though nothing is published: the owner asked why they were told to run it. Each now says that until IntelliRig is on PyPI the line needs `--find-links <folder of wheels>`, and the skill tells the agent to ask for the folder.

### Amendment 7: the precondition rule ships

The owner ruled that an instruction waits until the person has met its preconditions, and that every project receives the rule. It was first written in `rules/local/`. The session guard refused a note in the agent's own memory folder, rightly: what is worth remembering goes in the repository. It now ships as `rules/practice/state-the-precondition-with-the-instruction.md` in the adopted form. Its relation first named `check-the-environment-the-person-runs`, a rule of this repository's own that projects do not receive, and now names the shipped `required-tool-unavailable-halt`. A test pins that a shipped rule relates only to shipped rules. Shipped rules: 74 (49 practice). The README's count of this repository's own rules was also stale (six, when there were seven before this unit and eight for a moment) and now reads seven. Tests: `test_a_rule_this_repository_ships_is_in_the_adopted_form` and the wheel's contents (A21).

### A break found by the full suite

Amendment 5 changed the agents' fallback message in the three hook templates and not in the three `surface.fragment.json` files, which declare the same command exactly. A project set up from that wheel would have had an undeclared hook command, and its guard, failing closed, would have denied every call. The targeted tests run after the change did not include the adapter suites. The full suite did: 236 failed. The fragments now match. `test_every_command_an_agent_template_registers_is_on_its_declared_surface` checks it directly. The owner was told not to use the wheel built in between. While checking the new test, a command meant only to run it also stashed the corrected fragment: no other change was touched, the 51 staged moves stayed staged, and the file was restored from the stash, checked, and the stash dropped.

### Amendments 8 and 9: every rig tool, run in a project set up from the package

The owner's BlueSky status page showed eight components as "Missing" (Amendment 8). The owner then asked for every command to be checked. Every tool and its read-only options were run in a project set up from a wheel of the current source, from its root and from a subfolder (`rig help` lists them; a script ran about 80 invocations). Faults: the status page looked for a tool's file only in the project's tree; `mcp_stdio` did not fill in `{PYTHON}`, so `rig mcp_health`, a release gate, could start neither server; `rig <tool> --help` ran tools with no options parser, and `rig leave --help` removed the clone's git hooks (older than this unit); `rig update` looked for the project only in the current folder (Amendment 9). Checked and not faults: `pins` and `currency` refuse until the first `pins --add` writes `rig/scanner-pins.json`, as the pack's README says; the other non-zero exits were refusals a new project should give (no plan named, no entries to score, nothing swept, a harness already set up). Tests: the stack test reads the components and finds none "Missing" (A22); `test_the_servers_start_help_runs_nothing_and_update_finds_the_project_from_a_subfolder` (A23). Writing the `--help` fix, a heredoc turned `\n` into a line break a third time; the strike is on `write-escapes-with-the-file-tool-not-a-heredoc`.

The test runs here also showed that this machine's pytest failed to start: the `pytest-vcr` and `pytest-recording` plugins load vcrpy 4.2.1, which breaks on urllib3 2.2.1. The owner had `pytest-vcr` removed; nothing in IntelliRig uses either plugin. With them gone pytest started with `pytest-benchmark` loaded, which writes an empty `.benchmarks` folder at the root on every run, and the layout test failed on it (the full suite: 2 failed, 850 passed; the other was the plan gate, waiting on M2). Shown by a run that made the folder and one with `-p no:benchmark` that did not. Amendment 10 makes it scratch: the layout test ignores it and `.gitignore` names it (A24).

### Amendment 11: the README's setup section on update

The owner refreshed BlueSky with `rig update`. A first run used an older 0.11.0 left in BlueSky's own `.venv`, active in that shell, and added nothing; it was discarded, the `.venv` removed (its Python was held by the agent session's MCP servers until that session closed) and `rig join` rerun. The second run, with the per-user `rig`, added the precondition rule and refreshed the hook message and `CLAUDE.md`, both of which point at the README's Development setup section. That section kept the earlier wheel's text: for a project whose requirement is declared in `README.md` or `CONTRIBUTING.md`, `requirement_edits` returns nothing once the section exists, so the update's branch that replaced it never ran. The update now replaces the section, keeping the rest of the file. Test: `test_the_readme_setup_section_takes_the_current_text_and_the_rest_is_kept` (A25). The owner chose to hold BlueSky's update until this ships. With the rebuilt wheel the update refreshed the section, and the owner committed it as BlueSky's H-2 through its gates.

### M2: a fresh machine

The owner ran M2 in Windows Sandbox, a fresh Windows with nothing of theirs: Git, uv and Claude Code installed there, BlueSky cloned from a `git bundle`, the wheel read from a read-only mapped folder and its hash checked. Before `rig` was installed every agent tool call was refused with the install message, and the agent stopped and told the owner. After `uv tool install` (uv fetched CPython 3.15.2, a third interpreter version for the package) and `rig join`, the tool calls ran and a signed-off commit passed BlueSky's 14 level-1 gates. One finding: the `--find-links` folder written into a project's setup section is the folder on the machine it was set up on, so a teammate whose wheel is elsewhere edits the command. It ends when the package is published (D-H-11-1), and the agent in the sandbox saw it on its own.

### Amendment 12: the release run refused the first commit

The first `git commit` of this unit ran level 2: every level-1 gate passed, and test shards 2 and 3 failed in `tests/test_package.py` with "No such file or directory: core\intellirig.egg-info\SOURCES.txt". The release runs the suite in four shards at once; each shard holding package tests built the wheel in the repository, which writes `build/` and `core/intellirig.egg-info/` there, and deleted both when done, so one shard removed what another was building in. Every full-suite run during the unit was one process, so none showed it: the verification ran a different command from the one that judges the commit. The `wheel` fixture now copies the source to its own temporary folder and builds there. Verified with `rig gates` with the change log staged, the release run itself (A26).

A correction to the Amendment 10 note above: the release run sets `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` (`rig.config.json`, `release.level2`), so neither the broken `vcr` plugins nor `.benchmarks` could have failed it. Both affected plain `pytest` runs only, as people run it by hand; the agent told the owner otherwise before reading the release command.

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `rig update` re-hashed into `rig/records/shipped.json` the shipped rules and templates it had kept because the project changed them. The next update would have taken the project's edit for IntelliRig's text and overwritten it: a project's strike or ruling lost | high: silent loss of what a project produced, against Article 18 | Fixed: kept files are left out of `record_shipped`. Test: the re-run dry run reports 0 updated and the kept rule still kept |
| 2 | `rig init` rewrote a CRLF `pyproject.toml` with LF, so the one-line requirement edit showed as a whole-file change and separation counted it as product | medium: the bootstrap commit refused on Windows checkouts | Fixed: `write_keeping_endings`. Test: the requirement-ecosystem case with CRLF |
| 3 | The plan gate refused the bootstrap commit of a project with history and plans enforced, because the requirement edit in `pyproject.toml` looked like code | medium: bootstrapping such a project needed a waiver | Fixed: a requirement-only change to a requirement file is accepted like the other bootstrap files |
| 4 | `rig update --add-pack` with a commit failed on the registry (the committed config lacked the pack) and on separation (`rig/supply-chain.json` counted as product) | medium: D-H-4-2 not usable | Fixed: the registry reads pack files from the gates manifest; `PACK_SETTINGS` is harness |
| 5 | The hook's fallback to `rig` on PATH ran whatever answered to `rig`; a stale personal launcher ran old code | medium: gates judged by a different program | Fixed: the fallback runs only a `rig` whose `--version` starts with `intellirig ` |
| 6 | `guard lint` failed in a project that uses no agent and so has no registry | low | Fixed: no registry, nothing to check, exit 0 |
| 7 | Two checks of the guard can each refuse the other's only repair | medium: found while building; recorded as the local rule `a-change-the-guard-judges-by-leaves-every-repair-open` | Deferred: D-H-11-3 |

Findings: 6 fixed in this change, 1 deferred.

## What surprised us

- **Git Bash heredocs turned `\n` inside Python strings into real newlines,**
  twice, breaking test files. That is the second occurrence of its shape, so
  it is now the local rule `write-escapes-with-the-file-tool-not-a-heredoc`,
  with a guard check deferred (D-H-11-4).
- **The first serious bug was in the very promise this unit makes.** Article
  18 says what a project produces stays with it; finding 1 would have broken
  that on the second update. It was found by a test that runs update twice,
  not by reading the code.
- **H-5's semantics shape every migration.** A commit that changes `requires`
  passes, and the next one needs the new version. A8 tests exactly that.
- **NOTICE still described `rig/tools/`.** A2's grep found it at audit; it now
  describes the package and the data files `rig init` writes.
