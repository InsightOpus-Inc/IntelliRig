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

Run:

```
python install.py --target <the target> --inspect
```

It prints JSON with four parts:

| Part | What it is |
|---|---|
| `facts` | What the target holds: whether it is new or established, its languages, dependency manifests, Dockerfiles, CI, existing agent files and hooks |
| `blockers` | Anything that stops the scripted install: a harness already installed, a hook manager, hooks of the target's own |
| `questions` | What to ask the person, in the words to use, each with a default |
| `suggested_answers` | The answers file, pre-filled from what was found |

If `blockers` names an installed harness, stop and go to "Updating".

The script looks only for what it was written to look for. Read the target's
top level yourself as well. If you see something that bears on the install
and is not under `facts` (an unusual layout, a second repository inside, a
generated tree), tell the person before you show a plan.

Do not reimplement the core in another language on your own initiative.

## Step 2. Ask

Tell the person what was found, in two or three sentences, so they can
correct a wrong reading. Then ask the `questions` from Step 1 that have no
`kind`, as written, in one batch, offering each default. Skip a question only
when the person has already answered it. You are one of the coding agents the
`agents` question asks about: include yourself.

Then walk the person through each question of kind `choice`, one at a time.
These are policy decisions: whether code needs an approved plan, whether
documents are classified, and, when the project has dependencies, whether
and how they are checked for known vulnerabilities. That last one is also a
privacy decision: the inspection has looked at which scanners this machine
has, and each option says what it would install and what it would send off
the machine. The choice binds every member who joins later, so it is the
person's and nobody else's. Show the question, then every option with its label
and what it means, in the words the inspection gives. The person picks. A
reply of "defaults" to the batch does not answer a choice, and you never pick
one for them. What they leave off is listed again at the end of the install
with how to turn it on, and `rig status` shows it from then on.

Write the answers to a JSON file outside the target, using the keys under
`suggested_answers`. `gates` (extra lines for the commit gates, such as the
target's own lint and tests) and `config` (anything else for
`rig.config.json`) are yours to add when the person asks for them.

## Step 3. Propose

Run the installer as a dry run with the answers file. It writes nothing:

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

The person's policy choices are applied by the installer. "Plans required" is
on from the install (the bootstrap commit itself is exempt). "Classify
documents" needs the person: the installer's closing steps say how, and
`rig status` shows it as asked for and not yet on until it is done. Do not
leave it undone without telling them.

If the person chose a dependency sweep method, it is written in
`rig/supply-chain.json` and its gate is on. If this machine lacks the scanner
they chose, the install says so under "missing": tell them what to install,
and do not switch to another method. After the first commit, run `rig sweep`,
show them the findings marked ANSWER, and commit the record.

**Present the constitution.** The install wrote a draft to
`rig/constitution.md`. A constitution is the foundation an AI project stands
on: an agent writes most of the code, and the only limits on it are the ones
written down. Show the person the articles (`rig constitution`), ask what this
project must never do whatever a customer or a task asks, and write their
answers into the last section as articles. They ratify it; you never do:
`rig constitution --ratify --reason "<why>"`. Until then it is a draft, and
`rig status` says so.

If the person left plans off and wants them later, set `plan.enforce` to true
in `rig.config.json` and commit that change on its own. A commit is judged by
the config committed before it, so that commit needs no plan, and every commit
after it does. Turning plans off again is judged the same way: it needs a plan
the owner approved. Every gate reads the committed config, not only the plan
gate: a commit that turns off `separation.enforce`, `librarian.enforce` or
`memory.enforce` is still checked by that gate, and an edit to
`rig.config.json` takes effect from the commit after the one that commits it.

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

For a target that already has a harness. Get the newer source first (pull it,
or clone it again), then from the target's folder:

```
python <source>/install.py --target . --update --dry-run
```

Show the person what it prints, and wait for a yes. Then run it again without
`--dry-run`. It prints what to do next; the last step is a commit on its own.

If it lists added rules that resemble one the project wrote, put each pair to
the person and let them choose: keep both and link the local rule to the
shipped one (the usual answer, because the local rule holds the project's own
strikes and rulings), retire the local one by ruling, or neither. Do not
choose for them, and do not retire a rule by deleting its file.

What an update does, and never does:

| | |
|---|---|
| Replaced | The harness's machinery: the tools, the commit hook, each agent's guard. A local change to one of these is reported when it is replaced. |
| Added | Gates, rules and templates the source has and the project lacks. The project's own gate lines, and any gate it switched off, stay as they are. |
| Reconciled | A shipped rule or template both sides have. Unchanged by the project: it takes the new text. Changed by the project (a strike recorded, its own wording): kept, and listed. |
| Never touched | `rig.config.json`, the constitution, both logs, the plans, `rig/rules/local/`, and every recorded strike. |

Telling "unchanged by the project" from "changed" needs the commit the project
installed from, which `rig/BOOTSTRAP-RECORD.md` records. When this source is
not a git checkout that still holds that commit, every differing rule and
template is kept and listed; none is overwritten on a guess.

The update writes its own entry in the harness log and a line in the bootstrap
record. Where plans are required, it also drafts a plan for the update: present
it to the person, record their approval in it in their own words, then commit.
New settings take their defaults; the update does not turn anything on.

A project that was not installed by the installer has no bootstrap record. Do
it by hand: compare the folders, and apply the table above yourself.

## Contributing back

A project that compiles a rule likely to hold elsewhere (transfer `practice`
or `craft`) can offer it upstream. See `CONTRIBUTING.md`. Strip everything
specific to the project first: names, paths, vendors, incidents.
