---
name: check-for-an-llms-txt-first
description: Before crawling a vendor's documentation, fetch `/llms-full.txt` or `/llms.txt` at its root; where they are silent, a probe of the live service is still the fallback
transfer: practice
origin: adopted
evidence: In the originating practice agents crawled many documentation pages for facts a single llms.txt file at the documentation root held
enforcement:
  kind: prose
  ref: 'prose: no check can see what an agent read before it concluded'
trigger:
- reading a vendor's documentation
relates:
- to: read-the-documentation-before-concluding
  kind: specializes
occurrences: []
index:
  section: Evidence before conclusions
  order: 511
  hook: Before crawling vendor docs, fetch /llms-full.txt or /llms.txt at the docs root
---

**The rule.** Before crawling a vendor's documentation, fetch `/llms-full.txt`, then `/llms.txt`, at the
documentation root.

**Why.** Where they exist they hold the documentation in one file written for this use, so crawling is slower and
misses less only by accident.

**How to apply.** Where those files are silent on a detail, the documentation pages and then a read-only probe of
the live service are still the fallback.
