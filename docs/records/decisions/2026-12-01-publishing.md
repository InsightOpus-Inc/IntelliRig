---
librarian:
  class: record
  as_of: "2026-12-01"
rulings: [2026-12-01-identity-published, 2026-12-01-publish-to-github]
---
# Decision, 2026-12-01: publishing IntelliRig

Recorded at the founder's request, so the decision is on the open record
(constitution, Article 12).

## The founder's identity stays in the published history

The founder decided that their email address and name may be published as
they stand. The email address is in the authorship of every commit, in each
`Signed-off-by:` line (Article 11), in the approval records of the plans, and
in the constitution's ratification record. The name is in the paper's file
name under `paper/dist/`. The history is not rewritten: doing so would change
every commit id and break the recorded approvals and the signature on the
constitution.

The founder's words: "email and name are ok."

## Where IntelliRig is hosted

`https://github.com/InsightOpus-Inc/IntelliRig`, a private repository as of
this date, pushed from `main` after a scan of all history for secrets found
none.

## What remains before the repository is made public

From H-9's release runbook:

1. Name the code of conduct's reporting contact (D-H-9-1,
   `CODE_OF_CONDUCT.md`).
2. Turn on GitHub's private vulnerability reporting in the repository's
   settings once it is public (D-H-9-2, `SECURITY.md`).

The constitution is already ratified (commit 0ef8f14).
