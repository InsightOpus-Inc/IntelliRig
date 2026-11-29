# Change log

One entry per release of this repository, newest first. Each entry carries a
cause annotation; the format is in `spec/causal-grammar.md`.

- **2026-11-29** The rig command
  **Trigger:** [cause:owner files:core/rig/command.py,core/rig/__main__.py,core/rig/join.py,core/rig/status.py,install.py] The owner asked that no one type the Python path: every tool should run as a short cross-platform command, such as rig status. Bootstrap and join now install one launcher per person, in a folder of theirs that is already on PATH. It looks upward for the project's configuration and runs that project's own tools, so it works from any folder and across projects on different versions. PATH is never edited and a different program of the same name is never replaced. rig help lists every tool with what it does, and rig status prints its summary in the terminal as well as writing the page.

- **2026-11-29** Memory is never kept only where an agent can purge it
  **Trigger:** [cause:owner files:core/rig/memory.py,install.py,adapters/claude-code/settings.example.json,adapters/claude-code/transcripts.py] The owner reported that in his own project the agent deleted its records every 30 days, and asked that nobody who bootstraps loses memory. The rules, logs and plans were already files in the repository. What was exposed was the session transcript that proves a plan's approval: once it was deleted, work under that plan would have been refused. Bootstrap now sets the agent to keep its session records and never lowers a value already set; a sixth health check fails when the retention is short and reports agent memory held outside the repository; and the refusal says that a deleted transcript is a possible cause.

- **2026-11-29** Formats for the artifacts of a unit of work
  **Trigger:** [cause:owner files:templates/README.md,templates/runbook.md,templates/test-cases.md,templates/log-entry.md,templates/rule.md] The owner asked that adopters inherit good practice for plans, runbooks and test cases of each kind. The templates folder gains a release runbook, a guide to choosing and writing each kind of test case, a log-entry format and a rule template, and its guide now shows the order the artifacts are written in and how they connect. Tests hold the examples to the grammar and the kinds to the acceptance table.

- **2026-11-29** A project can offer its rules back
  **Trigger:** [cause:owner files:core/rig/contribute.py,CONTRIBUTING.md] The owner asked that whoever uses the harness have an easy way to contribute rules, so that the shipped rules become the judgment of many projects. `contribute` checks that a project's own rule qualifies, writes it in the form other projects adopt, and lists by line everything that may identify the project. It sends nothing; a person finishes the evidence line and opens the pull request. The contributing guide says what maintainers look for, and that a rule several projects earned independently is the strongest kind.

- **2026-11-29** A status page for the rig
  **Trigger:** [cause:owner files:core/rig/status.py] The owner asked for a simple way to see the harness's components and their state in a browser, from one command. `status` writes one self-contained page: each component at the stage of work it fires at, the last result of every gate on this machine, the switches, the rules, both ledgers, the findings, memory health and the surface. A gate that has not run on this machine is shown as not measured, never as passing.

- **2026-11-29** A project with history can be bootstrapped in one commit
  **Trigger:** [cause:audit files:core/rig/separation.py,tests/test_bootstrap.py] Generating a status page in a scratch project showed that the bootstrap commit was refused whenever the repository already had a commit: the separation gate counted the agent settings and the git attributes file as product code. Every test had installed into a repository with no history. The agents' folders are now machinery, git's own bookkeeping files belong to neither side, and a test installs into a repository that has history.

- **2026-11-28** Teams: join, regen, and harness changes kept apart from product changes
  **Trigger:** [cause:owner files:core/rig/separation.py,core/rig/join.py,core/rig/changelog.py,install.py] The owner asked how a group shares rules on check-in, and for the separation his own platform keeps between harness changes and product changes. A fresh clone is set up with one command, every generated store is rebuilt with one command, and a commit that mixes the harness machinery with product code is refused. Harness changes are recorded in a log of their own, which feeds the same causal graph.

- **2026-11-28** Every plan pays down deferred work
  **Trigger:** [cause:owner files:core/rig/plan_gate.py,core/rig/causal_grammar.py,core/rig/causal_graph.py,core/rig/scorecard.py] The owner pointed out that the deferral ledger was carried over without the duty that keeps it from growing. A plan now owes the open, eligible deferrals on the files it changes, up to three: each is taken by the plan or left by the owner in words, and what a plan took must be resolved by the entry that closes it. The scorecard scores the same duty. Ideas get a separate roadmap ledger, `[R-...]`, which nothing schedules or scores.

- **2026-11-28** IntelliRig is placed under its own harness
  **Trigger:** [cause:owner files:rig.config.json,core/rig/gates.py,core/hooks/pre-commit,install.py] The owner asked that the repository be able to bootstrap its own harness. It now runs its gates from `core/` directly, with nothing copied; what its harness files may consist of is declared in `rig/surface.json`. The causal grammar, the promotion gate and the rule manifest apply from this date; the seventeen earlier commits were checked by the test suite only. A release commit also runs the full test suite, detached from the commit in progress: the first commit attempted under the harness was refused, because twelve tests saw the identity the committing command had passed to git.

- **2026-11-28** First run on Windows finds three defects
  **Trigger:** [cause:audit pattern:read-back-what-a-tool-wrote,check-the-environment-the-person-runs,normalise-before-converting-a-fixture files:preflight.py,core/tests/test_librarian.py] The suite was run natively on Windows for the first time: 355 of 356 passed. The one failure was a test that doubled line endings the fixture had already written. The script used for the run had been altered by the tool that wrote it, and the preflight tested the interpreter it was running under, not the one a terminal would start. All three are fixed, and each is compiled as a rule in `rules/local/`.
