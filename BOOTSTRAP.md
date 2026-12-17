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
it, and for that it needs ShellCheck. Install the package with its extra,
`intellirig[shellcheck]`, which brings ShellCheck on Windows x64, macOS and
Linux x64; on another machine install the system's package (`apt install
shellcheck`, `brew install shellcheck`). On a Mac or Linux machine where
PowerShell scripts are run, PowerShell 7 (`pwsh`) is needed too. While
ShellCheck is absent, the guard refuses a script run or a recursive delete
and names the install line; every other command is untouched. `python
preflight.py` and `rig join` report it.

Check whether IntelliRig is already installed: `rig --version` prints
`intellirig <version>`. If it does not, tell the person what you will install
and where, get a yes, and install it for their user, once per machine:

```
uv tool install intellirig            # or: pipx install intellirig
uv tool install "intellirig[shellcheck]"   # the same, with ShellCheck for the script check
```

IntelliRig is not on PyPI yet, so today that line needs the folder of wheels
the person built or was given: `uv tool install intellirig --find-links
<folder>`. Ask for the folder; never guess one. That puts `rig` in the person's own bin folder, where every terminal, editor
and coding agent finds it, whatever the project is written in. An
organisation that serves packages from a folder or an internal index adds
`--find-links <folder>` or `--index-url <index>`. Never install it into the
system Python, and do not rely on a copy only in the project's virtual
environment: an agent started from an editor does not see that environment,
and the session guard refuses every call. The project's declared requirement
(step 5) pins the version; that is what CI and containers install from.

Then, once, add the bootstrap skill: `rig init --install-skill`. In the
project, `/intellirig-bootstrap` (Claude Code, Cursor) or
`$intellirig-bootstrap` (Codex) runs the steps below.

IntelliRig is not yet published to a public index. Until it is, build the
wheel from a clone (`python -m pip wheel --no-deps -w <folder> <clone>`) and
install from that folder with `--find-links <folder>`. Pass the same folder
as `find_links` in the answers file. It is one machine's path, so the install
never writes it into a file the project commits: the "Development setup"
section it writes tells each machine to name its own folder in its own uv
settings file (`uv.toml`).

After installing, `rig --version` must print the version. If the `rig`
command is not found, the environment is not active in this shell: activate
it, or install it as a tool.

## Step 1. Inspect (read-only)

```
rig init --inspect
```

It prints JSON with four parts:

| Part | What it is |
|---|---|
| `facts` | What the target holds: whether it is new or established, its languages, dependency manifests, Dockerfiles, CI, existing agent files and hooks, and where its development requirements are declared |
| `blockers` | Anything that stops the scripted install: a harness already set up, a hook manager, hooks of the target's own |
| `questions` | What to ask the person, in the words to use, each with a default |
| `suggested_answers` | The answers file, pre-filled from what was found |

If `blockers` names a harness already set up, stop and go to "Updating".

The script looks only for what it was written to look for. Read the target's
top level yourself as well. If you see something that bears on the install
and is not under `facts` (an unusual layout, a second repository inside, a
generated tree), tell the person before you show a plan.

## Step 2. Ask

Tell the person what was found, in two or three sentences, so they can
correct a wrong reading. Then ask the `questions` from Step 1 that have no
`kind`, as written, in one batch, offering each default. Skip a question only
when the person has already answered it. You are one of the coding agents the
`agents` question asks about: include yourself. The batch includes how many
days the agent's session transcripts are kept (`retention_days`, offering
3650): the question says what is kept, where, and what a shorter time costs.

Then walk the person through each question of kind `choice`, one at a time.
These are policy decisions:

- the `mode`: project (the harness is committed and binds every member) or
  personal (one member's, in their own clone, nothing committed; see "A
  member of a team" below);
- which seeds to take: all, chosen groups, or none;
- where the project declares its IntelliRig requirement, so that every clone
  installs the same version: `pyproject.toml`'s `harness` dependency group,
  `requirements-dev.txt`, `mise.toml`, a "Development setup" section in the
  README, or nowhere; then, unless the answer is nowhere, `find_links`: where
  members get the wheel;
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
`suggested_answers`. `gates` (extra lines for the commit gates, such as the
target's own lint and tests) and `config` (anything else for
`rig.config.json`) are yours to add when the person asks for them.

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
   otherwise. `requires` holds `intellirig==<version>`.
3. **Files to be added**: every path, and where each comes from. Every one is
   data (decision 4 of `spec/distribution.md`); none is code.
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
8. **Existing safeguards**: how each existing hook or hook manager is kept.
9. **What is not installed**, and why. Components marked pending in
   `spec/README.md` are listed here.

## Step 4. Wait for approval

Stop. Do not write anything until the person approves the plan in their own
words. If they change the plan, show the changed plan and wait again.

## Step 5. Apply

```
rig init --answers <answers.json>
```

It writes `rig.config.json`, the constitution draft, the gates manifest, each
chosen agent's settings, the project's own (empty) guard entries
(`rig/guard-rules.json`), and each pack's settings; imports the seeds the
person chose into `rig/seeds/intellirig/` (`rig seeds import`: the rules,
templates and guard entries of this version, CC0 1.0, kept exactly as
published and locked in `rig.config.json`); declares the harness's own
surface; declares the requirement where the person chose; writes the number
of days transcripts are kept into `memory.retention_days` and the agent's
`cleanupPeriodDays`; writes the first harness-log entry; builds the generated
stores; runs `rig join`, which writes this clone's git hooks into
`.git/hooks/`; runs the verifier; and writes `rig/BOOTSTRAP-RECORD.md`. In
project mode it also writes the CI workflow `.github/workflows/intellirig.yml`,
which runs `rig gates --ci` on every pull request, merge group and push to the
default branch, and prints a suggested `CODEOWNERS` block for the harness's
paths, which it does not write (see "Making it binding" below). In personal
mode it declares no requirement and writes no workflow. The test-run log,
`rig/records/test-runs.jsonl`, gets its first line from the first release
run, and the sessions ledger, `rig/records/sessions.jsonl`, from the first
commit an agent session worked toward: which model did the work, committed
with the work (`spec/self-evaluation.md`). It never overwrites a file, writes no code into the tree, and does not
commit.

If it stops with `IN THE WAY`, or the approved plan includes something the
answers file cannot express (folder moves, an existing hook manager, level-2
release runs in a container), apply by hand.

### Applying by hand

Apply exactly the approved plan, in this order. Every file you write is data.

1. Create a branch in the target if the person works with branches.
2. Write `rig.config.json`, with `requires: ["intellirig==<version>"]`.
3. Import the seeds the person chose: `rig seeds import --include <groups>
   --stack <tags>` (groups: `rules/practice`, `rules/craft`, `templates`,
   `guard`; omit `--include` for all of them). It copies them into
   `rig/seeds/intellirig/` and writes the lock into `rig.config.json`. Never
   copy seed files by hand: `rig seeds --check` compares them with the lock at
   every commit. Create an empty `rig/rules/local/` for the rules this project
   will compile itself.
4. Write the gates manifest, `.githooks/fast-gates.txt`, from the plan.
   - No existing hooks: run `rig join`. It writes `.git/hooks/pre-commit`,
     `commit-msg` and `pre-push`, each a few lines that run the installed
     package.
   - A hook manager is present: add one hook entry to it that runs
     `rig gates`, one for commit messages that runs `rig commit_msg "$1"`,
     and one for pushes that runs `rig gates --pre-push`.
     Do not change `core.hooksPath` and do not remove existing hooks.
5. Create the plans folder (config `paths.plans`); the templates are among
   the seeds. Add `rig/reports/`, `.mcp.json` and
   `.cursor/mcp.json` to `.gitignore`.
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
9. Declare the graph server in `rig.config.json` under `mcp_servers`
   (command `{PYTHON}`, arguments `-m intellirig.graph_server {REPO}`), and
   the documentation server likewise if the librarian is adopted. `rig join`
   registers both with each agent, for this machine.
10. Build the generated stores: `rig regen`.
11. Apply approved moves last, each as `git mv`, in a commit of their own.

The CI workflow, `.github/workflows/intellirig.yml`, has no step here: `rig
init` writes it, and `rig update` offers it to a project in project mode that
lacks it. `rig init` lists it under `record_required_for` in
`rig/surface.json`, so it changes only with a harness-log entry; a surface
written by hand lists it the same way.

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
on from the install (the bootstrap commit itself is exempt). "Classify
documents" needs the person: the install's closing steps say how, and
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

**Move the agent's own memory in.** If the installer said the agent keeps
memory for this project outside the repository, it is unshared and unchecked.
`rig harvest` lists it. Draft each lesson as a rule in `rig/rules/` or a log
entry, and let the person keep, edit or drop each one; an instruction they
once gave becomes a ruling only from their words typed now, as an ordinary
message (`rig rule`). `rig harvest --land <file> --into <path>` records where
each file went, and the person deletes the files with `rig harvest --delete`
in a terminal: it removes only what has landed.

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

The rule manifest was written during Step 5, so `memory.enforce` can be set to
true at this point as well: from then on a rule cannot change or disappear
without a manifest row or a ruling. `memory.baseline` is `install`: every rule
the install commit holds must stay in the index or leave it by ruling.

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
write the whole record yourself. Commit it only on the person's word, staging
it by name (in personal mode it stays uncommitted, like every harness file).

Tell the person to start a new agent session. Hooks and MCP servers are
loaded when a session starts, so the session that ran the bootstrap is not
guarded by it.

Report to the person: what was installed, what was skipped and why, every
advisory, and what they do next. Tell them the commit workflow the gates
expect: stage the change, run `rig regen`, stage what it wrote under
`rig/records/`, commit with a subject that starts with the unit of work
(`H-<n>: ` for a harness change, the project's own unit label for a product
change; not checked in personal mode). The agent's `git commit` and
`git push` wait for the person to confirm each one.

## Joining: every other member, once per clone

The harness travels with the repository; the package does not. Each member,
after cloning:

1. Installs `rig` for their user, once per machine, at the version the
   project requires: `uv tool install intellirig==<version>` (the
   "Development setup" section the install wrote gives the exact line). An
   install only in the project's virtual environment is not enough for an
   agent started from an editor.
2. Runs `rig join`. It writes the clone's git hooks into `.git/hooks/` and
   registers the MCP servers with each agent, for this machine. Neither is
   committed.

Until then, the agent's session guard refuses every tool call with these
instructions, and git refuses every commit. When the project moves to a newer
version, the requirement changes in a commit; each member installs it and
carries on. A member running another version is stopped with the command
that installs the right one.

## A member of a team: trying it, proposing it, removing it

**Try it in personal mode first.** On a team that has not adopted IntelliRig,
one member can use it in their own clone without touching the team's
repository: answer `personal` to the install's `mode` question. Every
harness file goes under `rig/` and is hidden from git in this clone only
(`.git/info/exclude`); the guard's entries go in `.claude/settings.local.json`
and the instructions in `CLAUDE.local.md`, neither of which is committed.
`git status` stays clean, and a commit that would stage a harness file is
refused. Commit subjects stay as the team writes them: the unit check is off
in personal mode.

**Back out at any time** with `rig remove` in the clone. It removes
everything the install and `rig join` wrote, and leaves every tracked file as
it was. Your records go with it, so it asks you to choose:
`--keep-records <folder>` (copied outside the clone first) or
`--discard-records`.

**Propose it to the team** with `rig promote --branch <name>`. On a new
branch it turns your personal setup into the project's: the harness files
are no longer hidden, the guard's entries move to `.claude/settings.json`,
the instructions to `CLAUDE.md`, and it writes the CI workflow. It commits
nothing and shows what changed. Review that, commit it (the commit's gates
run), push the branch and open a pull request.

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
  for your maintainers team; they do not write the file:

  ```
  /.github/workflows/intellirig.yml  @your-org/harness-maintainers
  /rig.config.json                   @your-org/harness-maintainers
  /rig/                              @your-org/harness-maintainers
  /.claude/settings.json             @your-org/harness-maintainers
  /.githooks/fast-gates.txt          @your-org/harness-maintainers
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
- **CI reaches the package** the way the project's setup says: with
  `uv sync --group harness` where the requirement is in the `harness`
  dependency group, or from the wheel or index the project names. The
  workflow pins the version, and the hash when it installs a wheel.

### Removing it from the project

Removing IntelliRig is a pull request, like adopting it, and `rig remove` is
the only way a removal passes. Run `rig remove --branch <name>`: on a new
branch it removes the machinery (the guard's entries, the harness section of
the instruction files, the requirement, the workflow, the gates manifest,
`rig.config.json` and `rig/`), keeps what the project produced (the logs,
plans, scorecards, test-run log, sessions ledger, constitution and its own
rules; `--all` removes those too), writes the harness-log entry the removal commit needs, and
commits nothing. A partial or unrecorded removal is refused. While the check
is required, the removal's pull request cannot merge until an administrator
lifts the requirement: both are the team's acts, on the record.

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
approval or ruling is their own words. Claude Code deletes a session after 30
days by default, and an approval older than the retention can no longer be
proven. So the install asks how many days to keep them, offering 3650, and
writes the answer into `cleanupPeriodDays` (in `.claude/settings.json`, or
`.claude/settings.local.json` in personal mode) and `memory.retention_days`.
That is a data-retention choice: the team decides it against its own
data-retention policy before adopting IntelliRig.

## Try it on a test project

A sequence to see the whole path on one machine, with IntelliRig built from a
clone. `<clone>` is your clone of IntelliRig; `<wheels>` is any empty folder.
The commands work in PowerShell and in Git Bash.

```
# 1. Build the wheel from the clone, then install rig for your user and add the skill
python -m pip wheel --no-deps -w <wheels> <clone>
uv tool install intellirig --find-links <wheels>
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
   its questions (the wheel folder among them, with `<wheels>` offered), shows
   the plan, and installs only when you say yes. It then shows you what the
   install added and asks before it commits; on your word it stages those
   files by name and makes the bootstrap commit, which runs every gate through
   `.git/hooks`.
4. Start a new agent session. The session guard is now active.

A teammate, on another machine or user account, with the wheel at the same
path:

```
uv tool install intellirig==<version> --find-links <wheels>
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

For a target whose harness is already set up. Install the newer version of
the package first, then from the target's root:

```
rig update --dry-run
```

Show the person what it prints, and wait for a yes. Then run `rig update`. It
prints what to do next; the last step is a commit on its own. `--to <version>`
refuses to run unless that version is the one installed; `--add-pack
<pack>` switches on a pack at the same time.

If it lists added rules that resemble one the project wrote, put each pair to
the person and let them choose: keep both and link the local rule to the
shipped one (the usual answer, because the local rule holds the project's own
strikes and rulings), retire the local one by ruling, or neither. Do not
choose for them, and do not retire a rule by deleting its file.

What an update does, and never does:

| | |
|---|---|
| Updated | The requirement in `rig.config.json` and the project's manifest; the declared surface; each agent's hook settings; the harness section of the instruction file. |
| Added | Gates this version has and the project lacks. The project's own gate lines, and any gate it switched off, stay as they are. |
| Seeds | `rig seeds update` to this version: `rig/seeds/intellirig/` and its lock are replaced with the chosen groups of this version. A new seed rule or guard entry arrives proposed, not in force, until the person accepts it (`rig seeds review`; `seeds.new: "accept"` in the lock puts new seeds in force at once). A changed rule in force is applied, and review shows its difference. A changed guard entry is held at the earlier version until accepted. Each new seed rule is compared with the project's own rules in `rig/reports/seed-update.md`. |
| Never touched | The constitution (a draft takes an offered article only on the person's yes), both logs, the plans, the project's rules and overlays in `rig/rules/`, `rig/guard-rules.json`, every recorded strike, and every `rig.config.json` key but `requires`, `packs`, the seed lock and what the person accepts of the offers listed below. |

The update stops, writing nothing, when a new seed rule would take the name
of one of the project's rules (adopt the seed, or rename yours with
`rig seeds rename-local`), or when a seed rule the project has an overlay on
leaves (detach it with `rig seeds detach`, keeping it as the project's own,
or decline it first).

**A version that moved the harness's files** ships a migration, and `rig
update` runs it first. It runs every migration between the project's version
(its pinned requirement) and the installed one, oldest first. All of them
are planned before anything is written, and the dry run lists each one's
changes. The update refuses while the harness's own files have uncommitted
changes, so `git` can undo it. In personal mode git does not see the
harness's files, so it cannot undo an update there, and `rig update` says
so. A project set up before IntelliRig 0.12.0
(its rules planted in `rig/rules/practice/` and `rig/rules/craft/`) is moved
this way:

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

Besides the migrations, `rig update` asks yes or no, never switching on
silently, for what this version offers and the project lacks: the unit check
on commit subjects (not in personal mode); the lookup and rule-reference
checks; the data-classification template; taking out a wheel-folder line an
earlier install wrote into a shared file, and moving IntelliRig into the
`harness` dependency group; the tested-commit article for the constitution
(written into a draft, shown to the person to ratify when it is ratified);
the CI workflow `.github/workflows/intellirig.yml` (project mode); the
script gate, which lints each shell or PowerShell script a commit stages
(0.21.0); and each
default release run it lacks, among them `mcp health` and `oracles due`. New
guard entries, such as the ones that ask before the agent's `git commit` and
`git push`, arrive proposed, for `rig seeds review`.

While the installed IntelliRig is newer than the project requires, the
session guard allows only `rig update --dry-run` and `rig update`. Run the
dry run, show the person what it prints, then run the update.

The update writes its own entry in the harness log and a line in the bootstrap
record. Where plans are required, it also drafts a plan for the update:
present it to the person, record their approval in it in their own words,
then commit. New settings take their defaults; the update does not turn
anything on.

A project that was not set up by `rig init` has no bootstrap record. Do it by
hand: compare the folders, and apply the table above yourself.

## Contributing back

A project that compiles a rule likely to hold elsewhere (transfer `practice`
or `craft`) can offer it upstream: `rig contribute <rule>`. See
`CONTRIBUTING.md`. Strip everything specific to the project first: names,
paths, vendors, incidents.
