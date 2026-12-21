---
extends: intellirig/an-asserted-line-moves-with-its-test@0.17.0
occurrences:
- '2026-12-11'
- '2026-12-16'
- '2026-12-18'
- '2026-12-19'
- '2026-12-20'
enforcement:
  planned: D-H-27-9
---

Why this repository holds it: in H-21 the agent added a gate-enforced rule, `the-catalog-is-rebuilt-after-the-last-edit`, without searching the tests for what counts the rules. `core/tests/test_graph_server.py::test_rule_tools` asserts how many rules a gate enforces, and failed in the fresh-clone run (H-21 audit, finding 9). In H-20 the same count had to move when a gate-enforced seed was added.

In H-27 four asserted lines were found by a run and not by a search before the change: the count of practice rules in `tests/test_self_hosted.py`, by a host run; the number of offers `rig update` makes, twice in `tests/test_release_runs.py`, by the first release run; and the number of seed rules `rig init` records a hook for, in `tests/test_bootstrap.py`, by the second, moved by the unit's own amendment. Each search looked for the name of what was changed, not for the counts the change moves (H-27, findings 26 and 28).

In H-28, recording three strikes added three overlays to this folder, and `README.md` states the number of overlays in words, which `tests/test_docs_sweep.py` asserts against the folder. The tests were not searched for what the new files move. A run of the affected tests found it, before a release run was spent on it (H-28, finding 28).

In H-29 a seed rule and its guard entry were added, and four asserted counts were found by the release run and not by the search: the rules that ship, in `core/tests/test_seed_rules.py` and `tests/test_self_hosted.py`; the practice rules, in `tests/test_self_hosted.py`; and the seed rules `rig init` records a hook for, in `tests/test_bootstrap.py`. Two of the four are the lines H-27 missed in the same way. The search at code complete looked for the lines the change removed, and a count is in none of them; the audit said the asserted lines were accounted for. It cost a release run of 33 minutes (H-29, finding 16).

In H-30 three asserted lines moved without their tests, found by the second release run and not by the searches: the bootstrap skill's `rig update --dry-run`, which decision 19 made `rig update --to <version> --dry-run` (`tests/test_bootstrap.py`); the rule that a module declaring itself to the registry is named in a document tied to its file, which the new `update_journal.py` was not (`tests/test_docs_cover.py`, H-28's A10); and the suite's probe that no `RIG_` variable but the shard reaches a test, which the root conftest's new `RIG_COMMAND_DIR` broke (`tests/test_suite_environment.py`). The searches looked for the words each change removed; a needle, a rule over every module and a probe over the environment hold none of them. It cost a release run of 36 minutes (H-30, audit).
