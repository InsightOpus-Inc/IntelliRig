# intellirig

A harness for AI-assisted software development that any repository can
bootstrap, and the reference implementation of the
[Judgment Compiler](paper/README.md).

Coding agents are probabilistic. intellirig puts a deterministic harness around
them: gates that refuse a commit, rules compiled from real failures, and a
record of why each change happened. The harness is not tied to a language, a
platform or a particular agent.

## Bootstrap a harness

Point your coding agent at this repository and ask it to bootstrap:

> Read AGENTS.md in the intellirig repository and bootstrap a harness for this
> project.

The agent inspects your repository, asks what it could not determine, and
shows you a written plan. Nothing is changed until you approve it. The
protocol is in [`BOOTSTRAP.md`](BOOTSTRAP.md).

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
| Preflight (`preflight.py`) and scripted install (`install.py`) | Implemented; tested end to end through a real commit on Linux, not yet on Windows |
| Adoptable rules | 73: 48 practice, 25 craft |
| The Judgment Compiler paper, v0.8, as Markdown with a generated Word copy | In `paper/` |
| Supply-chain pack: scanners pinned by digest; a release scan that stops on a showstopper, an unscanned image or undeclared native code, and re-rates earlier proposals; liveness and currency reports | Implemented against fakes; not yet run with a real container engine |
| Claude Code adapter: a session guard that refuses or warns on tool calls, with its registry and lint | Implemented against the documented hook contract; not yet run in a live session |
| Plans: templates, an acceptance table with exact verdicts, and a gate that holds code without an approved plan or with unverified acceptance | Implemented; off until a project turns it on |
| Deferral settlement schedule: each open deferral's constraint evaluated against the calendar, probe snapshots, rulings and later entries | Implemented |
| Harness surface and tool registry: the harness checks its own hooks, settings and server registrations, and catalogues its own tools | Implemented |
| Librarian: every document classified as living, record, generated or template; one authority per topic; runtime state answered by a probe; an MCP server for both | Implemented; reports only until a project turns it on |
| Self-evaluation: a scorecard per unit of work read at its own commit, differential oracles with a deadline on each finding, and judgment receipts | Implemented; figures that need session transcripts are pending |
| Memory: an append-only hash manifest of every rule version, a recall route per rule, rules ranked for a described task, a health check and a replay of past recall | Implemented; reports only until a project turns it on |
| Codex adapter: the same session guard under Codex's hook contract | Implemented against the documented hook contract; not yet run in a live session |
| Cursor adapter: the same session guard under Cursor's shell, MCP and tool-call hooks | Implemented against the documented hook contract; not yet run in a live session |
| Self-hosting: this repository runs its own gates from `core/`, with a declared boundary between what is shipped and what is its own (`product.json`) | Implemented; three rules of its own so far, in `rules/local/` |
| Teams: one command to set up a fresh clone (`join`), one to rebuild every generated store (`regen`), and a gate that keeps harness changes and product changes in separate commits and separate logs | Implemented |
| The deferral ledger's pickup duty: every plan takes, or the owner leaves, the open deferrals on the files it changes | Implemented |
| Memory is never kept only where an agent can purge it: bootstrap sets the agent to keep its session records, and a health check fails if that is undone | Implemented |
| The `rig` command on Windows, macOS and Linux: `rig status`, `rig join`, `rig regen`, `rig help`. One launcher per person; it runs the harness of the project you are standing in. Installed by bootstrap and by `join`; never edits PATH | Implemented |
| The constitution: a short, ratified file that ranks above every rule. Bootstrap writes a draft and the agent presents it; a person ratifies it; an unsigned amendment fails the commit (`rig constitution`) | Implemented |
| Leased enforcers: a gate supplied by an outside authority plugs in with one command, under a recorded delegation. The engine is pinned, the policy is the project's, and it is revocable (`rig enforcers`) | Implemented; signed engines pending |
| The bench: `rig bench` reports, per decision class, how many people have a qualifying record of ruling, and each person's reversal rate. Attribution comes from git and the plan approval record; nobody declares a role | Implemented |
| Updating an installed harness: `install.py --update` replaces the machinery, adds new gates and rules, and keeps the project's settings, constitution, logs, own rules and recorded strikes | Implemented |
| Status page: `rig status` writes one HTML page showing every component, the stage it fires at, and its state | Implemented |
| Contributing a rule back: `python rig/tools/rig contribute <rule>` drafts the adopted form and lists what may identify the project | Implemented |
| Templates: plan, acceptance table, test cases by kind, release runbook, audit record, log entry, rule | Implemented |
| Bootstrap skill (`skills/intellirig-bootstrap`) for Claude Code, Codex and Cursor | Implemented; not yet invoked in a live session |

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

You need a coding agent (Claude Code, Codex or similar) and this repository's
address. Nothing else has to be installed first: the agent checks your
machine and installs what is missing, after asking you.

1. Open your project folder in your coding agent. An empty folder is fine.
2. Say:

   > Bootstrap a harness into this project from `<this repository's URL>`.
   > Clone it to a folder outside this project, then follow its `AGENTS.md`
   > and `BOOTSTRAP.md`. Check the prerequisites first and install what is
   > missing. Show me the plan before you change anything.

3. Answer its questions. There are a few: who approves changes, which coding
   agents you use, what your project is written in.
4. Read the plan it shows you and say yes, or say what to change.
5. When it finishes, start a new session. The hooks and tools it installed
   are loaded when a session starts.

If you already have a copy of this repository on your machine, give the agent
its folder path in place of the URL and drop the sentence about cloning.

With a copy on your machine you can also install the bootstrap as a skill,
once: `python install.py --install-skill`. After that, in any project, type
`/intellirig-bootstrap` in Claude Code or Cursor, or `$intellirig-bootstrap`
in Codex.

Whichever way it starts, the same two scripts do the work: `preflight.py`
checks the machine, and `install.py` inspects the project, lists the
questions, prints the plan and installs. The agent relays; it does not decide
what to look for or what to ask.

## Requirements

Git, and Python 3.10 or later for the reference core. The core depends on
PyYAML only. `prerequisites.json` lists them with the install command for
each operating system, and `python preflight.py` checks a machine.

## Run the tests

```
python -m pytest core/tests -q
python -m pytest packs/supply-chain/tests -q
python -m pytest adapters/claude-code/tests -q
```

## Contributing

Each top-level folder is one kind of contribution with its own bar. See
[`CONTRIBUTING.md`](CONTRIBUTING.md). The paper is refined by a working group;
see [`paper/README.md`](paper/README.md).

## License

IntelliRig is licensed under the [Apache License, Version 2.0](LICENSE); see
also [`NOTICE`](NOTICE). Every shipped file whose format allows a comment says
so in its header (`SPDX-License-Identifier: Apache-2.0`), and the installer
copies `LICENSE` and `NOTICE` into each project's `rig/tools/`, beside the files
it copies. A project's own files, including the documents it writes from
IntelliRig's templates, remain its own.
