# Leased enforcers

Status: implemented in `core/intellirig/enforcers.py`. Signed engines and proof that
a person made the delegation are pending.

## The idea

A project does not have to build every check it runs. A security scanner, a
licence checker or a compliance engine can come from an authority the project
trusts, the way an organisation buys antivirus: **the vendor supplies the
engine; the project sets the policy.** The engine is a black box. The project
does not read its code, and an agent cannot argue with its verdict.

What the project must own is the decision to trust it and the policy it
applies. A vendor update that loosens a check is a change to the project's
judgment that nobody accountable approved. So the trust is a **delegation**:
explicit, scoped, recorded and revocable.

## Plugging one in

The authority hands over two files: a descriptor and, usually, a starting
policy. Then, by a person:

```
rig enforcers --delegate <descriptor.json> --class <decision class> --reason "<what was reviewed, why it is trusted>"
```

This writes the delegation record `rig/enforcers/<name>.json`, copies the
starting policy into the repository if the project has none, and pins the
engine and the policy. Commit both files with an entry in the harness log.
From the next commit the gate `python -m intellirig.enforcers --check` runs it.

```
rig enforcers                              each leased enforcer and its state; --json for programs
rig enforcers --delegate <name> --reason   renew: after an engine update or a policy change
rig enforcers --revoke <name> --reason     stop running it; the record is kept
rig enforcers --check                      the commit gate: run every active enforcer
```

`--class` may be left out when the descriptor carries `class`; `--fires
commit|release` overrides the descriptor's `fires`. An enforcer's state is
one of `active`, `revoked`, `refused` (the policy or the engine is not what
was delegated), `unavailable` (the engine is not on this machine, or does not report its
version) and `invalid` (the record is incomplete or malformed). The gate runs an active one (one that
fires on `release`, only in a release), reports a revoked one, and fails on
each of the others.

## The descriptor (what an authority ships)

```json
{
  "name": "acme-scan",
  "authority": "Acme Security",
  "scope": "credentials in staged files",
  "policy": "rig/enforcers/acme-scan.policy.json",
  "fires": "commit",
  "engine": {
    "run": ["acme-scan", "check", "--policy", "{POLICY}", "--files", "{STAGED}"],
    "version": ["acme-scan", "--version"],
    "file": "acme-scan",
    "install": "Install acme-scan 2.4.1 from the Acme portal."
  }
}
```

| Field | Meaning |
|---|---|
| `name` | The record's file name. No dots. |
| `authority` | Who supplies the engine. |
| `scope` | What it may judge, in words. Shown wherever it runs. |
| `policy` | Optional. A file in this repository. The project owns it. |
| `class` | Optional. The decision class it rules in; `--class` at delegation sets or replaces it. |
| `fires` | `commit` (default) or `release`. |
| `engine.run` | The command. `{ROOT}`, `{POLICY}` and `{STAGED}` are replaced. |
| `engine.version` | A command that prints what the engine is, on its first line. |
| `engine.file` | Optional. The engine's executable; pinned by its hash. |
| `engine.install` | What to tell someone whose machine lacks the engine. |

The delegation adds `class` and `delegated: {by, at, reason, engine_version,
policy_sha256, engine_sha256}`, and later perhaps `revoked: {by, at, reason}`.

## The engine contract

Any executable, in any language.

| | |
|---|---|
| Input | The `run` command. `{STAGED}` is a file listing the staged paths, one a line. The same values are in the environment: `RIG_ROOT`, `RIG_POLICY`, `RIG_STAGED`. |
| Verdict | Exit `0` allow, `1` deny, `2` escalate. |
| Reason | The last line it prints. |
| Failure | Any other exit code, or no answer within `enforcers.timeout_seconds`, blocks the commit. |

**Escalate** means the engine cannot decide under the authority it was given.
The commit is blocked and the message names the decision class, so that a
person on the bench for that class rules, and changes the policy or the work.

## Contract

1. **No delegation, no run.** A record without who, when and why is invalid,
   and an invalid record blocks the commit. It is never skipped.
2. **The engine is pinned.** The version it reports must be the one
   delegated, and when `engine.file` is given its hash must match. Otherwise
   the commit is refused until someone reviews the update and delegates again.
3. **The policy is the project's.** Its hash is in the record. The project may
   change it at any time. A changed policy, or a missing one, puts the
   enforcer in the state `refused`, and the gate fails every commit until
   someone delegates again, which records who changed it.
4. **Revocable in one command.** A revoked enforcer is reported and not run.
   Nothing is deleted.
5. **A missing engine fails closed**, with the install instruction. There is
   no fallback.
6. **Every enforcer runs and every refusal is reported.** The last line is
   the count.
7. **A delegation is a ruling.** It counts on the bench in its decision
   class, for the person who made it.
8. **The records are harness machinery.** A change to one goes in a harness
   commit with a harness-log entry, never beside product code.

## What it does not do

- **Verify a signature.** The pin detects a changed engine. It does not prove
  the engine came from the authority; that needs the authority's signing key
  and a verifier.
- **Prove a person delegated.** The record carries the git identity. Unlike a
  plan's approval, it is not checked against a session transcript. What
  stands between an agent and the command is the session guard: its entry
  `person_only_rulings` refuses `rig enforcers --delegate` and `--revoke`
  from an agent, in each form it reads a rig command by (rule
  `a-person-makes-the-ruling`; the guard's limits are in
  `spec/threat-model.md`). The record itself does not show who ran it.
- **Sandbox the engine.** It runs with the committer's permissions, like any
  gate.
- **Hide the engine from agents.** It is a black box by agreement, not by
  access control.
- **Run at tool-call time.** Leased enforcers fire at commit and release only.
