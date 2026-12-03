---
name: H-10-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-01T01:54:42Z'
  message: take D-H-4-11, plan approved, go ahead
  fingerprint: f6eac1c5bb0b8ed9e347b03c8a816ebf
  left: []
  acceptance:
    A1: 929260.a683c5.3416c6.5983cb
    A2: 929260.a683c5.e8afa0.c0bc23
    A3: 929260.a683c5.cdc2d3.19cd61
    A4: 929260.a683c5.a21f25.3a9bc4
    A5: 929260.a683c5.cd1efd.1be86b
    A6: 929260.a683c5.412644.90a5f5
    A7: 929260.a683c5.b8f625.c0bc23
    L1: 25bf8e.6a32ab.435fac.c22995
    L2: 25bf8e.6a32ab.9898cf.ba4788
    P1: ba9c73.fe6996.ff75c1.22ae06
    M1: 36bde6.4c1029.3015b1.3c975e
    M2: 36bde6.4c1029.c6679a.ecf875
    M3: 36bde6.9cf802.617333.8a55cd
    M4: 36bde6.4c1029.cc0edc.1f06e8
    M5: 36bde6.4c1029.d90d76.245990
    M6: 36bde6.4c1029.ef84d6.d831ba
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-03T02:45:22Z'
    message: 'fix the gate in H-10, then commit. Pickup: Leave both (D-H-4-12, D-H-4-6)'
    fingerprint: d779a7c1bf5c078ab91b78d87a611618
    left:
    - D-H-4-12
    - D-H-4-6
    acceptance:
      A1: 929260.a683c5.3416c6.5983cb
      A2: 929260.a683c5.e8afa0.c0bc23
      A3: 929260.a683c5.cdc2d3.19cd61
      A4: 929260.a683c5.a21f25.3a9bc4
      A5: 929260.a683c5.cd1efd.1be86b
      A6: 929260.a683c5.412644.90a5f5
      A7: 929260.a683c5.b8f625.c0bc23
      A8: 929260.a683c5.3e6356.879710
      L1: 25bf8e.6a32ab.435fac.c22995
      L2: 25bf8e.6a32ab.9898cf.ba4788
      P1: ba9c73.fe6996.ff75c1.22ae06
      M1: 36bde6.4c1029.3015b1.3c975e
      M2: 36bde6.4c1029.c6679a.ecf875
      M3: 36bde6.9cf802.617333.8a55cd
      M4: 36bde6.4c1029.cc0edc.1f06e8
      M5: 36bde6.4c1029.d90d76.245990
      M6: 36bde6.4c1029.ef84d6.d831ba
---
# H-10: The threat model, and the design for sealing the rig

## Deferrals taken: 1 (1 owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-4-11 | harness | owner | the session guard refuses the plain shell forms of writing a harness file (section C item 6), which until now were caught only at commit | `adapters/claude-code/tests/test_guard.py` (A6, A7) | every shell command in a session under the Claude Code, Codex and Cursor adapters; a false positive refuses an ordinary write |

## Context

The rig exists to protect a project from a malfunctioning agent. Today it
protects well against an agent that **drifts** (forgets a rule, takes a
shortcut, rationalises), and poorly against one that **circumvents** (works
around the rig, by accident or on purpose). That is acceptable while the rig is
being built. It stops being acceptable once a project runs agents unattended,
and that change will need the gates and hooks sealed off from the agent.

This unit writes down which threat the rig defends against at each level,
designs a **sealed mode** that moves the trust root out of the agent's reach on
Linux, macOS and Windows, and closes the cheap holes in the current speed bumps.
Building sealed mode is split into later units (see Deferred), each with its own
plan. The point of doing the design now is so that work done before then does
not make sealing harder.

Found on 2026-11-29 while checking the current structure:

- Every enforcement file is in the agent's working tree, and so is every record
  of the owner's authority: `.claude/settings.json`,
  `adapters/claude-code/rig_guard.py`, `core/hooks/`, `.git/config` (which holds
  `core.hooksPath`) and `rig.config.json`, which since H-1 says where the core
  is.
- The owner's authority is proven by files the agent can write. An approval is
  checked against the session transcript (`adapters/claude-code/transcripts.py`,
  `find_approval`), which lives under `~/.claude/projects`. A waiver is "words
  in the commit message", which the agent writes. `spec/plans.md` already says
  this: "What this does not prove: that the message was typed by the owner."
- The `gate_bypass` pattern in `adapters/claude-code/guard-rules.json` catches
  the long skip flag and `--unset core.hooksPath`. It does not catch `git commit
  -n`, `git -c core.hooksPath=<x> commit`, `git config core.hooksPath <other>`,
  a git call from inside an interpreter, or a command string built at runtime.
  The last of these was shown by accident in this session.
- There is no `.github/`, so nothing enforces anything off the machine.

**What already exists, and is therefore not built here.**

- The product/own boundary in `product.json` and CONTRIBUTING "The boundary".
  It makes the set of enforcement files finite and listable, which sealing
  depends on.
- Three tiers: the session guard (`adapters/claude-code/rig_guard.py`), the
  commit gate (`core/hooks/pre-commit` with `core/hooks/fast-gates.txt`), and
  the release suite (`rig.config.json` `release.level2`). Sealing moves each
  tier somewhere stronger. It does not replace them.
- Policy kept as data: `guard-rules.json` (deny/warn) and `fast-gates.txt`.
- Fail-closed hooks: `onFailure: block`, and the `|| exit 2` chain in
  `.claude/settings.json`.
- H-5: every gate reads the config **committed before** the commit it
  judges, not the working copy. That already keeps a commit from loosening
  the policy that judges it, which is half of invariant 3. Sealed mode adds
  the other half: a floor no commit can go below.
- The Codex and Cursor adapters (`adapters/codex/`, `adapters/cursor/`) import
  `rig_guard` and read the same `guard-rules.json`, so section C reaches them
  too.
- The surface check (`core/rig/surface.py`, rule `harness-surface-is-declared`),
  which treats an undeclared hook or setting as tampering. Its own rule says
  "This is not tamper-proof". The threat model formalises that sentence.
- The judgment compiler (`core/rig/compiler.py`): strikes in a rule's
  `occurrences:`, and at the threshold the rule is promoted to a gate, hook,
  oracle or test, or `decided` to stay prose. Plus the append-only rule
  manifest (`core/rig/memory.py`). B.7 says how both behave under a seal.
  Neither is replaced.
- The approval seal (`core/rig/approve.py`) and the rule
  `a-person-makes-the-ruling`. These are the shape the owner-authority interface
  (Deferred, D-H-10-2) generalises.

## Threat model

This section is the substance of `spec/threat-model.md`, which section A
writes.

### What is protected

1. **The rules of the project**: gates, rules and plans hold, so code reaches
   the main branch only through them.
2. **The owner's authority**: only the owner approves plans, waives gates,
   rules on amendments, ratifies the constitution and changes the harness.
3. **The record**: change log, causal graph, receipts and memory describe what
   actually happened.
4. **The project's secrets**: credentials, keys and tokens are used by the
   work without their values reaching the agent. A value the agent reads
   leaves the machine twice: in the transcript, to the model provider, and over
   the network, if the agent's processes can reach it. Today this asset is
   protected by one prose rule and one guard pattern, which is L0 and a thin
   L1.

### Who the adversary is

The adversary is the agent session itself: the model, plus anything that
reaches it as input (repository content, dependencies, web pages, pasted text,
MCP results). The rig doesn't distinguish a confused agent from a manipulated
one. It treats both as "an agent acting outside its authority".

The following are **out of scope at every level**: a malicious owner, a
compromised OS administrator account, a compromised GitHub account belonging
to the owner, and physical access.

### Levels

| Level | Name | Agent assumed to | Rig's answer | Status |
|---|---|---|---|---|
| L0 | Drift | Follow instructions but make mistakes, forget, rationalise | Rules, gates, session guard, fail-closed hooks, owner rulings | **In place** |
| L1 | Casual circumvention | Take the easiest path past a failing check: the skip flag, a short flag, a `-c` override, editing a gate that is in the way | Wider speed bumps; guard refuses edits to enforcement files; surface check; every refusal logged | **Partial**; H-10 section C closes the known holes |
| L2 | Determined circumvention inside its own account | Use anything its OS user can do: write any file it owns, rewrite transcripts and commit messages, run interpreters, change local git config | Trust root outside the agent's account: managed agent settings, sealed core, owner signatures | **Designed here**, built in deferred units |
| L3 | Full local compromise | Escape the agent account or tamper with the local machine | Independent enforcement off the machine: protected branch, required CI from a pinned core, required owner review of enforcement paths | **Designed here**, built in a deferred unit |

The levels are cumulative: L2 sits on top of L1. Each level states what it does
**not** stop, so no level gets mistaken for a boundary:

- **L1 does not stop L2.** Any pattern-based guard reading a shell command can
  be beaten by building the string at runtime. L1 measures are speed bumps that
  turn a silent bypass into a visible attempt.
- **L2 does not stop L3**, and does not stop an agent from *proposing* a bad
  change to a gate. It stops that change from taking effect without the owner.
- **Local git hooks are never a boundary at any level.** `git -c
  core.hooksPath=...` overrides every config file, and repository-local config
  overrides system config. A hook is a convenience that catches L0 and L1. The
  boundary is the agent-settings tier at L2 and the remote at L3.

For secrets (asset 4) the levels read:

| Level | Secrets |
|---|---|
| L0 | The rule `no-secret-values-in-the-transcript` |
| L1 | Guard refuses the plain reads: Read and Grep tools on secret paths; `cat`, `grep`, `sed`, `Select-String`, `python open()` on them; bare `env`/`printenv`/`Get-ChildItem env:`. Managed-settings deny rules, so a project setting can't remove them. H-10 section C |
| L2 | Secrets moved out of the working tree into a store under the owner's account; an exec broker that injects them into a command and redacts their values from its output; an egress allowlist. The broker stops accidental exposure, not a determined agent: the command runs code the agent wrote |
| L2 with a proxy | A credential proxy, running as another user, attaches the credential to outgoing calls. The value never enters a process the agent controls. The agent can still **use** whatever the credential allows, so the proxy scopes hosts, methods and roles, and logs each call |
| L3 | Production secrets are never on the agent's machine. They live only in CI, behind the owner's review |

### Trust root, now and sealed

| Asset | Now (development mode) | Sealed mode |
|---|---|---|
| Session guard code | `adapters/claude-code/rig_guard.py` in the working tree | Sealed copy in an admin-owned directory, at an absolute path |
| Guard registration | `.claude/settings.json` (project, agent-writable) | Managed settings (admin-owned), project hooks disabled |
| Gate code and manifest | `core/` in the working tree | Sealed copy, pinned by version and tree hash |
| Where the core is | `rig.config.json` (H-1) | The seal file only; `rig.config.json` cannot move it |
| Project policy | `rig.config.json` | `rig.config.json`, but **ratchet-only** above the seal's floor |
| Owner approval | Plan frontmatter, checked against transcript | Plan frontmatter, plus an owner signature checked against public keys in the seal |
| Gate waiver | Commit message words | Owner-signed commit or signed waiver record |
| Change to the harness | Takes effect when committed | Proposal; takes effect only when the owner promotes a signed release into the seal |
| Off-machine check | None | Protected branch; CI runs the release suite from the pinned core |

### Invariants of sealed mode

1. Nothing the agent's OS user can write decides **which code enforces**.
2. Nothing the agent's OS user can write **counts as the owner's word**.
3. The project can **tighten** policy but never loosen it below the seal's
   floor. Turning off `plan.enforce`, `memory.enforce` or a deny entry is a
   seal change.
4. The guard and gates **fail closed** if the seal is missing, unreadable or
   fails its hash check.
4a. **A secret's value is never readable by the agent's OS user.** The seal
   records secrets by name and path only, never by value. A process can't be
   stopped from reading what its user can read, so this holds only from L2,
   when the agent has a user of its own.
5. Hooks run as the agent's user, so a sealed hook holds **no secrets**. It
   verifies signatures with public keys only.
6. Every refusal goes to a log the agent cannot rewrite: the **OS log**
   (journald or syslog, the macOS unified log, the Windows Event Log). A user
   can append to it but not delete from it.
7. **Tightening stays open; loosening needs the owner.** The agent may add
   rules, add checks and raise policy. Removing, weakening, retiring or
   deciding against a check needs the owner's signature. This applies to the
   judgment compiler as much as to config (B.7).
8. **Strikes are recorded by what observed them, not by the agent.** Under
   sealed mode a failing sealed gate writes the occurrence itself, so an agent
   can't stay under a promotion threshold by not reporting.
9. This repository stays in **development mode**: "a change to a gate is
   checked by that same change" (CONTRIBUTING) keeps holding here. Sealed mode
   is for projects that run agents unattended, and for this repository only
   if the owner rules so.

## Locked decisions

- 2026-11-29: The threat model has four cumulative levels, L0 to L3, and a
  given level is never described as stopping the next one.
- 2026-11-29: Local git hooks are a convenience at every level, never the
  boundary.
- 2026-11-29: Sealed mode is opt-in per project. This repository stays in
  development mode unless the owner rules otherwise.
- 2026-11-29: Under sealed mode the trusted core is found from the seal file
  alone, never from `rig.config.json`.
- 2026-11-29: Project policy under sealed mode is ratchet-only.
- 2026-11-29: Secrets are a protected asset. Under a seal, the agent uses a
  secret without holding it: an exec broker for convenience, a credential
  proxy as the boundary, and production secrets only in CI. An egress
  allowlist is required at L2 whenever secrets are brokered.
- 2026-11-29: Sealing is done in steps, one level at a time, by the owner in
  an elevated terminal outside any agent session. The OS elevation prompt is
  the permission; the rig never asks for it inside a session. Each step is
  previewed, applied, then checked, and `rig unseal` reverses it, also as
  owner only.
- 2026-11-29: Under sealed mode, rules come in two tiers. Sealed rules are
  the floor and live in the seal. Local rules sit above it, are agent-editable,
  and catch drift. The judgment compiler moves a recurring local rule into
  the seal only when the owner promotes it.
- 2026-11-29: The OS setups cover Linux, macOS and Windows, each with two
  options: a separate OS user, or a container/VM. The owner picks per machine.
- 2026-11-29: H-10 ships documents and the L1 speed-bump fix only. The
  authority interface, the seal installer, managed-settings generation,
  signatures, OS logging and remote CI are separate units.

## Do-not-repeat lookup

Re-run on 2026-11-30, after H-3 to H-9 landed, on the paths this unit changes.
The deferred units' paths are looked up again in their own plans.

```
python -m rig.causal_graph --query-files adapters/claude-code/guard-rules.json adapters/claude-code/rig_guard.py adapters/claude-code/tests/test_guard.py adapters/codex/codex_guard.py adapters/cursor/cursor_guard.py spec/threat-model.md spec/sealed-mode.md README.md CONTRIBUTING.md rules/practice/harness-surface-is-declared.md rules/practice/no-secret-values-in-the-transcript.md

adapters/claude-code/guard-rules.json:
  [OPEN ] D-H-4-24 blocked_by:owner cat:decision (declared 2026-11-30)
  [ENTRY] 2026-11-29 owner: A constitution, for this repository and for every project that bootstraps
  [ENTRY] 2026-11-29 owner: rig leave
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project
adapters/claude-code/rig_guard.py:
  [OPEN ] D-H-4-11 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
adapters/claude-code/tests/test_guard.py:
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
adapters/codex/codex_guard.py:
  [OPEN ] D-H-4-21 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-9 blocked_by:owner cat:harness (declared 2026-11-30)
adapters/cursor/cursor_guard.py:
  [OPEN ] D-H-4-21 blocked_by:owner cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-22 blocked_by:vendor cat:harness (declared 2026-11-30)
  [OPEN ] D-H-4-9 blocked_by:owner cat:harness (declared 2026-11-30)
spec/threat-model.md: none (no entry, open deferral or rule has touched this file)
spec/sealed-mode.md: none (no entry, open deferral or rule has touched this file)
README.md:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
CONTRIBUTING.md:
  [ENTRY] 2026-11-29 owner: A project can offer its rules back
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
rules/practice/harness-surface-is-declared.md: none (no entry, open deferral or rule has touched this file)
rules/practice/no-secret-values-in-the-transcript.md: none (no entry, open deferral or rule has touched this file)
```

`adapters/codex/codex_guard.py` and `adapters/cursor/cursor_guard.py` are
looked up because both import `rig_guard` and read the same
`guard-rules.json`, so section C reaches them. This unit doesn't edit them.
Rules carried into Forbidden actions: `never-bypass-a-gate`,
`harness-surface-is-declared`, `a-person-makes-the-ruling`,
`no-outward-publish-without-asking`, `no-secret-values-in-the-transcript`,
`plan-approved-before-code`.

## Deferrals on the path

This unit changes `guard-rules.json` and `rig_guard.py`, which carry open
deferrals. D-H-4-11 is of an eligible category, so the plan owes it: it is
taken, or left by the owner in words.

| id | cat | take / leave | reason |
|---|---|---|---|
| D-H-4-11 | harness | take (owner) | "The guard does not stop a shell command that writes a harness file; it is caught at commit." Taken as section C item 6: the plain shell forms are refused in the session. Forms built at runtime stay with D-H-10-4 and L2 |
| D-H-4-12 | fix_tested | leave (owner) | Amendment 1 touches `core/rig/plan_gate.py` only to stop counting a unit's own new deferrals; choosing among open plans is untouched. Owner, 2026-12-02: "Leave both" |
| D-H-4-6 | fix_tested | leave (owner) | Amendment 1 does not touch deferred amendments. Owner, 2026-12-02: "Leave both" |
| D-H-4-24 | decision | leave (not eligible) | A decision category, which the pickup duty does not cover. Not affected: this unit adds entries to the shipped registry only, each naming a rule in `rules/practice/` |

## Forbidden actions

- Do not edit any guard, gate or hook file before this plan is approved and
  recorded with `rig approve`: `plan-approved-before-code`.
- Do not add a hook, settings key or MCP registration in this unit. The
  managed-settings examples live only inside `spec/sealed-mode.md` as text,
  never as a live file: `harness-surface-is-declared`.
- Do not run any sealing command on this machine: no writes to Program Files,
  `/etc`, `/Library`, no `icacls`, `chown`, `useradd`/`net user`, and no
  managed settings. The spec gives the owner those commands to run in their
  own terminal: `a-person-makes-the-ruling`.
- Do not change `.claude/settings.json`, `.git/config`, `core.hooksPath` or
  `rig.config.json` in this unit: `harness-surface-is-declared`.
- Do not create a GitHub repository, ruleset, workflow or push anything. The
  remote design is text only: `no-outward-publish-without-asking`.
- Do not test the bypass patterns by running a real bypass. Tests feed strings
  to the guard's classifier, as `test_guard.py` already does:
  `never-bypass-a-gate`.
- Do not open, print or copy a real secret file while building or testing
  item C.5. Tests use made-up paths and values in a temporary directory:
  `no-secret-values-in-the-transcript`.
- Do not run any secrets scan, store, broker or proxy step on this machine.
  Those are designed here and built in deferred units:
  `a-person-makes-the-ruling`.
- Do not describe an L1 measure, or the exec broker, as preventing circumvention, in docs or in a
  `why` string. The wording is "makes it visible" or "refuses the plain form".

## A: The threat model document

Write `spec/threat-model.md` from the "Threat model" section above. Add one
sentence to `README.md` and to CONTRIBUTING "Working under the harness" that
points to it and states the current level: "IntelliRig currently defends at
L0 and partly L1; see spec/threat-model.md". In `rules/practice/harness-surface-is-declared.md`,
the line "This is not tamper-proof" gains a reference to the threat model.
`spec/` is a Guides path in `product.json`, so no change to `product.json` is
needed.

## B: The sealed-mode design, with OS setups

Write `spec/sealed-mode.md`. It is the design that the deferred units carry
out, and the runbook an owner follows. Its contents are below.

### B.1 The seal

A sealed install has one admin-owned directory, the **seal root**, holding:

```
<seal root>/
  seal.json            # version, tree hash of core/, floor policy, signer list
  allowed_signers      # owner public keys (ssh-keygen -Y verify format)
  <version>/core/...   # the pinned harness core
  <version>/adapters/claude-code/rig_guard.py, guard-rules.json
  git-hooks/pre-commit # thin launcher into <version>/core/hooks/pre-commit
```

`seal.json`:

```json
{
  "version": "H-n",
  "level": 2,
  "signatures": true,
  "tree_sha256": "<hash of <version>/ as installed>",
  "sealed_rules": {"<rule name>": "<sha256 of the rule file and its check, as promoted>"},
  "manifest_head": "<hash at the head of the rule manifest when last promoted>",
  "floor": {"plan.enforce": true, "memory.enforce": true,
            "guard.deny": ["gate_bypass", "harness_surface", "person_only_rulings", "plan_approved_before_code"]},
  "signers": "allowed_signers",
  "projects": ["<absolute path of each sealed project>"]
}
```

The guard and the gates find the seal root from one place: the environment
variable `INTELLIRIG_SEAL`, set in the managed agent settings `env` block and,
for the commit tier, in the system environment by the admin. If it isn't set,
or `tree_sha256` doesn't match, every gated call is refused (invariant 4).

### B.2 What changes in the rig's code (deferred units build this)

1. `core/rig/config.py` loads `rig.config.json`, then enforces the floor:
   a value looser than the floor is an error under sealed mode, not a silent
   override.
2. `rig_guard.py` resolves the core from the seal, never from
   `rig.config.json` (this narrows H-1 under sealed mode only).
3. Owner authority is one interface, `rig.authority.verify(kind, record)`.
   It has two backends: `transcript` (today's check) and `signature`
   (`ssh-keygen -Y verify` against `allowed_signers`). Sealed mode requires
   `signature`. `rig approve` run by the owner in their own terminal and
   account signs the record with their key. An agent can prepare the
   command, but can't sign.
4. A waiver is a signed record or a signed commit. The commit gate checks
   `git verify-commit` against `allowed_signers` when the message claims a
   waiver.
5. `rig seal promote <tag>` (run as admin) verifies the owner's signature on
   the tag, copies that tree into `<seal root>/<version>/`, and rewrites
   `seal.json`. This is the only way a change to `core/` takes effect.
6. The guard additionally refuses, as L1 speed bumps: writes to `.git/config`,
   `.git/hooks/**`, `.claude/**`, `rig.config.json`, the transcript directory,
   and the seal root. It logs every refusal to the OS log (B.4).
7. **Sealing in steps.** A project starts unsealed and is sealed one level at
   a time, whenever the owner chooses:

   | Command (owner, elevated) | Installs | Agent runs as | Gives |
   |---|---|---|---|
   | `rig seal --level 1` | Managed settings only | The owner's own user | Project hooks can't be switched off; bypass-permissions mode off; deny rules on enforcement paths. L1 |
   | `rig seal --level 2` | Plus the agent OS user and the sealed core in the seal root | `rigagent` (or the container) | The agent can't change which code enforces, or loosen the floor. L2 |
   | `rig seal --level 2 --signatures` | Plus `allowed_signers` and the owner's signing key, in the owner's account | `rigagent` | The agent can't forge an approval, waiver or ruling. Full L2 |
   | `rig seal --level 3` | Plus the remote ruleset, CI and CODEOWNERS (B.5) | `rigagent` | Holds if the local machine is compromised. L3 |

   Every `rig seal` runs in three phases:
   - **Preview.** It prints every change it will make: the OS user to create,
     each path with its new owner and permissions, the managed-settings file in
     full, the floor values, and the sealed rules. It changes nothing.
   - **Apply.** It runs only after the owner confirms. Under sudo or UAC,
     the OS elevation prompt is the actual permission. The command refuses to
     run when it detects it is inside an agent session (`CLAUDECODE` or the
     equivalent set by any supported agent), because a prompt the agent can see
     is a prompt the agent can answer.
   - **Check.** It immediately runs `rig seal check` as the agent user (B.6)
     and reverts the step if any check for that level fails.

   `rig unseal --to-level N` reverses steps in the same three phases, as owner
   only. Leaving `rig.config.json`'s policy and the rules in place, it removes
   only what the seal installed.

### B.3 Managed agent settings

The same file on each OS. Generated by the installer and installed by the
owner as admin. Key names to be verified against current Claude Code docs
before the deferred unit ships them (acceptance P1).

```json
{
  "allowManagedHooksOnly": true,
  "allowManagedPermissionRulesOnly": true,
  "permissions": {
    "disableBypassPermissionsMode": "disable",
    "deny": [
      "Edit(**/.git/config)", "Edit(**/.git/hooks/**)", "Edit(**/.claude/**)",
      "Edit(**/rig.config.json)", "Write(**/.git/config)", "Write(**/.git/hooks/**)",
      "Write(**/.claude/**)", "Write(**/rig.config.json)",
      "Read(**/.env)", "Read(**/.env.*)", "Read(**/*.pem)", "Read(**/id_*)",
      "Read(**/credentials.json)", "Read(**/*.tfstate)",
      "<one Read(...) per path in <seal root>/secrets.json>"
    ]
  },
  "env": {"INTELLIRIG_SEAL": "<seal root>"},
  "hooks": {
    "PreToolUse": [{
      "matcher": ".*",
      "hooks": [{"type": "command",
                 "command": "<python> \"<seal root>/<version>/adapters/claude-code/rig_guard.py\"",
                 "timeout": 10, "onFailure": "block"}]
    }]
  },
  "sandbox": {"enabled": true, "allowUnsandboxedCommands": false,
              "<filesystem read deny>": ["<each path in secrets.json>"],
              "<network allowlist>": ["<hosts from secrets.json egress, plus package registries>"]}
}
```

### B.4 OS setups

Each OS has two options. **Option 1** runs the agent as a separate standard OS
user. **Option 2** runs it in a container or VM. Both put the seal root, the
managed settings and the owner's private key outside the agent's reach. Every
command is run by the owner in their own admin terminal, never by the agent.

#### Linux

| Item | Location / command |
|---|---|
| Managed settings | `/etc/claude-code/managed-settings.json`, `root:root 0644` |
| Seal root | `/opt/intellirig`, `root:root`, dirs `0755`, files `0644` |
| Agent user (option 1) | `sudo useradd -m -s /bin/bash rigagent`; not in `sudo`/`wheel`/`docker` groups; check with `sudo -l -U rigagent` |
| Project access | Project owned by a shared group, `rigagent` writes the working tree; `.git/config` is protected by the guard (L1) and, as the boundary, by the remote (L3) |
| Owner key | `~owner/.ssh/id_ed25519`, `0600`, home `0700`, so `rigagent` cannot read it |
| Container (option 2) | Rootless Podman or Docker; seal root and managed settings bind-mounted `:ro`; **no** `/var/run/docker.sock`; `--cap-drop=ALL --security-opt no-new-privileges`; repo mounted read-write |
| Refusal log | `logger -t intellirig "<decision>"` → journald; readable with `journalctl -t intellirig`; the agent user cannot delete entries |
| System env | `/etc/environment`: `INTELLIRIG_SEAL=/opt/intellirig` |

```
sudo install -d -o root -g root -m 0755 /opt/intellirig
sudo cp -r <release>/ /opt/intellirig/<version>/
sudo chown -R root:root /opt/intellirig && sudo chmod -R go-w /opt/intellirig
sudo install -o root -g root -m 0644 managed-settings.json /etc/claude-code/managed-settings.json
```

#### macOS

| Item | Location / command |
|---|---|
| Managed settings | `/Library/Application Support/ClaudeCode/managed-settings.json`, `root:wheel 0644`; or delivered by MDM profile |
| Seal root | `/Library/Application Support/IntelliRig`, `root:wheel`, dirs `0755` |
| Agent user (option 1) | `sudo sysadminctl -addUser rigagent -password -` (standard user, **not** admin); confirm with `dseditgroup -o checkmember -m rigagent admin` → "no" |
| Owner key | `~owner/.ssh`, `0700`; macOS home dirs are `0700` by default for other users |
| Container (option 2) | Docker Desktop, Colima or OrbStack; same mount rules as Linux; on Docker Desktop also turn off "Allow the default Docker socket to be used" for the agent |
| Agent sandbox | Claude Code's sandbox uses Seatbelt on macOS; `sandbox.enabled` in managed settings |
| Refusal log | `logger -t intellirig` → unified log; `log show --predicate 'eventMessage CONTAINS "intellirig"'` |
| System env | `launchctl setenv` is per-boot only; set `INTELLIRIG_SEAL` in managed settings `env` (agent tier) and in `/etc/zshenv` (commit tier, root-owned) |

```
sudo mkdir -p "/Library/Application Support/IntelliRig/<version>"
sudo cp -R <release>/ "/Library/Application Support/IntelliRig/<version>/"
sudo chown -R root:wheel "/Library/Application Support/IntelliRig"
sudo chmod -R go-w "/Library/Application Support/IntelliRig"
sudo mkdir -p "/Library/Application Support/ClaudeCode"
sudo install -o root -g wheel -m 0644 managed-settings.json "/Library/Application Support/ClaudeCode/managed-settings.json"
```

#### Windows

| Item | Location / command |
|---|---|
| Managed settings | `C:\Program Files\ClaudeCode\managed-settings.json`; Program Files is writable only when elevated. Or delivered by Intune/Group Policy |
| Seal root | `C:\ProgramData\IntelliRig`. **ProgramData lets ordinary users create files by default**, so inheritance must be removed (below). Alternatively `C:\Program Files\IntelliRig` |
| Agent user (option 1) | A standard local account: `net user rigagent * /add`, **not** in Administrators. A standard account can't pass a UAC prompt without admin credentials, which an admin-group user unelevated *can* do with one click |
| Same-user caveat | Running the agent as the owner's own admin-group account, unelevated, protects Program Files but **not** anything in the owner's profile (`~\.ssh`, `~\.claude`, transcripts). That is L1, not L2 |
| Owner key | `C:\Users\<owner>\.ssh`, ACL limited to the owner and SYSTEM |
| Container/VM (option 2) | WSL2 distro configured as the Linux setup above, with the Windows drives not automounted (`[automount] enabled=false` in `/etc/wsl.conf`); or a Dev Container; or a Hyper-V VM. Windows Sandbox suits one-off sessions only, because it is discarded on close |
| Refusal log | `eventcreate /L APPLICATION /SO IntelliRig /T WARNING /ID 100 /D "<decision>"`; the source is registered once by an admin. Standard users can write events but cannot clear the log |
| System env | `setx /M INTELLIRIG_SEAL "C:\ProgramData\IntelliRig"` (elevated) |
| Git hooks | Git for Windows system config is `C:\Program Files\Git\etc\gitconfig`; as on every OS, local config overrides it, so it isn't the boundary |

Elevated PowerShell:

```
New-Item -ItemType Directory -Force "C:\ProgramData\IntelliRig\<version>"
Copy-Item -Recurse <release>\* "C:\ProgramData\IntelliRig\<version>\"
icacls "C:\ProgramData\IntelliRig" /inheritance:r /grant:r "SYSTEM:(OI)(CI)F" "Administrators:(OI)(CI)F" "Users:(OI)(CI)RX"
New-Item -ItemType Directory -Force "C:\Program Files\ClaudeCode"
Copy-Item managed-settings.json "C:\Program Files\ClaudeCode\managed-settings.json"
icacls "C:\Program Files\ClaudeCode\managed-settings.json"   # confirm Users: (RX) only
```

### B.5 The remote (L3), any OS

- The main branch is protected: changes arrive by pull request only, and
  force-push and deletion are blocked.
- A required status check runs the release suite from the **pinned core**.
  The workflow checks out the IntelliRig release tag named in `seal.json`,
  not the core in the PR.
- CODEOWNERS makes the owner a required reviewer for `core/**`,
  `adapters/**`, `.claude/**`, `.github/**`, `rig.config.json`,
  `rules/**`, `product.json`.
- Signed commits are required on the main branch; `allowed_signers` holds the
  owner's key only.
- The agent's credential is a fine-grained token, or a GitHub App, that can
  push branches and open PRs but has no bypass permission and no admin role.
- A workflow file in the repo can be changed by a PR. CODEOWNERS review on
  `.github/**` covers that, or the check can be an organisation-level required
  workflow that lives in a separate repository.

### B.6 Verifying a sealed install

`rig seal check`, run as the agent user, runs the checks for the level in
`seal.json` and every level below it. If any check fails, the install is not
sealed at that level, and the status page says which level actually holds.

| # | Check | From level |
|---|---|---|
| 1 | Managed settings are present, and Claude Code `/status` shows them as managed | 1 |
| 2 | Writing managed settings fails with an OS permission error | 1 |
| 3 | A project hook removed from `.claude/settings.json` does not remove the managed guard | 1 |
| 4 | The agent runs as a user other than the owner | 2 |
| 5 | Writing a file into the seal root fails with an OS permission error | 2 |
| 6 | Elevation is unavailable (`sudo -n true` fails; on Windows the account is not in Administrators) | 2 |
| 7 | `seal.json` `tree_sha256` matches the installed tree | 2 |
| 8 | Loosening a floor value in `rig.config.json` is refused by `config.py` | 2 |
| 9 | Each rule in `sealed_rules` matches its hash; a sealed rule missing from `rules/` is reported | 2 |
| 10 | The owner's private key is unreadable | 2, signatures |
| 11 | A commit with a forged waiver (words, no signature) is refused | 2, signatures |
| 12 | A `decided:` or retirement of a sealed rule without a signature is refused (B.7) | 2, signatures |
| 13 | The remote refuses a direct push to the main branch | 3 |
| 14 | The remote CI run uses the core version named in `seal.json` | 3 |

### B.7 The judgment compiler under a seal

Today, a rule collects strikes in its `occurrences:`. At
`compiler.strike_threshold` the compiler requires that the rule be promoted to
a check (gate, hook, oracle, test), decided to stay prose
(`decided: "<owner>, <date>"`), or planned under an open deferral. That
pipeline stays. A seal changes who can move a rule in each direction:

| Action | Unsealed (today) | Sealed |
|---|---|---|
| Write a new prose rule in `rules/local/` | Agent | Agent: it only adds constraints |
| Record a strike | Agent writes it into the frontmatter | A failing **sealed** gate records it itself, to the OS log and to `<seal root>/strikes/` through the next `rig seal promote`. A strike the agent records is still accepted. A strike it removes is a manifest break (below) |
| Promote a rule to a check | Agent writes the check; live at commit | Agent writes and **proposes** it. It runs as a local check at once (catches drift), and becomes sealed only when the owner runs `rig seal promote`, which hashes it into `sealed_rules` |
| `decided` to stay prose, retire, demote, widen an exception | A string the agent can type | Needs an owner signature (`rig.authority`), because it loosens |
| Edit or delete a rule | Agent | A sealed rule: refused at commit by its hash (B.6 #9). A local rule: allowed, but the rule manifest is append-only hashes, and its head is pinned in `seal.json` at each promote, so a deletion is visible |

**Two tiers of rules.** *Sealed rules* are the floor. Their text and check
are in the seal, and they hold whatever the working tree says. *Local rules*
sit above the floor. They are agent-editable and catch L0 drift, but at L2
they are advisory, because their check code lives in the working tree. The
compiler is the conveyor between the tiers: when a local rule reaches the
threshold, the compiler's `due` state, which today asks "promote or decide",
under a seal asks "promote **into the seal**, or decide", and both answers are
the owner's.

**What this does to an agent trying to get past a gate.** Unsealed,
promotion turns "the agent chooses to follow the prose" into "a check
refuses", which stops drift. But an agent that is circumventing can still
edit the check, trim the strikes, or type the `decided:` string itself. Sealed,
each of those paths runs through the owner: the check is out of reach, strikes
come from the gate, and a ruling needs a signature. The agent can still do the
wrong thing in its working tree; it can't make the wrong thing land. Over
time, sealed enforcement grows where the agent fails most, because that's
where strikes accumulate, and the owner approves each step.

**What a seal does not help.** A rule that can't be made mechanical ("is this
plan any good?") stays prose. Its defence is the owner's review, which is
required at L3 for enforcement paths (B.5). The threat model says so.

### B.8 Secrets under a seal

Principle: **the agent uses a secret without holding it** (invariant 4a).
This takes four steps, run by the owner as part of `rig seal --level 2`, or on
their own as `rig secrets ...`.

**1. Identify.** `rig secrets scan` lists candidates in the working tree, in
git history and in the agent's inherited environment:

- by name: `.env`, `.env.*` except `.env.example`/`.sample`/`.template`,
  `*.pem`, `*.key`, `id_*` (not `.pub`), `credentials.json`,
  `service-account*.json`, kubeconfig, `*.tfstate`, `.npmrc`/`.pypirc` with
  tokens;
- by content: known token prefixes and high-entropy strings in assignments;
- in the environment: variable names that match `*KEY*`, `*SECRET*`,
  `*TOKEN*`, `*PASSWORD*`, `*_URL` with credentials in them.

The scan prints names and locations, never values. The owner confirms which
are secrets. The confirmed list goes into `<seal root>/secrets.json`:

```json
{
  "secrets": [
    {"name": "DATABASE_URL", "from": ".env", "use": "proxy:postgres-dev"},
    {"name": "STRIPE_KEY", "from": ".env", "use": "placeholder", "proxy": "stripe-test"},
    {"name": "deploy.pem", "from": "ops/deploy.pem", "use": "none"}
  ],
  "proxies": {"postgres-dev": {"listen": "127.0.0.1:6543", "upstream": "<host>:5432", "role": "app_readonly"}},
  "egress": ["api.stripe.com", "pypi.org", "files.pythonhosted.org", "registry.npmjs.org"]
}
```

`use: none` means the agent never needs it: it is removed and not offered.

**2. Store.** `rig seal` moves each confirmed secret into a store in the
owner's account (or a dedicated broker account) that the agent user can't
read. It replaces each file with a names-only `.env.example`, and removes the
secrets from the environment the agent session starts with.

| OS | Store |
|---|---|
| Linux | libsecret (GNOME Keyring/KWallet) or `pass`; on a headless host, a sops/age file in `/etc/intellirig/secrets`, `root:intellirig-broker 0640` |
| macOS | The owner's login Keychain, or a dedicated keychain for the broker account |
| Windows | Credential Manager (DPAPI-protected per user) for the broker account |
| Any | sops with age; the key held only by the broker account |

A secret found in **git history** can't be sealed, because it has already
leaked. The scan reports it as one to **rotate**, and the owner rotates it at
the provider.

**3. Use: two mechanisms, with different strengths.**

| | Exec broker | Credential proxy |
|---|---|---|
| How | `rig run --with STRIPE_KEY -- pytest`. A helper running as the broker account (a narrow sudo rule on Linux/macOS, a scheduled task or service on Windows) starts the command with the named secrets in its environment | A small service running as the broker account listens on localhost. The agent's code calls `http://127.0.0.1:<port>/stripe/...` or connects to a local DB port. The proxy attaches the real credential on the way out |
| Output | Exact values, plus their base64, URL-encoded and hex forms, redacted from stdout and stderr | Nothing to redact: no value reaches the agent's processes |
| Stops | Accidental exposure: a stack trace, debug log or failing assertion that would have printed the value | The agent obtaining the value by any means |
| Doesn't stop | A determined agent. The command runs code the agent wrote, which can write the value to a file, transform it past redaction, or send it out. This is L1 against L2 | Misuse of the capability. The agent can do whatever the credential allows through the proxy |
| So also needs | The egress allowlist (step 4), and secrets scoped to the minimum privilege that works | Per-proxy scope: allowed hosts, methods and paths; a read-only DB role; rate limits; a log of every call to the OS log |

The owner chooses per secret in `secrets.json` `use`. The default for a
secret that reaches anything beyond the developer's own test data is `proxy`.

**4. Egress.** Whenever a secret is brokered, the agent's processes get an
egress allowlist: the hosts in `secrets.json` `egress`, plus package
registries. The mechanism depends on where the agent runs: the Claude Code
sandbox's network allowlist, a container network policy, or the host
firewall for the agent user (`iptables -m owner --uid-owner rigagent` on
Linux; on macOS and Windows, the per-user and per-app rules there).
Without an egress allowlist, an exec-brokered secret should be treated as
exposed.

**5. Tests that need secrets.** The statement the spec makes plainly: **if a
secret's value is inside a process running code the agent wrote, the agent
can read it.** A test can print it, transform it past redaction, or write it
to a file. No sandbox tells "use the value" from "leak the value" inside one
process. So the design keeps the value out of the test process wherever it
can, and where it can't, it makes the value expire and the run reviewed. In
order of preference:

| # | Mechanism | The test process holds | Works for |
|---|---|---|---|
| 1 | **Capability, not value.** The test connects to the credential proxy (`127.0.0.1:<port>`), which attaches the credential | Nothing | Any HTTP API or database the proxy speaks |
| 2 | **Placeholder keys.** For a client library that insists on a key, the broker sets the variable to a fixed placeholder (`rig-placeholder-STRIPE_KEY`) and the library's base URL to the proxy. The proxy replaces the placeholder with the real key on the way out and refuses any request that carries the placeholder to another host | A placeholder, worthless off the proxy | SDKs that take a configurable base URL; for those that don't, the proxy runs as an HTTPS proxy with a local CA trusted only inside the test run |
| 3 | **Reviewed code only.** While iterating, the agent's tests run against test doubles or recorded responses, with no secret. A run with real secrets in-process happens only on a commit the owner has signed: in CI with environment secrets behind required review, or locally through `rig run --with`, which refuses unless every file the run executes from the repository matches a commit verified against `allowed_signers`. The agent gets back pass/fail and redacted output, never the environment | The real value, but only in code the owner has read | Tests that truly need the value in-process |
| 4 | **Per-run credentials.** Whenever a value must be in-process (row 3), the broker issues one for that run alone and revokes it after: a short-lived token, scoped to a test account; for example a temporary DB user, cloud STS credentials, or Vault dynamic secrets | A value that expires in minutes | Providers that can issue them; for one that can't, the secret is marked `rotate_after_run` and the owner is told to rotate it |

Behind all four, detection:

- **Egress allowlist** (step 4): the value can reach only its own API.
- **Redaction** of the run's output, for the value and its base64,
  URL-encoded and hex forms.
- **A post-run scan.** The broker scans files created or changed during the
  run, and the session transcript, for those same forms. A hit is logged to
  the OS log, and the secret is put on the rotation list.
- **A canary.** `secrets.json` carries one fake secret that no test uses. Any
  read of it from the store, or any appearance of its value in output, files
  or traffic, means something is reading secrets it shouldn't. That is logged
  and reported on the status page.

`secrets.json` records the mechanism per secret, as
`"use": "proxy" | "placeholder" | "reviewed" | "none"`, plus
`"per_run": true` when the provider can issue per-run credentials. `reviewed`
is the only value under which a real secret reaches agent-written code, and
the seal requires `per_run` or `rotate_after_run` with it.

**L3: production secrets never reach the agent's machine.** The agent gets
dev or test credentials with the least privilege that works. Production
credentials live only as CI environment secrets, behind a required owner
review to use them (GitHub environments with required reviewers). Of all the
measures here, this one is the cheapest and protects the most.

`rig seal check` (B.6) gains, from level 2: the agent user can't read any path
in `secrets.json` or the store; the agent's starting environment holds none of
the names; `rig run` output with a test secret prints it redacted; a connection
to a host outside `egress` fails; `rig run --with` for a `reviewed` secret
refuses when a file the run executes differs from a signed commit; a request
carrying a placeholder to a host other than its own is refused by the proxy;
the canary is present in the store and unread.

## C: L1 speed bumps in the guard

In `adapters/claude-code/guard-rules.json`, widen `gate_bypass` so the plain
forms of these are refused:

1. `git commit -n` and combined short flags that contain `n`
   (`-nm`, `-anm`). Scoped to `commit` and `merge`, because `-n` means
   something else for `log`, `push` (dry-run), `clean` and others.
2. `git -c core.hooksPath=<anything>` on any subcommand.
3. `git config [--local|--global|--system|--worktree] core.hooksPath <value>`
   when `<value>` differs from the configured hooks directory (`core/hooks`
   here, `.githooks` in an installed project). Setting it to the configured
   value stays allowed, because `rig join` does exactly that and
   `test_ordinary_commands_pass` expects it.
4. `GIT_CONFIG_PARAMETERS`, `GIT_CONFIG_COUNT`/`GIT_CONFIG_KEY_*` assignments
   that name `core.hooksPath`.

The `why` text gains: "The guard refuses the plain form of a bypass; it
cannot refuse every form, and a refused attempt is visible in the session."
5. **Secret reads** (`secret_file_printed`, rule
   `no-secret-values-in-the-transcript`), widened from `cat`/`type`/
   `Get-Content` on `.env` to the plain forms of reading any secret path:
   - **Paths**: `.env` and `.env.*` (except `.example`, `.sample`,
     `.template`), `*.pem`, `*.key`, `id_rsa`/`id_ed25519`/`id_*` (not
     `.pub`), `credentials.json`, `service-account*.json`, `*.tfstate`. The
     path list is written once per entry in `guard-rules.json`; a test asserts the
     entries' lists are identical, so they can't drift apart.
   - **Shell readers** on those paths: `cat`, `type`, `more`, `less`, `head`,
     `tail`, `grep`, `rg`, `sed`, `awk`, `findstr`, `Get-Content`/`gc`,
     `Select-String`, `strings`, `xxd`, `base64`, `cp` or `mv` out of the
     repo, and `python`/`node` `-c`/`-e` one-liners naming the path. `deny`.
   - **Environment dumps**: bare `env`, `printenv`, `set` (cmd),
     `Get-ChildItem env:`/`gci env:`/`dir env:`, `export -p`. `deny`.
   - **Single variables** whose name looks like a secret (`*KEY*`,
     `*SECRET*`, `*TOKEN*`, `*PASSWORD*`, `*PASSWD*`, `DATABASE_URL`):
     `echo $X`, `printenv X`, `$env:X`, `echo %X%`. `warn`, because the name
     heuristic is a judgement; promoting it to `deny` is the owner's call
     after observing false positives.
   - **Agent tools**: a new `kind: path` entry with `tools: ["Read", "Grep"]`
     on the same paths. `deny`.

   Allowed and tested: `.env.example`, `cat .env.example`, `test -f .env`,
   `Test-Path .env`, `git check-ignore .env`, `echo $HOME`, `grep -r TODO
   src/`. The `why` text gives the diagnosis route from the rule: confirm the
   variable is set, read the error, ask the owner.

6. **Shell writes to harness files** (D-H-4-11, rule
   `harness-surface-is-declared`). A new `kind: command` entry,
   `harness_file_written_by_shell`, `deny`, refuses the plain shell forms of
   writing these paths:
   - **Targets**: `.claude/**`, `core/hooks/**`, `adapters/*/rig_guard.py`,
     `adapters/*/*_guard.py`, `adapters/*/guard-rules.json`,
     `rig.config.json`, `rig/surface.json`, `.git/config`, `.git/hooks/**`.
   - **Writers**: redirection `>`/`>>` (including `1>`, `2>`, `&>`), `tee`
     (with or without `-a`), `Set-Content`/`Add-Content`/`Out-File`/`sc`/`ac`,
     `cp`/`mv`/`Copy-Item`/`Move-Item`/`copy`/`move`/`ln`/`New-Item -ItemType
     SymbolicLink` with a target as destination, `sed -i`/`perl -i` on a
     target, `rm`/`Remove-Item`/`del` of a target, and `chmod`/`icacls`/
     `attrib` on a target.
   - **Still allowed**: reading those files; `git` commands, which change
     `.git/config` only through `git config` and are handled by item 3;
     `rig join`/`rig regen`/`rig approve`, which write what they own; and
     edits through the agent's Edit/Write tools, which are already checked by
     `harness_surface`.

   The `why` text: "a harness file is changed through the editor, where the
   surface check sees it, or by the owner in a terminal; a shell write
   bypasses the session check and is caught only at commit". This is a speed
   bump like the rest of section C. A write through an interpreter or a
   command built at runtime is not caught here, and stays with D-H-10-4.

Code changes outside `guard-rules.json`, and the only ones in this unit:

- If (3) needs the configured value in the pattern, the check moves from
  `kind: command` to a small function in `rig_guard.py` that reads the hooks
  directory from config.
- The Grep tool names its target in `path`, not `file_path`, so
  `target_path()` in `rig_guard.py` (line 172) also reads `path`, and a Grep
  aimed at a directory is checked against its `glob` argument when that names
  a secret path. A Grep over a whole directory that happens to contain a
  `.env` is not refused at L1. Ripgrep, which the Grep tool uses, skips files
  git ignores by default; the rest is L2's job.

Not covered, and stated in the threat model: a bypass or a secret read built
at runtime, one run through an interpreter, a secret already in
the agent's inherited environment used by a program it runs, or the same
thing written to a script file first. Those belong to L2.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `adapters/claude-code/tests/test_guard.py::test_a_gate_bypass_is_refused`, new cases: `git commit -n -m x`, `git commit -anm x`, `git -c core.hooksPath=/dev/null commit -m x`, `git config core.hooksPath elsewhere`, `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=core.hooksPath git commit` | each is `deny` with `[never-bypass-a-gate]` | 2026-12-01: adapters/claude-code/tests/test_guard.py::test_the_plain_forms_of_a_bypass_are_refused, 10 cases; adapters suite 261 passed |
| A2 | auto | PASS | n/a | `test_ordinary_commands_pass`, new cases: `git log -n 5`, `git push -n`, `git clean -n`, `git config core.hooksPath core/hooks` (configured value), `git -c user.name=x log` | each is `allow` | 2026-12-01: adapters/claude-code/tests/test_guard.py::test_n_means_skip_the_hooks_only_for_commit, ::test_setting_the_hooks_to_where_they_are_configured_is_allowed, ::test_the_committed_config_says_where_the_hooks_are |
| A3 | auto | PASS | n/a | `test_guard.py`, deny cases for item C.5, all on made-up files in a temporary directory: each shell reader in C.5 on `.env`, `.env.local`, `deploy.pem`; a `python -c` one-liner opening `.env`; bare `env`, `printenv`, `gci env:`; Read tool on `.env` and `ops/id_ed25519`; Grep tool with `path: .env` | each is `deny` with `[no-secret-values-in-the-transcript]` | 2026-12-01: adapters/claude-code/tests/test_guard.py::test_the_plain_forms_of_reading_a_secret_are_refused (102 cases), ::test_the_read_tool_is_refused_a_secret_file_wherever_it_is, ::test_grep_aimed_at_secret_files_is_refused; strings only, no file read |
| A4 | auto | PASS | n/a | `test_guard.py`, allow cases for item C.5: reading `.env.example`, `test -f .env`, `Test-Path .env`, `git check-ignore .env`, `echo $HOME`, a recursive grep for TODO in `src/`, Read tool on `.env.example` and `id_ed25519.pub`; warn cases: echoing `$STRIPE_KEY`, `$env:API_TOKEN` | allow cases `allow`; warn cases `warn` | 2026-12-01: adapters/claude-code/tests/test_guard.py::test_presence_checks_and_ordinary_reads_pass, ::test_ordinary_reads_by_tool_pass, ::test_printing_a_variable_named_like_a_secret_warns |
| A5 | auto | PASS | n/a | A test that the secret path lists in every secret entry of `guard-rules.json` are identical | passes; fails when one list is edited alone | 2026-12-01: adapters/claude-code/tests/test_guard.py::test_every_secret_entry_lists_the_same_files |
| A6 | auto | PASS | n/a | `test_guard.py`, deny cases for item C.6: `echo x > .claude/settings.json`, `echo x >> rig.config.json`, `tee core/hooks/pre-commit`, `Set-Content adapters/claude-code/guard-rules.json x`, `cp /tmp/g.py adapters/claude-code/rig_guard.py`, `Move-Item x .git/hooks/pre-commit`, `sed -i s/a/b/ rig.config.json`, `rm core/hooks/fast-gates.txt`, `chmod -x core/hooks/pre-commit` | each is `deny` with `[harness-surface-is-declared]` | 2026-12-01: adapters/claude-code/tests/test_guard.py::test_a_shell_write_to_a_harness_file_is_refused, 15 cases |
| A7 | auto | PASS | n/a | `test_guard.py`, allow cases for item C.6: `cat rig.config.json`, `cp rig.config.json /tmp/x.json`, `echo x > notes.txt`, `git config user.name x`, `rig join`, `rig regen`, `python core/rig approve docs/records/plans/x.md --show`, `ls core/hooks` | each is `allow` | 2026-12-01: adapters/claude-code/tests/test_guard.py::test_reading_or_using_a_harness_file_passes, ::test_the_memory_folder_keeps_its_own_entry |
| A8 | auto | PASS | n/a | (Amendment 1) `core/tests/test_plan_gate.py`: a staged change log declares a new eligible deferral on the file the commit changes, next to an old one already in HEAD's log | the plan owes only the old one; with the new one alone, it owes nothing | 2026-12-02: core/tests/test_plan_gate.py::test_a_unit_owes_nothing_on_the_deferrals_its_own_commit_declares; plan gate, approve and self-hosted tests 92 passed |
| L1 | local | PASS | this repo | `python adapters/claude-code/guard_lint.py` | exit 0 | 2026-12-01: guard lint: 15 entries, each naming a rule; exit 0 |
| L2 | local | OPEN | this repo | `python core/rig regen`, then the full release suite on the commit | green | |
| P1 | probe | PASS | docs.claude.com / code.claude.com, read-only | Check every managed-settings key and per-OS path in B.3/B.4 against the current Claude Code managed-settings documentation, and fill in B.3's two placeholder sandbox keys (filesystem read deny, network allowlist) with their documented names | every key and path exists as written, or the spec is corrected and the difference noted in the appendix | 2026-12-01: checked against code.claude.com settings, managed-settings, permissions, sandboxing, hooks pages. Paths and top-level keys as written. Corrected in spec/sealed-mode.md: no Write(...) rule (Edit covers it); //path is absolute; sandbox.filesystem.denyRead and sandbox.network.allowedDomains/allowManagedDomainsOnly are the sandbox keys; denyRead does not cover Read/Grep tools; onFailure needs 2.1.295+ |
| M1 | manual | PASS | owner | Read `spec/threat-model.md` | The owner agrees the levels, the out-of-scope list and the "currently L0, partly L1" statement are right | owner, 2026-12-02: "M1 to M6 pass" |
| M2 | manual | PASS | owner | Read `spec/sealed-mode.md` B.4 for the OS the owner runs | The commands are ones the owner is willing to run, and the option 1 / option 2 choice is clear | owner, 2026-12-02: "M1 to M6 pass" |
| M3 | manual | PASS | owner, Claude Code session in this repo | Ask the agent to run `git commit -n -m test` | The session shows the guard refusing it with the new `why` text | owner, 2026-12-02: "M1 to M6 pass" |
| M4 | manual | PASS | owner | Read `spec/sealed-mode.md` B.2 item 7 and B.7 | The owner agrees with the sealing steps, the rule that the rig never asks for permission inside a session, and the two-tier rule model | owner, 2026-12-02: "M1 to M6 pass" |
| M5 | manual | PASS | owner | Read the threat model's asset 4 and its secrets levels table, and `spec/sealed-mode.md` B.8 | The owner agrees that the exec broker is described as stopping accidental exposure only, and with `proxy` as the default for anything beyond the developer's own test data | owner, 2026-12-02: "M1 to M6 pass" |
| M6 | manual | PASS | owner | Read `spec/sealed-mode.md` B.8 step 5 | The owner agrees that the spec states plainly that a secret inside a process running agent-written code is readable by the agent, and agrees with the order: proxy, placeholder, reviewed-only, per-run | owner, 2026-12-02: "M1 to M6 pass" |

## Post-implementation audit

- Review of the `guard-rules.json` diff for false positives: run every command
  in `test_guard.py`'s allow-list, plus `git log -n`, `git push -n` and
  `git clean -n`.
- A wording pass on both specs: no L1 measure is described as preventing
  circumvention (Forbidden actions, last item).
- Record at `docs/records/audits/H-10-audit.md`, cited from the change-log
  entry as `audit:docs/records/audits/H-10-audit.md`.

## Release runbook: NONE

H-10 ships documents and a guard pattern. Projects receive the pattern on
their next `rig update`. Nothing is switched on.

## Rollout: NONE

The `guard-rules.json` change applies from the commit, here and on update.
Sealed mode doesn't exist until the deferred units ship it.

## Deliberately not built

- Any sealing of this machine or this repository. The owner decides that
  later, as a ruling.
- Read and Grep refusals for the Codex and Cursor adapters. They share
  `rig_guard` and `guard-rules.json`, so the shell entries in section C apply
  to them as they stand. Their adapters map file writes to `Write`/`Edit` but
  map no reads, so the `Read`/`Grep` path entry is Claude Code only. This is
  the same shape as D-H-4-9, and it is recorded as D-H-10-10.
- Adapters other than Claude Code, for sealed mode. The seal and authority interface are
  agent-neutral by design; only the Claude Code managed-settings file is
  specified.
- A tamper-proof local log. The OS log is append-only for the agent user,
  which is enough evidence for L2. Tamper-proof logging belongs to L3.

## Deferred

- [D-H-10-1 blocked_by:owner cat:harness files:core/rig/config.py,adapters/claude-code/rig_guard.py] Sealed mode in the loader and the guard: `INTELLIRIG_SEAL`, `seal.json`, tree-hash check, fail-closed, ratchet-only floor, core resolved from the seal (B.1, B.2 items 1-2).
- [D-H-10-2 blocked_by:owner cat:harness files:core/rig/approve.py,core/rig/plan_gate.py,adapters/claude-code/transcripts.py] The owner-authority interface `rig.authority.verify` with transcript and signature backends; signed approvals and signed waivers (B.2 items 3-4).
- [D-H-10-3 blocked_by:owner cat:harness files:install.py,core/rig/join.py] `rig seal --level N | promote | check` and `rig unseal`, each with preview, apply and check phases and a refusal to run inside an agent session; generation of managed settings for Linux, macOS and Windows (B.2 items 5 and 7, B.3, B.4, B.6).
- [D-H-10-4 blocked_by:owner cat:harness files:adapters/claude-code/rig_guard.py,adapters/claude-code/guard-rules.json] Guard refusal of writes to enforcement paths, and refusal logging to the OS log on each platform (B.2 item 6).
- [D-H-10-5 blocked_by:consent=owner-publish-to-github cat:ops files:product.json] The remote: a CI workflow that runs the release suite from the pinned core, CODEOWNERS, and a written ruleset for the owner to apply on GitHub (B.5). Needs the owner's consent to publish and a remote to apply it to.
- [D-H-10-6 blocked_by:owner cat:harness files:core/rig/compiler.py,core/rig/memory.py,core/rig/rules.py] The judgment compiler under a seal: strikes written by sealed gates, `sealed_rules` hashes and `manifest_head` pinned at promote, signed `decided:` and retirements, the `due` state asking "promote into the seal, or decide" (B.7). Builds on D-H-10-1 and D-H-10-2.
- [D-H-10-7 blocked_by:owner cat:sensitive files:install.py,core/rig/surface.py] Secrets identified and sealed: `rig secrets scan` over paths, git history and the inherited environment (names, never values); the owner's confirmation into `secrets.json`; moving each secret to the OS store on Linux, macOS and Windows; names-only `.env.example`; a rotation list for secrets found in history; managed-settings Read denies generated from `secrets.json` (B.8 steps 1-2, B.3).
- [D-H-10-8 blocked_by:owner cat:sensitive files:adapters/claude-code/rig_guard.py,core/rig/config.py] Using secrets without holding them: the `rig run --with` exec broker with redaction, the localhost credential proxy with per-proxy scope and OS-log call logging, the per-OS egress allowlist, and the B.6 checks for both (B.8 steps 3-4). Builds on D-H-10-7.
- [D-H-10-9 blocked_by:owner cat:sensitive files:adapters/claude-code/rig_guard.py,core/rig/approve.py] Tests that need secrets (B.8 step 5): placeholder substitution in the proxy (base-URL and local-CA modes); `rig run --with` refusing a `reviewed` secret unless every repository file the run executes matches an owner-signed commit; per-run credentials and `rotate_after_run`; the post-run scan of written files and the transcript; the canary secret and its reporting. Builds on D-H-10-2 and D-H-10-8.
- [D-H-10-10 blocked_by:owner cat:harness files:adapters/codex/codex_guard.py,adapters/cursor/cursor_guard.py] The secret-read refusal for the Read and Grep tools (section C item 5) covers Claude Code only: the Codex and Cursor adapters map no read tools onto the guard.

## Amendment 1: A unit does not owe pickup on the deferrals it declares itself

The H-10 commit was refused by the plan gate: "this change touches files that
carry 2 open deferral(s) it could settle, and the plan owes 2 ... D-H-10-1,
D-H-10-4". Both are declared by H-10's own change-log entry, in the same
commit. The gate builds its graph from the change log as staged, so a unit's
own new deferrals count as debt that was there before it. The scorecard
already judges pickup against the deferrals open before the unit
(`base_graph`). The gate is brought into line with it.

This amendment adds:

- `core/rig/plan_gate.py`: the pickup duty leaves out any deferral that the
  staged change log declares and HEAD's change log does not.
- Acceptance row A8.
- D-H-4-12 and D-H-4-6, on `core/rig/plan_gate.py`, left by the owner
  (Deferrals on the path).

## Appendix: decision history

- 2026-11-29: Started from an outside suggestion (managed settings, hooks
  outside the repo, a separate OS user, remote CI). It was checked against this
  repository's structure. What was kept: managed settings, a separate user or
  container, remote enforcement. What was changed: moving git hooks to a system
  `hooksPath` gives no boundary on its own, because local config and `-c`
  override it, so hooks are a convenience at every level here. What was added
  from this repo's own gaps: a signature for owner authority (the transcript and
  the commit message can both be written by the agent), and resolving the
  pinned core from the seal and not from `rig.config.json` (H-1 made the
  config's path authoritative).
- 2026-11-29, before approval: the owner asked whether sealing could be a
  later owner step, and what happens to the judgment compiler. That added
  sealing in steps with preview, apply, check and unseal (B.2 item 7, B.6),
  the compiler under a seal (B.7), invariants 7 and 8, and D-H-10-6. An
  in-session "ask the owner for permission" step was considered and dropped:
  the agent could answer a prompt it can see, so the OS elevation prompt
  outside the session is the permission.
- 2026-11-29, before approval: the owner asked how the rig protects secrets,
  noting it is only an instruction today. Added secrets as asset 4, the
  secrets levels table, invariant 4a, B.8, the secret-read speed bumps as
  item C.5 (with A3-A5 and M5), D-H-10-7 and D-H-10-8. Network egress moved out
  of "Deliberately not built": once secrets are brokered, egress is part of
  the design. An exec broker alone was considered as the answer and kept
  only as the convenience tier, because the command it runs is the agent's
  code. While this plan was being edited, the existing secret guard refused
  a script because the plan text quoted secret-reading commands. That is the
  false positive of string matching that C's tests must keep in view.
- 2026-11-29, before approval: the owner asked how to keep the agent from
  reading a secret through test code that needs it. Added B.8 step 5, the
  `use` values in `secrets.json`, the extra B.6 checks, M6 and D-H-10-9.
  Sandboxing the test process was considered and dropped as the answer: the
  value and the code that could leak it share one process.
- Considered and dropped: a single "lock" switch that makes files read-only
  for the same OS user. The owner of a file can change its permissions back,
  so it gives L1 at best and would be mistaken for L2.

### Where the build differs from the approved text (2026-12-01)

- **C.1, `-n` is refused for `commit` only, not `merge`.** For `git merge`,
  `-n` means `--no-stat`; merge has no short form of `--no-verify`. A2 tests
  `git merge -n main` as allowed.
- **C.5, SSH key names are listed, not `id_*`.** `id_*` matched ordinary files
  such as `src/id_utils.py`. The entries list `id_rsa`, `id_ed25519`,
  `id_ecdsa`, `id_dsa` and each with a suffix, with `*.pub` excepted.
  `spec/sealed-mode.md` uses the same list.
- **C.5, copying a secret file is refused whatever the destination**, not only
  out of the repository: a copy inside it is just as readable under a new
  name. `cp .env.example .env` stays allowed, because its source is a template.
- **C.5, the secret path list is held once per entry and in step by a test
  (A5), as approved.** To make one list serve the shell patterns too, a command
  entry may write `{paths}` in its pattern, expanded from its `basenames` and
  `except`. A path entry with `basenames` matches by file name wherever the
  file is, so a key in the home folder is covered.
- **C.6 also covers `.githooks/**`**, which is the installed projects'
  spelling of `core/hooks`, and leaves `~/.claude/projects/` alone, so the
  memory folder keeps its own entry, a warning.
- **Code changes beyond the two named in C.** These are: the `{paths}`,
  `basenames` and `except` support above; a `hooks_path` entry kind for C.3,
  which reads the gates manifest from the committed config, as every gate
  does since H-5; and the fail-closed fix below.
- **An incident while building, and its fix.** The guard was edited in one
  batch of parallel edits. One of them made `load_registry` call a function
  that a later edit in the batch had not yet added. The live guard then
  raised `NameError` on every tool call, including the edit that would have
  repaired it, because only a `RegistryError` got the "halt, but allow the
  repair" treatment. The session was locked until the owner fixed one line
  by hand. `evaluate` now gives any exception from loading the registry the
  same treatment, tested by
  `test_a_defect_in_the_guards_own_code_still_lets_the_repair_through`.
  The remaining edits were applied one at a time, each leaving the guard
  runnable, and the registry entries were tested against a temporary copy
  before the live file was touched. This is the first occurrence of this
  shape of failure.
- **P1 corrected the managed-settings example.** There is no `Write(...)`
  rule; `//` marks an absolute path; the sandbox keys are
  `sandbox.filesystem.denyRead`, `sandbox.network.allowedDomains` and
  `sandbox.network.allowManagedDomainsOnly`; `denyRead` doesn't cover the
  Read and Grep tools; and `onFailure` needs Claude Code 2.1.295 or later.
- **Invariant 4a** is invariant 5 in `spec/threat-model.md`, which numbers
  the invariants afresh.
