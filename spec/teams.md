# Teams: sharing the harness, and keeping it apart from the product

Status: implemented in `core/intellirig/separation.py` and `core/intellirig/join.py`.

## What is shared, and how

Everything the harness knows is a file in the repository: the rules, the two
logs, the plans, the settings, the declared surface. A teammate gets all of
it by pulling, and contributes to it by committing. A rule one person
compiles is in force for everyone on their next pull.

IntelliRig's code is not in the repository either. It is the `intellirig`
package, which the project declares as a development requirement at the
version it requires (`requires` in `rig.config.json`, and the project's own
manifest). Each member installs the project's development requirements, and
with them the `rig` command, then sets up the clone once:

```
rig join
```

| Not in a clone | Why | What `join` does |
|---|---|---|
| The git hooks | Git never copies hooks | Writes `.git/hooks/pre-commit` and `commit-msg`, a few lines each that run the installed package, with the path of the interpreter that has it. Until then the gates do not run in that clone. |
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
is touched, and `rig join` comes back.

It removes only the hooks that carry `join`'s mark, and unsets a hooks setting
only when it is the one an older `join` made. A
session guard refuses `rig leave` from an agent: switching the gates off for
a clone is a person's decision, made in a terminal.

## Generated files and merges

The files under `rig/records/` are generated. Two people who each commit will
both have regenerated them, and a merge can conflict there.

**A generated file is never merged by hand.** Take either side, then:

```
rig regen
```

`regen` rebuilds the rule manifest, the registry and the causal graph, in
that order, from the files that did merge. The same command is run before
every commit. For the rule manifest, which is append-only, taking the other
side and regenerating re-appends your own versions after theirs.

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
manifest and its folder, `rig.config.json`, the surface file, the agents' own
folders (`.claude/`, `.codex/`, `.cursor/`, `.agents/`), and any globs a
project adds in `separation.harness`. A project whose product is itself a
harness turns the gate off (`separation.enforce`), as this repository does.

## Pending

- A commit-message check that a code commit names its unit of work.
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
when they join, not at their first refused commit.

The first person to set a project up makes these choices once. Members who
join later use the same mechanism, even where that means installing
something. The harness does not substitute a different tool on a machine
that lacks the chosen one: a check made a different way is a different
check, and its result would sit in the record looking the same. The
supply-chain pack's dependency sweep is the first user of this; see
`packs/supply-chain/README.md`.
