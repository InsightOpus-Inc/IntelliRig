---
name: check-the-environment-the-person-runs
description: A check of the machine runs the program a person's shell would start, by its resolved path; a bare name started from inside another program can resolve to a different one
transfer: craft
origin: adopted
evidence: 'Recorded in IntelliRig''s own development: a preflight check reported the interpreter it was itself running under, not the one the person''s terminal started'
enforcement:
  kind: prose
  ref: 'prose: a project checks it with a test of its preflight, named in How to apply'
trigger:
- probing which interpreter or tool is installed
- starting a program by bare name from a script
- writing a preflight or environment check
relates:
- to: read-back-what-a-tool-wrote
  kind: sibling
occurrences: []
index:
  section: Evidence before conclusions
  order: 504
---

**The rule.** To learn what a person's terminal would run, resolve the name on the search path first and run that file.

**Why.** On Windows a program that starts another by bare name looks first in its own folder, so a check run from inside a program can find a different interpreter or tool from the one the person's shell would start, and write the wrong answer into what it sets up.

**How to apply.**

- Resolve the name the way a shell does, then execute the resolved path.
- Report the path that was tested, so a wrong answer can be seen.
- Treat "it worked from inside my process" as no evidence about the person's shell.
- A project with a preflight can test that it reports the resolved path of each program.
