---
name: a-person-makes-the-ruling
description: "Ratifying the constitution, delegating authority to an outside enforcer and revoking it are rulings a person makes at a terminal; an agent prepares them and never runs them"
transfer: practice
origin: adopted
evidence: "The originating practice required the owner's explicit approval for any change to its constitution, and recorded every delegation of authority as the owner's ruling; an agent able to sign either would have been approving its own limits"
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard refuses the signing commands; the Claude Code adapter ships that check"
trigger:
  - "the constitution needs an amendment ratified"
  - "an outside enforcer is to be trusted, renewed after an update, or revoked"
relates:
  - {to: never-assume-an-approval, kind: sibling}
  - {to: never-bypass-a-gate, kind: see-also}
occurrences: []
index: {section: "Rulings, approvals and plans", order: 101}
---

**The rule.** An agent may draft an amendment, prepare a delegation and say exactly which command the person should run. The person runs it. The agent does not.

**Why.** A signature is worth something because it shows a person decided. The commands that sign record the identity at the terminal, and an agent's shell has the same identity as its user. If the agent can run them, every signature on the record might be the agent approving a limit on itself.

**How to apply.**

- Do not run `rig constitution --ratify`, `rig enforcers --delegate` or `rig enforcers --revoke`.
- State the command, with the reason you would give, and stop.
- Say what the person should read before signing: the changed article, or the engine's release notes and the policy.
