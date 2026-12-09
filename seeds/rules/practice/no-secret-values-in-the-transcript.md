---
name: no-secret-values-in-the-transcript
description: "Never run a command that prints the resolved value of a secret, even to debug connectivity; confirm that it is set and diagnose from other signals"
transfer: practice
origin: adopted
evidence: "In the originating practice the owner refused a command that would have printed a production secret into the session"
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard matches the project's secret-reading commands"
trigger:
  - "debugging a connection or configuration problem"
  - "about to read a secret store or an environment file"
relates:
  - {to: no-personal-data-in-committed-artifacts, kind: sibling}
occurrences: []
index: {section: "Safety, secrets and publishing", order: 402}
---

**The rule.** A secret's value never appears in a transcript, a log or shell history.

**Why.** Secrets are stored encrypted for a reason. A transcript is a copy that nobody rotates.

**How to apply.** To diagnose without the value:

- Confirm the variable is set, not what it is set to.
- Read the error message, which often contains the resolved host.
- Use the provider's own console.
- Ask the person to read the value privately and share only the part that matters.
