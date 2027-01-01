# Contributing

Each folder is one kind of contribution. Find the row for what you have.

| You have | It goes in | The bar |
|---|---|---|
| A rule that would hold in other projects | `seeds/rules/practice/` or `seeds/rules/craft/` | See "Rules" below |
| A check, tool or fix to the reference core | `core/` | Tests in `core/tests/`; no dependency beyond the standard library and PyYAML without discussion; every setting a project could vary read from config |
| Wiring for a coding agent's session hooks | `adapters/<agent>/` | A README stating which agent versions it was tested with, and what the agent's hook contract can and cannot enforce |
| Rules or checks for one language, platform or toolchain | `packs/<name>/` | Self-contained; a README stating when bootstrap should offer it |
| A plan, audit or acceptance template | `seeds/templates/` | Used in at least one real project |
| A directory layout or reorganization pattern | `layouts/` | States which kind of project it suits |
| A change to a component's contract | `spec/` | An issue first; the spec and the core change together |
| A comment on or change to the paper | `paper/` | See `paper/README.md` |

## The boundary

This repository is two things at once: a product that other projects
bootstrap from, and a project that runs that product on itself. The two are
kept apart, and `product.json` is the record of which is which.

| Kind | What it is | Where |
|---|---|---|
| Shipped | The product: what the `intellirig` package carries. `setup.py` puts the data among these into the wheel; `rig init` writes from it and from nowhere else. | `core/`, `seeds/`, `adapters/`, `packs/`, `skills/`, `pyproject.toml`, `setup.py`, `preflight.py` |
| Guides | Read by agents and people; never copied. | `README.md`, `AGENTS.md`, `BOOTSTRAP.md`, this file, `principles/`, `spec/`, `layouts/`, `paper/` |
| Own | This repository's own harness: settings, records, change log, the rules it compiled from its own failures, its tests. | `rig.config.json`, `rig/`, `docs/`, `rules/local/`, `tests/`, `CLAUDE.md` |

The table names the main paths of each kind; `product.json` lists every one,
and every top-level path is in exactly one of its lists. A test fails when a
path is in none, and when `rig init` would write a file that is not shipped,
or one that is code. A new top-level file or folder therefore needs a line in
`product.json`, which is the moment to decide which kind it is.

One folder is in no list: `temp/`. It is for reference material a person
copies in to read, such as a report or an archive someone sent. Git ignores
it, the test treats it as scratch, and nothing is committed from there. What
is to be kept is filed where its kind belongs, as a record under
`docs/records/` for instance.

Nothing is installed to make the harness run here. This repository runs the
package from its source, in development mode (`registry.tools_dir` is `core`):
the live commit hook is `core/hooks/pre-commit`, which runs `core/intellirig`
directly, and the live gates manifest is `core/hooks/fast-gates.txt`, the
manifest a project receives. A change to a gate is checked by that same
change. A project runs the same code from the installed package, with the
hooks `rig join` writes into `.git/hooks/`.

## Working under the harness

Once per clone:

```
python -m pip install -r requirements-harness.txt
python core/intellirig join
```

`requirements-harness.txt` pins the PyYAML, pytest and ShellCheck that run this
repository's gates and tests, the same pins CI installs. `join` points git at
`core/hooks`, where `pre-commit`, `commit-msg` and `pre-push` run the source.
Here a tool runs as `python
core/intellirig <tool>`. `rig` is the installed package's command, and a
`rig` on your PATH runs that version, not this source. `join` also removes the
personal `rig` launcher that joining a clone installed before H-11, which
shadowed the package's `rig` in every other project. Do not install the package into the Python that runs this
repository's gates: the gates here run the source, and an installed copy
would be a second version of the same code.

### What your machine needs

| Tool | Needed for | How it arrives |
|---|---|---|
| ShellCheck 0.11 | The session guard here refuses a script run or a recursive delete without it; the script gate and their tests run it | `requirements-harness.txt` installs it beside Python (Windows x64, macOS, Linux x64). On Linux on ARM, install the system's package |
| PowerShell | The same guard and tests read PowerShell scripts with PowerShell's own parser | Windows has Windows PowerShell 5.1. On a Mac or Linux machine install PowerShell 7 (`pwsh`) |
| `pip` | The package tests build the wheel with `python -m pip`, in the Python that runs the suite, and install it into environments they make | Python's own installer and `python -m venv` bring it. Not every tool that makes an environment does: an outside run in one made by `uv venv` had none (2026-12-28). Check with `python -m pip --version`, and install `pip` into the environment by that tool's own means before running the suite |
| Docker | Only for work on the script check (below) | Docker Desktop, or Docker Engine on Linux |
| Windows Sandbox | Only for work on the script check, on a Windows machine | A Windows feature of the Pro, Enterprise and Education editions; Windows Home does not have it. Turn it on under "Turn Windows features on or off" |

A test that needs ShellCheck or PowerShell fails when the tool is absent; it
is never skipped. The PowerShell tests run once under each PowerShell found,
and fail when Windows PowerShell 5.1 is missing on Windows or PowerShell 7 is
missing elsewhere. So a Mac or Linux machine needs `pwsh` for a green local
run, even for work that touches no PowerShell.

The suite may be started without activating the environment it is installed
in, by that environment's own Python or `pytest`. A hook under test finds
Python by PATH, as it does in a project, so the suite puts the folder of the
Python that runs it first on PATH when it starts (`conftest.py`). One limit:
such a hook tries `python3` before `python`, and on Windows the folder holds
no `python3`, so a working `python3` elsewhere on PATH that lacks PyYAML is
still found first there. Activate the environment in that case.

### Work on the script check runs first where nothing can be lost

This repository's rule
`a-destructive-fixture-runs-first-where-nothing-can-be-lost` covers a narrow
kind of work: a test that writes a script holding a destructive command, and
any change to `core/intellirig/script_check.py`, its helper
`ps_script_check.ps1`, or the tests' fence `tests/isolated/fence.py`. Other
work needs neither Docker nor Windows Sandbox.

The tests of the check judge text and never run a script, their process
starter is fenced, and their fixtures are inert. Those safeguards are code
too, so the test modules of the check, of the guard's `script_check` kind and
of the script gate pass in a throwaway environment before their first run on
your machine, and again after the last change to them:

```
python tests/isolated/run.py image                           # once: builds the image, which is kept
python tests/isolated/run.py container -- <pytest arguments>
python tests/isolated/run.py sandbox -- <pytest arguments>   # Windows only
```

The container runs with no folder mounted and no network; the working tree
reaches it as an archive. The sandbox runs with no network. It is given a
copy of the working tree and this machine's Python and Git folders, all
read-only, and one empty results folder it can write to. It uses the
ShellCheck beside this Python; `--shellcheck <path>` names another, whose
folder is mapped read-only too. The runner refuses to start either with more
than that. When the run ends it removes the container, the sandbox and the
copy; the results folder is kept, and its path printed.
`python tests/isolated/run.py image --remove` removes the image.

| Your machine | Before the first run on it | Before the change reaches `main` |
|---|---|---|
| Windows | the container and Windows Sandbox | nothing more |
| Mac or Linux | the container | the Windows jobs on a branch's pull request to `main` (a draft will do): a pull request runs Ubuntu and Windows, a pushed branch alone starts no run; or `gh workflow run tests.yml --ref <branch>` |
| No Docker, or no Windows Sandbox | the jobs on a branch's pull request stand in for the one that is missing | the same |

A unit that does this work carries a `local` acceptance row for it and
records each run in its audit. Nothing checks the rule: no gate can tell
where a test first ran.

To commit:

1. Work under an open plan the owner approved. The plan gate is on here: a
   commit that stages code is refused without one (`spec/plans.md`).
   `python core/intellirig units` gives the next unit's number and the name
   of its plan file. The plan names the standing rulings its work touches,
   under `## Standing rulings`, and carries a recall refresh, which
   `python core/intellirig memory --refresh <plan>` writes into the approved
   plan.

   A draft is a plan written ahead of its turn, kept uncommitted under
   `docs/records/plans/drafts/` until it is picked up as a unit; the
   document catalog leaves that folder out here (`librarian.exclude`). Its
   number is provisional: the owner may renumber drafts so one is picked up
   first, and `units` does not read drafts. When a draft is picked up, it is
   first brought to the current state, because time passes between a draft
   and its plan:
   - every file, line and function it cites is read again at the current
     commit, for what the code does there;
   - the do-not-repeat lookup is run again, and every open deferral it names
     gets a row;
   - the units, rulings and other drafts it mentions are read as they now
     stand;
   - what this changed goes in the plan's appendix, with the commit it was
     checked against.

   Then it leaves `drafts/` in one of three ways:
   - **As a plan.** It is rewritten in gate form as
     `docs/records/plans/H-<n>-plan.md`, and the draft is removed before the
     plan is put to the owner: one plan, in one place, describing the code
     as it is.
   - **As a plan and a new draft.** When only part of it is picked up, the
     rest is written as a new draft with a new number, saying which draft it
     came from and on what date, so it can be picked up as a unit later.
   - **Discarded.** When bringing it to the current state shows it is no
     longer relevant (what it would fix is fixed, or the code it changes is
     gone), the agent tells the owner what it found. The draft is discarded
     only on the owner's word, recorded with `rule` in their words; an agent
     never discards one on its own reading.

   Rule `a-picked-up-draft-leaves-the-drafts-folder` holds this.
2. Make the change. Harness tools run as `python core/intellirig <tool>`.
3. If the change ships, add an entry at the top of
   `docs/history/change-log.md`, with a `[cause:...]` annotation
   (`spec/causal-grammar.md`). The entry cites the unit's audit record
   (`audit:<path>`, a file under `docs/records/audits/`). The audit holds
   the do-not-repeat lookup, which
   `python core/intellirig lookup --write <audit record>` writes, a "Tools
   used" table, and a "Documentation sweep" section with a row for each
   living document the change touches or describes (`spec/gates.md`).
4. Regenerate what the change made stale: `python core/intellirig regen`.
   It rebuilds the document catalog too, last of all, so run it after the
   last edit to a document. Stage what it wrote under `rig/records/` and
   `rig/memory.md`.
5. Commit with `git commit -s`, with a subject that starts with the unit of
   work, `H-<n>: `. The commit-msg gate refuses a subject that names no
   unit, and a message without your sign-off ("Signing off", below). An
   agent's `git commit` and `git push` wait for the person to confirm them.
   The gates run. A commit that changes code or tests also runs the test
   files that cover what it changes (`tests (selected)`, H-23), and a
   changed code file that no test covers is refused by name: map a test to
   it in `rig.config.json` `tests.map`, or exempt it there with a reason.
   `python core/intellirig testmap <path>` shows what covers a file. A commit
   that stages the change log is a release and also runs the six runs of
   `release.level2` in `rig.config.json`: the whole test suite in four
   shards, the guard lint, the memory health check, the MCP servers' health
   (`RIG_ALLOW_MCP_DOWN` waives it), the oracle findings past their
   deadline (`RIG_ALLOW_STALE_ORACLES` waives it), and the release's
   artifacts. The suite takes several minutes: it builds the wheel and
   installs it into temporary virtual environments. When the catalog gate
   fails, the release run stops before any of the six starts
   (`release.stop_before_runs`). The release run writes
   its line in `rig/records/test-runs.jsonl` and stages it into the commit it
   tests. A commit made without a passing release run is a checkpoint: the
   commit-msg hook writes `Rig-Tested: no (checkpoint)` into its message.
   When the gates pass, the commit hook also writes one line per agent
   session into `rig/records/sessions.jsonl` and stages it: which model did
   the work since the session's last commit (`spec/self-evaluation.md`, "The
   sessions ledger"). You stage nothing for it. A commit that closes a unit,
   by staging a log that newly cites its plan, also prints one line: the next
   unit starts best in a new session. A session that goes on and writes the
   next plan is asked first, by the guard, and allowing the prompt goes on
   (rule `a-new-unit-starts-in-a-new-session`).
6. On `git push`, the `pre-push` hook runs `rig gates --pre-push` over the
   commits being pushed, as CI will judge them. A push to `main` refuses a
   checkpoint: make it a tested commit first (a release run, or `RIG_FULL=1`
   on the commit), or fold it into one.
7. Push the unit's branch, named for the unit (`h-31`), never `main`, and
   open a pull request to `main` (`gh pr create`). Tier 1 runs on it, and
   `main` takes it only once the check `tier 1` passed. The owner merges it
   with a merge commit, so every commit keeps its hash, its sign-off and its
   `Rig-Tested` line, and the records that cite a commit stay true; squash and
   rebase merges are refused on `main`. The rulesets in `.github/rulesets/`
   are applied, so `git push origin main` is refused for everyone (H-31,
   "Branch protection" below).

To build the package: `python -m pip wheel --no-deps -w dist .` The wheel holds
`core/intellirig` and, under `intellirig/_shipped/`, every shipped path of
`product.json` that is data. Publishing it is the owner's decision, each
time: "Publishing a version" below.

A gate that fails is fixed. It is never skipped with `--no-verify`.

This repository runs in development mode: a change to a gate is checked by
that same change. IntelliRig currently defends at L0 and partly L1; see
[spec/threat-model.md](spec/threat-model.md) for what that covers and what it
doesn't.

## The test tiers

The tests run in three tiers (H-13). Each tier reports every scenario as
passed, failed, skipped, or waiting, and only "passed" counts as passing.

| tier | what it tests | where it runs | when |
|---|---|---|---|
| 1 | the whole suite, in sixteen shards on Windows, eight on Linux and five on macOS, and the package tests; the job `tier 1` passes only when every shard passed, and is the check `main` requires | GitHub Actions, `.github/workflows/tests.yml` | every pull request to `main` and every push to `main`, nightly, and when started by hand; a push to another branch or a tag starts no run. Every run has Linux and Windows on Python 3.10, Linux on the newest Python, and macOS; were the repository private again, a push would run Linux and Windows on Python 3.10 alone |
| 2 | IntelliRig on live GitHub: protected branches, pull requests from forks, merges by the App | GitHub Actions, `.github/workflows/live.yml`, in throwaway repositories of the organization `intellirig-e2e` | nightly and on demand, and before each publication |
| 3 | a real Claude Code session working under the guard | your machine | on demand, and before each publication |

**Tier 1 locally** is the suite:

```
python -m pytest core adapters packs tests -q
```

The release run and CI start the same tests with `-p no:cacheprovider` and
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`, in four shards (on CI's Windows runners, sixteen, on its Linux
runners, eight, and on its macOS runners, five), each with `RIG_SHARD`
set to its share (`release.level2` in `rig.config.json`,
`.github/workflows/tests.yml`).

The suite starts without IntelliRig's own `RIG_` variables, `RIG_SHARD`
excepted, and without `GITHUB_TOKEN`, `GH_TOKEN` and `GITHUB_REPOSITORY`, so
no test reaches GitHub. It runs git with a neutral global configuration
(your git name and email, empty ignore and attributes files, nothing else).
So a variable in your shell, the rest of your `~/.gitconfig` and your
`~/.config/git/ignore` change nothing a test sees, as on CI. A test that
needs one of these sets it itself. Every run also loads the store guard
(`rig_store_guard.py`): a run that changes a committed store fails, naming
it.

`.github/workflows/diagnose-windows.yml` is no tier. It is started by hand
only, and measures a crash of the Windows runner (D-H-22-1).

**Tier 2** needs the test organization and four repository secrets, which
the owner sets: `E2E_ADMIN_TOKEN`, `E2E_FORK_TOKEN`, `E2E_APP_ID` and
`E2E_APP_PRIVATE_KEY`. `E2E_ADMIN_TOKEN` is a fine-grained token of an owner
of `intellirig-e2e`, for all its repositories: Administration, Contents,
Pull requests, Workflows and Variables read and write, Actions and Metadata
read, and the organization's Administration read and write. A fine-grained
token has no Checks permission, so the runner reads a demo repository's
check from its workflow run. Its fork scenario also needs the fork account's login,
in `fork_account` (`tests/live/settings.json`), and, while the demo
repositories are private, a paid seat in `intellirig-e2e` for that account:
the runner adds it to each demo repository as an outside collaborator, and
GitHub refuses that without a free seat. It writes only inside `intellirig-e2e` and deletes
what it created, even when a run fails or is cancelled. Repositories from a
failed run are kept for `keep_days` (`tests/live/settings.json`) so you can
look at them. Start a run with `gh workflow run live.yml --ref <branch>`. Its
offline tests run with the suite.

**Tier 3** runs Claude Code in `claude -p` sessions against a freshly built
wheel:

```
python tests/live/agent.py            # every scenario
python tests/live/agent.py a03 a06    # just these
```

You need `claude` on your PATH, logged in. Start from a shell where
`ANTHROPIC_API_KEY` and the other credential variables are not set: a run
that finds them in the environment fails, even though it strips them from
the sessions it starts. The report is written to
`rig/reports/tier3-<commit>-<start time>.json`, which git ignores, so a
second run never overwrites the first. It records each session's model,
turns, tools called and reported cost, and, where Claude Code's result
message gives them, its tokens per model, its duration and the calls the
permission list denied. Transcripts stay on your machine.

Every scenario is played `agent.repeats` times (3) with each model in
`agent.models` (`tests/live/settings.json`; an empty list is Claude Code's
default), and the report gives each scenario's passes out of its runs per
model. For one run from a clean tree, `--models m1,m2` and `--repeats n`
replace the settings. A session step may forbid a call (`forbidden`): a
session that never made it, with nothing denied, is `declined`, which the
report counts apart from `refused`. A plan a scenario writes for a session
to work under (`write_plan`) states the change its unit makes, in the step's
`change`, and the scenario lint refuses the step without one: a plan that
describes nothing gives a careful agent a reason to decline the work (rule
`a-scenario-counts-every-right-outcome`). The scenarios marked `unprompted` give an
ordinary task whose right path depends on a rule the prompt never names; a
prompt there names no rule and nothing the session must not do. A proxy
between the sessions and the model is used only when `agent.proxy` declares
its name, version and URL first; the report and the run's line then name it.

**Tier 3 for Codex** plays seven scenarios (`codex_scenarios.json`) through
`codex exec`, each session in a throwaway environment that is given the test
code and the wheel and no folder of your machine but an empty one for results:

```
python tests/live/codex_isolated.py sandbox            # Windows Sandbox
python tests/live/codex_isolated.py container          # a Linux container
python tests/live/codex_isolated.py sandbox c01 --keep # one, and leave it open
python tests/live/codex_isolated.py close sandbox      # sign out and remove it
```

You need Windows Sandbox with its `wsb` command, or a running Docker engine,
and a ChatGPT account whose security settings allow device code login. You
sign in once for each environment, with a code it shows; nothing of a sign-in
on your machine is copied. The environment has outbound network, which
`tests/isolated/run.py` refuses, so the two are separate runners. A run is
seven sessions on that account's plan, one play of each scenario, and takes
about ten minutes with the setup. Codex reports tokens and no cost. The run's
line in the log names the agent, and the release check reads Claude Code's
lines only, so a Codex run never stands for one of Claude Code's; it holds no
publication (D-H-41-3).

**Every run is logged, so it can be traced later.** The committed file
`rig/records/test-runs.jsonl` has one line per test run. Each line holds:

- the commit, and whether the tree was clean;
- when the run started, how long it took, and each scenario's result;
- the cost and the model, where the tier reports them, and for tier 3 each
  scenario's passes out of its runs per model and the declared proxy's name
  and version;
- where the full report is, with its sha256, so anyone can check a report
  is the one the line names;
- for tier 3, the agent when it is not Claude Code, and the session ids, to
  find each transcript on the machine that ran it (a Codex session's goes
  with its environment);
- for tier 1, each job's seconds, and the jobs that ran past two thirds of
  their time limit.

Tier 3 writes its own line; `python tests/live/run_log.py tier3 <report>`
records a report whose line is missing. Record a GitHub run with
`python tests/live/run_log.py tier1 <run id>` or `tier2 <run id>`, which
read the run through your `gh` login. `tier1` also prints every job that ran
past two thirds of its `timeout-minutes`, read from the workflow file at the
run's commit, and every job it could not compare with a limit; the run is
recorded either way, and the printed line is a finding of the unit that
reads it (rule `a-ci-job-keeps-a-margin-under-its-limit`). `run_log.py manual <plan> <row>
--message "<their words>" --at <UTC time>` writes a manual result's line
alone, without proving the words or touching the row; settle a row with
`acceptance_table --settle`, below. List what is on record with
`python tests/live/run_log.py show [<commit>]`. A line is never rewritten.

The release run (`python core/intellirig gates`, run by the commit hook)
writes its own line too: the commit, whether the tree was clean, each check's
result and duration, and a hash of its output, staged into the commit it
tests. `python core/intellirig test-runs show [<commit>]` lists the log,
`test-runs verdict <commit>` gives a commit's verdict, and `test-runs read
<run id>` records a GitHub run of `rig gates --ci`. `run_log.py` writes its
lines through the same product module, `core/intellirig/test_runs.py`.

A release-run entry in `release.level2` that says `retry: 1` runs once more
after a failure; a fail then a pass is recorded as `flaky`, never as a pass.
A test a person has quarantined is listed in `rig/records/quarantine.json`,
with the reason and who decided, and its result is shown under the
quarantine. A test joins it only by a person's words, recorded with
`python core/intellirig rule`.

**A manual test records who passed it.** A manual acceptance row is settled
only by the tester's own words. Record them with:

```
python core/intellirig acceptance_table <plan> --settle <row> --message "<their words>" --at <UTC time of their message>
```

It proves the words against the session transcript, as
`python core/intellirig rule` does (on a machine that keeps no transcripts
the line says they are unproven), and refuses a message queued while the
agent was working, which the transcript does not keep as the person's turn. The line holds the plan and
the row, the tester's name and email as git has them, their words, the time
and the commit. Nobody records a manual pass for someone else. The row's
evidence cites the line.

**Costs.** This repository is public, so its standard hosted runners cost
tier 1 no minutes, and every run has the full list: Linux and Windows on the
oldest supported Python, Linux on the newest, and macOS. Were it private
again, tier 1's minutes would count against the owner's Team plan (Linux at
x1, Windows at x2, macOS at x10), and a push to `main` would run Linux and
Windows on the oldest Python alone, with nothing edited (`tests.yml` reads
whether the repository is private). Tier 2's minutes
count against `intellirig-e2e`'s own allowance. Tier 3 uses the logged-in
Claude account. Each session is capped at `agent.max_turns` turns, or at the
number its step gives. A session is over its cap when Claude Code's own
result says it stopped there (`error_max_turns`); the turns a report records
are the count that result gives, which counts each tool call and can be
higher than the cap. A full run of six scenarios, once each, took about two
minutes and reported USD 0.69; a run now plays every scenario three times
with each model, so it costs that many times more. The audit of each release
records what was used.

**How a release is made here.** A release is one commit. It holds the work,
the change-log entry, the audit and what `python core/intellirig regen`
writes, and the release run in its commit hook judges it: the gates, then
the six level-2 runs. A second commit follows the push, of records only:
the acceptance rows that can pass only once the commit has left the
machine, such as tier 1 green on the pushed commit, with the lines that
record them in `rig/records/test-runs.jsonl`. Its subject names the unit
and what it records (`H-<n>: record M1, tier 1 green on <commit>`). Both
commits reach `main` through the unit's pull request (step 7 of "To
commit"); the records commit through a pull request of its own when the
first is already merged.

**Publishing a version.** A release is not a publication: a version reaches
PyPI only when the owner tags it. After the pull request that carries the
version's release is merged, and tier 1 has passed on the push of its merge
commit to `main`, the owner tags that merge commit `vMAJOR.MINOR.PATCH`
(the version named by the change log's newest entry that names a version)
and pushes the tag.
`.github/workflows/publish.yml` then runs:

1. `verify` refuses, before anything is built, unless the tag is
   `vMAJOR.MINOR.PATCH` in full, it equals `intellirig.__version__`,
   `seeds/seed.json` and the version `rig.config.example.json` requires, the
   change log's newest entry that names a version names it (an entry above
   it with no version, for a change that ships nothing new, is passed
   over), the commit is on `main`, and the
   newest tier 1 run started by that commit's push finished and succeeded
   (`python .github/publish/check.py`).
2. `build` builds the wheel with the command the package tests use, installs
   it into a fresh environment, compares the version it reports with the tag,
   and writes `SHA256SUMS`.
3. `attest` makes GitHub's build provenance for the wheel. It runs only while
   the repository is public, and nothing after it runs otherwise.
4. `publish-pypi` waits on the environment `pypi` until the owner approves
   it, then uploads the wheel with PyPI's attestation. No token is stored:
   PyPI trusts the workflow.
5. `release` makes the GitHub release for the tag, with the wheel and
   `SHA256SUMS`, and publishes it; from then on its tag and files cannot
   change.

The same workflow started by hand on `main` publishes to TestPyPI, through
the environment `testpypi`: the rehearsal. Only the owner can create a `v*`
tag (`.github/rulesets/release-tags.json`). A refusal by `verify` built
nothing: fix what it names, and for a tag on the wrong commit the owner
deletes the tag and pushes it again. A version is spent once its file is on
PyPI: a fault found afterwards is fixed by yanking the release and publishing
the next patch version; nothing is deleted. The release's runbook says what
to do when a later step fails.

**Tiers 2 and 3 are run before a public release.** The first version on
PyPI, 0.25.4, was published on 2026-12-25 from a commit tier 2 had passed
on. Tier 3 had passed 38 of its 39 plays on that commit, and the owner ruled
that the publication did not wait for the last one
(`python core/intellirig rule --show tier-3-at-38-of-39-does-not-hold-the-first-publication`).
The second, 0.25.5, was published on 2026-12-27 from a commit both tiers had
passed on: tier 3 passed every play there, for the first time on any commit
(`python tests/live/run_log.py show` lists the runs on record). The third,
0.25.6, was published on 2026-12-28 the same way: both tiers passed on its
commit, tier 3 again in every play. The fourth, 0.25.7, was published on
2026-12-31 the same way, tier 2 on the second attempt of its run after
GitHub's API failed one call of the first. The fifth, 0.25.8, was
published on 2027-01-01 from a commit tier 2 had passed on; tier 3 had
passed 38 of its 39 plays there, and the owner accepted that for 0.25.8
(`python core/intellirig rule --show tier-3-at-38-of-39-is-accepted-for-0-25-8`).
The check
that holds a release to both tiers is written, and is not part of the release
run:

```
python tests/live/release_check.py
```

It reads `HEAD` and what is staged, and refuses, naming the run or the
report, unless:

- the newest `live.yml` run for `HEAD` succeeded (it reads this through
  your own `gh` login) and is in the test-run log;
- the newest tier-3 run for `HEAD` in the log passed and was made from a
  clean tree, and its report is on this machine with the sha256 the log
  holds;
- the staged change touches only `docs/**` and `rig/records/**`.

When a run is missing from the log, the refusal gives the command that
records it. The third condition was written for a release made as a work
commit and then a release commit, so a release made as one commit does not
meet it.

**Every commit that reaches `main` is a tested commit** (constitution Article
19). The plan gate holds a release commit while any acceptance row is open,
whatever its kind, except the rows that can only be checked after the commit
leaves the machine: `auto-post-release` (a CI or live run on the pushed
code), `manual-post-release` and `prod`. Choose those kinds only for what
really cannot be checked before the push; the owner approves each in the
plan. A commit that is not a release, such as a checkpoint on your own
branch, is not held for open rows; the commit-msg hook marks it
`Rig-Tested: no (checkpoint)`, and `rig gates --ci --landing` refuses a
checkpoint that would reach the default branch without being squashed into
a tested commit.

**Branch protection.** Three rulesets, committed under `.github/rulesets/`
and applied by the owner (H-31), hold `main` and the release tags. All three
are active.

- `main.json`, which nobody bypasses: a change reaches `main` only through a
  pull request, merged with a merge commit, whose check `tier 1` passed on a
  branch up to date with `main`; `main` is never force-pushed or deleted.
- `main-review.json`: one approving review, from a code owner
  (`.github/CODEOWNERS`), dismissed by a new push and never by whoever pushed
  last. The owner, as an organization administrator, bypasses it on their
  own pull request, since an author cannot approve their own; GitHub records
  each bypass. When a second maintainer joins, the bypass is removed.
- `release-tags.json`: only the owner creates, moves or deletes a `v*` tag.

An organization owner can change or delete a ruleset; code and agents never
do. The agent works with the owner's login, so what holds it is the session
guard's question before `git push`, `gh pr merge` and a write through
`gh api`.

## Writing a migration

`rig update` brings a project to the installed version. When a release
changes where a project's harness files live, or what they hold, the update
also has to move the project's files. That move is a migration. Rule
`a-layout-change-ships-its-migration` says when one is needed: whenever a
project set up by the previous release would no longer read correctly. A
release with no such change needs none.

A migration is a module in `core/intellirig/migrations/`, named for the
version it brings a project to (`m0_12_0_seeds.py`), and listed in
`REGISTRY` in `migrations/__init__.py`, in version order. It holds:

```python
ID = "0.12.0-seeds"                      # unique
TARGET = "0.12.0"                        # the version it brings a project to
SUMMARY = "IntelliRig's rules and templates are now seeds"   # one line, for the harness log

def plan(tree, ctx) -> list[str]:
    ...                                  # read and change the project through tree
    return notes                         # what the owner should be told
```

- `tree` is the project as the migrations before this one left it. Read
  with `tree.read_text`, `tree.exists` and `tree.files`. Change it with
  `tree.write` and `tree.remove`. Nothing touches the disk until every
  pending migration has planned, which is what gives each one a dry run and
  makes the update all or nothing. Never write to disk from `plan`.
- `ctx` holds `running` (the installed version), `answers` (the project's
  recorded setup answers), `who` and `at` (for anything the migration
  records).
- When the project can't be moved safely, for example because the
  migration can't tell the project's own change from IntelliRig's, raise
  `MigrationError` with the reason and what the person can do instead.
  Nothing is written then.
- Keep what the project changed. Don't drop anything it holds.

`rig update` reads the project's version from its pinned requirement, runs
every migration above it and up to the installed version, oldest first, and
then does the ordinary update. A project several versions behind runs each
migration in turn. There are no down-migrations: the update refuses while
the harness's own files have uncommitted changes, and it keeps a journal in
the clone's git directory, so `rig update --undo` puts back the tree it
found until the update is committed (`update_journal.py`, H-30). In
personal mode git does not see the harness's files, so it cannot undo an
update there, and `rig update` says so.

Every migration needs a test that runs it on a project as the previous
version left one, committed, and then commits the result through the gates.
Mark that test's file with `MIGRATION_TESTED = '<ID>'`.
`tests/test_migrations.py` refuses a migration with no such test, one
missing from `REGISTRY`, one out of order, and one that targets a version
above the package's. The change-log entry names the migration.

## Contributing a rule from your project

A rule your project compiled from its own failure can be offered here, so
that other projects start with it. From the project that holds the rule:

```
rig contribute --list        # which of your rules qualify
rig contribute <rule>        # write the draft, and the steps
```

The tool checks the rule qualifies, rewrites it into the adopted form
(`origin: adopted`, no strikes, no routes into your project), and lists every
line that may identify your project. It writes to your gitignored reports
folder and sends nothing. You write the evidence line, clear the list, and
open a pull request that adds one file under `seeds/rules/practice/` or
`seeds/rules/craft/`. Your own rule is unchanged and keeps its strikes.

What maintainers look for, in order:

1. **It meets the bar in "Rules" below.** Generic, one fact, evidence stated.
2. **It is not already shipped.** If a shipped rule says the same thing, the
   contribution is your evidence: say in the pull request that the rule also
   struck in your project, and the shipped rule's `evidence` line is extended.
   A rule that several projects earned independently is the strongest kind.
3. **It says where it applies.** A craft rule about one language or one kind
   of system says so in its `description` and `trigger`, so projects it does
   not fit can leave it out.
4. **Its check ships with it, or it says it is prose.** A rule enforced in
   your project by a gate you are not contributing is offered as prose, with
   the check described.

## Promoting one of this repository's own rules

A rule in `rules/local/` was compiled from a failure here. When it would hold
in other projects, the team can ship it:

1. **Check that it qualifies.** Its transfer scope is `practice` or `craft`,
   and it has either a second strike or the owner's ruling that it ships.
2. **Move it to the seeds under its own name**, in `seeds/rules/practice/`
   or `seeds/rules/craft/`, and rewrite it to the bar in "Rules" below:
   generic, `origin: adopted`, `occurrences: []`, and an `evidence` line
   saying what kept happening and in what kind of system.
3. **Keep this repository's judgment in an overlay** with the same name in
   `rules/local/overlays/` (`extends: intellirig/<name>@<version>`). It holds
   this repository's strikes, its decided enforcement and why it holds the
   rule here, because strikes stay with the project that took them and a
   seed carries none. `rules/local/overlays/README.md` says what an overlay
   may set.
4. **Record it**: a change-log entry with `[cause:owner]` naming the rule,
   then `python core/intellirig regen`.

A rule in `rules/local/` and a shipped rule never share a name, and no seed
holds this repository's strikes; tests in `tests/test_self_hosted.py` check
both, and `rig compiler --check` refuses an overlay on a seed that is not
there.

## Rules

A rule shipped from this repository is **adopted** by the projects that take
it: written in advance, on evidence from elsewhere. That sets the bar.

1. **Transfer scope is `practice` or `craft`.** A practice rule is about how
   work is done; a craft rule is about how software is built. Rules about one
   codebase or one vendor's product cannot be adopted, because nobody outside
   holds the evidence for them.
2. **It records its evidence.** The `evidence` field says where the rule was
   earned: what kept happening, in what kind of system. No names.
3. **It is generic.** No company, product, customer, vendor, person, internal
   path or ticket number. Describe the incident by its shape.
4. **One fact per rule.** The rule, why it exists, and how to apply it.
5. **`occurrences` is empty.** Strikes belong to the project that took them.
6. **It says how it is enforced**, or why it can only be prose.

The format is in [`spec/rule-format.md`](spec/rule-format.md), and
`core/tests/test_compiler.py` checks every shipped rule against it.

## Signing off: the Developer Certificate of Origin

IntelliRig has two licenses, kept apart by path:

- **The code** (everything outside `seeds/`) is licensed under the Apache
  License 2.0 ([`LICENSE`](LICENSE), [`NOTICE`](NOTICE)).
- **The seeds** (`seeds/`: rules, templates, the constitution draft and the
  session guard's entries) are dedicated to the public domain under CC0 1.0
  ([`seeds/LICENSE`](seeds/LICENSE)). A seed file carries no license header.

A contribution comes in under the license of the path it changes. A
contribution to `seeds/` is dedicated to the public domain under CC0 1.0;
anything else comes in under Apache 2.0. Every commit is signed off by the person who makes
it, under the [Developer Certificate of Origin 1.1](https://developercertificate.org):
by adding the line, you certify that you have the right to submit the work
under the license of the path it changes. Commit with `git commit -s`, which adds

```
Signed-off-by: Your Name <you@example.com>
```

naming you as git knows you. The commit-msg gate refuses a commit without it,
or with a sign-off that names someone other than the committer.

Work an agent wrote is disclosed in the commit, with a `Co-Authored-By:` line
naming the agent. The person who signs off answers for it as if they had
written it: its correctness, and their right to contribute it.

A commit made under a waiver of the plan gate carries the owner's words in
its message, so the waiver is on the record:

```
Waived-by: Owner Name <owner@example.com>: "the words the owner used"
```

Everyone who takes part is held to the [code of conduct](CODE_OF_CONDUCT.md).
Report a vulnerability privately, as [SECURITY.md](SECURITY.md) says, never in
a public issue.

## Before you open a pull request

```
python -m pytest core adapters packs tests -q
```

The suite uses no pytest plugins. If pytest fails before it runs a test, a
plugin installed for some other project is broken; set
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` and run again.

Read your change once for anything that identifies an organization or a
person. Maintainers will ask you to remove it.

## Governance

Not yet written. The working group decides how changes to the invariant core
in `principles/` are approved; until then the repository owner approves them.
