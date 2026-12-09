---
name: child-process-does-not-inherit-stdin
description: "A process spawned by code that may run under a stdio protocol passes a closed stdin or explicit input; a child that inherits stdin holds the protocol pipe and hangs every request"
transfer: craft
origin: adopted
evidence: "Two strikes in the originating practice; a version-control call inside a tool server stalled every tool, with nothing on stderr"
enforcement:
  kind: prose
  ref: "the gate runner spawns every child with stdin closed; a test over the real transport pins each server"
trigger:
  - "spawning a subprocess from a library that a server imports"
relates: []
occurrences: []
index: {section: "Code craft", order: 702}
---

**The rule.** Every spawn sets stdin to the null device, or feeds the child its input explicitly.

**Why.** Under a stdio transport the server's stdin is the request channel. A child that inherits it can consume or block it, and the failure is a hang with no error.

**How to apply.**

- Wrap process spawning in one helper that closes stdin.
- Test a server tool over its real transport. A test that calls the handler in-process passes while the server is hung.
