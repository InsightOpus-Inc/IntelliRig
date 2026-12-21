---
name: a-destructive-fixture-runs-first-where-nothing-can-be-lost
description: "Here, a test that writes a script holding a destructive command, and any change to the script check, its helper or the tests' process fence, passes in a throwaway environment (a container with nothing mounted, Windows Sandbox, or GitHub's runners on a branch) before its first run on a developer's machine"
transfer: codebase
origin: induced
enforcement:
  kind: prose
  ref: judgment
trigger:
  - "adding or changing a test that writes a script holding a delete, a move or an overwrite"
  - "changing core/intellirig/script_check.py, its PowerShell helper, or tests/isolated/fence.py"
  - "running such a test module for the first time, or for the first time after a change to it"
relates:
  - {to: never-test-a-tool-against-a-real-record, kind: sibling}
  - {to: reproduce-in-the-shipping-runtime, kind: see-also}
  - {to: a-script-is-checked-before-it-runs, kind: see-also}
occurrences:
  - "2026-12-16"
index: {section: "Tests and verification", order: 611, hook: "Here, a test that writes a destructive script passes in a throwaway container and sandbox before it first runs on a developer's machine"}
---

**The rule.** In this repository, work on the script check is run first where
a mistake can delete nothing. That work is: a test that writes a script
holding a destructive command, `core/intellirig/script_check.py`, its helper
`ps_script_check.ps1`, and the tests' fence, `tests/isolated/fence.py`. Each
test module of the check, of the guard's `script_check` kind and of the script
gate passes in a throwaway environment before its first run on a developer's
machine, and again after the last change to it, to the check or to the fence.
Other work needs none of this.

**Why.** The safeguards around these tests (nothing is executed, the process
starter is fenced, fixtures are inert, each test keeps a canary) are code
written in the same unit as the tests. The first run of a new test module is
where a mistake in a safeguard would show, and on a developer's machine that
mistake could cost the machine's files. The owner, 2026-12-16: "cant have any
mistakes leading to deletes", and "i dont want any generated test script on
windows to impact this development pc". On the same day the container run
found a defect the Windows runs could not: on Linux, a PowerShell call written
`.\x.ps1` was not resolved to its file, so the script was not read.

**How to apply.** By the developer's machine:

- **Windows:** `python tests/isolated/run.py container -- <pytest arguments>`
  and `python tests/isolated/run.py sandbox -- <pytest arguments>`, both
  passing, before the first run on the machine. The container has no folder
  mounted and no network; the sandbox has no network and one empty results
  folder it can write to.
- **Mac or Linux:** the container, before the first run on the machine; and
  the Windows jobs of the test workflow on a branch's pull request to main,
  opened (as a draft, if the work is not ready) before the change reaches
  main. A pull request runs Ubuntu and Windows; a pushed branch alone starts
  no run. `gh workflow run tests.yml --ref <branch>` runs the same jobs
  without a pull request.
- **No Docker, or no Windows Sandbox:** the jobs on a branch's pull request
  stand in for the one that is missing. GitHub's runners are discarded after
  each job.
- The image is built once with `python tests/isolated/run.py image` and kept;
  each run's container or sandbox is removed when the run ends.
- A unit that does this work carries a `local` acceptance row for it, and its
  audit records each run: the environment, the modules, the count and the
  result.
- Never start a fixture script, in any environment: the tests judge text.
  ShellCheck and the PowerShell helper take code on standard input and run
  nothing of it.

Nothing checks this rule. No gate can tell where a test first ran, and until
main takes changes only through pull requests, nothing but the rule stops a
push to main that skips the branch step.
