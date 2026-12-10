---
name: check-freshness-before-trusting-a-derived-store
description: "Any index or materialized store is checked for freshness, with a canary read, before a query against it is believed; an audit starts with that check and a refresh"
transfer: practice
origin: adopted
evidence: "Three strikes in the originating practice; an audit ran on a stale code index and missed callers outside the edited files"
enforcement:
  kind: prose
  ref: "prose until an adapter's session guard enforces it; the originating practice warns when a store is queried before its freshness check in a session"
trigger:
  - "starting an audit"
  - "querying a code index, search index, cache or generated catalogue"
  - "a query against a derived store returned nothing"
relates:
  - {to: empty-result-verify-the-names-first, kind: sibling}
  - {to: required-tool-unavailable-halt, kind: see-also}
occurrences: []
index: {section: "Memory, records and documents", order: 307}
---

**The rule.** A tool that serves a derived store has three layers, used in order: check freshness, update, then query.

1. **Check.** Compare the store with its sources and return fresh, stale or broken, plus a canary: a known-true fact read back from the store.
2. **Update.** Rebuild when stale. Cheap rebuilds can happen automatically; expensive ones are explicit.
3. **Query.** Every response carries the store's generation.

**Why.** The canary is what makes an empty result a real zero and not a broken index. Without it, "no callers found" and "the index is empty" look the same.

**How to apply.**

- Make freshness the first pass of every audit, before any conclusion is written.
- A long-lived server that rebuilds or writes a store checks first that its own loaded code is current. When it is not, it reports itself broken and writes nothing.
