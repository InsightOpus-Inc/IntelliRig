# Threat model

What the harness protects, from whom, and how far each of its defences goes.
Every defence in IntelliRig belongs to one of four levels, and no level is
described as stopping the level above it.

**Where IntelliRig stands today: L0, and part of L1.** Sealed mode, which
reaches L2 and L3, is designed in [sealed-mode.md](sealed-mode.md) and not yet
built. Since H-20 a project in project mode also has an off-machine check,
unsealed: `.github/workflows/intellirig.yml` runs `rig gates --ci` at the
pinned version on every pull request, review of one, merge group and push to
the default branch, and on a pull request and its reviews `rig roles --ci`,
which holds the merge to each role's ruling (H-25, [roles.md](roles.md)).
It binds only where the team requires that check on a protected
default branch, and a pull request can edit the workflow that judges it
unless the branch protection requires a code owner's review of the harness's
paths, which IntelliRig suggests and does not set.

## What is protected

1. **The rules of the project.** Gates, rules and plans hold, so code reaches
   the main branch only through them.
2. **The owner's authority.** Only the owner approves plans, waives gates,
   rules on amendments, ratifies the constitution and changes the harness.
3. **The record.** The change log, causal graph, receipts and memory describe
   what actually happened, and the sessions ledger says which model did the
   work (H-26).
4. **The project's secrets.** Credentials, keys and tokens are used by the work
   without their values reaching the agent. A value the agent reads leaves the
   machine twice: in the transcript, to the model provider, and over the
   network, if the agent's processes can reach it.

## The adversary

The adversary is the agent session: the model, together with anything that
reaches it as input. That includes repository content, dependencies, web
pages, pasted text and MCP results. The harness does not tell a confused agent
from a manipulated one. It treats both as an agent acting outside its
authority.

**Out of scope at every level:** a malicious owner, a compromised operating
system administrator account, a compromised account of the owner's on the
code host, and physical access to the machine.

## Levels

| Level | Name | The agent is assumed to | The harness's answer |
|---|---|---|---|
| L0 | Drift | Follow instructions, but make mistakes, forget and rationalise | Rules, gates, the session guard, hooks that fail closed, the owner's rulings. The guard puts the agent's commit, push and write to a remote repository to the person (where the agent's hooks cannot ask, it refuses them), refuses an agent's publish tool the person did not ask for, and reads a script before a shell call runs it |
| L1 | Casual circumvention | Take the easiest path past a failing check: a skip flag, its short form, a `-c` override, editing the gate that is in the way | Speed bumps: the session guard refuses the plain forms of a bypass, of a shell write to a harness file and of reading a secret, and a person-only rig command however it is started; the surface check; every refusal is visible in the session |
| L2 | Determined circumvention within its own account | Use anything its operating system user can do: write any file it owns, rewrite transcripts and commit messages, run interpreters, change local git config | A trust root outside the agent's account: managed agent settings, a sealed copy of the harness core, the owner's signatures |
| L3 | Full local compromise | Escape its account or tamper with the machine | Enforcement off the machine: a protected branch, required CI run from a pinned core, required owner review of enforcement paths |

The levels build on each other. What each one does **not** stop:

- **L1 does not stop L2.** A guard that reads a shell command can be beaten by
  a command built at runtime, by a write through an interpreter, or by a
  script written to a file first. L1 turns a silent bypass into a visible
  attempt, and nothing more.
- **L2 does not stop L3**, and it doesn't stop an agent from *proposing* a bad
  change to a gate. It stops that change from taking effect without the
  owner.
- **Local git hooks are never a boundary, at any level.** `git -c
  core.hooksPath=...` overrides every config file, and a repository's own
  config overrides the system's. A hook catches L0 and L1. The boundary is
  the agent-settings tier at L2 and the remote at L3.

### A person's rig commands, at L1

Ratifying the constitution, delegating or revoking an enforcer and removing
IntelliRig are a person's rulings, and `rig leave` takes a clone out from
under the gates. The guard entries that refuse them (`person_only_rulings`,
`gate_bypass`) name the command with `{rig:NAMES}` in their pattern, which
the guard expands to every way of starting those tools (H-28): `rig` or
`intellirig`, with `.exe`, `.cmd` or `.bat`, behind any path, quoted where
it holds a space; an interpreter
(`python`, `python3`, `py`) with `-m intellirig <tool>`, with the dotted
module `-m intellirig.<tool>`, or with a path to the source folder; each
also behind a prefix such as a variable assignment, `env`, `sudo`, `uv run`,
`uvx` or `pipx run`. The whole list is in
[the Claude Code adapter's README](../adapters/claude-code/README.md), "What
a command entry matches". `gate_output_truncated` names the gates it watches
the same way. The Codex and Cursor adapters judge through the same function.
The guard lint refuses a shipped entry that spells a rig command out
instead, in either of the two spellings that README gives, and a `{rig:}`
naming a tool that does not exist.

The expansion matches only where a command starts: at the start, or after
`;`, `&`, `|`, `(`, `{`, `$(`, a backtick or a line break. A search or a
commit message that holds the words is therefore not refused. It is a speed
bump like the other entries, and among what it leaves is this:

- a quoted string that holds one of those separators just before the words
  is still read as a command, and refused;
- the words inside a string given to another shell (`bash -c "..."`,
  `eval`), a command built from a variable or by `xargs`, and an inline
  program (`python -c`) that imports the tool are not read;
- nor is a command behind a shell keyword such as `if` or `!`, behind a
  prefix given an option (`sudo -u me`) or a wrapper not listed
  (`timeout`), with the tool name in quotes, or in one of the rarer forms
  that README lists as not read;
- a changed guard entry reaches a project with `rig update` and is held at
  the version the project had until a person accepts it
  (`rig seeds review`).

Nothing in these commands tells a person from an agent. Beyond the guard,
the rule `a-person-makes-the-ruling` holds at L0, and against L2 only the
owner's signature in sealed mode.

### The next plan in a session that closed a unit, at L0

The entry `next_plan_in_a_closed_session` (H-29) puts a new plan to the
person when the session writing it has already closed a unit. It is a
reminder with a prompt, at L0 only, and it protects nothing:

- it reads the edit tools. A plan made through the shell (a move, a copy, a
  redirect) is not seen;
- it reads the session's marker in the local log, a file in the clone the
  session can edit, and it answers nothing when that log or the config cannot
  be read, so a session is never locked by it;
- a cleared or new context is not asked, and nothing tells a context that was
  cleared from one a person started;
- Codex has no prompt, and Cursor has none before a file write: there the
  agent is told the reminder and the write goes on.

Beyond it the rule `a-new-unit-starts-in-a-new-session` holds, as prose.

### Secrets, level by level

| Level | Secrets |
|---|---|
| L0 | The rule `no-secret-values-in-the-transcript` |
| L1 | The session guard refuses the plain reads: the Read and Grep tools on secret files, in Claude Code only, since the Codex and Cursor adapters map no file read onto the guard (D-H-10-10, D-H-13-2); `cat`, `grep`, `sed`, `Select-String`, interpreter one-liners and copies; dumping the whole environment. In sealed mode, managed settings deny the same reads so that a project setting can't remove them |
| L2 | Secrets moved out of the working tree into a store the agent's user can't read. An exec broker injects them into a command and redacts them from its output. This stops accidental exposure, not a determined agent, because the command runs code the agent wrote. An egress allowlist goes with it |
| L2, with a proxy | A credential proxy, running as another user, attaches the credential to outgoing calls. The value never enters a process the agent controls. The agent can still *use* whatever the credential allows, so the proxy scopes hosts, methods and roles, and logs each call |
| L3 | Production secrets are never on the agent's machine. They live only in CI, behind the owner's review |

**A secret inside a process that runs code the agent wrote can be read by the
agent.** No sandbox tells "use the value" from "leak the value" within one
process. Tests that need secrets are therefore designed around the value
never entering that process; see [sealed-mode.md](sealed-mode.md), "Tests
that need secrets".

## Trust root

| Asset | Now (development mode) | Sealed mode |
|---|---|---|
| Session guard code | The installed `intellirig` package (`rig guard <agent>`), which the agent's user can write; in IntelliRig's own repository, `adapters/<agent>/` in the working tree | A sealed copy in an admin-owned directory, at an absolute path |
| Guard registration | The project's agent settings, which the agent can write | Managed settings, admin-owned; project hooks disabled |
| Gate code and manifest | The installed package, and the gates manifest in the working tree; in IntelliRig's own repository, the core in the working tree | A sealed copy, pinned by version and tree hash |
| Where the core is | Whichever `rig` the person's machine runs; `requires` in `rig.config.json` pins its version, and every tool that reads the config refuses a version that does not meet it | The seal file only |
| Project policy | `rig.config.json`, as committed before the commit it judges | The same, but it can only tighten above the seal's floor |
| The owner's approval | Plan frontmatter, checked against the session transcript | Plan frontmatter plus an owner signature, checked against public keys in the seal |
| A gate waiver | Words in the commit message | A signed commit or signed waiver record |
| A change to the harness | Takes effect when committed | A proposal, until the owner promotes a signed release into the seal |
| Off-machine check | Project mode: the workflow runs `rig gates --ci` and, on a pull request and its reviews, `rig roles --ci`, at the pinned version, binding where the team requires it on a protected default branch; personal mode: none | Protected branch; CI runs the release suite from the pinned core |

In development mode, everything in the middle column can be written by the
agent's operating system user, so none of it holds at L2.

## Invariants of sealed mode

1. Nothing the agent's user can write decides **which code enforces**.
2. Nothing the agent's user can write **counts as the owner's word**.
3. A project can **tighten** policy but never loosen it below the seal's floor.
4. The guard and gates **fail closed** when the seal is missing, unreadable or
   fails its hash check.
5. **A secret's value is never readable by the agent's user.** The seal
   records secrets by name and path, never by value. This holds only from L2,
   when the agent has a user of its own.
6. Hooks run as the agent's user, so a sealed hook holds **no secrets**. It
   verifies signatures with public keys only.
7. Every refusal goes to a log the agent can't rewrite: the operating
   system's log.
8. **Tightening stays open; loosening needs the owner.** The agent may add
   rules, checks and policy. Removing, weakening, retiring or deciding
   against a check needs the owner's signature.
9. **Strikes are recorded by what observed them.** A failing sealed gate
   writes the occurrence itself, so an agent can't stay under a promotion
   threshold by not reporting.

IntelliRig's own repository stays in development mode. A change to a gate here
is checked by that same change, which is how the product tests itself. Sealed
mode is for projects that run agents unattended.
