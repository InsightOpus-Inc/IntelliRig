# Teams: sharing the harness, and keeping it apart from the product

Status: implemented in `core/intellirig/separation.py` and `core/intellirig/join.py`.
Personal mode, promotion, removal and the CI check (H-20) are in
`core/intellirig/personal.py`, `promote.py`, `remove.py`, `ci.py` and
`workflow.py`.

## What is shared, and how

Everything the harness knows is a file in the repository: the rules, the two
logs, the plans, the settings, the declared surface. A teammate gets all of
it by pulling, and contributes to it by committing. A rule one person
compiles is in force for everyone on their next pull.

IntelliRig's code is not in the repository either. It is the `intellirig`
package, which the project declares as a development requirement at the
version it requires (`requires` in `rig.config.json`, and the project's own
manifest). Each member installs the `rig` command for their user, once per
machine, at the version the project requires (`uv tool install
intellirig==<version>`; an install only in the project's environment is not
found by an agent started from an editor; to install another version over it,
they first close every editor and agent session open on a project that uses
IntelliRig, or on Windows the install fails with "Access is denied"), then
sets up the clone once:

```
rig join
```

| Not in a clone | Why | What `join` does |
|---|---|---|
| The git hooks | Git never copies hooks | Writes `.git/hooks/pre-commit`, `commit-msg` and `pre-push`, a few lines each that run the installed package, with the path of the interpreter that has it. Until then the gates do not run in that clone. |
| The files that tell an agent how to start the harness's servers | They hold absolute paths | Writes them for this machine. They are gitignored. |

Then it runs the verifier and reports anything missing. A member running a
version the project does not require is stopped by the gates, the session
guard and the servers alike, with the command that installs the right one.

The `rig` command comes with the package and runs against the project you
are standing in, from any of its folders. `python -m intellirig <tool>` is the
same through the interpreter that has the package.

### Leaving

`rig leave` undoes `join` in one clone: the hooks `join` wrote are removed
from `.git/hooks/`, and the harness's servers are removed from this machine's
registration files (anything else in those files is kept). Nothing committed
is touched, and `rig join` comes back. It also runs where no
`rig.config.json` is left, as in a clone that pulled the team's removal, and
then removes the hooks and the server entries that remain.

It removes only the hooks that carry `join`'s mark, and unsets a hooks setting
only when it is the one an older `join` made. `rig leave --command` also
removes the old personal `rig` launcher, where one is left. A
session guard refuses `rig leave` from an agent: switching the gates off for
a clone is a person's decision, made in a terminal.

The hooks decide whether IntelliRig is set up here before they look for the
package: `rig.config.json` committed at `HEAD`, or present in the working
tree. Where neither holds, they let the commit through with a note naming
`rig leave`. Where the harness is in force and the package is missing, they
refuse the commit and say what to install.

### Trying it, proposing it, removing it (H-20)

- **Personal mode** is one member's harness in their own clone, nothing of
  it committed: its files are under `rig/` and `rig.config.json`, and the
  agent's settings and instructions go in `.claude/settings.local.json` and
  `CLAUDE.local.md`. A marked block in `.git/info/exclude` hides all four in
  this clone, and `.mcp.json` too when the project tracks none; a block in
  `.git/info/attributes` keeps the gates manifest's line endings
  (`rig/fast-gates.txt text eol=lf`). `rig remove` takes both blocks out. A
  commit that stages a harness file is refused, and the unit check is off. It
  supports Claude Code only, and is refused in a repository already in
  project mode.
- **`rig promote --branch <name>`** turns a personal setup into a project one
  on a new branch, for the team to review as a pull request. It commits
  nothing.
- **`rig remove`** takes IntelliRig out, in either mode, and is the only way a
  removal passes: a commit that deletes `rig.config.json` passes only as the
  complete removal `rig remove` makes, with the harness-log entry it writes.
  In project mode it works on the new branch `--branch <name>` gives and
  keeps what the project produced (the logs, the plans, the decisions, the
  scorecards, the test-run log, the constitution, the project's own rules);
  `--all` removes those too, all but the harness log, which carries the
  removal's entry. It commits nothing. In personal mode the records go with
  the setup, so it refuses unless given `--keep-records <folder>`, which
  copies them outside the clone first, or `--discard-records`. The session
  guard refuses it from an agent.
- **Once adopted, the server binds every member.** A member can skip the
  local hooks, so the binding layer is the CI check: `rig gates --ci` run by
  `.github/workflows/intellirig.yml`, made required on the default branch by
  the team's branch protection (`spec/gates.md`, BOOTSTRAP's team section).

## Generated files and merges

The files under `rig/records/` are generated. Two people who each commit will
both have regenerated them, and a merge can conflict there.

**A generated file is never merged by hand.** Take either side, then:

```
rig regen
```

`regen` rebuilds the rule manifest and the memory index (`rig/memory.md`),
the registry, the record of moves and the causal graph, then each declared
role's skill under `.claude/skills/` (H-25, `spec/roles.md`), and last the
document catalog (H-28), in that order, from the files that did merge. The
catalog comes last because it hashes the documents the steps before it
write, and it is rebuilt only where the project keeps one: a stored catalog,
or `librarian.enforce` on. The same command is run before
every commit. For the rule manifest, which is append-only, taking the other
side and regenerating re-appends your own versions after theirs.

Two files under `rig/records/` are not generated, and `regen` does not
rebuild them: the test-run log (`test-runs.jsonl`) and the sessions ledger
(`sessions.jsonl`, H-26). Each is a record that commits append lines to.
When both sides of a merge added lines, keep both sides' lines, theirs
first; taking one side loses the other's record. The ledger gains a line at
every commit an agent session worked toward, so two branches that both
committed will usually both have added to it.

## Two logs, two kinds of change

| | Product change | Harness change |
|---|---|---|
| What it is | What the product does | How the work is checked: the gates manifest, `rig.config.json`, `rig/surface.json`, the guard's registry, an agent's settings, a pack's settings, and the IntelliRig requirement |
| Recorded in | `docs/history/change-log.md` | `docs/history/harness-log.md` |
| Commit | Its own | Its own |

Both logs use the same annotation grammar and feed the same causal graph, so
a deferral or a strike recorded in either is seen everywhere.

## Contract

1. **A commit changes the machinery or the product, never both.** Mixed in
   one commit, a weakened check rides in beside the feature it would have
   caught, and review of the feature does not look at it. The commit gate
   refuses the mix and says which files are which.
2. **A change to the machinery has a recorded cause.** A commit that stages
   machinery must stage a new entry in the harness log.
3. **Rules and generated records are neither.** A rule compiled because of a
   product change travels with that change, and so do the stores rebuilt
   from it.
4. **The first commit of a repository is exempt**, so a bootstrap into an
   empty project is one commit.

What counts as machinery: the registry's scope, the tools folder, the gates
manifest and its folder, `rig.config.json`, the surface file, the guard's
registry, the enforcers' folder, the constitution, the imported seeds and the
project's choices about them, the CI workflow
(`.github/workflows/intellirig.yml`), a pack's settings, the agents' own
folders (`.claude/`, `.codex/`, `.cursor/`, `.agents/`), and any globs a
project adds in `separation.harness`. So is what an install from before
IntelliRig was a package left behind (`rig/tools/`, `.githooks/pre-commit`,
`.githooks/commit-msg`), and a manifest (`pyproject.toml`, `mise.toml` or `.mise.toml`, a
top-level `requirements*.txt`) whose staged change is the IntelliRig
requirement alone. `.gitignore` and `.gitattributes` belong to neither
side. A project whose product is itself a
harness turns the gate off (`separation.enforce`), as this repository does.

## Pending

- A merge driver that regenerates the stores during the merge.


## What every member's machine must have

Some of the harness's work needs a program on the machine: a scanner, for
example. A project that depends on one says so in `rig.config.json`:

```json
"requires": [ { "name": "the dependency sweep's method (Trivy)",
                "check": "python -m intellirig.packs.supply_chain.sweep --ready" } ]
```

`rig join` and `rig verify` run each check and report a failing one as
MISSING, with whatever the check printed. A member learns what to install
when they join, not at their first refused commit. A check whose program
cannot be started on the machine is a failing check: the row names the
program and carries the check's `install` hint, as for one that ran and
failed (H-39). At the harness level, which a commit that changes the
harness runs here and on the server, the row is an advisory either way.

`rig join` also prints an advisory when the session guard's script entries
are in force, or the script gate is on, and the machine lacks ShellCheck or
PowerShell (H-27), with the line that installs it. Joining does not fail for
it: until the tool is there the guard refuses a script run or a recursive
delete, and nothing else.

The first person to set a project up makes these choices once. Members who
join later use the same mechanism, even where that means installing
something. The harness does not substitute a different tool on a machine
that lacks the chosen one: a check made a different way is a different
check, and its result would sit in the record looking the same. The
supply-chain pack's dependency sweep is the first user of this; see
`packs/supply-chain/README.md`.
