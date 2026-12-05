# \<Unit of work>: \<title>: audit

> Copy to the project's records folder and cite it from the change-log entry
> (`audit:<path>`, when the project requires that token). Every section below
> is pasted evidence, not a summary: a green line with no command under it is a
> claim. Delete these notes from the copy.

**Date:** \<YYYY-MM-DD>
**Scope:** \<one sentence: what changed>
**Verdict:** \<CLEAN | N findings fixed in this change | N awaiting the owner>

## Pass 0: freshness and lookups

### Store freshness, before any query

```
rig-graph check_freshness -> status=<fresh|stale|broken> generation=<stamp>
  canary: <probe> degree=<n> resolves=<bool> files_index_back=<bool>
```

A broken canary means every empty result below proves nothing. Fix the store
first.

### Tools used

Every tool the audit relied on, and its status as this session saw it. A tool
that was unavailable halts the work; a row for one is valid only with the
owner's ruling.

| tool | status | used for | ruling |
|---|---|---|---|
| rig-graph | fresh, canary ok | do-not-repeat lookup | |

### Do-not-repeat lookup: every file this unit changed

Run it at plan time and again at code complete. The second run is the one that
counts, because work grows after planning.

```
python -m intellirig.causal_graph --query-files <every changed path>
```

\<paste the output, including the paths that returned "none">

Each rule the lookup named, and what it changed about the approach:

| rule | applied how |
|---|---|
| `<rule-name>` | \<one line, or "read: not applicable because ..."> |

## Parallel paths

Required when the unit adds or moves a shared helper. A shared helper proves
parallel paths exist: list every caller, and the side effects each caller's
siblings perform, so one is not moved while the others are missed. Delete the
section when there is no such helper.

| helper | callers | each caller's sibling side effects | verified |
|---|---|---|---|

## The standard passes

Use the project's own list. For each pass: the command, its output, the verdict.

| pass | applies? | result |
|---|---|---|
| Names consistent across layers | | |
| Signatures match every call site | | |
| Configuration declared everywhere | | |
| No hardcoded thresholds or limits | | |
| Data migration needed? | | |
| Access and tenancy scoping | | |
| Deletion and erasure paths cover the new data | | |
| Lint and type checks | | |

## Findings

| # | finding | severity | disposition |
|---|---|---|---|

Findings: N fixed in this change, M awaiting the owner.

## What surprised us

Where the result differed from what the plan expected. This is the raw material
for the next rule.
