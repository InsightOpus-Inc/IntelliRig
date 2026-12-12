---
name: a-mode-variable-never-reaches-the-suite
description: "Nothing from the machine that starts a test suite reaches the projects its tests build: a variable an IntelliRig process sets to tell its own tools how they run (RIG_CI, RIG_JUDGED_AUTHOR, RIG_FULL, RIG_JUDGE_COMMITTED) is removed, and git runs with a neutral global configuration instead of the person's own, because the suite's fixtures inherit both"
transfer: codebase
origin: induced
enforcement:
  kind: test
  ref: "core/tests/test_gates.py::test_a1_a_suite_starts_without_the_mode_variables_and_an_intellirig_tool_keeps_them"
trigger:
  - "adding an environment variable that changes how an IntelliRig tool behaves"
  - "starting a test suite from a gate, a hook or `rig gates --ci`"
  - "a test passes alone and fails when the suite is started by a gate or with a variable set in the shell"
  - "a test passes on this machine and fails on CI, or the other way round"
relates:
  - {to: test-on-the-inputs-production-passes, kind: see-also}
  - {to: never-truncate-a-gate, kind: see-also}
occurrences:
  - "2026-12-11"
  - "2026-12-11"
  - "2026-12-12"
index: {section: "Tests and verification", order: 312, hook: "Here, nothing from the machine that starts the suite reaches it: IntelliRig's mode variables (RIG_CI, RIG_FULL, ...) are removed, and git runs with a neutral global configuration"}
---

**The rule.** In this repository, nothing from the machine that starts a test
suite reaches the projects its tests build. A variable one IntelliRig process
sets to tell its own tools how they run never reaches the suite: the gates
start a level-2 run that is not an IntelliRig tool without `RIG_CI`,
`RIG_JUDGED_AUTHOR`, the release's force variable and `RIG_JUDGE_COMMITTED`,
and the suite's root `conftest.py` clears every `RIG_` variable but
`RIG_SHARD` when it starts. And git runs with a neutral global configuration:
the root `conftest.py` points `GIT_CONFIG_GLOBAL` at a file holding only the
person's git name and email and empty ignore and attributes files, so the
rest of their `~/.gitconfig` and their `~/.config/git/ignore` change nothing
a test sees. A new
mode variable is added to both, named by the constant its writer uses.

**Why.** The suite's tests build temporary projects from the environment they
were started with. On 2026-12-11 (H-20, finding 54) `RIG_FULL`, set in the
agent's shell for a release run, reached them and three tests that expect a
commit not to be a release failed. The same day the pre-push check refused
the push of H-20: `rig gates --ci` sets `RIG_CI` for the gates it judges a
commit with, the gates started the suite, and eight tests behaved as if they
ran on the server. The commit's own release run had passed every test both
times. On 2026-12-12 (H-22) the same shape hid a failure instead of causing
one: the owner's global git ignore file lists
`.claude/settings.local.json`, so a test that expected `git status` to be
empty after `rig remove` passed on this machine and failed on every CI
machine, where nothing hides the file.

**How to apply.**

- A new `RIG_` variable that changes how a tool behaves is added to
  `Runner.mode_variables` in `gates.py`, unless every test should see it.
- A test that needs a mode variable, or a global git configuration of its
  own, sets it itself, with `monkeypatch` or an explicit environment, never
  by inheriting it.
- A failure that appears only when the suite is started by a gate, a hook or
  `rig gates --ci`, or only on CI, is first checked for something inherited
  from the machine that started it.
- Held by A1's test of H-21 (the enforcement above) and by
  `tests/test_suite_environment.py::test_a2_the_suite_runs_git_without_the_persons_global_configuration`.
