# BOOTSTRAP.md

The protocol a coding agent follows to install a harness, tailored to one
repository. The person points you at this repository and asks you to bootstrap.
You work through the steps below in order. Steps 1 to 3 change nothing in
the target.

The short version: check the machine (Step 0), look at the target and ask the
person a few questions (Steps 1 and 2), show them the plan that
`install.py --dry-run` prints (Step 3), wait for their yes (Step 4), run
`install.py` (Step 5), commit (Step 6), and finish the record (Step 7).

"The target" below means the person's repository. "The source" means your copy
of intellirig. If the person gave you a URL and not a folder, clone it first,
to a folder OUTSIDE the target (beside it, or in the person's home folder):
the source is never copied into the target whole, and the installer refuses a
target inside the source. Record the source's commit hash before you start; it goes in the
bootstrap record.

## Step 0. Preflight

From the source, run:

```
python preflight.py --target <the target>
```

If `python` is not found, try `python3`, then `py`. If none exists, Python is
the first thing to install: `prerequisites.json` has the command for each
operating system.

Preflight checks each prerequisite and prints the install command for any
that is missing. Tell the person what you are about to install on their
machine, get a yes, install it, and run preflight again until it prints
`ready to bootstrap`. Do not go on while anything is marked MISSING.

Note the `python command` it prints. That is the name a working interpreter
has on this machine, and it goes in the answers file in Step 5.

## Step 1. Inspect (read-only)

Find out the following from the target. Do not ask the person for anything you
can determine yourself.

| Question | Where to look |
|---|---|
| Is it a git repository? How many commits, how old, how many contributors? | `git log`, `git shortlog -sn` |
| Languages, package managers, build tools | manifests and lockfiles at the root and one level down |
| How are tests run, and where (host, container, CI only)? | scripts in manifests, `Makefile`, CI config, `Dockerfile`s |
| Is there CI? What does it gate? | `.github/workflows`, `.gitlab-ci.yml`, and similar |
| Existing git hooks or a hook manager | `git config core.hooksPath`, `.husky/`, `.pre-commit-config.yaml`, `lefthook.yml` |
| Existing agent instructions | `AGENTS.md`, `CLAUDE.md`, `.cursor/`, `.github/copilot-instructions.md`, and similar |
| Documentation layout | `docs/`, a change log, decision records, runbooks |
| Operating system and shell | the environment you are running in |
| Is a harness already installed? | `rig.config.json` at the root |

Then classify the target:

- **New**: fewer than about 20 commits, or no source files yet.
- **Established**: anything else.

If `rig.config.json` already exists, stop and go to "Updating".

Do not reimplement the core in another language on your own initiative.

## Step 2. Ask

Ask only what inspection could not answer, in one batch. State what you found
first, so the person can correct a wrong reading.

1. **Who approves?** The role whose approval and rulings the harness records
   (`owner_role`): for example owner, maintainer, tech-lead.
2. **What is a unit of planned work called** (`work_unit`): phase, milestone,
   ticket?
3. **What marks a release?** The harness runs its heavier checks on a commit
   that stages a release record. Ask which file that is, or propose
   `docs/history/change-log.md`.
4. **Where does the product's test suite run for real?** If the product ships
   in a container, the release check runs the suite in that image, not on the
   host.
5. **Which coding agents are used here?** This selects adapters.
6. **How strict to start?** Recommend: gates on, causal grammar and promotion
   gate adopted from today, so existing history is reported and never failed.
7. **Should code changes require an approved plan?** If yes, `plan.enforce`
   is set to true once the bootstrap commit is in. Explain what it means: no
   code is edited without a plan the owner approved in words, and no code is
   committed while a manual acceptance case is open.
8. **Should documents be classified?** If yes, the librarian is adopted:
   every document is marked living, record, generated or template, and each
   topic gets one authority. On an established target this needs the owner
   to review a proposed class for every existing document, so it can also be
   left for later.
9. **Established targets only: is reorganizing folders welcome?** If not, the
   harness is installed around the existing layout and Step 3 proposes no
   moves.

Skip any question the inspection already answered.

## Step 3. Propose

Write the answers file (its keys are listed at the top of `install.py`) and
run the installer as a dry run. It writes nothing:

```
python install.py --target <the target> --answers <answers.json> --dry-run
```

Show the person its output, with a sentence on each thing it lists that they
may not know: what a gate is, what the rules are, what the session guard
does. For a new or simple target that output is the whole plan.

If the dry run ends with `IN THE WAY`, the target has hooks or files of its
own that the installer will not touch. Write the plan by hand instead, as
below, and apply it with "Applying by hand".

A plan written by hand contains:

1. **What you found**: the inspection results in a short table.
2. **The configuration**: the complete `rig.config.json` you will write.
   Start from `rig.config.example.json`. Set `grammar.adopted` and
   `compiler.promotion_adopted` to today's date unless the person chose
   otherwise.
3. **Files to be added**: every path, and where each comes from in the source.
4. **Gates**: the lines of the level-1 manifest and each level-2 run. Use the
   target's own test and lint commands. A level-2 run that executes in a
   container names a `runtime_cmd` and its `requires`.
5. **Rules**: which rules from `rules/` you will copy. Take every `practice`
   rule. Take a `craft` rule only when its `applies_to` matches what you found,
   or it has no `applies_to`.
6. **Adapters and packs**: which apply, and what each one wires. Read each
   pack's README for when to offer it and what it installs. A pack's package
   goes beside the core, in `rig/tools/`. Each adapter's README has its own
   install steps; follow them exactly, and never overwrite an existing agent
   settings file.
7. **Layout**:
   - New target: the directory tree from `layouts/README.md`, adjusted to the
     languages you found.
   - Established target, reorganization welcome: a move manifest, one row per
     move (from, to, why), as a separate optional part the person can decline
     without declining the harness.
   - Established target otherwise: no moves.
8. **Existing safeguards**: how each existing hook or hook manager is kept.
9. **What is not installed**, and why. Components marked pending in
   `spec/README.md` are listed here.

## Step 4. Wait for approval

Stop. Do not write anything until the person approves the plan in their own
words. If they change the plan, show the changed plan and wait again.

## Step 5. Apply

Run the installer with the approved answers:

```
python install.py --target <the target> --answers <answers.json>
```

It copies the core, the selected rules, the templates and the commit hook;
writes `rig.config.json`; installs each chosen adapter and pack; declares the
harness's own surface; writes the first change-log entry; builds the
generated stores; runs the verifier; and writes `rig/BOOTSTRAP-RECORD.md`. It
never overwrites a file, and it does not commit.

If it stops with `IN THE WAY`, or the approved plan includes something the
answers file cannot express (folder moves, an existing hook manager, level-2
release runs in a container), apply by hand.

### Applying by hand

Apply exactly the approved plan, in this order.

1. Create a branch in the target if the person works with branches.
2. Copy `core/rig/` to `rig/tools/rig/`.
3. Write `rig.config.json`.
4. Copy the selected rules to `rig/rules/`, keeping the `practice/` and
   `craft/` folders. Create an empty `rig/rules/local/` for the rules this
   project will compile itself.
5. Install the hook:
   - No existing hooks: copy `core/hooks/pre-commit` and
     `core/hooks/fast-gates.txt` to `.githooks/`, make the hook executable, and
     run `git config core.hooksPath .githooks`.
   - A hook manager is present: add one hook entry to it that runs
     `python rig/tools/rig gates`. Do not change
     `core.hooksPath` and do not remove existing hooks.
   Write the manifest lines from the plan.
6. Copy `templates/` to `docs/templates/`, and create the plans folder
   (config `paths.plans`).
   Add `rig/reports/` to `.gitignore`.
   Copy `core/surface.example.json` to `rig/surface.json`. For each adapter
   and pack installed, merge its surface fragment:
   `python rig/tools/rig surface --merge <fragment>`.
   Write the first change-log entry: the bootstrap itself, with
   `[cause:planned]`, naming `rig/surface.json` in its text. The surface gate
   requires that record.
   Build the generated stores once, so their gates have something to compare
   with: `python rig/tools/rig causal_graph --write` and
   `python rig/tools/rig registry --write`. Hash the rules into
   the manifest: `python rig/tools/rig memory --write`.
7. Install the harness's dependencies from `core/requirements.txt` into an
   environment that holds no product dependencies, where the target's setup
   allows it.
8. Add a short section to the target's agent instruction file (create
   `AGENTS.md` if none exists) saying that a harness is installed, where its
   rules are, that gates are never bypassed with `--no-verify`, and that the
   second occurrence of a failure shape compiles a rule.
9. Apply adapters and packs.
   Declare the graph server in `rig.config.json` under `mcp_servers`
   (command `python`, argument `{REPO}/rig/tools/rig/graph_server.py`), and
   register the same command with each coding agent the person uses, in that
   agent's own MCP configuration. Do the same for the documentation server
   (`{REPO}/rig/tools/rig/docs_server.py`) if the librarian is adopted.
10. Apply approved moves last, each as `git mv`, in a commit of their own.

Never overwrite an existing file. If a path in the plan already exists, stop
and ask.

## Step 6. Verify

The installer ran the verifier and printed its output. After applying by
hand, run it yourself from the target's root:

```
python rig/tools/rig verify
```

Every check prints a verdict. `0 missing` is required; advisories are reported
to the person and are theirs to decide. Then prove the gates fire with one
real commit of the files you added. If a gate fails, fix what it names. Do not
bypass it.

## Step 7. Record and report

If the person chose plan enforcement, set `plan.enforce` to true now, in a
commit of its own, after the bootstrap commit. Turning it on earlier would
refuse the bootstrap itself.

If the person chose to classify documents, adopt the librarian now, following
"Adopting it in an existing project" in `spec/librarian.md`: propose classes,
have the owner review the proposal, write it into the documents, regenerate
the catalogue, and only then set `librarian.enforce` to true, in a commit of
its own. Start the topic map (`rig/records/topics.json`) with the few topics
the person names as most often confused; it grows as questions come up.

The rule manifest was written during Step 5, so `memory.enforce` can be set to
true at this point as well: from then on a rule cannot change or disappear
without a manifest row or a ruling.

Tell the person about the self-evaluation tools, which are run by hand: at
the end of a unit of work, `python -m rig.scorecard --unit latest --write`
scores it; `python -m rig.oracles --open` lists what disagrees. Nothing is
scored during bootstrap.

Complete `rig/BOOTSTRAP-RECORD.md` in the target. The installer wrote the
date, the source commit, the answers, what was installed and the verify
output. Add what you found in Step 1 and each question with the person's
answer. After applying by hand, write the whole record yourself. Commit it.

Tell the person to start a new agent session. Hooks and MCP servers are
loaded when a session starts, so the session that ran the bootstrap is not
guarded by it.

Report to the person: what was installed, what was skipped and why, every
advisory, and what they do next (the first change-log entry with a
`[cause:...]` annotation is a good first exercise).

Tell them the commit workflow the gates expect: stage the change, run
`python rig/tools/rig causal_graph --write`, stage the graph
file, commit. Add the same lines to the agent instruction file. The registry
needs `python -m rig.registry --write` only when a harness tool is added or
changed.

## Updating

For a target that already has `rig.config.json`:

1. Read `rig/BOOTSTRAP-RECORD.md` for the source commit it was installed from.
2. Compare that commit with the current source: changed core modules, new or
   changed rules, new adapters and packs.
3. Propose the update as a plan, as in Step 3. Rules in `rig/rules/local/` and
   any rule the project has edited or recorded strikes against are never
   overwritten: show the difference and let the person decide.
4. Wait for approval, apply, verify, and append to the bootstrap record.

## Contributing back

A project that compiles a rule likely to hold elsewhere (transfer `practice`
or `craft`) can offer it upstream. See `CONTRIBUTING.md`. Strip everything
specific to the project first: names, paths, vendors, incidents.
