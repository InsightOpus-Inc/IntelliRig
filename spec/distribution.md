# Distribution: the package, and what stays with the project

Status: implemented in H-11 (`core/intellirig/init.py`, `join.py`,
`githooks.py`, `guard.py`, `requirement.py`, `update.py`, `shipped.py`;
`pyproject.toml` and `setup.py` at the root). Publishing to a public index is
not done yet (D-H-11-1).

IntelliRig reaches a project the way any development tool does: as a
package the project requires. Two rules, both in the constitution (Article
18), decide where everything goes.

1. **No executable file from IntelliRig goes into a project's tree.** A coding
   agent can edit any file in the tree it works in, and a commit carries the
   edit to the whole team. Code that judges the agent does not belong there.
2. **What a project produces stays in its tree, committed and shared.** Its
   rules, rulings, plans, logs and records are the point of the harness. The
   package is machinery and holds no state.

## The package

| | |
|---|---|
| Distribution | `intellirig`, a pure-Python wheel; Python 3.10 or later; depends on `PyYAML>=6.0` only |
| Commands | `rig`, and `intellirig` as an alias; `python -m intellirig <tool>` is the same |
| Import package | `intellirig` (the packs are inside it: `intellirig.packs.supply_chain`) |
| Shipped data | rules, templates, the agents' example settings and guard code, the surface fragments, `LICENSE` and `NOTICE`, under `intellirig/_shipped/`. `setup.py` copies them from the paths `product.json` lists as shipped |
| Runs at install | nothing. A wheel runs no code when it is installed; only `rig join` changes a clone |

The version is `intellirig.__version__`. A project names the version it
requires in `rig.config.json`:

```json
"requires": ["intellirig==0.11.0"]
```

`requires` is a list: the IntelliRig requirement (a PEP 440 specifier) beside
any machine checks the project declares. The running package checks it
whenever it reads the configuration. On a mismatch the gates, the session
guard and the MCP servers all stop, with the command that installs the
version required. A commit that changes the requirement is judged by the
configuration before it, so the team moves to a new version in one commit;
from the next commit on, each member needs it installed.

## What goes into the project's tree

`rig init` writes these, and only these. Each is data. A test checks every
file `rig init` writes for a code suffix, a shebang and the executable bit.

| What | Path |
|---|---|
| Configuration | `rig.config.json` (with the seed lock), `rig/surface.json`, `rig/supply-chain.json` (with the pack), `rig/guard-rules.json` (the project's own guard entries, with an agent) |
| The gates manifest: a list of commands | `.githooks/fast-gates.txt` |
| Seeds, as published (CC0 1.0): rules, templates, guard entries | `rig/seeds/intellirig/`, never edited; the project's choices about them in `rig/seed-choices.json` |
| The project's rules: overlays of seed rules, and its own | `rig/rules/<name>.md` (an overlay, `extends: intellirig/<name>@<version>`), `rig/rules/local/` |
| The constitution | `rig/constitution.md`, from the seed template, or the bare form with no templates |
| The two logs | `docs/history/change-log.md`, `docs/history/harness-log.md` |
| Plans | `docs/records/plans/` |
| Generated records | `rig/records/` (the causal graph, the registry, the rule manifest) |
| The bootstrap record | `rig/BOOTSTRAP-RECORD.md` |
| Agent settings: command lines only | `.claude/settings.json`, `.codex/hooks.json`, `.cursor/hooks.json` |
| The requirement | one line in `pyproject.toml`, `requirements-dev.txt` or `mise.toml`, or a "Development setup" section in the README |
| Instructions for the agent | a section in `AGENTS.md` and `CLAUDE.md` |
| Git's bookkeeping | lines in `.gitignore` and `.gitattributes` |

What the project produces afterwards stays in the same places: rulings
(`rig/records/rulings.json`), ratifications, audits and scorecards
(`docs/records/`), the librarian's catalogue and topics, probes and
enforcers' delegations (`rig/probes/`, `rig/enforcers/`). All of it is
committed.

Local to one clone, and never committed: `rig/reports/` (run logs, the
guard's trace, the status page), `.mcp.json` and `.cursor/mcp.json` (absolute
paths of this machine), and the git hooks.

Seeds are copied whole, never reconciled file by file (H-12): `rig seeds
update` replaces `rig/seeds/intellirig/` with the chosen groups of the new
version, and what the project recorded about a seed lives in its own files,
which no update changes.

## What runs, and from where

| What | Committed in the project | Runs |
|---|---|---|
| The commit gates | `.githooks/fast-gates.txt`: the commands | `.git/hooks/pre-commit`, written by `rig join`: it runs the package with the absolute path of the interpreter that has it, then an IntelliRig `rig` on PATH, and otherwise refuses the commit with the install instruction |
| The commit-message gate | nothing | `.git/hooks/commit-msg`, written by `rig join` likewise |
| The session guard | the agent's settings: `rig guard <agent>` | the package. When `rig` is not found, the Claude Code command exits 2 with the install instruction, and `onFailure: "block"` refuses the call; Codex and Cursor are registered to fail closed as their hook contracts allow |
| The guard's registry | `rig/guard-rules.json` | read by the package |
| The MCP servers | `mcp_servers` in `rig.config.json`: `{PYTHON} -m intellirig.graph_server {REPO}` | `rig join` writes each agent's registration for this machine |

`rig join` never sets `core.hooksPath`. It refuses to replace a hook it did
not write, and to run while `core.hooksPath` points somewhere it did not set;
an old `.githooks` setting from before the package is cleared. `rig leave`
removes only the hooks that carry its mark.

The git hooks name the interpreter by its absolute path, but an agent's hook
runs `rig` from the agent's own PATH. An agent started where the project's
environment is not active (an editor opened from the Start menu or the Dock,
say) finds no `rig`, or another one, and its guard refuses every call. Either
start the agent from a shell with the environment active, or install `rig`
for the user as well (`uv tool install intellirig==<version>`). `rig join`
says which `rig` the shell finds and what the agents will meet. It also removes
the personal `rig` launcher that joining a clone of IntelliRig installed before
H-11: in a project that uses the package, that launcher refuses every call.

## Declaring the requirement

`rig init` asks where the project keeps its development tools, and adds one
line there:

| The project has | The line goes in | Members install with |
|---|---|---|
| `pyproject.toml` | `[dependency-groups] dev` (PEP 735) | `uv sync`, or `pip install --group dev` (pip 25.1+) |
| `requirements*.txt`, or Python files | `requirements-dev.txt` | `pip install -r requirements-dev.txt` |
| `mise.toml` | `[tools] "pypi:intellirig"` | `mise install` |
| none of these | a "Development setup" section in the README | `uv tool install intellirig==<version>`, or `pipx` |

The integrity pin is the project's lockfile (`uv.lock`, or
`pip-compile --generate-hashes`): IntelliRig adds no hash scheme of its own.
A requirement-only change to one of these files counts as a harness change,
so it commits with the harness and not with the product.

## Where people install it from

1. **Every developer.** `uv tool install intellirig==<version>` (or `pipx`),
   once per machine, then `rig join` once per clone. This is the install the
   agents depend on: it puts `rig` in the person's own bin folder, where an
   agent started from any editor finds it. The project's requirement pins the
   version; a copy only in the project's environment is found only by a shell
   or an agent started with that environment active.
2. **A team behind a proxy.** The organisation's index mirrors `intellirig`
   (Artifactory, Nexus, CodeArtifact, Azure Artifacts, Google Artifact
   Registry). The project's lockfile pins the hashes.
3. **Air-gapped.** A folder of wheels (`intellirig` and `PyYAML`) on a share or
   removable drive, installed with `--no-index --find-links <folder>`. The
   share is where the wheels come from, never where the code runs from.
   `rig init` writes the folder into the requirement when the answers name
   one (`find_links`).
4. **A managed fleet.** Device management installs `intellirig` into an
   environment only an administrator can write (`/opt/intellirig`,
   `C:\Program Files\IntelliRig`, `/Library/Application Support/IntelliRig`),
   and managed settings point the agents' hooks at that absolute path. That
   is the step into sealed mode ([`sealed-mode.md`](sealed-mode.md)).
5. **CI.** Install the development requirements, then run the gates with
   level 2 forced:

   ```yaml
   # GitHub Actions
   - run: pip install -r requirements-dev.txt     # or: uv sync
   - run: RIG_FULL=1 rig gates
   ```

   ```yaml
   # GitLab CI
   script:
     - pip install -r requirements-dev.txt
     - RIG_FULL=1 rig gates
   ```

   ```yaml
   # Azure Pipelines
   - script: |
       pip install -r requirements-dev.txt
       RIG_FULL=1 rig gates
   ```

6. **Dev containers and images.** Install the development requirements when
   the image is built; run `rig join` in the container's post-create step.

Not supported, and why:

| | |
|---|---|
| Running the code from a network share | the share becomes a single writable copy that every machine trusts |
| A git submodule of IntelliRig | it puts IntelliRig's code back into the tree |
| Committed hook scripts (the husky pattern) | the same |
| Joining automatically at install | installing must run nothing; the person runs `rig join` |

## An older project

A project set up before 0.12.0 has its rules planted in `rig/rules/practice/`
and `rig/rules/craft/` (and, before H-11, IntelliRig's code copied into its
tree). `rig update` moves it, with the 0.12.0 migration (H-12, Amendment 5,
which reversed decision 11). A version that changes the layout ships a
migration (`core/intellirig/migrations/`). The update runs every migration
between the project's pinned version and the installed one, oldest first,
all planned before anything is written. A project without
`rig/records/shipped.json` can't tell its changes from IntelliRig's, so the
update stops and says how to set the project up again with `rig init`.

## This repository

IntelliRig's own clone runs the package from its source, in development mode:
`registry.tools_dir` is `core`, `rig join` points git at `core/hooks`, and
`python core/intellirig <tool>` runs a tool. The wheel is built with
`python -m pip wheel --no-deps -w dist .`; the package tests build it and
install it into temporary virtual environments. Installing the package into
the interpreter that runs this repository's gates is not supported: the gates
here judge the source being changed.

## Limits

In a project that is not sealed, the agent can still edit the installed
package where its environment is writable by the user, or the hooks in
`.git/hooks/`. Both are outside the tree, so the edit does not reach the
team, and the guard refuses the plain forms of both. Stopping it is sealed
mode.
