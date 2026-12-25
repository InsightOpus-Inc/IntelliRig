---
librarian:
  class: record
  as_of: "2026-12-21"
---
# Release runbook: H-31

| | |
|---|---|
| Unit | `H-31` |
| Plan | `docs/records/plans/H-31-plan.md` |
| Commit | the H-31 commit on `main` (the one the full gates passed on) |
| Written by, on | the agent, 2026-12-21, when the code was complete |
| Run by, on | |

## What ships

- **`main` takes a change only through a pull request that passed tier 1,** once the owner applies the rulesets:
  `tests.yml` gains the job `tier 1`, the one check the rulesets require; a push runs only for `main`; a run on
  `main` is never cancelled; a push runs the full matrix once the repository is public. Three rulesets under
  `.github/rulesets/` and `.github/CODEOWNERS`.
- **A version tag the owner pushes and approves puts the wheel on PyPI** through `.github/workflows/publish.yml`,
  after `.github/publish/check.py` refuses anything that does not match; with PyPI's attestation, GitHub's build
  provenance and an immutable GitHub release. A run by hand goes to TestPyPI.
- **The documents** say IntelliRig is on PyPI from 0.25.0; `SECURITY.md` says how to verify a release and names
  `security@intellirig.dev`; the code of conduct names `conduct@intellirig.dev`.
- **Here:** a branch's Windows jobs run on its pull request (Amendment 1).

## Before you start

Every step lists what must already be true. The agent gives a step only after the owner confirms its preconditions
(`state-the-precondition-with-the-instruction`). The agent applies no ruleset, sets no environment, registers no
publisher, changes no repository setting, pushes no tag and starts no run of `publish.yml`.

## Steps

1. **`rig regen`, and stage what it wrote.** Done before the commit, after the last document edit.
2. **The last direct push to `main`.**
   - Preconditions: the H-31 commit is made, as a tested commit, on `main` locally; the owner's word for the push.
   - Then: `git push origin main`. Tier 1 runs; the new job `tier 1` is among its checks (P1). The records commit
     that follows is the last commit pushed straight to `main`; from step 4 every change is a pull request.
3. **M1 and M2: the rehearsal of the rulesets.**
   - Preconditions: a throwaway private repository in `intellirig-e2e`, created by the owner, holding a copy of
     `tests.yml`'s `tier 1` job and `CODEOWNERS`; for M2, the second account of H-13's setup for tier 2.
   - Then: the owner applies each file with `gh api repos/{owner}/{repo}/rulesets --input <file>`, and plays the
     steps of M1 (and M2). What GitHub answers at each step goes in the audit. The owner deletes the repository.
4. **M3: this repository's settings, then public.**
   - Preconditions: M1 passed; this unit's commit is on `main`; the owner has read the three files once more.
   - Then, in this order, each by the owner:
     1. apply `main.json`, `main-review.json` and `release-tags.json` (P2);
     2. create the environments `pypi` (deployments from tags `v*`) and `testpypi` (from `main`), each with the
        owner as its one required reviewer, "Prevent self-review" off and administrators not allowed to bypass
        (P3);
     3. scan the history for secrets again, the output kept whole;
     4. make the repository public;
     5. turn on private vulnerability reporting, secret scanning, push protection and release immutability.
   - From here, `git push origin main` is refused; every change is a pull request.
5. **Tier 2's first pass** (decision O4): H-13's setup for tier 2, then a passing `live.yml` run; or the owner's
   words that the first publication does not wait for it.
6. **M4: the rehearsal on TestPyPI.**
   - Preconditions: steps 4 and 5; the owner has registered a pending publisher on TestPyPI for this repository,
     `publish.yml`, environment `testpypi`.
   - Then: the owner starts `publish.yml` by hand on `main` and approves the job on the environment's page. The
     wheel installed from TestPyPI into a temporary environment reports the version; `gh attestation verify` passes
     on it.
7. **M5: the first publication.**
   - Preconditions: M4 passed; the owner's consent for D-H-11-1 in words, recorded with `rig rule <id>
     --closes owner-publish-release`; a pending publisher on PyPI for this repository, `publish.yml`, environment
     `pypi`; tier 1 passed on the push of the merge commit to be tagged.
   - Then: the owner tags that commit `v0.25.0`, or the version its change log names, pushes the tag, and approves
     the job (P4).

**Stop conditions.** A refusal by `verify`: nothing was built; fix what it names, and for a tag on the wrong commit
the owner deletes the tag and pushes it again. A failure in `build` or `attest`: nothing reached PyPI; run the job
again. The approval not given: nothing reached PyPI. A failure in `publish-pypi`: read the whole log before anything
else; if the file is on PyPI the version is spent, and the next attempt is the next patch version. A failure in
`release` after the upload: run that job again; it completes the release it finds. PyPI refusing the name: stop,
and the owner decides the name.

## Probes

| id | kind | Check | Must see | Result |
|---|---|---|---|---|
| P1 | probe | Tier 1 on GitHub after the push | every job passes, `tier 1` among them | run 50883321062 on the push of `bf33e91`, 2026-12-21T19:42:23Z to 20:12:00Z: success; the eight shards (ubuntu-latest and windows-latest, py3.10, 1/4 to 4/4) each success, then `tier 1` success at 20:11:57Z |
| P2 | probe | `gh ruleset list` and `gh ruleset check main`, then `gh api repos/{owner}/{repo}/rulesets/<id>` for each | three active rulesets whose rules and bypass lists equal the committed files | 2026-12-22, after the owner applied them: 30171489, 30171491, 30171494, active; every name, target, condition, bypass list and rule type equal to the files, every parameter the files set equal but one, the tag rule `update` read back with no parameters where the file sets `update_allows_fetch_and_merge: false`; GitHub adds defaults the files do not set (audit, M3); `gh ruleset check main` lists the five rules from the two branch rulesets |
| P3 | probe | `gh api repos/{owner}/{repo}/environments/pypi` and `.../testpypi` | the owner as the one reviewer, no administrator bypass, the tag or branch policy of decision 11 | 2026-12-22, after the owner created them, the repository public: `pypi` and `testpypi` each `can_admins_bypass: false`, one required reviewer (the owner, a user), `prevent_self_review: false`, custom policies only; `pypi` allows the tag pattern `v*` (type tag), `testpypi` the branch `main` (type branch); no wait timer, no secrets |
| P4 | probe | PyPI's page for the project and the file | the version, the wheel, and its provenance naming this repository and `publish.yml` | 2026-12-25, read from PyPI's JSON record and its integrity API (the web page is the owner's to look at, and they did: "M5 passes, provenance shows on the page", 16:33:11Z): `intellirig` 0.25.4, one file, `intellirig-0.25.4-py3-none-any.whl`, 763687 bytes, uploaded 16:31:09Z, sha256 `3413fd9338dbf46d1079c194b6e93ecc01e71f7f1d6faa7107d866b0918ad5ee`; its provenance names the publisher GitHub, `InsightOpus-Inc/IntelliRig`, `publish.yml`, environment `pypi`; `gh attestation verify` on the downloaded wheel and `gh release verify v0.25.4` each exit 0 (audit, M5) |
| P5 | probe | The next nightly run | every job passes | the nightly run 51078950545 on `bf33e91`, 2026-12-22T14:12:52Z: success |
