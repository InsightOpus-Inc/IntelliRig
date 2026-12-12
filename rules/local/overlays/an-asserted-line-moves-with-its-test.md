---
extends: intellirig/an-asserted-line-moves-with-its-test@0.17.0
occurrences:
- '2026-12-11'
---

Why this repository holds it: in H-21 the agent added a gate-enforced rule, `the-catalog-is-rebuilt-after-the-last-edit`, without searching the tests for what counts the rules. `core/tests/test_graph_server.py::test_rule_tools` asserts how many rules a gate enforces, and failed in the fresh-clone run (H-21 audit, finding 9). In H-20 the same count had to move when a gate-enforced seed was added.
