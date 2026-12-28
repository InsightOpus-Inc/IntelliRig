# Distribution: the package, and what stays with the project

Status: implemented in H-11 (`core/intellirig/init.py`, `join.py`,
`githooks.py`, `guard.py`, `requirement.py`, `update.py`, `shipped.py`;
`pyproject.toml` and `setup.py` at the root). Published to PyPI from 0.25.4
(H-31): `.github/workflows/publish.yml` builds the wheel, and only the wheel,
from a tag the owner pushes and approves, with PyPI's attestation and GitHub's
build provenance. From 0.25.6 (H-39) the package's Homepage and Documentation
links open the site, `https://intellirig.dev/` and its `/docs/`; Source,
Issues and Changelog stay on the repository. Since then: seeds (`seeds.py`, H-12), migrations
(`migrations/`, one per layout change), and, in H-20, personal mode, promotion,
removal, the CI check and the test-run log (`personal.py`, `promote.py`,
`remove.py`, `ci.py`, `workflow.py`, `test_runs.py`).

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
| Shipped data | the seeds (rules, templates, guard entries), the adapters (the agents' example settings and guard code, the surface fragments), the packs' example settings and surface fragments, the bootstrap skill, `core/hooks`, the two surface examples (`core/surface.example.json`, `core/surface.personal.json`), `prerequisites.json`, `rig.config.example.json`, `LICENSE` and `NOTICE`, under `intellirig/_shipped/`. `setup.py` copies them from the paths `product.json` lists as shipped, leaving out the package itself, the build files and `preflight.py` |
| Extra | `intellirig[shellcheck]` adds `shellcheck-py>=0.11`, which puts the ShellCheck program beside Python where its package has a build (Windows x64, macOS, Linux x64). The script check looks for ShellCheck on `PATH`, then there. It is optional because it is a GPL-3.0 program run as a separate process, and because some platforms have no build; without it the session guard refuses a script run and names the install line (`spec/gates.md`, "The script gate") |
| Package data | `ps_script_check.ps1`, the PowerShell helper of the script check, beside the module that runs it; and the status page's `*.html` |
| Runs at install | nothing. A wheel runs no code when it is installed; only `rig join` changes a clone |

The version is `intellirig.__version__`. A project names the version it
requires in `rig.config.json`:

```json
"requires": ["intellirig==0.25.4"]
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
| Configuration | `rig.config.json` (with the seed lock, and `release.docs_describe` and `release.docs_cover` empty), `rig/surface.json`, `rig/supply-chain.json` (with the pack), `rig/guard-rules.json` (the project's own guard entries, with an agent), `rig/classification.json` and `rig/data-ownership.md` (where the person took the data-classification template) |
| The gates manifest: a list of commands | `.githooks/fast-gates.txt` |
| Seeds, as published (CC0 1.0): rules, templates, guard entries | `rig/seeds/intellirig/`, never edited; the project's choices about them in `rig/seed-choices.json` |
| The project's rules: overlays of seed rules, and its own | `rig/rules/<name>.md` (an overlay, `extends: intellirig/<name>@<version>`), `rig/rules/local/` |
| The constitution | `rig/constitution.md`, from the seed template, or the bare form with no templates |
| The two logs | `docs/history/change-log.md`, `docs/history/harness-log.md` |
| Plans | `docs/records/plans/` |
| Generated records | `rig/records/` (the causal graph, the registry, the rule manifest), and the memory index `rig/memory.md` |
| The bootstrap record | `rig/BOOTSTRAP-RECORD.md` |
| Agent settings: command lines only | `.claude/settings.json`, `.codex/hooks.json`, `.cursor/hooks.json` |
| The requirement | one line in `pyproject.toml`, `requirements-dev.txt` or `mise.toml`, or a "Development setup" section in `CONTRIBUTING.md` (in `README.md` where the project has none) |
| Instructions for the agent | a section in `CLAUDE.md` for Claude Code, in `AGENTS.md` for Codex and Cursor and where no agent was chosen; the "Development setup" section follows it there, unless that section is itself the requirement's declaration |
| Git's bookkeeping | lines in `.gitignore` and `.gitattributes` |
| The CI check (project mode) | `.github/workflows/intellirig.yml`: a workflow file, data to GitHub, which runs `rig gates --ci` and `rig roles --ci` |

### Two modes

`rig init` asks for a mode. **Project mode**, above, commits the harness and
binds the team, through CI once the team protects its default branch.
**Personal mode** is one member's, in their own clone: every file above goes
under `rig/` (the configuration as `rig.config.json` beside it), git hides
them in this clone only (`.git/info/exclude`), the agent's settings and
instructions go in `.claude/settings.local.json` and `CLAUDE.local.md`, and no
workflow is written. It supports Claude Code only, because Codex and Cursor
have no per-person settings file for the guard, and it declares no
requirement. Nothing of it is committed, and a commit that would stage a
harness file is refused. `rig promote --branch <name>` turns it into project
mode on a branch, for the team to review as a pull request; `rig remove`
takes either mode out (BOOTSTRAP.md's team section). `rig remove` is a
person's command: the session guard refuses it from an agent.

What the project produces afterwards stays in the same places: rulings and
ratifications (`rig/records/rulings.json`,
`rig/records/constitution-ratifications.json`), audits and scorecards
(`docs/records/`), the test-run log (`rig/records/test-runs.jsonl`: one line
per release run, CI run read back and manual row settled), the sessions
ledger (`rig/records/sessions.jsonl`: which model did the work of each
commit), each declared role's skill (`.claude/skills/intellirig-<role>/`,
written by `rig regen`), the librarian's catalogue and topics (`rig regen`
rebuilds the catalogue last, where the project keeps one or enforces the
librarian), probes and enforcers' delegations (`rig/probes/`,
`rig/enforcers/`). All of it is committed.

Local to one clone, and never committed: `rig/reports/` (run logs, the
guard's trace, the status page), `.mcp.json` and `.cursor/mcp.json` (absolute
paths of this machine), and the three git hooks `rig join` writes.

Seeds are copied whole, never reconciled file by file (H-12): `rig seeds
update` replaces `rig/seeds/intellirig/` with the chosen groups of the new
version, and what the project recorded about a seed lives in its own files,
which no update changes.

## What runs, and from where

| What | Committed in the project | Runs |
|---|---|---|
| The commit gates | `.githooks/fast-gates.txt`: the commands | `.git/hooks/pre-commit`, written by `rig join`: it runs the package with the absolute path of the interpreter that has it, then an IntelliRig `rig` on PATH, and otherwise refuses the commit with the install instruction |
| The commit-message gate | nothing | `.git/hooks/commit-msg`, written by `rig join` likewise |
| The pre-push gate | nothing | `.git/hooks/pre-push`, written by `rig join` likewise: `rig gates --pre-push` judges the commits being pushed as the CI check will |
| The CI check (project mode) | `.github/workflows/intellirig.yml` | GitHub, on each pull request, review of one, merge group and push to the default branch: `rig gates --ci` at the pinned version, and on a pull request or a review `rig roles --ci`, which holds the merge to each declared role's ruling |
| The session guard | the agent's settings: `rig guard <agent>` | the package. When `rig` is not found, the Claude Code command exits 2 with the install instruction, and `onFailure: "block"` refuses the call; Codex and Cursor are registered to fail closed as their hook contracts allow |
| The guard's registry | `rig/guard-rules.json` | read by the package |
| The MCP servers | `mcp_servers` in `rig.config.json`: `rig-graph` (`{PYTHON} -m intellirig.graph_server {REPO}`) and `rig-docs` (`{PYTHON} -m intellirig.docs_server {REPO}`) | `rig join` writes both, for this machine, into `.mcp.json` where the project uses Claude Code and into `.cursor/mcp.json` where it uses Cursor. Codex reads neither file: the person registers each server with `codex mcp add <name> -- <python> -m intellirig.<module> <repository>` |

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
line there. What it suggests is the first row that fits, in this order:

| The project has | The line goes in | Members install with |
|---|---|---|
| `pyproject.toml` | `[dependency-groups] harness` (PEP 735) | `uv sync --group harness`, or `pip install --group harness` (pip 25.1+) |
| `requirements*.txt` | `requirements-dev.txt` | `pip install -r requirements-dev.txt` |
| `mise.toml` or `.mise.toml` | `[tools] "pypi:intellirig"` | `mise install` |
| `*.py` at the root or under `src/`, and none of the above | `requirements-dev.txt` | `pip install -r requirements-dev.txt` |
| none of these | a "Development setup" section in `CONTRIBUTING.md`, or in `README.md` where the project has none | `uv tool install intellirig==<version>`, or `pipx` |

In personal mode nothing is declared.

The integrity pin is the project's lockfile (`uv.lock`, or
`pip-compile --generate-hashes`): IntelliRig adds no hash scheme of its own.
A requirement-only change to one of these files counts as a harness change,
so it commits with the harness and not with the product. That is a change
whose every line names IntelliRig, or, in a list written on one line (`dev =
["pytest", "intellirig==<version>"]`), a removed line and an added line that
differ only by one IntelliRig item and the comma and spaces that joined it.
The update's edit removes the requirement with its own line, or its own item,
and leaves every other byte of the file as the project wrote it. The lock is
not part of that change: an update that changes `pyproject.toml` where the
project tracks `uv.lock` says to run `uv lock` and commit the lock apart,
because the separation gate counts a lock file as the product's.

## Where people install it from

1. **Every developer.** `uv tool install intellirig==<version>` (or `pipx`)
   from PyPI, once per machine, then `rig join` once per clone. pip and uv
   check a file's hash, not its attestation; `SECURITY.md` says how to verify
   one by hand. This is the install the
   agents depend on: it puts `rig` in the person's own bin folder, where an
   agent started from any editor finds it. The project's requirement pins the
   version; a copy only in the project's environment is found only by a shell
   or an agent started with that environment active. To install another
   version over it, close every editor and agent session open on a project
   that uses IntelliRig first: on Windows `uv tool install --force`
   otherwise fails with "Access is denied". Then `rig update --to <version>`
   in the project (after `--dry-run`): a copy in an active virtual
   environment answers before the one in the person's bin folder, and only
   `--to` makes a copy of another version refuse. An update also stops when
   the machine holds a newer `rig` than the one running, and names it.
2. **A team behind a proxy.** The organisation's index mirrors `intellirig`
   (Artifactory, Nexus, CodeArtifact, Azure Artifacts, Google Artifact
   Registry). The project's lockfile pins the hashes.
3. **Air-gapped.** A folder of wheels (`intellirig` and `PyYAML`) on a share or
   removable drive, installed with `--no-index --find-links <folder>`. The
   share is where the wheels come from, never where the code runs from.
   A folder can be one machine's path, so `rig init` never writes it into the
   project's manifests (`pyproject.toml`, `requirements-dev.txt`,
   `mise.toml`), where it would break every other install (H-19). When the
   answers name one (`find_links`), it does write it into what the project
   commits: the install line of the "Development setup" section and of the
   harness section of the agent's instruction file ends with
   `--find-links <folder>`. The "Development setup" section also tells each
   machine to name the folder in its own installer settings (for uv,
   `find-links` in the user's `uv.toml`). `rig update` offers to take out a
   folder line an earlier `rig init` wrote into a manifest.
4. **A managed fleet.** Device management installs `intellirig` into an
   environment only an administrator can write (`/opt/intellirig`,
   `C:\Program Files\IntelliRig`, `/Library/Application Support/IntelliRig`),
   and managed settings point the agents' hooks at that absolute path. That
   is the step into sealed mode ([`sealed-mode.md`](sealed-mode.md)).
5. **CI.** The binding layer (H-20): `rig gates --ci <base>..<head>` judges
   each commit of a pull request as its commit hook would have, by the config
   and gates committed before it; with `--landing`, on a push to the default
   branch or a merge group, it also refuses a checkpoint commit (one made
   without a passing release run) that was not squashed into a tested one.
   On GitHub, `rig init` in project mode and `rig promote` write the workflow
   `.github/workflows/intellirig.yml`; `rig update` offers it to a project in
   project mode that lacks it, and rewrites it with the new pinned version
   where the project has it, naming each line of the file it replaces, in
   the dry run too (H-39). It runs on `pull_request`,
   `pull_request_review`, `merge_group` and pushes to the default branch,
   with `contents: read` and `pull-requests: read`, checks out the full
   history, pins each action by its commit hash, installs `intellirig` at the
   pinned version and runs the check; on a pull request or a review it then
   runs `rig roles --ci`. The install step is `uv sync --group harness` where
   the requirement is in that group; otherwise `pip install
   intellirig==<version>` from pip's default index, with the wheel's hash
   (`--require-hashes`) where the IntelliRig that wrote the workflow was
   installed from a wheel, then `pip install -r requirements-dev.txt` where
   the requirement is declared there. The workflow names no wheel folder and
   no index of the project's (D-H-20-9). The branch protection that makes it
   binding is the team's; `BOOTSTRAP.md`'s team section says which settings.
   Elsewhere, run the same command over the pull request's range:

   ```yaml
   # GitLab CI
   script:
     - uv sync --group harness        # or: pip install -r requirements-dev.txt
     - rig gates --ci "$CI_MERGE_REQUEST_DIFF_BASE_SHA..$CI_COMMIT_SHA"
   ```

   ```yaml
   # Azure Pipelines
   - script: |
       uv sync --group harness
       rig gates --ci "origin/$(System.PullRequest.TargetBranch)..HEAD"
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
migration (`core/intellirig/migrations/`). Two more ship now: 0.13.0's
(H-16) adds the rulings store and, where plans are required, the dates from
which a plan carries its recall refresh and standing rulings; 0.17.0's
(H-20) adds the committed test-run log in project mode and tells the owner
to run `rig join` in each clone for the pre-push hook and to require the
workflow's check once it is merged. The update runs every migration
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
