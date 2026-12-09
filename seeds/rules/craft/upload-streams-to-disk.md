---
name: upload-streams-to-disk
description: "A file-upload endpoint streams the body to disk in chunks with a running byte counter enforcing the size limit; reading the whole body into memory makes memory use proportional to file size times concurrency"
transfer: craft
origin: adopted
evidence: "Found as existing debt in the originating practice and ruled out for every new endpoint"
enforcement:
  kind: prose
  ref: "checked at review"
trigger:
  - "writing an endpoint that accepts a file"
relates: []
occurrences: []
index: {section: "Code craft", order: 722}
---

**The rule.** Process memory for an upload is bounded by the chunk size, not the file size.

**How to apply.**

- Read a chunk, add its length to a counter, stop and reject when the counter passes the limit, write the chunk.
- Delete the partial file on rejection or error.
- Do not trust a declared content length as the limit.
