# Change log

One entry per release of this repository, newest first. Each entry carries a
cause annotation; the format is in `spec/causal-grammar.md`.

- **2026-11-28** IntelliRig is placed under its own harness
  **Trigger:** [cause:owner files:rig.config.json,core/rig/gates.py,core/hooks/pre-commit,install.py] The owner asked that the repository be able to bootstrap its own harness. It now runs its gates from `core/` directly, with nothing copied; what its harness files may consist of is declared in `rig/surface.json`. The causal grammar, the promotion gate and the rule manifest apply from this date; the seventeen earlier commits were checked by the test suite only. A release commit also runs the full test suite, detached from the commit in progress: the first commit attempted under the harness was refused, because twelve tests saw the identity the committing command had passed to git.

- **2026-11-28** First run on Windows finds three defects
  **Trigger:** [cause:audit pattern:read-back-what-a-tool-wrote,check-the-environment-the-person-runs,normalise-before-converting-a-fixture files:preflight.py,core/tests/test_librarian.py] The suite was run natively on Windows for the first time: 355 of 356 passed. The one failure was a test that doubled line endings the fixture had already written. The script used for the run had been altered by the tool that wrote it, and the preflight tested the interpreter it was running under, not the one a terminal would start. All three are fixed, and each is compiled as a rule in `rules/local/`.
