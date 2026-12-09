---
name: harness-surface-is-declared
description: "The files that run the harness (agent settings and hooks, git hooks, MCP server registrations) hold only what a declared surface lists; anything else is refused, and the surface itself changes only with a record"
transfer: practice
origin: adopted
evidence: "Adopted in the originating practice after public reports of malicious packages persisting by writing a hook into an agent's settings file, where it ran at the start of every session"
enforcement:
  kind: prose
  ref: "python -m intellirig.surface at commit; the Claude Code adapter adds the same check to the session guard"
trigger:
  - "adding a hook, a settings key or an MCP server"
  - "a dependency install changed a file under an agent's settings directory"
relates:
  - {to: required-tool-unavailable-halt, kind: see-also}
  - {to: never-bypass-a-gate, kind: see-also}
occurrences: []
index: {section: "Gates and commits", order: 205}
---

**The rule.** Declare what the harness's own files may contain, and check them against the declaration at every commit and, where an adapter allows, at every tool call.

**Why.** A hook nobody declared runs code in every session. These files are edited rarely and reviewed almost never, and some of them are not tracked by version control at all, so a change to them is invisible unless something looks.

**How to apply.**

- List each directory's allowed entries, each settings file's allowed keys, events and exact hook commands, and each MCP registration file.
- A setting that can run code or change what runs is on the surface or it is refused.
- Change the surface file only together with a change-log entry that names it.
- This is not tamper-proof: whoever can edit the repository can edit the surface. It makes a silent change cost a visible one. It is an L1 defence in the terms of `spec/threat-model.md`; holding against an agent determined to get round it needs the sealed mode in `spec/sealed-mode.md`.
