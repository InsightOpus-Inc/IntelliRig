---
librarian:
  class: living
---
# BOOTSTRAP.md

The protocol a coding agent follows to set up a harness in one repository.
The person points you at IntelliRig and asks you to bootstrap. You work
through the steps below in order. Steps 0 to 3 change nothing in the target.

IntelliRig is a Python package, `intellirig`, that a project takes as a
development requirement, as it would a linter. The package holds all of
IntelliRig's code. The project's tree receives only data: configuration,
rules, templates, records, and agent settings that hold a command line. Where
everything goes is in [`spec/distribution.md`](spec/distribution.md).

The short version: install the package where the project's development tools
live (Step 0), inspect the target and ask the person a few questions (Steps 1
and 2), show them the plan `rig init --dry-run` prints (Step 3), wait for
their yes (Step 4), run `rig init` (Step 5), verify and, only on their word,
commit (Step 6), and finish the record (Step 7). In personal mode nothing of
the harness is committed, so there is no commit at all.

"The target" below means the person's repository. Every command runs from the
target's root.

## Step 0. Install the package

The target needs Git, and Python 3.10 or later on the machine. The package
depends on PyYAML only.

The session guard reads a shell or PowerShell script before an agent runs
it, and for that it needs ShellCheck. It looks for ShellCheck on `PATH`, then
in the scripts folder of the Python that runs `rig`. Install the package with
its extra, `intellirig[shellcheck]`, which puts ShellCheck in that folder on
Windows x64, macOS and Linux x64; on another machine install the system's
package (`apt install shellcheck`, `brew install shellcheck`). On a Mac or
Linux machine where PowerShell scripts are run, PowerShell 7 (`pwsh`) is
needed too. While ShellCheck is absent, the guard refuses a script run or a
recursive delete and names the install line; every other command is
untouched. `rig join` says what the machine lacks. `preflight.py`, run from a
clone of IntelliRig, looks for ShellCheck too, though not for PowerShell 7;
it is not in the installed package.

Check whether IntelliRig is already installed: `rig --version` prints
`intellirig <version>`. If it does not, tell the person what you will install
and where, get a yes, and install it for their user, once per machine:

```
uv tool install intellirig            # or: pipx install intellirig
uv tool install "intellirig[shellcheck]"   # the same, with ShellCheck for the script check
```

The extra goes into the same install as the package, because the check looks
for ShellCheck on `PATH` and then beside the Python that runs IntelliRig: with
uv that is the second line above. The guard and `rig join` name the extra as
`python -m pip install "intellirig[shellcheck]"`, and the install's
script-gate question as `pip install "intellirig[shellcheck]"`; either puts
ShellCheck where the check looks only when it runs in that same Python. The
line the install writes for the project's members,
`uv tool install intellirig==<version>`, names no extra.

The install line above installs from PyPI. Where the machine cannot reach an
index, it needs the folder of wheels the person built or was given:
`uv tool install intellirig --find-links <folder>`. Ask for the folder; never
guess one. That puts `rig` in the person's own bin folder, where every terminal, editor and coding agent finds
it, whatever the project is written in. An organisation that serves packages
from a folder or an internal index adds `--find-links <folder>` or
`--index-url <index>`. Never install it into the system Python, and do not
rely on a copy only in the project's virtual environment: an agent started
from an editor does not see that environment, and the session guard refuses
every call. The project's declared requirement (step 5) pins the version, and
the CI workflow installs that version ("Making it binding" below).

Then, once, add the bootstrap skill: `rig init --install-skill`. In the
project, `/intellirig-bootstrap` (Claude Code, Cursor) or
`$intellirig-bootstrap` (Codex) runs the steps below.

IntelliRig is on PyPI from 0.25.4. Where the project's members cannot reach
an index, build the wheel from a clone (`python -m pip wheel --no-deps -w
<folder> <clone>`) and install from that folder with `--find-links <folder>`.
Pass the folder the
project's members can reach as `find_links` in the answers file. The install
keeps it out of the project's manifests (`pyproject.toml`,
`requirements-dev.txt`, `mise.toml`), where one machine's path would break
every other install. It does write it into files the project commits: the
install line in the "Development setup" section and in the harness section of
the agent's instruction file ends with `--find-links <folder>`, and the
"Development setup" section tells each machine to name the folder in its own
uv settings file (`uv.toml`). So give a share, or a path every machine has.

After installing, `rig --version` must print the version. If the `rig`
command is not found, the environment is not active in this shell: activate
it, or install it as a tool.

## Step 1. Inspect (read-only)

```
rig init --inspect
```

It prints JSON with five parts:

| Part | What it is |
|---|---|
| `facts` | What the target holds: whether it is new or established, its languages, dependency manifests, Dockerfiles, CI, existing agent files and hooks, and where its development requirements are declared |
| `blockers` | Anything that stops the scripted install: a harness already set up, a hook manager, hooks of the target's own |
| `questions` | What to ask the person, in the words to use, each with a default |
| `suggested_answers` | The answers file, pre-filled from what was found |
| `for_the_agent` | How to put the questions to the person: Step 2 below, in the installer's own words |

If `blockers` names a harness already set up, stop and go to "Updating".

The script looks only for what it was written to look for. Read the target's
top level yourself as well. If you see something that bears on the install
and is not under `facts` (an unusual layout, a second repository inside, a
generated tree), tell the person before you show a plan.

**A repository never pushed.** Check whether the target has a remote branch
(`git branch -r`). If it has commits and no remote branch holds them, push
that history first, before `rig init`: what is pushed before the bootstrap is
never judged. Every commit after the bootstrap is judged by the server as its
commit hook would have judged it, so a repository bootstrapped before its first
push carries commits that were never judged on any remote. Once the shared
branch exists on GitHub, make it the default branch (Settings, General,
Default branch): `rig verify` warns when `origin/HEAD` names a branch the CI
workflow does not run on.

A repository already past that point, whose unpushed history after the
bootstrap would be refused, can settle it once by a ruling:

1. The owner rules where judging starts, recorded with `rig rule <id>`, in a
   commit before the next one.
2. In a commit of its own, `ci.judged_after` in `rig.config.json` names that
   commit in full and the ruling, with a harness-log entry naming
   `ci.judged_after`, and the causal graph and document catalogue `rig regen`
   rebuilt from the entry. The commit may also hold the sessions ledger and
   the test-run log, which its own hook writes into it. The commit gate
   refuses it if anything else is in it, if the ruling is not in force, or if
   a remote already holds the commit.
3. `rig gates --ci` then lists each commit up to the starting point as "not
   judged: before the starting point set by ruling <id>", and judges the rest.

The starting point opens a branch of the person's own (`git push origin
main:<their branch>`). It never opens the shared branch: a checkpoint is still
refused there, and the history reaches it squashed into a tested commit.

## Step 2. Ask

Tell the person what was found, in two or three sentences, so they can
correct a wrong reading. Then ask the `questions` from Step 1 that have no
`kind` and no `ask_when`, as written, in one batch, offering each default.
Skip a question only when the person has already answered it. You are one of
the coding agents the `agents` question asks about: include yourself. The
batch includes how many days the agent's session transcripts are kept
(`retention_days`, offering 3650): the question says what is kept, where, and
what a shorter time costs.

Then walk the person through each question of kind `choice`, one at a time.
These are policy decisions:

- the `mode`: project (the harness is committed and binds every member) or
  personal (one member's, in their own clone, nothing committed; Claude Code
  only, and no requirement is declared; see "A member of a team" below);
- which seeds to take: all, chosen groups, or none;
- where the project declares its IntelliRig requirement, so that every clone
  installs the same version: `pyproject.toml`'s `harness` dependency group,
  `requirements-dev.txt`, `mise.toml`, a "Development setup" section in
  `CONTRIBUTING.md` (in `README.md` where the project has none), or nowhere;
  then, unless the answer is nowhere, `find_links`: where members get the
  wheel. It is the question with `ask_when`, asked right after this one;
- whether code needs an approved plan;
- whether documents are classified;
- whether the data the project stores is classified (`classify_data`);
- whether each shell or PowerShell script a commit stages is linted
  (`script_gate`); the gate reports until the project sets `scripts.enforce`;
- and, when the project has dependencies, whether and how they are checked
  for known vulnerabilities. That one is also a privacy decision: each option
  says what it would install and what it would send off the machine, and the
  choice binds every member who joins later.

Show the question, then every option with its label and what it means, in the
words the inspection gives. The person picks. A reply of "defaults" to the
batch does not answer a choice, and you never pick one for them. What they
leave off is listed again at the end of the install with how to turn it on,
and `rig status` shows it from then on.

Write the answers to a JSON file outside the target, using the keys under
`suggested_answers`. Two answers have no key there: add `classify_data` and
`script_gate` yourself, each with what the person chose. In personal mode set
`requirement` to `none`: `suggested_answers` carries where a project would
declare it, which personal mode refuses. `gates` (extra lines for the
commit gates, such as the target's own lint and tests) and `config` (anything
else for `rig.config.json`, a level-2 release run under `release.level2`
among it) are yours to add when the person asks for them.

## Step 3. Propose

Run the install as a dry run with the answers file. It writes nothing:

```
rig init --answers <answers.json> --dry-run
```

Show the person its output, with a sentence on each thing it lists that they
may not know: what a gate is, what the rules are, what the session guard
does. For a new or simple target that output is the whole plan.

If the dry run ends with `IN THE WAY`, the target has hooks or files of its
own that the install will not touch. Write the plan by hand instead, and
apply it with "Applying by hand".

A plan written by hand contains:

1. **What you found**: the inspection results in a short table.
2. **The configuration**: the complete `rig.config.json` you will write.
   Start from `rig.config.example.json`. Set `grammar.adopted` and
   `compiler.promotion_adopted` to today's date unless the person chose
   otherwise. `requires` holds `intellirig==<version>`. Set what `rig init`
   sets and the example leaves off or holds as a sample:
   `grammar.lookup_from` (today), `compiler.resolve_refs` (true),
   `memory.enforce` (true), `memory.baseline` (`install`) and
   `memory.retention_days`; `plan.enforce` as the person chose, and
   `plan.sealed_from` (the adopted date); `librarian.adopt_requested` as they chose;
   `commit_msg.unit` (true in project mode); `packs`; both `mcp_servers`;
   `release.docs_sweep_from` (today), with `release.docs_describe` and
   `release.docs_cover` empty; in `release.level2` the runs `oracles due`
   (`python -m intellirig.oracles --due`, `waiver`
   `RIG_ALLOW_STALE_ORACLES`) and `mcp health`
   (`python -m intellirig.mcp_health`, `waiver` `RIG_ALLOW_MCP_DOWN`), and in
   `release.harness_runs` the runs `rig verify`
   (`python -m intellirig.verify --harness`) and `mcp health`. With the
   supply-chain pack, `separation.harness` lists
   `rig/supply-chain.json`, `rig/scanner-pins.json` and
   `rig/unpackaged-components.json`.
3. **Files to be added**: every path, and where each comes from. Every one is
   data (rule 1 of `spec/distribution.md`); none is code.
4. **Gates**: the lines of the level-1 manifest and each level-2 run. Use the
   target's own test and lint commands. A level-2 run that executes in a
   container names a `runtime_cmd` and its `requires`.
5. **Seeds**: the person's answer to the seeds question: all (the default),
   the groups they chose (practice rules; craft rules, of which only those
   whose `applies_to` matches the stack, or that have none, are imported;
   templates; guard entries), picked rule by rule or not, or none. Seeds are
   imported into `rig/seeds/intellirig/`, never written into `rig/rules/`.
6. **Agents and packs**: which apply, and what each writes. Each agent's
   settings hold one command line, `rig guard <agent>`; each pack is switched
   on by name in `packs`.
7. **Layout**:
   - New target: the directory tree from `layouts/README.md`, adjusted to the
     languages you found.
   - Established target, reorganisation welcome: a move manifest, one row per
     move (from, to, why), as a separate optional part the person can decline
     without declining the harness.
   - Established target otherwise: no moves.
8. **Existing safeguards**: what each existing hook or hook manager runs,
   and the line of the gates manifest that will run it from then on. The
   hooks themselves cannot stay (step 4 of "Applying by hand").
9. **What is not installed**, and why. Components marked pending in
   `spec/README.md` are listed here.

## Step 4. Wait for approval

Stop. Do not write anything until the person approves the plan in their own
words. If they change the plan, show the changed plan and wait again.

## Step 5. Apply

```
rig init --answers <answers.json>
```

It runs `git init` where the target is not yet a repository. It writes
`rig.config.json` (with `release.docs_describe` and `release.docs_cover`
empty, for the project to fill), the constitution draft, the gates manifest,
an empty `rig/rules/local/`, the plans folder, the change log where the
target has none, each chosen agent's settings, the project's own (empty)
guard entries (`rig/guard-rules.json`), and each pack's settings; imports the
seeds the person chose into `rig/seeds/intellirig/` (`rig seeds import`: the
rules, templates and guard entries of this version, CC0 1.0, kept exactly as
published and locked in `rig.config.json`), and writes an overlay,
`rig/rules/<name>.md`, for each seed rule a guard entry enforces; where the
person took the data-classification template, writes `rig/classification.json`
and `rig/data-ownership.md` and adds its article to the constitution draft;
declares the harness's own surface; adds its lines to `.gitignore` and
`.gitattributes`; writes the harness section into the agent's instruction
file (`CLAUDE.md` for Claude Code, `AGENTS.md` for Codex and Cursor, and
`AGENTS.md` where no agent was chosen), with the "Development setup" section
after it unless that section is itself the requirement's declaration;
declares the requirement where the person chose; writes the number of days
transcripts are kept into `memory.retention_days` and the agent's
`cleanupPeriodDays`; writes the first harness-log entry; builds the generated
stores, the memory index `rig/memory.md` among them; runs `rig join`, which
writes this clone's git hooks into `.git/hooks/`; runs the verifier; and
writes `rig/BOOTSTRAP-RECORD.md`. In project mode it also writes the CI
workflow `.github/workflows/intellirig.yml`, which runs `rig gates --ci` on
every pull request, review of one, merge group and push to the default
branch, and `rig roles --ci` on a pull request or a review, and prints a
suggested `CODEOWNERS` block for the harness's paths, which it does not write
(see "Making it binding" below). In personal mode it declares no requirement,
writes no workflow, and lists the harness's files in `.git/info/exclude` in
place of `.gitignore`. The test-run log, `rig/records/test-runs.jsonl`, gets
its first line from the first release run, and the sessions ledger,
`rig/records/sessions.jsonl`, from the first commit an agent session worked
toward: which model did the work, committed with the work
(`spec/self-evaluation.md`). It never overwrites a file, writes no code into
the tree, and does not commit.

Where Codex is among the agents, the closing steps print one line for each
server, `codex mcp add <name> -- <python> -m intellirig.<module> <repository>`
for `rig-graph` and `rig-docs`, and say to trust the hook with `/hooks`:
Codex reads no file of the project for either.

If it stops with `IN THE WAY`, or the approved plan includes something the
answers file cannot express (folder moves, an existing hook manager), apply
by hand. A level-2 release run, one in a container included, goes in the
answers file's `config`, under `release.level2`.

### Applying by hand

Apply exactly the approved plan, in this order. Every file you write is data.

1. Create a branch in the target if the person works with branches.
2. Write `rig.config.json` as the plan holds it (Step 3, item 2), with
   `requires: ["intellirig==<version>"]`.
3. Import the seeds the person chose: `rig seeds import --include <groups>
   --stack <tags>` (groups: `rules/practice`, `rules/craft`, `templates`,
   `guard`; omit `--include` for all of them). It copies them into
   `rig/seeds/intellirig/` and writes the lock into `rig.config.json`. Never
   copy seed files by hand: `rig seeds --check` compares them with the lock at
   every commit. Create an empty `rig/rules/local/` for the rules this project
   will compile itself. Write the constitution draft: `rig constitution
   --init` (from the seeds' template, or the bare form where no templates
   were imported).
4. Write the gates manifest, `.githooks/fast-gates.txt`, from the plan.
   - No existing hooks: run `rig join`. It writes `.git/hooks/pre-commit`,
     `commit-msg` and `pre-push`, each a few lines that run the installed
     package.
   - A hook manager, or hooks of the target's own: they cannot stay beside
     IntelliRig's. `rig join` refuses while `core.hooksPath` points somewhere
     it did not set, or while `.git/hooks` holds a `pre-commit`, `commit-msg`
     or `pre-push` it did not write. `rig verify` reports either as missing,
     and the surface gate refuses a commit while `core.hooksPath` is set or
     `.git/hooks` holds a live hook `rig join` did not write. So, as the
     approved plan says: add what the existing hooks ran as lines of the
     gates manifest, have the person clear `core.hooksPath` in a terminal
     and move the old hooks aside, then run `rig join`.
5. Create the plans folder (config `paths.plans`); the templates are among
   the seeds. Create the change log (`paths.change_log`) where the target
   has none. Add `rig/reports/`, `__pycache__/`, `.mcp.json` and
   `.cursor/mcp.json` to `.gitignore`, and the line
   `.githooks/fast-gates.txt text eol=lf` to `.gitattributes`.
6. Write `rig/surface.json` from `core/surface.example.json` in the package's
   shipped data, merging each agent's and pack's surface fragment:
   `rig surface --merge <fragment>`. Write the first harness-log entry: the
   bootstrap itself, with `[cause:planned]`, naming `rig/surface.json` and
   `rig/guard-rules.json` in its text. The surface gate requires that record.
7. Each agent's settings: merge the hook groups from the agent's
   `settings.example.json` (Claude Code) or `hooks.example.json` (Codex,
   Cursor) into the target's own settings file. Never overwrite an existing
   settings file. Write `rig/guard-rules.json` as `{"rules": {}}`: the
   project's own entries, applied on top of the seed entries. Set
   `cleanupPeriodDays` in Claude Code's settings, and `memory.retention_days`
   in `rig.config.json`, to the number of days the person chose.

   With the supply-chain pack, write `rig/supply-chain.json` from the pack's
   `supply-chain.example.json` in the shipped data, with `sweep.method` as
   the person chose. Where they chose a method, add the gate
   `python -m intellirig.packs.supply_chain.sweep --check` to the manifest,
   and to `requires` the machine check
   `{"name": "<the method>", "check": "python -m intellirig.packs.supply_chain.sweep --ready"}`.
   Where the person took the data-classification template, run
   `rig classify --adopt`.
8. Declare the requirement where the person chose (Step 2), and add a short
   section to the target's agent instruction file (create `AGENTS.md` if none
   exists) saying that a harness is set up, where its rules are, that gates
   are never bypassed with `--no-verify`, and that the second occurrence of a
   failure shape compiles a rule. The section carries the memory index: an
   `@rig/memory.md` line where the agent's instruction file can import one
   (Claude Code), or the markers `rig regen` copies the index between
   (`AGENTS.md`). It also carries the duties to look up a ruling before
   calling anything open, to record the owner's decisions with `rig rule`, to
   cite a record with its date, and to write the recall refresh into an
   approved plan before code (`rig memory --refresh <plan>`).
9. Declare both servers in `rig.config.json` under `mcp_servers`, as `rig
   init` does: `rig-graph` (command `{PYTHON}`, arguments
   `-m intellirig.graph_server {REPO}`) and `rig-docs`
   (`-m intellirig.docs_server {REPO}`). Then run `rig join` again: the
   join of step 4 ran before the servers were declared. It writes both, for
   this machine, into `.mcp.json` where the target uses Claude Code and into
   `.cursor/mcp.json` where it uses Cursor. Codex reads neither file:
   register each server with
   `codex mcp add <name> -- <python> -m intellirig.<module> <repository>`,
   and trust the hook with `/hooks`.
10. Build the generated stores: `rig regen`.
11. Apply approved moves last, each as `git mv`, in a commit of their own.

The CI workflow, `.github/workflows/intellirig.yml`, has no step here: `rig
init` writes it, and `rig update` offers it to a project in project mode that
lacks it (the update reads the bootstrap record: write it as Step 7 says).
`rig init` lists it under `record_required_for` in `rig/surface.json`, so it
changes only with a harness-log entry; a surface written by hand lists it the
same way.

Never overwrite an existing file. If a path in the plan already exists, stop
and ask.

## Step 6. Verify

The install ran the verifier and printed its output. After applying by hand,
run it yourself: `rig verify`.

Every check prints a verdict. `0 missing` is required; advisories are reported
to the person and are theirs to decide. Then stop before the first commit:
show the person what the install added (`git status`) and what `rig verify`
said, and ask whether to commit it. Only on their word, stage those files by
name, never with `git add -A`, which would stage their own work too, and
commit with `git commit -m "H-1: Bootstrap the harness"`. That commit proves
the gates fire. Once the guard is loaded it asks the person before an agent's
`git commit` or `git push` in any case. If a gate fails, fix what it names. Do
not bypass it. In personal mode there is no commit: `git status` shows the
same as before the install.

## Step 7. Record and report

The person's policy choices are applied by the install. "Plans required" is
on from the install (the bootstrap commit itself is exempt), and the
data-classification template and the script gate are in place where the
person took them. "Classify documents" needs the person: the install's
closing steps say how, and `rig status` shows it as asked for and not yet on
until it is done. Do not leave it undone without telling them.

If the person chose a dependency sweep method, it is written in
`rig/supply-chain.json` and its gate is on. If this machine lacks the scanner
they chose, the verify output the install prints has a `MISSING` row for the
sweep's method, and the install ends there, before its closing steps: tell
them what to install, and do not switch to another method. After the first
commit, run `rig sweep`, show them the findings marked ANSWER, and commit the
record. The sweep pins the lockfiles git tracks. One it prints as not tracked
is not compared: if the project installs from it, add it with `git add` and
sweep again; if it sits in a folder git ignores, leave it.

**Present the constitution.** The install wrote a draft to
`rig/constitution.md`. A constitution is the foundation an AI project stands
on: an agent writes most of the code, and the only limits on it are the ones
written down. Show the person the articles (`rig constitution`), ask what this
project must never do whatever a customer or a task asks, and write their
answers into the last section as articles. They ratify it; you never do:
`rig constitution --ratify --reason "<why>"`. Until then it is a draft, and
`rig status` says so.

**Move the agent's own memory in.** If the installer said the agent keeps
memory for this project outside the repository, it is unshared and unchecked.
`rig harvest` lists it: Claude Code's memory folder for the project, the one
agent's it reads. Draft each lesson as a rule in `rig/rules/` or a log
entry, and let the person keep, edit or drop each one; an instruction they
once gave becomes a ruling only from their words typed now, as an ordinary
message (`rig rule`). `rig harvest --land <file> --into <path>` records where
each file went, `rig harvest --land <file> --dropped` that the person dropped
what is left of it, and the person deletes the files with
`rig harvest --delete` in a terminal: it removes only what has landed or was
dropped.

If the person left plans off and wants them later, set `plan.enforce` to true
in `rig.config.json` and commit that change on its own. A commit is judged by
the config committed before it, so that commit needs no plan, and every commit
after it does. Turning plans off again is judged the same way: it needs a plan
the owner approved. Every gate reads the committed config, not only the plan
gate: a commit that turns off `separation.enforce`, `librarian.enforce` or
`memory.enforce` is still checked by that gate, and an edit to
`rig.config.json` takes effect from the commit after the one that commits it.

If the person chose to classify documents, adopt the librarian now, following
"Adopting it in an existing project" in `spec/librarian.md`.

The install wrote the rule manifest and set `memory.enforce` to true: from
the first commit a rule cannot change or disappear without a manifest row or
a ruling. `memory.baseline` is `install`: every rule the install commit holds
must stay in the index or leave it by ruling.

If the person named terms the project must never mention (a former name, a
client), ask them to hash each one themselves, `rig privacy --hash` reading
from its input, and to add the hashes to `privacy.term_hashes`. Never write a
term into the config, a file or a commit message yourself.

Tell the person about the self-evaluation tools, which are run by hand: at
the end of a unit of work, `rig scorecard --unit latest --write` scores it;
`rig oracles --open` lists what disagrees. Nothing is scored during bootstrap.

Complete `rig/BOOTSTRAP-RECORD.md`. The install wrote the date, the version,
the answers, what was installed and the verify output. Add what you found in
Step 1 and each question with the person's answer. After applying by hand,
write the whole record yourself, in the form `rig update` reads: a line
`- source: intellirig <version>`, and a section `## Answers` holding the
answers as one fenced `json` block. Without that file, or without the
answers in it, `rig update` stops. Commit it only on the person's word,
staging it by name (in personal mode it stays uncommitted, like every harness
file).

Tell the person to start a new agent session. Hooks and MCP servers are
loaded when a session starts, so the session that ran the bootstrap is not
guarded by it.

Report to the person: what was installed, what was skipped and why, every
advisory, and what they do next. Tell them the commit workflow the gates
expect: stage the change, run `rig regen`, stage what it wrote, commit with a
subject that starts with the unit of work (`H-<n>: ` for a harness change,
the project's own unit label for a product change; not checked in personal
mode). `rig regen` rebuilds every generated store: the rule manifest, the
registry, the causal graph and the record of moves under `rig/records/`; the
memory index `rig/memory.md`, and its copy in an instruction file that
carries the markers (`AGENTS.md`); the `index:` line of a rule of the
project's own that had none; each declared role's skill under
`.claude/skills/`; and last, where the project keeps a document catalog or
enforces the librarian, the catalog. Stage whichever of these changed. The
agent's `git commit` and `git push` wait for the person to confirm each one.

## Joining: every other member, once per clone

The harness travels with the repository; the package does not. Each member,
after cloning:

1. Installs `rig` for their user, once per machine, at the version the
   project requires: `uv tool install intellirig==<version>` (the
   "Development setup" section the install wrote gives the exact line). An
   install only in the project's virtual environment is not enough for an
   agent started from an editor.
2. Runs `rig join`. It writes the clone's git hooks into `.git/hooks/`
   (`pre-commit`, `commit-msg` and `pre-push`) and, for this machine, the MCP
   servers' registrations: into `.mcp.json` where the project uses Claude
   Code, and into `.cursor/mcp.json` where it uses Cursor. Neither is
   committed. For Codex it writes no file: the member registers each server
   with `codex mcp add <name> -- <python> -m intellirig.<module> <repository>`
   and trusts the hook with `/hooks`. In personal mode, where `.mcp.json` is
   the team's own tracked file, it leaves that file alone and prints a
   `claude mcp add --scope local` line for each server.

Each hook is written by the package's `githooks` module and carries its mark,
so `rig join` rewrites only its own hooks and `rig leave` removes only those.
A hook runs the package by the absolute path of the interpreter that has it,
then an IntelliRig `rig` on `PATH`, and otherwise refuses with the instruction
that fixes it. Where `rig.config.json` is neither committed nor present, it
lets the commit through.

`rig join` also says which `rig` the shell finds and what the agents' hooks
will meet, and removes the personal `rig` launcher that an IntelliRig from
before the package installed. `rig command --where` says which `rig` the
shell finds at any time; `rig command` removes an old launcher as well.

Until `rig` is installed, the agent's session guard refuses every tool call
with these instructions. Git checks nothing in a clone until `rig join` has
written its hooks; the CI check judges each commit of a pull request whatever
a clone ran. When the project moves to a newer version, the requirement
changes in a commit; each member installs that version (`uv tool install
--force`, with the line in the "Development setup" section) and runs
`rig join` again. A member running another version is stopped with the
command that installs the right one.

## A member of a team: trying it, proposing it, removing it

**Try it in personal mode first.** On a team that has not adopted IntelliRig,
one member can use it in their own clone without touching the team's
repository: answer `personal` to the install's `mode` question. Every
harness file goes under `rig/` and is hidden from git in this clone only
(`.git/info/exclude`); the guard's entries go in `.claude/settings.local.json`
and the instructions in `CLAUDE.local.md`, neither of which is committed.
`git status` stays clean, and a commit that would stage a harness file is
refused. Commit subjects stay as the team writes them: the unit check is off
in personal mode. Personal mode supports Claude Code only, because Codex and
Cursor have no per-person settings file for the guard, and it declares no
requirement: an answers file that names another agent, or a `requirement`
other than `auto` or `none`, is refused.

**Back out at any time** with `rig remove` in the clone. It removes
everything the install and `rig join` wrote, and leaves every tracked file as
it was. Your records go with it, so it asks you to choose:
`--keep-records <folder>` (copied outside the clone first) or
`--discard-records`. `rig remove` is a person's command, run in a terminal:
the session guard refuses it from an agent.

**Propose it to the team** with `rig promote --branch <name>`. On a new
branch it turns your personal setup into the project's: it sets `mode` to
`project` and turns the unit check on; the harness files are no longer
hidden, and IntelliRig's lines go into `.gitignore` and `.gitattributes`; the
guard's entries move to `.claude/settings.json` and the instructions to
`CLAUDE.md`; it declares the requirement where `rig init` would, never with a
wheel folder; it writes the CI workflow and the harness-log entry the commit
needs; and it runs `rig join` and `rig verify`. The harness's files stay
under `rig/`, where the records name them. It refuses a setup already in
project mode, a branch that exists, a branch name it does not accept, and a
repository with no commit yet. It commits nothing and shows what changed.
Review that, commit it (the commit's gates run), push the branch and open a
pull request.

- **A reviewer who checks the branch out needs `rig` installed** at the
  version it requires. Without it, the guard refuses their agent's every
  call, because the branch they checked out says the harness is in force.
  Reading the pull request on GitHub needs nothing.
- **After the merge, each member installs `rig` and runs `rig join`** in
  their clone, as under "Joining" above.
- **`rig gates --ci`, run as a required CI check, is the one gate a member
  cannot skip.** A member can skip the local layers: not run `rig join`,
  switch hooks off, commit with `--no-verify`. The workflow
  `.github/workflows/intellirig.yml` judges each commit of every pull request
  as its commit hook would have, by the config and gates committed before it.
  It runs on a pull request, a review of one, a merge group and a push to
  the default branch, and reads pull requests (`pull-requests: read`): on a
  pull request or a review it also runs `rig roles --ci`, which holds the
  merge to each declared role's ruling and passes where no roles are
  declared.

### Making it binding: the repository's settings

IntelliRig does not change a repository's settings; only a repository
administrator can. These make the check binding:

- **Branch protection on the default branch**: the IntelliRig check
  required, a review required, administrators included (so the rule holds
  for them too).
- **A `CODEOWNERS` entry** for the harness's paths, with "Require review from
  Code Owners" turned on in the branch protection. A pull request runs the
  workflow as the pull request has it, so a change to
  `.github/workflows/intellirig.yml` that skipped `rig gates` would still
  report the check as passed; a code owner's review is what stops it. The
  install and `rig promote` print a block to start from, with a placeholder
  for your maintainers team; they do not write the file. It lists the
  workflow, `rig.config.json`, `rig/`, the gates manifest, then each settings
  file on the surface. For a project that uses Claude Code:

  ```
  /.github/workflows/intellirig.yml  @your-org/harness-maintainers
  /rig.config.json                   @your-org/harness-maintainers
  /rig/                              @your-org/harness-maintainers
  /.githooks/fast-gates.txt          @your-org/harness-maintainers
  /.claude/settings.json             @your-org/harness-maintainers
  /.claude/settings.local.json       @your-org/harness-maintainers
  ```

- **For an organization, a ruleset** that requires the IntelliRig workflow
  from a repository and ref the organization pins, so a pull request cannot
  change the workflow that judges it.
- **Forks.** A fork carries the harness files but not the protection,
  required checks or rulesets: IntelliRig binds this repository, not copies
  of it. A pull request from a fork is judged by this repository's
  protection: the workflow runs with no secrets (after a maintainer allows it,
  for a first-time contributor), and the check refuses what it refuses from a
  member. The maintainer's required review is the approval that counts.
- **Bots.** A Dependabot or Renovate pull request that changes only
  dependency manifests and lock files needs no plan; anything else in it is
  judged as usual. A bot that pushes with the workflow's own `GITHUB_TOKEN`
  starts no check, so a bot that must be checked pushes with an app token.
- **CI reaches the package** as the workflow was written: with
  `uv sync --group harness` where the requirement is in the `harness`
  dependency group of `pyproject.toml`; otherwise with
  `pip install intellirig==<version>`, followed by
  `pip install -r requirements-dev.txt` where the requirement is declared
  there. The workflow pins the version. Where the IntelliRig that wrote it
  was installed from a wheel, the `pip` step also pins that wheel's hash
  (`--require-hashes`). The workflow names no wheel folder and no index of
  the project's: the `pip` step installs from pip's default index.

### Removing it from the project

Removing IntelliRig is a pull request, like adopting it, and `rig remove` is
the only way a removal passes. It is a person's command, run in a terminal:
the session guard refuses it from an agent. Run `rig remove --branch <name>`:
on a new branch it removes the machinery (the guard's entries, the harness
section of the instruction files, the requirement, IntelliRig's own lines in
`.gitignore` and `.gitattributes`, the workflow, the gates manifest,
`rig.config.json` and `rig/`), keeps what the project produced (the two
logs, the plans, the decision notes, the scorecards, the test-run log, the
sessions ledger, the constitution with its ratifications, and its own rules;
`--all` removes those too, all but the harness log), writes into the harness
log the entry the removal commit needs, and commits nothing. A partial or
unrecorded removal is refused. While the check is required, the removal's
pull request cannot merge until an administrator lifts the requirement: both
are the team's acts, on the record.

After the removal is merged, each member pulls and runs `rig leave` for what
is left in their clone (the hooks and server registrations). Remove first,
then uninstall the package: with the harness still in force and the package
gone, every commit and call stops and asks for the package. By hand, in a
clone where the package is already gone: delete `.git/hooks/pre-commit`,
`.git/hooks/commit-msg` and `.git/hooks/pre-push`, and the `rig-*` servers
from the agents' settings.

### What the agent's transcripts keep, and for how long

IntelliRig copies no transcript and no image. Claude Code keeps every
session of the project (what was typed, pasted text and images included) on
each person's own machine, under their home folder, never in the repository.
The guard reads the typed text of a person's turns there to prove that an
approval or ruling is their own words. The sessions ledger takes from the
same files which model did the work and its token counts; a line of it holds
no prompt, no tool content and no path. It takes the same, and Codex's
version, from the session files Codex keeps under the person's home folder.
Claude Code deletes a session after 30
days by default, and an approval older than the retention can no longer be
proven. So the install asks how many days to keep them, offering 3650, and
writes the answer into `cleanupPeriodDays` (in `.claude/settings.json`, or
`.claude/settings.local.json` in personal mode) and `memory.retention_days`.
That is a data-retention choice: the team decides it against its own
data-retention policy before adopting IntelliRig.

## Try it on a test project

A sequence to see the whole path on one machine. It installs IntelliRig from
PyPI; to try a build of your own clone instead, build the wheel into any
empty folder `<wheels>` (`python -m pip wheel --no-deps -w <wheels> <clone>`)
and add `--find-links <wheels>` to each install line. The commands work in
PowerShell and in Git Bash.

```
# 1. Install rig for your user and add the skill
uv tool install intellirig
rig --version                     # intellirig <version>
rig init --install-skill

# 2. A test project
mkdir demo
cd demo
git init
echo "print('hello')" > app.py
git add app.py
git commit -m "the product so far"
```

3. Open `demo` in your coding agent and type `/intellirig-bootstrap`
   (`$intellirig-bootstrap` in Codex). The agent inspects the project, asks
   its questions (the wheel folder among them: none, or `<wheels>` for a
   build of your own), shows
   the plan, and installs only when you say yes. It then shows you what the
   install added and asks before it commits; on your word it stages those
   files by name and makes the bootstrap commit, which runs every gate through
   `.git/hooks`.
4. Start a new agent session. The session guard is now active.

A teammate, on another machine or user account (with `--find-links <wheels>`
and the wheel at the same path, for a build of your own):

```
uv tool install intellirig==<version>
git clone <demo> demo-clone
cd demo-clone
rig join
```

Then edit a file and commit: the gates run. To see what a member meets
without IntelliRig, start an agent session in the clone before the `uv tool
install` line: every tool call is refused with the install instruction, and
`git commit` is refused after `rig join` once `uv tool uninstall intellirig`
has removed it.

## Updating

For a target whose harness is already set up. First close every editor and
agent session open on a project that uses IntelliRig: they run the installed
`rig`, and on Windows `uv tool install --force` otherwise fails with "Access
is denied" while one of them holds it. Install the newer version of the
package, then from the target's root:

```
rig update --to <version> --dry-run
rig update --to <version>
```

Show the person what the dry run prints, and wait for a yes before the
second line. Name the version: a copy of `rig` in an active virtual
environment answers before the one installed for the user, and only `--to`
makes a copy of another version refuse. The refusal says which version is
running, from where, and every other copy the machine holds. From 0.24.0 an
update also stops, writing nothing, when the machine holds a newer `rig` than
the one running, and names the command that runs the newer one by its path.
`--add-pack <pack>` switches on a pack at the same time.

Before it writes anything, the update looks at the whole working tree. With
work not committed, a person at a terminal is asked whether to set it aside
(`git stash`, new files included) until the update is committed, or to go on
with it in place; with no terminal the update stops and lists the paths,
because moving a person's work is theirs to decide. At the version already
running, with nothing to add, it writes nothing and says so; `rig update
--refresh` rewrites the hook settings and the harness sections anyway.

The update is one transaction. It keeps a journal in the clone's git
directory, never in the tree, of the tree it found and of every file it
wrote (`rig-update.json`, kept by `update_journal.py`). It prints what to do
next, and three commands finish it:

| Command | What it does |
|---|---|
| `rig update --stage` | Stages exactly the files the update wrote. A file that already held the person's change is named and left for `git add -p`. |
| `rig update --undo` | Before the commit: puts back the tree the update found, and the work set aside. It refuses, changing nothing, when a file it wrote has changed since, or once the update is committed (then `git revert`). |
| `rig update --restore` | After the commit: brings back the work set aside. A generated store in conflict takes the committed copy (run `rig regen`); any other conflict is left for the person, and `rig update --restore --done` ends it. |

Then each teammate closes their editors and agent sessions, installs this
version and runs `rig join`, and everyone starts a new agent session. While a
journal is kept, `rig update` refuses to run again and `rig verify` names the
step that remains.

What the update offers (the list is below) is asked yes or no only of a
person at a terminal. Run by an agent, it takes none of the offers and lists
each as offered, not added. To take one, the person runs `rig update` in a
terminal themselves: in place of the agent, or again once the update is
committed.

If it lists added rules that resemble one the project wrote, put each pair to
the person with its three choices: keep both, linked (the usual answer,
because the project's rule holds its own strikes and rulings; it gains
`relates: [{to: <seed>, kind: see-also}]`); adopt the seed in its place
(`rig seeds adopt <project rule> <seed>`); or decline the seed
(`rig seeds decline <seed> --reason "<their words>"`). Do not choose for
them, and do not retire a rule by deleting its file.

What an update does, and never does:

| | |
|---|---|
| Updated | The requirement in `rig.config.json` and the project's manifest; the declared surface; each agent's hook settings; the harness section of the instruction file and the "Development setup" section; the CI workflow, where the project has one, with the new pinned version (the update writes that file whole and names each line it replaces, as "it replaced <n> line(s) the new file does not hold", and the dry run names them as "would replace": a step the project added to the workflow is put back by hand afterwards). `rig join` and `rig verify` are run, and then `rig regen` rebuilds every generated store, the document catalog last, after the last file the update writes. |
| Added | Gates this version has and the project lacks, but for the two that are offered and added only on a yes: the role-skills gate and the script gate. The project's own gate lines, and any gate it switched off, stay as they are. |
| Seeds | `rig seeds update` to this version: `rig/seeds/intellirig/` and its lock are replaced with the chosen groups of this version. A new seed rule or guard entry arrives proposed, not in force, until the person accepts it (`rig seeds review`; `seeds.new: "accept"` in the lock puts new seeds in force at once). A changed rule in force is applied, and review shows its difference. A changed guard entry is held at the earlier version until accepted. Each new seed rule is compared with the project's own rules in `rig/reports/seed-update.md`. |
| Never touched | The constitution (a draft takes an offered article only on the person's yes), both logs (but for the update's own entry in the harness log), the plans, the project's rules and overlays in `rig/rules/`, `rig/guard-rules.json`, every recorded strike, and every `rig.config.json` key but these: `requires`, `packs`, the seed lock, what the person accepts of the offers listed below, three keys under `release` added where the project lacks them (`docs_sweep_from`, set to the day of the update, and `docs_describe` and `docs_cover`, both empty), and, with the supply-chain pack on, `separation.harness`, which gains the pack's three files. A value the project set in a `release` key or in `separation.harness` is kept; `requires` is rewritten to name this version, with the project's other requirements kept. |

The update stops, writing nothing, when a new seed rule would take the name
of one of the project's rules (adopt the seed, or rename yours with
`rig seeds rename-local`), or when a seed rule the project has an overlay on
leaves (detach it with `rig seeds detach`, keeping it as the project's own,
or decline it first).

**A version that moved the harness's files** ships a migration, and `rig
update` runs it first. It runs every migration between the project's version
(its pinned requirement) and the installed one, oldest first. All of them
are planned before anything is written, and the dry run lists each one's
changes. While a migration is due, the update refuses to run with
uncommitted changes in the harness's own files, even when the person keeps
other work in place. In project mode, any update refuses while an earlier one
is applied and not committed, and names `rig update --undo`. In personal mode git does not see the harness's
files, so it cannot undo an update there, and `rig update` says so. A project
set up before IntelliRig 0.12.0 (its rules planted in `rig/rules/practice/`
and `rig/rules/craft/`) is moved this way:

- the planted rules and templates it never changed are removed, and the
  seeds take their place;
- a strike or other overlay change goes into the rule's overlay;
- a rule changed beyond that, or one the seeds no longer have, becomes its
  own in `rig/rules/local/`;
- guard entries it changed or added stay its own.

It needs `rig/records/shipped.json`, which 0.11.0 wrote. Without that file
the update stops and says how to set the project up again with `rig init`.

The other migrations:

| Brings a project to | What it adds |
|---|---|
| 0.13.0 (`0.13.0-recall`) | An empty rulings store; where plans are required, `memory.refresh_from` and `plan.standing_from` set to the day of the update; the project's own rules filed in the memory index. |
| 0.17.0 (`0.17.0-ci`) | In project mode, the committed test-run log, `rig/records/test-runs.jsonl`, empty. Its notes say to run `rig join` in each clone, which writes the new `pre-push` hook, and in project mode to require the CI workflow's check on the default branch once it is merged. |

0.20.0 needs no migration: `rig update` replaces the guard's hook command in
the agent's settings with the one that needs only `git` and `sh`, registers
the guard for `SessionStart` and `PreCompact`, and adds both to the surface.
The sessions ledger appears with the first commit after the update.

0.21.0 needs no migration either. The session guard's two script entries,
`guard:shell_script` and `guard:powershell_script`, arrive proposed like any
new seed, with the five rules beside them; `rig seeds review` shows them and
`rig seeds accept` puts them in force. Install ShellCheck on the machine
before accepting them (Step 0): once in force, the guard refuses a script
run or a recursive delete while ShellCheck is absent. `rig update` also asks
whether to add the script gate to the commit gates, and `rig join` says what
the machine lacks for either.

0.22.0 needs no migration either. `rig update` adds `release.docs_cover` to
the configuration as an empty list, and nothing is checked against it until
the project lists files there. The three guard entries that name a rig
command, `guard:person_only_rulings`, `guard:gate_bypass` and
`guard:gate_output_truncated`, now read the command however it is started. A
changed guard entry is held at the version the project had until a person
runs `rig seeds review` and `rig seeds accept`; until then the project keeps
the narrower refusals. `rig regen` now rebuilds the document catalog last,
where the project keeps one, and a release run of a project that enforces
the librarian stops before its tests while the catalog is stale; a project
that wants the run to go on sets `release.stop_before_runs` to an empty
list.

0.23.0 needs no migration either. `rig update` registers the guard for
`PostCompact` in the agent's settings and takes it out of `PreCompact`, so a
compaction is recorded when it has completed and a guard that cannot start
no longer refuses one. The surface allows `PostCompact` and no longer
`PreCompact`. A hook of the project's own under `PreCompact` stays in the
settings; as after any update up to 0.25.5, what the project added to its
surface for a hook of its own (its command, and here the event) has to be
added again. From 0.25.6 an update keeps what a project added to its
surface, and a project that updates from 0.20.0 to 0.22.0 goes on allowing
`PreCompact` there, with nothing registered under it.
From the first commit after the update, a commit that closes a unit prints
one line saying the next unit starts best in a new session, and `rig status`
lists the sessions on the machine that closed one. The guard entry that puts
the next plan in such a session to the person,
`guard:next_plan_in_a_closed_session`, arrives proposed with its rule,
`a-new-unit-starts-in-a-new-session`; `rig seeds review` shows them and
`rig seeds accept` puts them in force. Until a person accepts them nobody is
asked at a new plan.

0.24.0 needs no migration either. The update now writes a journal and offers
`--stage`, `--undo` and `--restore`, as above, and asks about work not
committed before it writes. Its own commit passes the gates it meets: the
`dev`-list edit takes out only the requirement's line, the classification
file is no longer counted as product code, and the stores and the document
catalog are rebuilt after the plan draft. A project that tracks `uv.lock` is
told to run `uv lock` and commit the lock apart. The script check's time
limit is the project's to set (`scripts.seconds` in `rig.config.json`,
default 7, from 1 to 120), and a refusal for time says the seconds it had.

0.25.0 needs no migration either, and changes nothing a project holds. It was
never published. 0.25.1 needs no migration either: `rig gates --ci` judges an
approved plan on a machine with no git identity. It was never published.
0.25.2 needs no migration either: the CI workflow is valid YAML when IntelliRig
was installed by version, and `rig update` rewrites a project's workflow for
the new version. It was never published. 0.25.3 needs no migration either:
`rig update` gives Claude Code's `Stop` hook its own command, so a session
ends when IntelliRig is not installed, and the commit hook judges what a
commit holds, not what the checkout holds. It was never published. 0.25.4
needs no migration either: the dependency sweep pins only the lockfiles git
tracks and names any other it finds, so a lockfile in a folder git ignores
no longer blocks every commit. A record made before it may pin such a file:
the gate names the files and says to run `rig sweep`, and one sweep writes
the record in the new shape. It is the first version on PyPI: from it,
`uv tool install intellirig==<version>` works without a folder of wheels.
0.25.5 needs no migration either, and changes nothing a project holds: the
missed-pickup oracle reads a file's whole path in a deferral's words, so a
longer path that ends in a changed file's name is no longer reported, and
the package's page on PyPI shows the logo and the Python versions.
0.25.6 needs no migration either, and changes nothing a project holds: a
requirement whose program a machine lacks is a `MISSING` row and never a
traceback, a log entry can overturn a plan other than the one it cites, the
commit that sets `ci.judged_after` may hold the sessions ledger and the
test-run log its hook writes, a message queued while the agent worked is
named wherever a person's words are proven, `rig update` names each line of
the CI workflow it replaces and keeps what a project added to its surface,
and the package's page links to the site.
0.25.7 needs no migration either, and nothing a project holds moves or
changes shape. The session guard refuses a hook call it cannot read as a
call: empty input, and an object that names no tool in `tool_name`, each of
which was let through with nothing judged; an agent that calls
`rig guard claude-code` or `rig guard codex` with another contract's field
names is therefore refused on every call, and the refusal names the fields
that arrived. `rig approve <plan> --show` exits 1 when it prints a
`PROBLEM:` line. The guard's cache stays out of a project whose temporary
folder is the project itself. `rig compiler --check` prints a seed's check
that the project does not run under `seed:` and counts it apart from the
backlog. A release run's line in the test-run log gains `content`, so a
commit made again with `git commit --amend` finds its run with `rig
test-runs verdict`; a line written before is read as it was. `rig oracles`
no longer holds a deferral against a unit when a later entry of the same day
declared it. One thing a project may newly be refused: a rule whose
`occurrences` or `refused` holds an item that is not a date (a mapping, a
number, other text) now fails `rig compiler --check`, and so a commit. Write
each strike as its date, `"2026-12-01"`, and keep what else the item held in
the rule's text.
0.25.8 has a migration that changes no file and tells a project with Codex
one thing to do. The session guard never ran in Codex on Windows before this
version: `rig update` writes a hook line that does, and each member then
trusts the changed hook again with `/hooks` in Codex. The sessions ledger
holds a Codex session's tokens and version, read from the session's own file
at the commit; lines written before stay as they are. Two things a project
may newly be refused, both by `rig surface` and so at a commit: a hook whose
`commandWindows` is not on the declared surface, and a hook that starts the
guard with `async` true, which could block nothing.

Besides the migrations, `rig update` offers what this version has and the
project lacks, asking yes or no at a terminal and never switching anything on
silently: the unit check on commit subjects (not in personal mode); the
lookup and rule-reference checks; the data-classification template; taking
out a wheel-folder line an earlier install wrote into a shared file, and
moving IntelliRig into the `harness` dependency group; the tested-commit
article for the constitution (written into a draft, shown to the person to
ratify when it is ratified); the CI workflow
`.github/workflows/intellirig.yml` (project mode); the role-skills gate
(`rig skills --check`); the script gate, which lints each shell or PowerShell
script a commit stages (0.21.0); each default release run it lacks: `mcp
health` where the project declares an MCP server, `oracles due`, and `code
graph fresh` where it declares a code-graph server; and each run of the
harness level it lacks, made by a commit that stages the harness log: `rig
verify` and `mcp health`. New guard entries, such as the ones that ask before
the agent's `git commit` and `git push`, arrive proposed, for
`rig seeds review`.

While the installed IntelliRig is newer than the project requires, the
session guard allows only `rig update`, with `--dry-run`, `--to <version>`
or both. Run the dry run, show the person what it prints, then run the
update. `--stage`, `--undo` and `--restore` are run once the project is
current, or by the person.

The update writes its own entry in the harness log and a line in the bootstrap
record. Where plans are required, it also drafts a plan for the update:
present it to the person, record their approval in it in their own words,
then commit. A setting this version adds takes its default, and the update
switches on nothing but the gates the table above lists. The one date it
sets without asking, `release.docs_sweep_from`, is the day from which a release's audit
owes a documentation sweep, checked where the project runs
`release_artifacts`.

`rig update` reads the bootstrap record for the answers the project was set
up with, and stops where the record is missing or holds no `## Answers`
block. A project set up by hand updates like any other once its record is in
the form Step 7 gives. Without one, do it by hand: compare the folders, and
apply the table above yourself.

## Contributing back

A project that compiles a rule likely to hold elsewhere (transfer `practice`
or `craft`) can offer it upstream: `rig contribute <rule>`. See
`CONTRIBUTING.md`. Strip everything specific to the project first: names,
paths, vendors, incidents.
