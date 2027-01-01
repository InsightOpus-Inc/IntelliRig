<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/InsightOpus-Inc/IntelliRig/main/docs/brand/intellirig-mark-on-dark.svg">
  <img src="https://raw.githubusercontent.com/InsightOpus-Inc/IntelliRig/main/docs/brand/intellirig-mark-on-light.svg" alt="IntelliRig" width="96" height="96">
</picture>

[![PyPI](https://img.shields.io/pypi/v/intellirig)](https://pypi.org/project/intellirig/)
[![Python](https://img.shields.io/pypi/pyversions/intellirig)](https://pypi.org/project/intellirig/)
[![License: Apache-2.0 AND CC0-1.0](https://img.shields.io/badge/license-Apache--2.0%20AND%20CC0--1.0-blue)](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/LICENSE)

# intellirig

**Checks, not trust, for AI coding agents.**

The site, with the documentation: [intellirig.dev](https://intellirig.dev/).

IntelliRig sits between a coding agent and your repository. It runs your
checks before every commit and refuses the ones that fail, asks you before the
agent does something you would want to see first, and keeps a record of why
each change was made. It works with Claude Code, Codex and Cursor, in any
language, on Windows, macOS and Linux.

> **If you are a coding agent** asked to install, set up or join IntelliRig,
> follow [`AGENTS.md`](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/AGENTS.md).

<img src="https://raw.githubusercontent.com/InsightOpus-Inc/IntelliRig/main/docs/brand/intellirig-hero.gif" alt="I told you this yesterday: you tell the agent to store timestamps in UTC; your words become a rule every new session is given; when it slips a second time you make it a check; a month later the check refuses a commit with local time, and nobody had to remember; a year later, rig story shows the drift it still caught, per model" width="100%">

<details>
<summary><b>Read the story frame by frame</b></summary>

1. **"I told you this yesterday."** Everyone working with AI agents has said it. IntelliRig makes it the last time.
2. **Monday: you correct the agent.** "Store every timestamp in UTC. Local time broke the billing report." The agent
   apologises and agrees, and usually that is where it ends, until the next session forgets.
3. **Your words become a rule.** `rig/rules/local/timestamps-are-utc.md` holds your instruction, your reason and how to
   apply it. It lives in your repository and is reviewed like code.
4. **Tuesday: a new session starts with it.** The rule's line is in `rig/memory.md`, which every session is given at
   the start. The agent saves `created_at` in UTC and cites the rule. Nobody repeated the instruction.
5. **Next week: it slips anyway, and the strike is recorded.** The change log ties the fix to the rule
   (`pattern:timestamps-are-utc`). A rule broken twice is due: make it a check, or decide it stays a rule.
6. **At two strikes, your rule becomes a check.** You decide; the agent writes a test that fails on local time. From
   then on it runs before every commit.
7. **A month later: your agent forgets, IntelliRig never forgets.** A commit with a local timestamp is refused
   (`commit blocked: fix the failing gate`), and the agent fixes it before you ever see it.
8. **A year later: drift still happens, you just don't have to see it.** Agents are probabilistic, so they keep
   drifting. `rig story` counts every slip the rig caught, per model, so you can see which model drifts least on your
   project. (The figures in the frame are from `rig story --example`, an invented year.)
9. **Your judgment, compiled.** `uv tool install intellirig`

</details>

## Why IntelliRig

A coding agent is fast and usually right. When it is wrong, it is wrong with
confidence: it says the tests pass when it ran half of them, skips a step you
asked for, or forgets a rule you gave it last week. Reviewing everything it
does by hand defeats the point of having it.

IntelliRig turns those expectations into checks that run whether or not the
agent remembers them. What you decide once is kept in the repository and
enforced every time, for every agent and every person on the team.

## What it looks like

An agent tries to commit code that no test covers, in a project that switched
on tests at every commit (the output shortened, and its long line wrapped):

```
$ git commit -m "add the export endpoint"
  FAIL tests (selected)
       no test covers src/export.py. Map a test to it in rig.config.json `tests.map`,
       or exempt it in `tests.exempt` with the reason no test covers it;
       `rig testmap <path>` shows what covers a file

commit blocked: fix the failing gate (do not --no-verify past it)
```

The commit does not happen. The agent is told exactly what is wrong and how to
fix it, and the session guard refuses its attempts to skip the check.

## Highlights

- **Gates on every commit.** Fast checks when you commit, and the full test
  suite when you release. A failing gate stops the commit.
- **A guard on the agent.** It sees the agent's tool calls, refuses the plain
  ways around a gate, and asks you before the agent commits or pushes.
- **Rules from your own failures.** A mistake that happens twice becomes a
  rule the agent is given; a rule that keeps being broken becomes a check.
- **Plans you approve.** If you switch it on, no code changes without a plan
  you approved in your own words.
- **A record of why.** The cause of each change, the decisions you made, which
  model did the work and what each run tested, committed with the code.

## What builds up over time

Gates protect the work in front of you today. The bigger return comes later:
everything the harness records stays in your repository and is given back to
the next session, so what your team has learned is not lost when a chat ends,
a person leaves or you change agents.

<img src="https://raw.githubusercontent.com/InsightOpus-Inc/IntelliRig/main/docs/brand/intellirig-map.svg" alt="IntelliRig: the stages of work, what enforces each, and the judgment that builds up" width="100%">

- **Your judgment becomes data.** Each decision you make is kept in your own
  words, and each mistake an agent repeats becomes a rule it is given next
  time. After a few months the repository holds how your team works, not just
  what it built.
- **Every change keeps its reason.** The change log records why each change
  happened, and the causal graph links each change to the files it touched,
  the rules it broke and what is still owed. Ask "why is this here?" and get an
  answer from the record, not from memory.
- **It is yours.** Everything is plain Markdown and JSON, committed with your
  code and reviewed like it. No IntelliRig code is written into your project,
  and removing IntelliRig keeps what your project produced.
- **The evidence stays on your machine.** Agent transcripts are not copied
  into the repository. They stay on each person's machine, kept as long as
  your team chooses, and prove that an approval was typed by a person.

## Engineering know-how, shared with everyone

AI has given engineers working breadth in fields they never trained in: an
engineer can now ask about a contract clause or a tax rule and get a competent
answer. IntelliRig does the same in the other direction. Because the harness
records why each change was made, what was decided and by whom, and what is
still owed, everyone else in the organization can ask about the engineering
work in plain language and get an answer grounded in that record, not in
someone's memory.

The questions people ask:

| Role | Asks | Answered from |
|---|---|---|
| Product manager | "What shipped this week, and what did we leave for later?" | The change log and what is still owed |
| Founder or lead | "Why did we build it this way?" | The cause of each change, and the rulings behind it |
| Legal or compliance | "What did we decide about storing customer data, and who decided?" | Rulings, kept in the words of the person who made them |
| Finance | "What work is still owed, and what is it waiting on?" | The deferral ledger: each open item, its files and what blocks it |
| A new engineer, or a new agent | "What are the rules here, and why?" | The rules grown from this team's own failures, each with its reason |

**It grows with use.** Every plan, ruling, refused commit and repeated mistake
adds to the record. A month in, it answers what happened; a year in, it holds
how your team works.

**From one founder to an enterprise:**

- **A founder building alone with an agent.** The record is the memory you do
  not have time to keep. Every decision you typed is still there when you come
  back to the code, switch agents or hire your first engineer.
- **A growing team.** A new person, or a new agent, starts from what the team
  already learned instead of from zero. A mistake one person's agent made
  twice becomes a rule every agent is given.
- **An organization.** Each role (product, design, legal, finance, or any you
  declare) gets its own view of the same record. A change to what a role owns
  waits for that role's approval, and the approval is kept as a ruling beside
  the engineers' own. Who decided what, and when, is on the record.

**How it works.** Connect Claude in Slack to the repository. Declare a role
with `rig roles --add <role>` (product, marketing and design come with
defaults; for any other, you say what its answers lead with), and `rig regen`
compiles a skill for it from the committed record. `rig skills --channel`
prints the instruction for the role's channel. A pull request that changes a
role's files waits for one of the role's people to approve it on GitHub, and
`rig roles --record` brings that approval into the rulings. GitHub only today;
see [Project status](#project-status).

## What it measures, and where it stays

Working with agents raises questions nobody could answer before: which model
did this, did it get worse, how often did a person have to step in, who on
the team actually decides what. IntelliRig records the answers as a side
effect of the work:

| Measure | What it tells you |
|---|---|
| Which model did the work | Every commit lists the agent sessions behind it and the models each one used |
| Tokens, context and compactions | What each session consumed, as the agent reports it (Claude Code today) |
| Judgment per model | For each model: the duties it kept, the drift caught, the rework, and the decisions a person had to make, with tokens last |
| Refusals and failures | What the guard refused, by rule, and which gates failed before each commit |
| Drift | Memory health checks, and oracles: two sources that must agree, compared, each finding with a deadline |
| The bench | For each kind of decision, who has a record of making it, and how often each person's rulings are later reversed |
| Every test run | Each release, CI and manual run, keyed to its commit, with who passed a manual check |

**Two pages to read it.** `rig status` shows the rig today: every component,
the stage it fires at and its state, what needs attention, and the sessions
that closed a unit. `rig story` shows the project over time: what was
learned, what is still owed, each rule's life from its first strike to its
check, and what each model cost in judgment. Both are single HTML pages built
on your machine from the record.

No cost or savings figure is computed: the record holds the tokens and the
outcomes, and what they are worth is yours to work out.

**It all stays with you.**

- **No telemetry, no IntelliRig server.** Everything above is plain files in
  your repository or on your machine.
- **Transcripts never leave the machine they were made on.** They stay where
  the agent keeps them, and a line of the sessions ledger holds no prompt, no
  tool content and no path.
- **Every network call is declared.** A tool that opens a connection must
  declare what it reaches and that the record is not sent, or the commit is
  refused. Only features you switch on reach out: the dependency sweep sends
  package names and versions to the OSV vulnerability database, the
  supply-chain pack reads public release pages, and roles read a pull
  request's reviews from GitHub.

> **A tip on your agent's side.** IntelliRig keeps its record with you, but
> your coding agent still sends your code and prompts to its provider. If you
> want your work kept out of model training, read your provider's data terms
> and choose a plan that excludes it: business plans (team, enterprise, API)
> commonly exclude your data from training by default, while personal plans
> may not, or leave it to a setting. A model you run locally keeps everything
> on your machine.

## Quick start

You need Git, Python 3.10 or later, [uv](https://docs.astral.sh/uv/) (or
pipx), and a coding agent: Claude Code, Codex or Cursor. Install `rig` once
per machine, for your user, so that an agent started from any editor finds it:

```
uv tool install intellirig        # or: pipx install intellirig
```

**One install, then once per project.** The install puts the `rig` command on
your machine; it changes no project. Each project you want IntelliRig in is
then set up once, by the bootstrap (or joined, if a teammate already set it
up). That writes the project's own rules, settings and records into that
project only, and names the IntelliRig version the project requires. From then
on, `rig` works on whichever project you run it in. If two of your projects
require different versions, `rig` stops in the one it does not match and
prints the command that installs the right one.

| Once per machine | Once per project | Once per clone of a set-up project |
|---|---|---|
| `uv tool install intellirig`, and `rig init --install-skill` so your agent knows the bootstrap | `/intellirig-bootstrap` in your agent, in that project | `rig join` |

Then choose your path:

| You want to | Who this is for | What you run | Does it change the repository? |
|---|---|---|---|
| [See it work](#see-it-work-on-a-throwaway-project) | Anyone curious | A six-line test project | Only a throwaway one |
| [Try it on your team's repository, just for you](#try-it-on-your-teams-repository-just-for-you) | A member of a team that has not adopted it | The setup, answering **personal** | No. Hidden from git in your clone |
| [Set it up for a project](#set-it-up-for-a-project) | The person who owns or leads the repository | `rig init --install-skill`, then `/intellirig-bootstrap` | Yes: one commit, after you approve a written plan |
| [Join a project that already uses it](#join-a-project-that-already-uses-it) | A teammate | The project's version, then `rig join` | No |

### See it work on a throwaway project

Nothing of yours is touched. In PowerShell or a POSIX shell:

```
rig init --install-skill
mkdir demo
cd demo
git init
echo "print('hello')" > app.py
git add app.py
git commit -m "the product so far"
```

Open `demo` in your coding agent and type `/intellirig-bootstrap`
(`$intellirig-bootstrap` in Codex). Answer its questions, read the plan, say
yes, then start a new agent session: the guard is now on.
[Try it on a test project](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/BOOTSTRAP.md#try-it-on-a-test-project)
has the rest, including what a teammate sees.

### Try it on your team's repository, just for you

For a team that has not adopted IntelliRig. Run the setup as in
[Set it up for a project](#set-it-up-for-a-project), and answer **personal**
when it asks whether the harness is the project's or only yours.

- **Nothing is committed.** Every harness file goes under `rig/` and is hidden
  from git in your clone only. `git status` stays clean.
- **Claude Code only** in personal mode.
- **Back out at any time** with `rig remove`, run yourself in a terminal.
  `--keep-records <folder>` first copies your records to a folder you name,
  outside the clone; `--discard-records` drops them.
- **Propose it to the team** with `rig promote --branch <name>`, where
  `<name>` is a new branch such as `adopt-intellirig`. It commits nothing:
  review it, commit, push and open a pull request.

[A member of a team](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/BOOTSTRAP.md#a-member-of-a-team-trying-it-proposing-it-removing-it)
has the details.

### Set it up for a project

For the person who owns or leads the repository:

```
rig init --install-skill          # once per machine: your agent learns /intellirig-bootstrap
```

Open the project in your coding agent (an empty folder is fine) and type
`/intellirig-bootstrap` (`$intellirig-bootstrap` in Codex). Without the skill,
say:

> Bootstrap the IntelliRig harness into this project, following `BOOTSTRAP.md`
> in https://github.com/InsightOpus-Inc/IntelliRig. Show me the plan before
> you change anything.

What happens next:

1. **It looks.** The agent inspects the repository without changing anything.
2. **It asks.** There are fourteen, and a fifteenth where the project has a
   dependency manifest or a lockfile. Six come together, each
   with a default; each of the others is put to you on its own, with what
   each answer means.
3. **It shows a plan.** Nothing changes until you approve it.
4. **It sets up and asks before committing.** It shows you what it added and,
   on your word, makes one commit, which runs every gate.
5. **Start a new agent session.** The hooks and the guard load when a session
   starts.

On GitHub the setup also writes a CI workflow that runs the same gates on
every pull request. Require it in the repository's branch protection, and it
is the one check no member can skip:
[Making it binding](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/BOOTSTRAP.md#making-it-binding-the-repositorys-settings).

### Join a project that already uses it

For a teammate, once per machine and once per clone:

```
uv tool install intellirig==<version>   # the version in the project's "Development setup" section
rig join                                # in your clone: its git hooks and your agent's servers
```

Until `rig` is installed, your agent's guard refuses every tool call and says
how to install it. Until you run `rig join`, git checks nothing in your clone,
but the CI check still judges what you push.

### Updating, removing, and machines without internet

**Update.** Close every editor and agent session on a project that uses
IntelliRig (on Windows the install otherwise fails with "Access is denied").
Then, in the project's folder, where `<version>` is the version you are moving
to, such as `0.25.4`:

```
uv tool install --force intellirig==<version>
rig update --to <version> --dry-run
rig update --to <version>
```

The first line installs it, the second shows what the update would change, and
the third makes the change.
[Updating](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/BOOTSTRAP.md#updating)
covers uncommitted work, and how to stage or undo an update.

**Remove it from a project.** A person runs `rig remove --branch <name>` in a
terminal, where `<name>` is a new branch such as `remove-intellirig`. It
removes IntelliRig on that branch, for a pull request, and keeps what the
project produced; after the merge, each member runs `rig leave`.
[Removing it](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/BOOTSTRAP.md#removing-it-from-the-project)
has the rest.

**A machine that cannot reach PyPI.** Build the package from a clone and
install it from a folder:

```
git clone https://github.com/InsightOpus-Inc/IntelliRig
python -m pip wheel --no-deps -w wheels IntelliRig
uv tool install intellirig --no-index --find-links wheels
```

The first line makes the folder `IntelliRig`, the source. The second builds
the package from it into a folder `wheels`, as one `.whl` file; pip creates
the folder. The third installs from that folder only. Teammates need the same
`.whl` file: the setup asks where they get it.

**The script check** on shell and PowerShell scripts needs ShellCheck, and
PowerShell where PowerShell scripts run. Install `"intellirig[shellcheck]"` in
place of `intellirig` to bring ShellCheck on Windows x64, macOS and Linux x64;
elsewhere install your system's package. `rig join` says what a machine lacks.

## Project status

IntelliRig is young, at version 0.25.8, and is developed under its own
harness: every change to this repository passes its own gates.

| Rules | Count |
|---|---|
| Adoptable rules | 112: 64 practice, 48 craft |
| This repository's own | eleven rules of its own so far, and eighteen overlays holding its own strikes on rules it ships |

- **Proven in live sessions:** the [Claude Code adapter](https://github.com/InsightOpus-Inc/IntelliRig/tree/main/adapters/claude-code),
  in live sessions on Windows, in this repository and in a test project, and
  in real Claude Code sessions before each release.
- **Run in live sessions, not yet in daily use:** the
  [Codex adapter](https://github.com/InsightOpus-Inc/IntelliRig/tree/main/adapters/codex),
  in seven scenarios on Windows and on Linux, one play of each, on
  2026-12-31. Before 0.25.8 its session guard did not run on Windows.
- **Built, not yet run in a live session:** the
  [Cursor adapter](https://github.com/InsightOpus-Inc/IntelliRig/tree/main/adapters/cursor),
  written to the tool's documented hook contract; the
  [supply-chain pack](https://github.com/InsightOpus-Inc/IntelliRig/tree/main/packs/supply-chain),
  tested against fakes and not yet with a real container engine.
- **Built, run against a test repository and channel, not yet in a team's
  daily use:** roles through Claude in Slack.
- **How far the protection goes:** IntelliRig stops an agent that drifts from
  your rules, and refuses the plain forms of a bypass, of a shell write to a
  harness file and of reading a secret. It does not stop an agent determined
  to get around it from inside your own user account; that needs sealed mode,
  which is designed and not yet built
  ([threat model](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/spec/threat-model.md)).

Every component, with its specification and its state, is in the
[component map](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/spec/README.md).

## Documentation

- [`BOOTSTRAP.md`](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/BOOTSTRAP.md):
  setting up, joining, trying, updating and removing, step by step.
- [`spec/`](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/spec/README.md):
  what each component does, and where everything goes
  ([distribution](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/spec/distribution.md)).
- [`SECURITY.md`](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/SECURITY.md):
  verifying a release, and reporting a vulnerability.
- [The Judgment Compiler](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/paper/README.md):
  the paper IntelliRig is the reference implementation of.

## Contributing to IntelliRig

This repository runs IntelliRig from its source, under its own harness. Each
top-level folder is one kind of contribution with its own bar, and the tests
run in three tiers: see
[`CONTRIBUTING.md`](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/CONTRIBUTING.md).
The paper is refined by a working group; see
[`paper/README.md`](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/paper/README.md).

IntelliRig is created and maintained by [InsightOpus](https://insightopus.com).

## License

IntelliRig has two licenses, kept apart by path. The code is licensed under
the [Apache License, Version 2.0](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/LICENSE);
see also [`NOTICE`](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/NOTICE). The
seeds under `seeds/` (rules, templates, the constitution draft and the
session guard's entries) are dedicated to the public domain under
[CC0 1.0](https://github.com/InsightOpus-Inc/IntelliRig/blob/main/seeds/LICENSE). The package's license expression is
`Apache-2.0 AND CC0-1.0`, and it carries `LICENSE`, `NOTICE` and
`seeds/LICENSE`. Every Python file and hook script of the code names its
license in its header (`SPDX-License-Identifier: Apache-2.0`); a seed file
carries no license header.

No IntelliRig code is written into a project's tree. The seeds a project
takes are copied into `rig/seeds/intellirig/` as published, and stay under
CC0. A project's own files, including the documents it writes from
IntelliRig's templates and the rules it grows, remain its own.
