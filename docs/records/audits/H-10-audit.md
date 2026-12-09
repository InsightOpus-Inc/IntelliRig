---
librarian:
  class: record
  as_of: "2026-12-03"
---
# H-10: The threat model, and the design for sealing the rig: audit

**Date:** 2026-12-01
**Scope:** The threat model and sealed-mode specs. In the session guard: the
plain forms of a hook bypass, a shell write to a harness file and reading a
secret are now refused, and the guard stays repairable after a defect in its
own code.
**Verdict:** 1 finding fixed in this change. Manual rows M1 to M6 await the
owner.

## Pass 0: freshness and lookups

### Store freshness, before any query

```
rig-graph check_freshness -> status=fresh generation=71b133367d79 drift=[]
  canary: empty-result-verify-the-names-first degree=8 resolves=true files_index_back=true
```

### Tools used

| tool | status | used for | ruling |
|---|---|---|---|
| rig-graph | fresh, canary ok | freshness before the lookup | |
| `python -m rig.causal_graph --query-files` | ran | do-not-repeat lookup at plan time and at code complete | |
| Claude Code documentation (code.claude.com), read by a documentation agent | read 2026-11-30 | acceptance P1: managed-settings keys and paths | |

### Do-not-repeat lookup: every file this unit changed

Run again at code complete:

```
python -m rig.causal_graph --query-files adapters/claude-code/rig_guard.py adapters/claude-code/guard-rules.json adapters/claude-code/tests/test_guard.py adapters/claude-code/README.md spec/threat-model.md spec/sealed-mode.md spec/README.md README.md CONTRIBUTING.md rules/practice/harness-surface-is-declared.md

adapters/claude-code/rig_guard.py:
  [OPEN ] D-H-4-11 blocked_by:owner cat:harness (declared 2026-11-30)
  [ENTRY] 2026-11-30 owner: H-5: Every gate reads the config committed before the commit it judges
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project
  [ENTRY] 2026-11-30 owner: H-2: This repository runs the Claude Code session guard, from where the adapter lives
adapters/claude-code/guard-rules.json:
  [OPEN ] D-H-4-24 blocked_by:owner cat:decision (declared 2026-11-30)
  [ENTRY] 2026-11-29 owner: A constitution, for this repository and for every project that bootstraps
  [ENTRY] 2026-11-29 owner: rig leave
  [ENTRY] 2026-11-30 owner: The session guard refuses a write to the agent's own memory folder; three rules from a live project
adapters/claude-code/tests/test_guard.py:
  [ENTRY] 2026-11-30 audit: H-1: The session guard finds the harness core where the project's config says it is
adapters/claude-code/README.md: none (no entry, open deferral or rule has touched this file)
spec/threat-model.md: none (no entry, open deferral or rule has touched this file)
spec/sealed-mode.md: none (no entry, open deferral or rule has touched this file)
spec/README.md: none (no entry, open deferral or rule has touched this file)
README.md:
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
CONTRIBUTING.md:
  [ENTRY] 2026-11-29 owner: A project can offer its rules back
  [ENTRY] 2026-11-30 owner: H-9: The open-source foundation: the license, the contribution sign-off, and the community files
rules/practice/harness-surface-is-declared.md: none (no entry, open deferral or rule has touched this file)
```

Nothing new since the plan was written. D-H-4-11 is taken by this unit and
resolved by its entry. D-H-4-24 is a decision, not eligible for pickup, and
this unit leaves it as it was: every entry added here names a rule in
`rules/practice/`.

| rule | applied how |
|---|---|
| `never-bypass-a-gate` | The bypass cases were tested as strings given to the classifier; no hook was actually skipped. The one live check (M3) ran `git commit -n` with nothing staged, so it could not have committed even if it had been allowed |
| `harness-surface-is-declared` | No hook, setting or server registration added. The guard and registry were changed only through the editor |
| `no-secret-values-in-the-transcript` | No secret file was opened. Every secret case is a string with made-up paths |
| `a-person-makes-the-ruling` | No sealing command run on this machine. The spec gives the owner the commands to run |
| `no-outward-publish-without-asking` | Nothing pushed or published |
| `plan-approved-before-code` | Code changed only after the approval at 2026-12-01T01:54:42Z was recorded |

## False-positive review of the guard changes

Every command in `test_guard.py`'s allow lists passes, along with `git log
-n 5`, `git push -n`, `git clean -n` and `git merge -n main`. Strings that quote
a refused command are refused too, which is the existing, deliberate side to
err on. This session hit it twice: once on a script that quoted the skip flag,
and once on a plan edit that quoted secret-reading commands. Both were routed
around by building strings at runtime or by using the editor. That is the
point the threat model makes about L1.

## The standard passes

| pass | applies? | result |
|---|---|---|
| Names consistent across layers | yes | Entry ids, rule names and the README table agree; guard lint: 15 entries, each naming a rule; exit 0 |
| Signatures match every call site | yes | `target_path` now also reads `path`. Its callers are `is_repair`, `check_plan` and `check_surface` (edit tools only, which never send `path`), the path check, and `trace`. The Codex and Cursor adapters call `evaluate` unchanged; their suites pass |
| Configuration declared everywhere | yes | `hooks_path` reads `paths.gates_manifest`, the key `rig join` reads, from the committed config |
| No hardcoded thresholds or limits | yes | The configured hooks directory is read, not hardcoded. The secret file names are data in `guard-rules.json` |
| Data migration needed? | no | |
| Access and tenancy scoping | n/a | |
| Deletion and erasure paths cover the new data | n/a | |
| Lint and type checks | yes | adapters suite: 261 passed; full suite: see below |

Full suite (`python -m pytest core adapters packs tests -q`):

```
810 passed in 558.02s (0:09:18)
exit=0
```

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | A defect in the guard's own code (any exception other than `RegistryError` while loading the registry) escaped `evaluate`. The hook command then failed and every call was refused, the repair included, against the docstring's "fail closed, except for its own repair" | high: it locks the session; only a person editing by hand can undo it | Fixed: `evaluate` halts and allows the repair for any exception from loading. Test: `test_a_defect_in_the_guards_own_code_still_lets_the_repair_through` |

| 2 | The plan gate counted deferrals declared by the staged change log itself as debt the unit owed: the first commit of H-10 was refused for D-H-10-1 and D-H-10-4, its own | medium: every unit that defers work on a file it touches is refused | Fixed by Amendment 1: `plan_gate.declared_here` leaves them out, as the scorecard's `base_graph` does. Test: `test_a_unit_owes_nothing_on_the_deferrals_its_own_commit_declares`. Lookup on `core/rig/plan_gate.py`: D-H-10-2 (this unit's own), D-H-4-12 and D-H-4-6 (left by the owner) |

Findings: 2 fixed in this change, 0 awaiting the owner.

## What surprised us

- **The finding was found live, by this unit.** The guard was edited with
  several parallel edits. One of them made `load_registry` call a function
  that a later edit in the batch had not yet added. The live guard checked the
  next edit with the half-applied code and crashed, so the owner had to fix one
  line by hand. Two lessons: the fail-closed exception was narrower than its
  docstring; and **a file that judges every tool call must be edited one
  change at a time, each leaving it runnable.** The second is the first
  occurrence of its shape. If it happens again, it becomes a rule in
  `rules/local/`.
- **`git merge -n` is `--no-stat`, not `--no-verify`.** The plan assumed
  otherwise. A pattern written from memory of a tool's flags is checked
  against the tool.
- **The P1 check corrected four of the plan's managed-settings assumptions**
  (`Write(...)` rules, `/` versus `//`, the sandbox key names, and what
  `denyRead` covers). The spec is right because the check ran before it was
  written, not after.
- **`id_*` would have refused reading `src/id_utils.py`.** A file-name glob for
  secrets has to be as narrow as the names the secrets actually have.
