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

Written by `rig lookup --write <this record>` at code complete, over every file
the unit changed since the last commit that changed a log: committed, staged,
in the working tree, or untracked. Run it again after the last change; it keeps
every answer already written. Answer each rule in the table: how it was applied,
or "read: not applicable because ...". `rig lookup --check <this record>` says
what is missing, and the change-log lint fails an entry whose record lacks it.

<!-- lookup:auto:start -->
<!-- lookup:auto:end -->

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

## Documentation sweep

Recorded every unit, also when no document needed a change. Read each living
document the change touches, and each document `release.docs_describe` maps to
a file the change touches, against what now ships. Bring what it says about
the present up to date; never rewrite what it says about an earlier time. One
row per document read: `current`, `updated`, or `deferred D-<id>`.

| document | result |
|---|---|
| \<path> | current |

Result: no document needed a change

(Or `Result: <n> updated, <m> deferred`, matching the rows.)

Where the project lists the files a document must describe
(`release.docs_cover`), a changed file that no entry of
`release.docs_describe` covers is answered one of two ways: add it to a
document's entry, which puts that document in the table above, or list it
here with the reason. Leave the table out when no such file changed.

| file | why no document describes it |
|---|---|
| \<path> | \<reason> |

## Findings

| # | finding | severity | disposition |
|---|---|---|---|

Findings: N fixed in this change, M awaiting the owner.

## What surprised us

Where the result differed from what the plan expected. This is the raw material
for the next rule.
