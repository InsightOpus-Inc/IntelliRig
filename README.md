<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/brand/intellirig-mark-on-dark.svg">
  <img src="docs/brand/intellirig-mark-on-light.svg" alt="IntelliRig" width="96" height="96">
</picture>

# intellirig

A harness for AI-assisted software development that any repository can
bootstrap, and the reference implementation of the
[Judgment Compiler](paper/README.md).

Coding agents are probabilistic. intellirig puts a deterministic harness around
them: gates that refuse a commit, rules compiled from real failures, and a
record of why each change happened. The harness is not tied to a language, a
platform or a particular agent.

## How it is installed

IntelliRig is a Python package, `intellirig`, that a project takes as a
development requirement, the way it takes a linter. The package holds all of
IntelliRig's code. The project's tree receives only data: its configuration,
its rules, its templates and records, and agent settings that hold a command
line. Nothing executable from IntelliRig is written into the project, so
nothing a coding agent edits there can change how the harness judges it, and
nothing of IntelliRig's travels to a teammate except as a declared, pinned
requirement. What a project produces (its rules, rulings, logs, plans and
records) stays in its own tree, committed and shared with its team.
[`spec/distribution.md`](spec/distribution.md) says where everything goes.

```
uv tool install intellirig    # once per machine (or pipx): rig for every project, editor and agent
rig init --install-skill      # once: your agent learns the bootstrap
/intellirig-bootstrap         # in your agent, in the project: inspect, ask, plan, set up, commit
```

**IntelliRig is not on PyPI yet.** Until it is, `uv tool install intellirig`
on its own finds nothing. Build the wheel from a clone and install from that
folder instead:

```
git clone https://github.com/InsightOpus-Inc/IntelliRig
python -m pip wheel --no-deps -w <wheels> IntelliRig
uv tool install intellirig --find-links <wheels>
```

Everywhere below, read `uv tool install intellirig` as that last line until
the package is published.

A teammate installs the version the project names (`uv tool install
intellirig==<version>`), clones, and runs `rig join` once. Until they do, their
agent's tool calls and their commits are refused with those instructions.

## Bootstrap a harness with your agent

Ask your coding agent to bootstrap:

> Bootstrap the IntelliRig harness into this project. Follow BOOTSTRAP.md in
> the IntelliRig repository. Show me the plan before you change anything.

The agent installs `rig` for you (after asking), inspects your repository,
asks what it could not determine, and shows you a written plan. Nothing is changed
until you approve it. The protocol is in [`BOOTSTRAP.md`](BOOTSTRAP.md), which
also has a sequence to try the whole path on a throwaway project.

## What you get today

| Component | Status |
|---|---|
| Gate runner: fast checks on every commit, heavier runs on a release, every run recorded with where it ran | Implemented |
| Rule format and reader | Implemented |
| Judgment compiler promotion gate: a rule that keeps recurring is promoted to a check or explicitly decided | Implemented |
| Causal grammar and change-log lint: cause, pattern and deferral annotations with closed vocabularies; every strike must reach its rule | Implemented |
| Causal graph: generated from the change log and rules, with a per-file lookup of past entries, open deferrals and rules | Implemented |
| MCP lifecycle contract, health probe, and a server offering the graph and rules as query tools | Implemented |
| Install verifier | Implemented |
| The `intellirig` package: `rig init` writes only data into a project, declares the requirement where the project keeps its development tools, and `rig join` writes each clone's git hooks; a project that requires another version is stopped with the command that installs it | Implemented; built and installed from a wheel, offline and by hash, in the test suite on Linux and Windows, and on macOS for pull requests to `main` and nightly; not yet published to an index |
| Adoptable rules | 111: 63 practice, 48 craft |
| Script check: a shell or PowerShell script is linted when an agent writes it, before it runs and at a commit (ShellCheck, PowerShell's own parser); a delete that an empty variable would aim at the root is refused, other findings go to the agent to fix or to a person | Implemented; the commit gate reports only until a project sets `scripts.enforce` |
| The Judgment Compiler paper, v0.8, as Markdown with a generated Word copy | In `paper/` |
| Supply-chain pack: scanners pinned by digest; a release scan that stops on a showstopper, an unscanned image or undeclared native code, and re-rates earlier proposals; liveness and currency reports | Implemented against fakes; not yet run with a real container engine |
| Claude Code adapter: a session guard that refuses, warns on or asks the person about tool calls, with its registry and lint. It asks before the agent's `git commit`, `git push` and writes to a remote repository through GitHub's tools or `gh` | Implemented; run in live sessions on Windows, in this repository and in a Next.js test project, failing closed when `rig` is missing. Tested in real `claude -p` sessions before each release. Since 0.12.1, file reads and searches reach the guard, and a call it allows is left to the person's own permission settings |
| Plans: templates, an acceptance table with exact verdicts, and a gate that holds code without an approved plan or with unverified acceptance | Implemented; off until a project turns it on |
| Deferral settlement schedule: each open deferral's constraint evaluated against the calendar, probe snapshots, rulings and later entries | Implemented |
| Harness surface and tool registry: the harness checks its own hooks, settings and server registrations, and catalogues its own tools | Implemented |
| Librarian: every document classified as living, record, generated or template; one authority per topic; runtime state answered by a probe; an MCP server for both | Implemented; reports only until a project turns it on |
| Self-evaluation: a scorecard per unit of work read at its own commit, differential oracles with a deadline on each finding, and judgment receipts | Implemented; figures that need session transcripts are pending |
| Memory: an append-only hash manifest of every rule version, a recall route per rule, rules ranked for a described task, a health check and a replay of past recall | Implemented; reports only until a project turns it on |
| The memory index and the owner's rulings: every session loads `rig/memory.md`, with the open questions, the standing rulings in the owner's words and one line per rule, held under a size budget; `rig rule` records a ruling with transcript proof that the owner typed it; an approved plan gets the rules its work needs written into it before code; a Claude Code `Stop` hook refuses a reply that calls a settled decision open without looking it up | Implemented (0.13.0); the index reaches Codex and Cursor as a copy in `AGENTS.md`, not yet run in a live session of either |
| Naming gate: terms a project never names are kept as hashes, and a commit that names one is refused, naming the line, never the term | Implemented (0.13.0); off until a project lists a term |
| Codex adapter: the same session guard under Codex's hook contract | Implemented against the documented hook contract; not yet run in a live session |
| Cursor adapter: the same session guard under Cursor's shell, MCP and tool-call hooks | Implemented against the documented hook contract; not yet run in a live session. File reads do not yet reach the guard (D-H-13-2); `rig guard lint` says so |
| Self-hosting: this repository runs its own gates from its source in `core/`, with a declared boundary between what is shipped and what is its own (`product.json`) | Implemented; six rules of its own so far, in `rules/local/`, and fifteen overlays holding its own strikes on rules it ships, in `rules/local/overlays/` |
| Teams: one command to set up a fresh clone (`join`), one to rebuild every generated store (`regen`), a gate that keeps harness changes and product changes in separate commits and separate logs, and a commit-message check that every subject names its unit of work | Implemented |
| Personal mode: one member uses IntelliRig in their own clone, with nothing of it committed and the team's files untouched; `rig promote` turns it into the project's on a branch, for a pull request; `rig remove` takes IntelliRig out again, in either mode, and is the only way a removal passes | Implemented (0.17.0); personal mode for Claude Code only |
| CI binding: `rig gates --ci <base>..<head>` judges each commit of a pull request as its commit hook would have. The install writes `.github/workflows/intellirig.yml` to run it on every pull request, review of one, merge group and push to the default branch, and `rig join` writes a `pre-push` hook that runs the same check | Implemented (0.17.0); binding once the team's branch protection requires the check (`BOOTSTRAP.md`, the team section) |
| Test runs for every project: each release run is a line in the committed `rig/records/test-runs.jsonl`, keyed to its commit; CI runs are read back with `rig test-runs read`; a manual acceptance row is settled only by the person's words, proven against the transcript (`rig acceptance_table --settle`). A commit made without a passing release run carries `Rig-Tested: no (checkpoint)`, and `rig gates --ci --landing` refuses one that reaches the default branch unsquashed. A run whose entry says `retry: 1` and passes only on the retry is recorded as flaky; `rig/records/quarantine.json` names the tests a person quarantined | Implemented (0.17.0) |
| Tests on every commit: with `tests.select` on, an ordinary commit runs the test files that cover the code it changes, found from the project's declared map and, for Python, from the tests that name a module; a changed code file no test covers is refused by name. `rig testmap` shows what covers a file | Implemented (0.18.0); off until a project switches it on, on in this repository |
| The deferral ledger's pickup duty: every plan takes, or the owner leaves, the open deferrals on the files it changes | Implemented |
| Memory is never kept only where an agent can purge it: bootstrap asks how many days the agent keeps its session records (offering 3650) and sets it, a health check fails if that is undone, and `rig harvest` brings into the repository the memory an agent kept for the project outside it | Implemented |
| The `rig` command on Windows, macOS and Linux: `rig status`, `rig join`, `rig regen`, `rig leave`, `rig rule`, `rig promote`, `rig remove`, `rig harvest`, `rig classify`, `rig test-runs`, `rig testmap`, `rig roles`, `rig skills`, `rig sessions`, `rig help` (every tool), `rig --version`. Installed with the package; it runs against the project you are standing in | Implemented |
| The constitution: a short, ratified file that ranks above every rule. Bootstrap writes a draft and the agent presents it; a person ratifies it; an unsigned amendment fails the commit (`rig constitution`) | Implemented |
| Data classification, if a project takes it: every store in one bin (institution, shared by consent, personal, never transferable), a store nobody classified refused until the owner decides, a bin changed only by ruling (`rig classify`) | Implemented; offered, never imposed |
| Leased enforcers: a gate supplied by an outside authority plugs in with one command, under a recorded delegation. The engine is pinned, the policy is the project's, and it is revocable (`rig enforcers`) | Implemented; signed engines pending |
| Roles: people in every role ask the codebase through Claude in Slack. `rig roles --add` declares a role (product, marketing and design ship with defaults), `rig regen` compiles a skill per role from the committed rules, rulings, deferrals and changes, and `rig skills --channel` prints the channel's instruction. A pull request that changes a role's files waits for one of its holders to approve what would be merged (`rig roles --ci`, in the CI workflow), and `rig roles --record` brings that approval into the rulings store | Implemented (0.19.0); GitHub only; run against a test repository and channel, not yet in a team's daily use |
| The bench: `rig bench` reports, per decision class, how many people have a qualifying record of ruling, and each person's reversal rate. Attribution comes from git and the plan approval record; nobody declares a role | Implemented |
| Updating: `rig update` brings a project up to the installed version, adds new gates and rules, and keeps the project's settings, constitution, logs, own rules and recorded strikes. It moves a project set up before IntelliRig was a package, whose code was copied into its tree, onto the package | Implemented |
| Status page: `rig status` writes one HTML page showing every component, the stage it fires at, and its state | Implemented |
| Which model did the work: every commit carries one line per agent session in the committed `rig/records/sessions.jsonl`, with the models that made its calls, the guard's refusals by rule, the gate failures and, where the agent reports them, tokens, the largest context and compactions. The scorecard names each unit's models, and `rig story` and `rig status` show what each model cost in judgment: duties kept, drift caught, rework, the decisions a person made, and tokens last (`rig sessions`) | Implemented (0.20.0); tokens, context and compactions for Claude Code only; no dollar figure is computed |
| Contributing a rule back: `rig contribute <rule>` drafts the adopted form and lists what may identify the project | Implemented |
| Templates: plan, acceptance table, test cases by kind, release runbook, audit record, log entry, rule | Implemented |
| Test automation for IntelliRig itself, in three tiers: the suite in CI on Linux, Windows and macOS; IntelliRig on live GitHub in a test organization; and real Claude Code sessions under the guard. Every run is logged with its commit in `rig/records/test-runs.jsonl`, and a manual test records who passed it | Implemented; the CI tier runs on GitHub on every push, and the agent tier holds 13 scenarios and last ran 6 of them, all passing, on 2026-12-08 (the seven added since have not run in a live session yet: three for personal mode, the commit question and promote, and four that give an ordinary task whose right path depends on a rule the prompt never names). It plays every scenario three times with each model it is given and reports passes out of runs per model; the live GitHub tier has not run yet, and waits on the owner's setup of the test organization. Every project now logs its own runs the same way (the test-run row above) |
| Bootstrap skill (`skills/intellirig-bootstrap`) for Claude Code, Codex and Cursor | Implemented; run once in Claude Code, on a Next.js test project; not yet in Codex or Cursor |

The full component map, with each item's status, is in
[`spec/README.md`](spec/README.md).

**How far the protection goes.** IntelliRig currently defends at L0 and partly
L1: it stops an agent that drifts, and refuses the plain forms of a bypass, of
a shell write to a harness file and of reading a secret. It does not stop an
agent determined to get around it within its own account. That needs sealed
mode, which is designed and not yet built. See
[`spec/threat-model.md`](spec/threat-model.md) and
[`spec/sealed-mode.md`](spec/sealed-mode.md).

## Quick start

You need a coding agent (Claude Code, Codex or similar), Git, Python 3.10
or later, and [uv](https://docs.astral.sh/uv/) or pipx.

1. Once per machine, install `rig` for yourself and add the bootstrap skill:

   ```
   uv tool install intellirig            # or: pipx install intellirig
   rig init --install-skill
   ```

   Installing it for your user, not into a project's virtual environment,
   is what lets an agent started from any editor find it.
2. Open your project folder in your coding agent. An empty folder is fine.
   Type `/intellirig-bootstrap` (Claude Code, Cursor) or
   `$intellirig-bootstrap` (Codex). Without the skill, say:

   > Bootstrap the IntelliRig harness into this project, following
   > `BOOTSTRAP.md` in `<this repository's URL or folder>`. Show me the plan
   > before you change anything.

3. Answer its questions. There are a few: whether the harness is the
   project's or only yours (**personal mode**, for trying it on a team that
   has not adopted it: nothing is committed, and `rig promote` proposes it
   later), who approves changes, which coding agents you use, what your
   project is written in, where the project declares its development tools,
   and how long the agent's transcripts are kept.
4. Read the plan it shows you and say yes, or say what to change.
5. When it finishes, start a new session. The hooks and tools it set up are
   loaded when a session starts.

A teammate who clones the project runs the same `uv tool install`
line, at the version the project's Development setup section names, then
`rig join` once in the clone. On GitHub, the install also writes a CI
workflow that runs `rig gates --ci` on every pull request: required by the
branch protection, it is the check no member can skip. `BOOTSTRAP.md`'s team
section has the settings, and how to remove IntelliRig again (`rig remove`).

Whichever way it starts, `rig init` does the work: it inspects the project,
lists the questions, prints the plan and sets up. The agent relays; it does
not decide what to look for or what to ask.

Until IntelliRig is published, step 1 is the build-and-install from a
folder shown under "How it is installed", and a teammate needs the same
folder (`--find-links <wheels>`). `BOOTSTRAP.md` has the full sequence.

## Requirements

Git, and Python 3.10 or later. The package depends on PyYAML only.

The session guard's script check and the script gate also need ShellCheck,
and PowerShell where PowerShell scripts are run (Windows has it; elsewhere
PowerShell 7, `pwsh`). `pip install "intellirig[shellcheck]"` brings
ShellCheck on Windows x64, macOS and Linux x64; elsewhere install the
system's package. While ShellCheck is absent the guard refuses a script run
or a recursive delete, and nothing else. `rig join` says what a machine
lacks.

## Run the tests

From a clone, with what `requirements-harness.txt` pins installed (PyYAML,
pytest and ShellCheck), and PowerShell 7 on a Mac or Linux machine:

```
PYTHONPATH=core python -m pytest core adapters packs tests -q
```

`tests/test_package.py` builds the wheel and installs it into temporary
virtual environments; nothing is installed into the Python that runs the
suite.

That is the first of three tiers. The others run IntelliRig on live GitHub
and in real Claude Code sessions. How to run each, what each costs, and how
every run is logged so it can be traced later are in
[`CONTRIBUTING.md`](CONTRIBUTING.md#the-test-tiers).

## Contributing

Each top-level folder is one kind of contribution with its own bar. See
[`CONTRIBUTING.md`](CONTRIBUTING.md). The paper is refined by a working group;
see [`paper/README.md`](paper/README.md).

## License

IntelliRig is licensed under the [Apache License, Version 2.0](LICENSE); see
also [`NOTICE`](NOTICE). Every file of the package whose format allows a
comment says so in its header (`SPDX-License-Identifier: Apache-2.0`), and the
package carries `LICENSE` and `NOTICE`. Nothing of the package is written into
a project's tree. A project's own files, including the documents it writes
from IntelliRig's templates and the rules it grows, remain its own.
