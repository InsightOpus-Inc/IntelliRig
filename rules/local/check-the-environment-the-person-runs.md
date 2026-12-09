---
name: check-the-environment-the-person-runs
description: "A check of the machine runs the program a person's shell would start, by its resolved path; a bare name started from inside another program can resolve to a different one"
transfer: craft
origin: induced
enforcement:
  kind: test
  ref: "tests/test_bootstrap.py::test_preflight_reports_each_prerequisite_and_the_python_command"
trigger:
  - "probing which interpreter or tool is installed"
  - "starting a program by bare name from a script"
  - "writing a preflight or environment check"
relates:
  - {to: read-back-what-a-tool-wrote, kind: sibling}
occurrences:
  - "2026-11-28"
index: {section: "Evidence before conclusions", order: 504}
---

**The rule.** To learn what a person's terminal would run, resolve the name on the search path first and run that file.

**Why.** The preflight reported that `python` was version 3.12. In the person's terminal `python` was 3.10. On Windows a program that starts another by bare name looks first in its own folder, so the check found the interpreter it was itself running under. The installer would have written the wrong answer into the files that start the servers.

**How to apply.**

- Resolve the name the way a shell does, then execute the resolved path.
- Report the path that was tested, so a wrong answer can be seen.
- Treat "it worked from inside my process" as no evidence about the person's shell.
