---
librarian:
  class: record
  as_of: "2026-12-09"
---
# H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes only on evidence: audit

**Date:** 2026-12-09
**Scope:** `rig lookup` and its change-log lint; enforcement refs resolved by
the compiler under `compiler.resolve_refs`, and "How to apply" required; a
deferral closed only on evidence; ruled checks riding along; the path table
with `propose (owner)` and one taken set; deferred amendments policed; the
scorecard's `record` duty and card C's compile date; commit annotations
linted; the `missed_pickup` oracle; the replay's needs from the rules read;
the config message without a traceback (D-H-17-2); 0.15.0.
**Verdict:** 13 findings, each fixed in this change, accepted as built by the
owner, recorded as a deferral (D-H-18-1), settled by Amendment 1, or recorded as a
rule strike. A1 to
A17 and L1 to L3 PASS; P1 and P2 in the plan's runbook run after the release.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-09 | "commit it with H-18" | D-H-17-2's record, written after H-17's release, is committed with this unit |
| 2026-12-09 | the three answers to the planning questions | The lookup block lives in the audit record; a prose rule carries a reason, and a planned deferral at strike 2; all 11 decisions in one unit |
| 2026-12-09T19:58:13Z | "H-18 plan approved as written" | The plan (sealed `545470f87c20be18181860c8f4abcf47`) |
| 2026-12-10T03:02:22Z | "ok good with findings 1,2,4,5,8. as for 2. leave it as deferral D-H-18-1." | Findings 1, 2, 4, 5 and 8 stand as built; finding 12, the second item put to the owner, is deferred as D-H-18-1, the id proposed for it |
| 2026-12-10T03:03:34Z | "L3 accepted with those items left outside H-18" | L3; D-H-10-5 called and not settled, the `AGENTS.md` and code-graph advisories and the bench stay outside this unit |
| 2026-12-10T03:05:19Z | "H-18 Amendment 1 approved as written" | Amendment 1 (sealed `cbf22c03e0d9`): D-H-11-4, which rides along with the rule this entry strikes, is left |

## Pass 0: freshness and lookups

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| causal_graph `--query-files` | fresh (the gate `causal_graph --check` passed) | the do-not-repeat lookup at planning | |
| `rig lookup --write` (this unit's tool) | built and tested in this unit (A1, A2) | the do-not-repeat lookup at code complete, below | |
| rig-graph, rig-docs | up, canary ok (`mcp_health`, 2026-12-09) | the recall refresh | |
| pytest 9 | available | the suite, four shards | |

### Do-not-repeat lookup: every file this unit changed

Written by `rig lookup --write` at code complete, over every file the unit
changed since the last commit that changed a log. Each rule surfaced is
answered in the table.

<!-- lookup:auto:start -->
Written by `rig lookup --write` at 2026-12-09T21:00:24Z, over 47 paths changed since `18fbe0ab9ae7`, the last commit that changed a log.

```
core/intellirig/__init__.py:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/__main__.py:
  [ENTRY] 2026-11-29 owner: The rig command (as core/rig/__main__.py)
  [ENTRY] 2026-11-29 owner: rig leave (as core/rig/__main__.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/approve.py:
  [OPEN ] D-H-10-2 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/approve.py)
  [OPEN ] D-H-10-9 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/approve.py)
  [OPEN ] D-H-12-4 blocked_by:owner cat:harness (declared 2026-12-04)
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling (as core/rig/approve.py)
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say (as core/rig/approve.py)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent (as core/rig/approve.py)
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it (as core/rig/approve.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/causal_lint.py:
  [ENTRY] 2026-11-29 incident: A plan named in prose is not closed, and the lint now says so (as core/rig/causal_lint.py)
  [ENTRY] 2026-11-30 audit: A rule retired by ruling may still be named by the entries that struck it (as core/rig/causal_lint.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/commit_msg.py:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as core/rig/commit_msg.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/compiler.py:
  [OPEN ] D-H-10-6 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/compiler.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/config.py:
  [OPEN ] D-H-10-1 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/config.py)
  [OPEN ] D-H-10-8 blocked_by:owner cat:sensitive (declared 2026-12-01) (as core/rig/config.py)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member (as core/rig/config.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/config.py)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as core/rig/config.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/init.py:
  [OPEN ] D-H-10-3 blocked_by:owner cat:harness (declared 2026-12-01) (as install.py)
  [OPEN ] D-H-10-7 blocked_by:owner cat:sensitive (declared 2026-12-01) (as install.py)
  [OPEN ] D-H-12-1 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-12-2 blocked_by:owner cat:harness (declared 2026-12-04)
  [OPEN ] D-H-4-4 blocked_by:owner cat:fix_tested (declared 2026-11-30) (as install.py)
  [ENTRY] 2026-11-28 owner: Teams: join, regen, and harness changes kept apart from product changes (as install.py)
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness (as install.py)
  [ENTRY] 2026-11-29 owner: The dependency sweep: the method is chosen at bootstrap and binds every member (as install.py)
  [ENTRY] 2026-11-29 owner: The rig command (as install.py)
  [ENTRY] 2026-11-29 incident: A plan named in prose is not closed, and the lint now says so (as install.py)
  [ENTRY] 2026-11-29 owner: Memory is never kept only where an agent can purge it (as install.py)
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source (as install.py)
  [ENTRY] 2026-11-29 incident: What the first real bootstrap showed (as install.py)
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness (as install.py)
  [ENTRY] 2026-11-29 owner: A constitution, for this repository and for every project that bootstraps (as install.py)
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install (as install.py)
  [ENTRY] 2026-11-29 owner: Bootstrap walks the person through each policy choice (as install.py)
  [ENTRY] 2026-11-30 audit: The installer dates its records in UTC, and knows a rule it promoted under either guard entry (as install.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as install.py)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent (as install.py)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as install.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree (as install.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/lookup.py (untracked):
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/memory.py:
  [OPEN ] D-H-10-6 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/memory.py)
  [ENTRY] 2026-11-29 owner: Memory is never kept only where an agent can purge it (as core/rig/memory.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/oracles.py:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/plan_gate.py:
  [OPEN ] D-H-10-2 blocked_by:owner cat:harness (declared 2026-12-01) (as core/rig/plan_gate.py)
  [OPEN ] D-H-13-5 blocked_by:owner cat:harness (declared 2026-12-07)
  [OPEN ] D-H-13-6 blocked_by:owner cat:harness (declared 2026-12-07)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 incident: A finished unit of work is closed before the next is committed (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-29 incident: A policy choice made at bootstrap is applied by the install (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/plan_gate.py)
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it (as core/rig/plan_gate.py)
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused (as core/rig/plan_gate.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/scorecard.py:
  [OPEN ] D-H-4-19 blocked_by:owner cat:harness (declared 2026-11-30) (as core/rig/scorecard.py)
  [ENTRY] 2026-11-28 owner: Every plan pays down deferred work (as core/rig/scorecard.py)
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say (as core/rig/scorecard.py)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges (as core/rig/scorecard.py)
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept (as core/rig/scorecard.py)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/intellirig/update.py:
  [OPEN ] D-H-4-3 blocked_by:owner cat:decision (declared 2026-11-30) (as update.py)
  [ENTRY] 2026-11-29 incident: A commit may close the finished units it would otherwise wait for (as update.py)
  [ENTRY] 2026-11-29 owner: An installed harness can be brought up to a newer source (as update.py)
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness (as update.py)
  [ENTRY] 2026-11-29 incident: An update does not mistake a document class for a change to the document (as update.py)
  [ENTRY] 2026-11-30 audit: The installer dates its records in UTC, and knows a rule it promoted under either guard entry (as update.py)
  [ENTRY] 2026-11-30 owner: An update names shipped rules that resemble a local one, for the owner to decide (as update.py)
  [ENTRY] 2026-11-30 owner: The story page: the project over time, for someone new to it (as update.py)
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files (as update.py)
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree (as update.py)
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_approve.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_commit_msg.py:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-08 incident: H-15: The suite runs on every Python IntelliRig supports, with the harness's pytest moved to 9
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-test-never-imports-from-conftest (2 strikes, test): A test file never imports from conftest; a name it needs is defined in the file or in an importable module, because with several conftest files in one run the module called conftest is whichever loade
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_config_message.py (untracked):
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_lookup.py (untracked):
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_memory.py:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_plan_gate.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-12-01 owner: H-10: The threat model, the design for sealing the rig, and the plain forms of a bypass, a harness write and a secret read refused
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_resolve_refs.py (untracked):
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
core/tests/test_self_eval.py:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
docs/history/change-log.md: none (no entry, open deferral or rule has touched this file)
docs/records/audits/H-18-audit.md (untracked): none (no entry, open deferral or rule has touched this file)
docs/records/plans/H-18-plan.md (untracked): none (no entry, open deferral or rule has touched this file)
rig.config.example.json:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig.config.json:
  [ENTRY] 2026-11-28 owner: IntelliRig is placed under its own harness
  [ENTRY] 2026-11-29 incident: The release run cannot be failed by another project's pytest plugin
  [ENTRY] 2026-11-29 performance: A release commit runs the suite in four shards at once
  [ENTRY] 2026-11-30 owner: H-2: Code changes in this repository need a plan the owner approved
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 owner: H-4: Every unit is scored, the known gaps are deferrals, and this repository's dependencies are swept
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rig/records/causal-graph.json: none (no entry, open deferral or rule has touched this file)
rig/records/doc-catalog.json: none (no entry, open deferral or rule has touched this file)
rig/records/registry.json: none (no entry, open deferral or rule has touched this file)
rig/records/rules-manifest.json: none (no entry, open deferral or rule has touched this file)
rules/local/the-plan-is-in-its-gate-form-before-the-owner-rules.md:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
rules/local/write-escapes-with-the-file-tool-not-a-heredoc.md:
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/craft/dependency-governed-where-declared-and-resolved.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/craft/except-handler-reads-only-bound-names.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/rules/practice/audit-after-every-sub-unit.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/seed.json:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-08 incident: H-14: What tier 1's first run found: the causal graph counts only what can be committed, and CI builds the wheel on Windows (0.12.2)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/templates/audit-record.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
seeds/templates/plan.md:
  [ENTRY] 2026-11-29 owner: An approval is sealed to the plan as approved; what is added later is an amendment with its own ruling (as templates/plan.md)
  [ENTRY] 2026-11-29 incident: What the first real bootstrap showed (as templates/plan.md)
  [ENTRY] 2026-11-29 owner: Units of work are numbered: Phase MAJOR.MINOR.PATCH for the product, H-N for the harness (as templates/plan.md)
  [ENTRY] 2026-11-30 audit: Findings from the first full unit built under the rig by a live agent (as templates/plan.md)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/causal-grammar.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/gates.md:
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/judgment-compiler.md:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
spec/plans.md:
  [ENTRY] 2026-11-30 owner: H-7: A unit is scored on every commit it made, and a deferral is taken or left only as the plan and its approval say
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-11-30 owner: H-8: An acceptance row is a requirement, sealed by the ruling that approved it
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_bootstrap.py:
  [ENTRY] 2026-11-29 audit: A project with history can be bootstrapped in one commit
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_release_runs.py:
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_seeds.py:
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-07 owner: H-13: Test automation in three tiers, and the Claude Code guard reaches every read and grants no permission (0.12.1)
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
tests/test_update.py:
  [ENTRY] 2026-11-30 audit: H-3: The plan gate judges a commit by the config committed before it
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
  [ENTRY] 2026-12-03 owner: H-11: IntelliRig is a package, and no IntelliRig code goes into a project's tree
  [ENTRY] 2026-12-04 owner: H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own
  [ENTRY] 2026-12-09 owner: H-18: The do-not-repeat lookup is written by a tool and every rule it surfaces is answered, a rule's enforcement points at something real, and a deferral closes
  [ENTRY] 2026-12-09 incident: H-16: Every session holds what the owner has ruled and what the rules say, and a ruling is never asked again (0.13.0)
  [ENTRY] 2026-12-09 owner: H-17: A release does not ship on a broken server, a stale finding or a wrong health check, and every commit names its unit (0.14.0)
  [RULE ] a-layout-change-ships-its-migration (1 strikes, test): A release that changes where a project's harness files live, or what they hold, ships a migration in core/intellirig/migrations/ that moves a project set up by the version before it, because without o
  [RULE ] the-plan-is-in-its-gate-form-before-the-owner-rules (3 strikes, test): Before asking the owner to approve a plan or an amendment, put every part the plan gate reads in its final form (deferral rows as `leave (owner)` one id per row, every acceptance row the amendment add
  [RULE ] the-rig-checks-itself-before-green (1 strikes, prose): Here, where IntelliRig runs under its own harness, nothing is called green until `python core/intellirig status` and `memory --health` run after the last change and the last manual step pass, because 
  [RULE ] write-escapes-with-the-file-tool-not-a-heredoc (13 strikes, prose): Text that carries escape sequences (a `\n` inside a Python string, a regex) is written with the file-writing tool, or to a script file first, never inlined through a shell heredoc, because the shell b
```

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | The plan was checked with `plan_gate --status` and `acceptance_table --check` before it was presented; this unit makes `rig approve` refuse a plan not in that form (A8), and the rule now names that test (finding 6) |
| `the-rig-checks-itself-before-green` | L3: `python core/intellirig status` and `memory --health`, from source, after the last change |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Broken three times in this unit: findings 3 and 7. From the second strike on, code went through the editor; the entry's `pattern:` and the rule's occurrences record all three |
| `a-layout-change-ships-its-migration` | No file moves and no file changes form, so 0.15.0 ships no migration. The two new switches default off for an existing project, and `rig update` offers each (A17); finding 5 keeps a project's own rules passing until it says yes |
| `a-test-never-imports-from-conftest` | The four new test files define what they need or import it from `intellirig`; none imports from conftest |
<!-- lookup:auto:end -->

## Parallel paths

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|
| `lookup.changed_paths` | `lookup.write`, `lookup.check`, `plan_gate.decide` (evidence at a release) | none: each reads the list | the three call sites read |
| `lookup.problems` | `lookup.check`, `causal_lint.lookup_problems`, `scorecard.a_record` | none | the three call sites read |
| `plan_gate.path_row_problems`, `plan_gate.acceptance_ref_problems` | `approve.record` (before writing), `plan_gate.decide` | `approve.record` refuses before it writes; `decide` reports | both read |

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `grammar.lookup_from` is 2026-12-10 in this repository, not the date of H-18: the H-16 and H-17 entries are dated 2026-12-09 and their audits predate the tool, and rewriting them is forbidden (`a-miss-stays-on-the-record`). H-18's own entry is dated 2026-12-09, the UTC day of the work and its three strikes (it is committed on 2026-12-10), so the lint does not check it; `rig lookup --check` on this record passes all the same | beyond plan wording | Accepted as built (owner, 2026-12-10T03:02:22Z) |
| 2 | The lookup lint checks change-log entries only, not the harness log's: `rig init` and `rig update` write harness-log entries with no audit, and `rig init` sets `lookup_from` to the install date, so a project's first commit would fail. Decision 1 says "an entry" | beyond plan wording | Accepted as built (owner, 2026-12-10T03:02:22Z) |
| 3 | Test code holding `\n` escapes was appended to `core/tests/test_lookup.py` through a quoted heredoc (sub-unit A), against `write-escapes-with-the-file-tool-not-a-heredoc` | rule strike | Escapes intact (the file parses); recorded on the rule and in the entry's `pattern:` |
| 4 | The resolver reports a seed rule's unresolved ref or missing "How to apply" as a note, not a failure: a project cannot edit a seed. Its own rules and overlays fail | beyond plan wording | Accepted as built (owner, 2026-12-10T03:02:22Z) |
| 5 | "How to apply" is required by the compiler under `compiler.resolve_refs`, not always in `rules.py` (sub-unit B names `rules.py`): always would fail every existing project's own rules on update, the shape of H-16's Unfiled finding | beyond plan wording | Accepted as built (owner, 2026-12-10T03:02:22Z) |
| 6 | `the-plan-is-in-its-gate-form-before-the-owner-rules` was planned on D-H-12-3, which this unit resolves; with `resolve_refs` on it would read resolved and fail | expected | Its enforcement is now the A8 test (`kind: test`) |
| 7 | Two more strikes of the same rule in this unit: a replacement script carrying `\\` escapes into `core/intellirig/scorecard.py` (sub-unit E), and the fixture fixes in `tests/test_update.py` and `tests/test_bootstrap.py` with `\n` escapes. Each landed correctly. Three in one unit, after H-17's: the rule's planned check, D-H-11-4, is overdue | rule strike | Recorded on the rule (three occurrences) and in the entry's `pattern:`; D-H-11-4 stays open for the owner to place |
| 8 | `missed_pickup` reads only units closed on or after `grammar.lookup_from` (decision 10 says "each closed unit"): before H-18 a plan gave rows only to what it owed, so every earlier unit would be an ASK finding, and `oracles --due` in the release run fails on findings older than 7 days | beyond plan wording | Accepted as built (owner, 2026-12-10T03:02:22Z) |
| 9 | The first four-shard run, 2026-12-09T20:28Z: 14 failed. Six self-hosted store checks awaited `regen`; seven were test fixtures' project rules with no "How to apply", in projects `rig init` now turns `resolve_refs` on in; one counted 7 oracles, now 8 | defect | Fixture rules carry the section, as a project's own rule must; the count is 8; stores rebuilt |
| 10 | `scorecard --check` stopped with `KeyError: 'record'` on rows scored before the duty existed, in `render_record`, `print_row` and `trend` | defect | Each reads a duty a row lacks as absent and skips it; `scorecard --check` passes on all 50 units |
| 11 | Editing a rule the recall refresh serves locked code edits, as the guard is meant to | expected | `memory --refresh` written again, then the edits made |
| 12 | `rig lookup --write` pastes the graph's lines as they come, and a rule's description cut at a fixed length can end in a space: 25 lines of this record's lookup block end in one. No gate reads it; `git apply` warns | cosmetic | Deferred as D-H-18-1 (owner, 2026-12-10T03:02:22Z) |
| 13 | At commit time the plan gate refused: the entry strikes `write-escapes-with-the-file-tool-not-a-heredoc`, whose planned check D-H-11-4 is open, so it rides along (decision 4) and the plan had no row for it. L1 and L2 did not show it, because the gate stopped first on the open L1 to L3 rows | defect | Amendment 1 gives it a `leave (owner)` row, approved by the owner, 2026-12-10T03:05:19Z |

## Release run (L1)

The four-shard suite before the release run, 2026-12-09: 771 passed, 0
failed. Then `rig gates` in this repository with the change log staged (47
files), the three untracked drafts moved out, `core/` on the import path as
the hook sets it:

```
level 2 (release), judged by the committed config
level 1: 15 of 16 ok; FAIL plan_gate (L1 to L3 open)
tests [1/4] ok   tests [2/4] ok   tests [3/4] ok
tests [4/4] 1 failed, 288 passed: test_every_commit_gate_passes_on_this_repository[plan_gate]
guard lint ok   memory health ok   mcp health ok   oracles due ok   release artifacts ok
```

The only failures are the plan gate refusing the release while L1 to L3 are
open, as for H-16 and H-17.

## Fresh clone (L2)

2026-12-09: a clone of HEAD with the staged change applied (`git apply
--index`, 47 files), `rig join` (exit 0; two advisories, below), `rig gates`:
the same as L1, gate for gate, with the same single refusal. Applying the
patch warned of 25 lines ending in a space, all in the lookup block of this
record: finding 12.

## Status and health after the last change (L3)

From source, 2026-12-09, after the last change: `memory --health` checks 1 to
4 and 6 to 10 PASS (check 6 now reads the session of 2026-12-09 that D-H-16-3
was found in and passes), check 5 WARN (no canaries; M2 of H-16). `status`:
caused by this unit and cleared by the commit, the plan gate's refusal in the
`plan_gate` and `tests` runs and the H-18 plan "not closed" (the entry citing
it is staged, not committed). Not caused by this unit: D-H-10-5 called and
not settled (left outside H-17 by the owner, 2026-12-09T19:17:25Z); the
advisory that `AGENTS.md` does not import the memory index (`verify.py`,
since H-16; in this repository `AGENTS.md` is the bootstrap brief for other
projects); the advisory that no code-graph server is declared; the bench.

The owner, 2026-12-10T03:03:34Z: "L3 accepted with those items left outside H-18".
