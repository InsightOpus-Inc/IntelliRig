---
name: read-back-what-a-tool-wrote
description: A file produced through a tool is read back before it is handed to a person, because the tool can change what was written
transfer: practice
origin: adopted
evidence: 'Recorded in IntelliRig''s own development: a tool rewrote a redirect in a generated Windows script, and the first diagnosis blamed the person''s machine'
enforcement:
  kind: prose
  ref: 'prose: no check can see a file that is handed over outside the repository'
trigger:
- writing a script for another operating system
- handing a person a file to run
- generating a file through a shell command
relates:
- to: check-the-environment-the-person-runs
  kind: sibling
occurrences: []
index:
  section: Tests and verification
  order: 601
---

**The rule.** After writing a file through a tool, read the file itself back and compare it with what was intended, before anyone runs it.

**Why.** The tool between the intention and the file can change what is written: a redirect, a path separator, a line ending. The file then fails on the person's machine, and the failure is blamed on the machine.

**How to apply.**

- Read back the bytes on disk, not the command that was meant to produce them.
- Look hardest at what differs by platform: redirects, path separators, line endings, quoting.
- When a script misbehaves on someone's machine, check the script as written before suspecting the machine.
