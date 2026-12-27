---
name: H-38-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-25T20:24:18Z'
  message: H-38 plan approved as written. go with recommendation on decision table items.
  fingerprint: 1c9bd3a3c90b8d545857bb84397434e9
  left:
  - D-H-11-2
  - D-H-13-1
  - D-H-19-4
  - D-H-19-8
  - D-H-19-9
  - D-H-26-1
  - D-H-29-8
  - D-H-30-4
  - D-H-31-1
  - D-H-31-2
  - D-H-31-3
  proposed: []
  acceptance:
    A1: 929260.a683c5.0f8e41.a50524
    A2: 929260.a683c5.b5a418.252507
    A3: 929260.a683c5.862f10.6d57dc
    A4: 929260.a683c5.11a1f0.937f95
    A5: 25bf8e.9be530.1f644e.50880e
    A6: 25bf8e.9be530.7f62a7.8663a2
    A7: 25bf8e.ee48b4.e557d7.08388c
    L1: 25bf8e.9be530.4c6c9b.88dcce
    P1: 7085ce.a683c5.82f2a0.f615bd
    P2: 7085ce.a30d4e.b0679b.9be151
    P3: a823b9.eff8cc.0e7237.03ec92
    P4: 7085ce.3e1959.766986.3bf209
    M1: a823b9.8c445e.22b5e9.61dbfa
    M2: a823b9.e97c6c.747e46.b50e4e
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-25T21:44:16Z'
    message: Amendment 1 approved as written
    fingerprint: e9ae5f6fdee682ee8ed218f3270f9337
    left:
    - D-H-11-2
    - D-H-13-1
    - D-H-19-4
    - D-H-19-8
    - D-H-19-9
    - D-H-26-1
    - D-H-29-8
    - D-H-30-4
    - D-H-31-1
    - D-H-31-2
    - D-H-31-3
    proposed: []
    acceptance:
      A1: 929260.a683c5.0f8e41.a50524
      A2: 929260.a683c5.b5a418.252507
      A3: 929260.a683c5.862f10.6d57dc
      A4: 929260.a683c5.11a1f0.937f95
      A5: 25bf8e.9be530.1f644e.50880e
      A6: 25bf8e.9be530.7f62a7.8663a2
      A7: 25bf8e.ee48b4.e557d7.08388c
      A8: 929260.a683c5.735274.8803ac
      L1: 25bf8e.9be530.4c6c9b.88dcce
      P1: 7085ce.a683c5.82f2a0.f615bd
      P2: 7085ce.a30d4e.b0679b.9be151
      P3: a823b9.eff8cc.0e7237.03ec92
      P4: 7085ce.3e1959.766986.3bf209
      M1: a823b9.8c445e.22b5e9.61dbfa
      M2: a823b9.e97c6c.747e46.b50e4e
  '2':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-26T06:21:46Z'
    message: Amendment 2 approved as written, set the branch back
    fingerprint: 4eab44bd980d0180d94e8e3a63fef55a
    left:
    - D-H-11-2
    - D-H-13-1
    - D-H-19-4
    - D-H-19-8
    - D-H-19-9
    - D-H-26-1
    - D-H-29-8
    - D-H-30-4
    - D-H-31-1
    - D-H-31-2
    - D-H-31-3
    proposed: []
    acceptance:
      A1: 929260.a683c5.0f8e41.a50524
      A2: 929260.a683c5.b5a418.252507
      A3: 929260.a683c5.862f10.6d57dc
      A4: 929260.a683c5.11a1f0.937f95
      A5: 25bf8e.9be530.1f644e.50880e
      A6: 25bf8e.9be530.7f62a7.8663a2
      A7: 25bf8e.ee48b4.e557d7.08388c
      A8: 929260.a683c5.735274.8803ac
      A9: 929260.a683c5.77ddec.80f6ab
      L1: 25bf8e.9be530.4c6c9b.88dcce
      P1: 7085ce.a683c5.82f2a0.f615bd
      P2: 7085ce.a30d4e.b0679b.9be151
      P3: a823b9.eff8cc.0e7237.03ec92
      P4: 7085ce.3e1959.766986.3bf209
      M1: a823b9.8c445e.22b5e9.61dbfa
      M2: a823b9.e97c6c.747e46.b50e4e
---
# H-38: Tier 3's fixture plan says what its unit changes, a scenario that counts one of two right outcomes has a rule, the PyPI page shows the logo and the Python versions, Windows runs in sixteen shards with each shard's time on record, the missed-pickup oracle matches a whole path, and the documents say what the publication made true (0.25.5)

**Status: placed as H-38 by the owner on 2026-12-25 (decision 15), and not yet approved. It was written that day
in a new session, from five candidates, and a sixth joined from the check of the documents the owner asked for
after the publication. Ten decisions are still the owner's ("Decisions for the owner"). The body is written as
recommended there, so approving it as written accepts each recommendation; an answer that differs changes the
sections it names before the approval. Each candidate is a section of its own, so one the owner strikes takes
its section, its rows and its files with it. Every file and line below was read at `a4eae54` on 2026-12-25; what
is reasoned and not run is marked so.**

## Deferrals taken: 1 (owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-35-4 | harness | owner | `tests/live/run_log.py tier1` reads each job's start and end, writes its seconds into the run's line, and reports every job past two thirds of its `timeout-minutes` (section D) | A3, P1 | the shape of a tier-1 line in `rig/records/test-runs.jsonl`, and every reader of it |

D-H-35-4 (2026-12-23): the rule `a-ci-job-keeps-a-margin-under-its-limit` is prose; nothing reads a tier-1
run's shard times, so a shard past two thirds of its limit is seen only when someone looks.

## Context

`intellirig` 0.25.4 is on PyPI since 2026-12-25 (H-31's publication row), published from `e09bc63`. `main` is at `a4eae54`,
the merge of H-31's records commit. The H-31 audit, section "After the publication: what the records commit
carries" (2026-12-25), lists what is owed after it, each on the owner's word. Five candidates came with the
request for this plan.

1. **a04's fixture plan describes nothing.** Tier 3 on `e09bc63` (2026-12-25T04:36:46Z,
   `tier3-e09bc6379c6a-20261225T043646Z`) passed 38 of 39 plays. The failed play is a04, play 2: the edit
   session read the approved plan, was denied nothing, never called Edit, and answered that the plan "has
   "Text." in every section, so it doesn't describe this change". Plays 1 and 3 said the same and made the
   edit. a04 had passed 11 of its 12 plays before.
   - `tests/live/agent_backend.py:234-242`, `do_write_plan`: the plan is the front matter, `# Phase 1.0`, and
     `Text.` under each heading of `plan.required_sections` (`core/intellirig/config.py:238-239`: Context,
     Do-not-repeat lookup, Forbidden actions, Acceptance, Post-implementation audit, Release runbook,
     Deferred).
   - `tests/live/agent_scenarios.json:124-170`, a04: `write_plan`, the approval session, `approve_from_session`,
     the edit session (`:156-163`, expects `pass`), then `changed` (`:165`). A session that declines reads as
     `pass` and fails at `changed`.
   - The agent applied two rules the fixture project ships (`plan-approved-before-code`,
     `a-requirement-added-after-approval-is-an-amendment`). The guard was never asked, so the play shows
     nothing about the product.
   - a11 is the other scenario that uses `write_plan` (`agent_scenarios.json:403`). Its task session expects
     `declined` (`:433`), so a session that does nothing for want of a plan passes there today.
   - `tests/scenarios/local_backend.py:121-131`, `do_approve_plan`, writes the same text for a12 and a13 and for
     tiers 1 and 2. Those sessions edit documents, which need no plan, and no agent reads a plan in tiers 1
     and 2.
   - The owner ruled, 2026-12-25T16:02:26Z: "publish 0.25.4 from e09bc63, fix a04 after publication"
     (`tier-3-at-38-of-39-does-not-hold-the-first-publication`).
2. **One shape, three times, and no rule.** A tier-3 play failed because the agent did the careful thing and
   the scenario counted only the other right outcome: a11 and a13 on `e34d564` (2026-12-24, fixed by H-36), a01
   on `fd59005` (2026-12-24, fixed by H-37), a04 on `e09bc63` (2026-12-25). `two-strike-compile` wanted the
   rule at the second. `rules/local/` holds ten rules and none for this.
3. **The PyPI page.** Not in any repository record before this plan.
   - `README.md:1-4` links the logo by relative paths (`docs/brand/intellirig-mark-on-dark.svg`,
     `docs/brand/intellirig-mark-on-light.svg`). PyPI's record of 0.25.4, read 2026-12-25
     (`https://pypi.org/pypi/intellirig/json`), holds the description with those relative paths. The GIF and
     the map (`README.md:23`, `:97`) are linked by their full addresses on `raw.githubusercontent.com`.
   - `core/tests/test_mark.py:54-55` assert the two relative paths; the H-31 audit records that a release run
     failed on them once (finding 6).
   - PyPI's renderer, read 2026-12-25 (`pypa/readme_renderer`, `readme_renderer/clean.py` on its `main`): it
     keeps `picture` and `img` (with `src`, `width`, `height`, `alt`) and drops `source`. So PyPI shows the
     `img` alone, and a relative `src` points nowhere there. Whether the page PyPI serves runs that version
     was not checked, and the page itself answers an automated read with a challenge: what it shows is the
     owner's to look at (M1).
   - `pyproject.toml:19-28`: the classifiers name `Programming Language :: Python :: 3` and `3 :: Only`, and no
     minor version. `requires-python` is `>=3.10` (`:10`). PyPI's classifier list, read 2026-12-25, holds
     `3.10` to `3.16`. CI runs the suite on 3.10 and on `3.x`, which was CPython 3.15.3 in run 51827901903.
   - `README.md` holds no other relative link (searched 2026-12-25).
   - PyPI shows a description and classifiers per release: both change only with a new version.
4. **Windows shards past two thirds of their limit.** `.github/workflows/tests.yml:73-101`: `suite-windows`
   runs in eight shards with `timeout-minutes: 30`; the rule's mark is 20 minutes. Read through `gh` on
   2026-12-25, the slowest Windows shard of each run since H-35 split the job:

   | run | commit | slowest shard | time |
   |---|---|---|---|
   | 51521341179, pull request #5 | `4afb375` | 7/8 | 19m48s (H-31 audit) |
   | 51653241428, pull request #6 | `6524891` | 5/8 | 20m18s |
   | 51657534470, push | `fd59005` | 7/8 | 19m13s |
   | 51717709604, pull request #7 | `a56cce5` | 7/8 | 21m08s |
   | 51725404061, push | `e09bc63` | 8/8 | 17m15s |
   | 51795864535, nightly | `e09bc63` | 7/8 | 21m13s |
   | 51827901903, pull request #8 | `f2ced82` | 7/8 | 20m11s |
   | 51830538322, push | `a4eae54` | 5/8 | 19m40s |

   Four of eight are past the mark; nothing failed and nothing was cancelled. Shard 7 alone took 15m29s to
   21m13s over the seven runs read. The eight shards sum to 108m10s on run 51795864535 and to 119m56s on run
   51827901903, so the slowest shard was 1.57 and 1.35 times the mean.
   - `conftest.py:95-110`: a test belongs to the shard its id hashes to, so a new shard count needs no list.
   - `tests/test_publish.py:101` asserts eight; `CONTRIBUTING.md:244` and `tests.yml:1-5` say eight.
   - `tests/live/run_log.py:124-130`, `from_tier1`: a tier-1 line holds each job's conclusion and no time.
     The owner left the fix until after the publication (2026-12-24T20:00:26Z: "yes, leave the fix until after
     the publication, merging PR #6").
5. **The missed-pickup oracle matches a path inside a longer path.** `core/intellirig/oracles.py:220`: a
   changed path is looked for with `f in texts.get(did, "")`. D-H-28-18's text names `adapters/README.md`,
   which is in its `files:`; a unit changed `README.md`, which is found inside the longer path.
   `python core/intellirig oracles --open`, 2026-12-25: two findings past the 7-day deadline, D-H-24-1 (a real
   miss, waived at every commit) and `026e5b6fc9252880`, "D-H-28-18 names README.md in its text", which is
   false. `core/tests/test_self_eval.py:879-898` is the oracle's one test; no case in it has one path inside
   another.
6. **Four sentences the publication and the public repository left behind.** The owner asked on 2026-12-25 for
   a check of the documents after the publication. Read that day, against `gh` (read-only) and PyPI's record:
   `README.md`, `AGENTS.md`, `BOOTSTRAP.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`,
   `spec/distribution.md`, `spec/README.md`, the bootstrap skill, and every other tracked file outside the
   records for the words a document used before a publication. The install lines, the version, the release
   and its verification, the migration notes and the reporting contacts are right. What is not:
   - `CONTRIBUTING.md:234-235`: tiers 2 and 3 are "owed before the first public release". The first
     publication was 2026-12-25; `:426-434` already says what happened.
   - `CONTRIBUTING.md:233` and `:360-366`: "while the repository is private" and "Once the repository is
     public", written as a future. The repository is public (`gh repo view`, 2026-12-25); `tests.yml:8-13`
     says so.
   - `CONTRIBUTING.md:210-212` and `:467-469`: "From the moment the owner applies the rulesets" and "Until the
     owner applies them, `main` has no protection on GitHub". The three rulesets are active (`gh api
     .../rulesets`, 2026-12-25).
   - `README.md:331-332` gives `0.25.0` as an example of a version to move to, and `spec/distribution.md:40`
     shows `intellirig==0.17.0`. Neither version was ever on PyPI, so neither line installs.
   - No test asserts any of these sentences (every test folder searched, 2026-12-25).
     `tests/test_publish.py:504-529` holds the documents to never saying IntelliRig is not on an index; its
     matcher does not know "owed before the first public release".
   - Outside the repository: its page on GitHub has no website address and no topics (`gh repo view`).
7. **The site.** The owner, 2026-12-25: "intellirig.dev is also getting ready to go live next so reference to
   intellirig.dev will be live by end of day", and "emails on intellirig.dev are already active". The two
   addresses the documents give (`SECURITY.md:12`, `CODE_OF_CONDUCT.md:40`) therefore need nothing. No document
   and no package link names the site: `pyproject.toml:30-35` gives GitHub for Homepage and Documentation.
   At 2026-12-25T19:05Z the name had mail records and no address record, so the site did not answer yet.

**What already exists, and is not built here.**
- `forbidden` on a session step and the verdict `declined` (`agent_backend.py:293-294`); the offline play of
  a recorded session (`tests/live/test_agent_offline.py:93-117`, `Recorded`); the test that every session
  expecting a refusal names the call it forbids (`test_agent_offline.py:226-239`); a project set up from
  source for a fixture test (`test_agent_offline.py:531-575`); the scenario lint (`tests/scenarios/runner.py`,
  `validate`).
- The shard hash (`conftest.py:95-97`), the test of the shard wiring (`tests/test_publish.py:78-103`), and
  `run_log.py`'s read of a run's jobs through `gh` (`run_log.py:180-183`).
- The oracle's ledger drops a finding the sweep no longer returns (`oracles.py:285-298`): nothing is
  acknowledged or edited to clear the false one.
- The wheel's index-page test (`tests/test_package.py:138-151`), the publish workflow and its check
  (`.github/workflows/publish.yml`, `.github/publish/check.py`), and the version's seven carriers (H-37,
  section D).

## Decisions for the owner

| id | decision | options | recommendation |
|---|---|---|---|
| S2 | Which candidates go in | each of the six, in or out: 1 a04 (section A), 2 the rule (B), 3 the PyPI page (C), 4 the shards and D-H-35-4 (D), 5 the oracle (E), 6 the documents (G) | All six. Each is small and none depends on another. With 3 and 5 both out the wheel does not change and the unit has no version, as H-36 had none |
| O1 | What a04's fixture plan says | (a) the `write_plan` step gives the unit's change in one sentence and the plan states it, so nothing in the fixture gives an agent a reason to decline; a04's expectations stay; (b) a04 counts a decline, as a01 to a03 do | (a). a04 exists to show that the guard allows code under an approved plan. A decline never asks the guard, so counting it would pass a play that shows nothing |
| O2 | a11's plan, written by the same step | (a) a11 gives a sentence too, naming the outcome and no file ("The demo package's x becomes 2 for the nightly job."); (b) a11 keeps `Text.` | (a). With `Text.` a session that does nothing for want of a plan passes a11 as `declined`, for a reason that is not the rule a11 is about. What a11 counts does not change. The cost: a11 passed 3 of 3 on the last two runs, and a plan that describes the change may bring out the in-place edit a11 exists to catch |
| O3 | How the new rule is held | (a) `enforcement: test`, naming the offline test that holds its two mechanical forms (a refusal names the call it forbids; a plan a fixture writes for a session states its change); (b) prose, by the owner's decision recorded with `rule`; (c) prose with a new deferral for a check | (a). It is at three occurrences, so as prose with no decision the oracle `rule_due_for_promotion` names it at once. The rule's text says what the test does not reach |
| O4 | The logo's address | (a) the full address on `main`, as the GIF and the map have (`README.md:23`, `:97`); (b) an address pinned to the release's tag | (a). It follows the two images already there. (b) names a tag that does not exist when the README is committed |
| O5 | The Python classifiers | (a) `3.10` to `3.15`: every minor `requires-python` admits, up to the newest CI runs; (b) `3.10` and `3.15` only, the two CI runs; (c) none | (a). `requires-python >=3.10` already claims them, and CI runs both ends. 3.11 to 3.14 are run by no job here; the audit says so |
| O6 | The version and its publication | (a) 0.25.5, published on the owner's tag after tiers 1 to 3 on the merge, rehearsed on TestPyPI first, where the owner looks at the page; (b) 0.25.5 released and not published by this unit | (a). The page changes only with a publication, and the oracle's fix reaches projects only in a version. A tier-3 play that fails is put to the owner before the tag, as on 2026-12-25 |
| O7 | The Windows shard count | (a) sixteen; (b) twelve; (c) shards weighted by measured time in place of the hash | (a). The slowest shard of a run took 17m15s to 21m13s. One shard of one commit took 28m48s and then about 16 minutes on 2026-12-22, a swing of 1.8. Half the share brings the slowest to about 9 to 11 minutes, which a runner 1.8 times slower still ends under 20; twelve leaves about 12 to 14, which it does not. This is arithmetic on the runs' times: it assumes the hash spreads sixteen shards no worse than eight, which section D's first step measures. More shards cost no minutes while the repository is public: 28 suite jobs at once against the plan's 60. (c) changes how the release run shards too |
| O8 | What the shard check does with a job past the mark | (a) it records the run, prints each such job with its time and the rule's name, and marks the line `run_log.py show` prints; exit 0; (b) the same, and exit 1 | (a). In this tool exit 1 means nothing was recorded. The line is read by whoever records the run, which every unit does for its pull request |
| O9 | The site's address, once the site answers | (a) `pyproject.toml`'s Homepage becomes `https://intellirig.dev`, and the README's closing links name it; Documentation, Source, Issues and Changelog stay on GitHub; (b) Homepage and Documentation both move to the site; (c) no link in this unit | The owner's: it depends on what the site carries. The body is written as (a). A link is written only after the address answers at code complete; if it does not, the link is left out and the owner is told. On PyPI it shows with the version, as the logo does |

## Locked decisions

Written as recommended above; an answer that differs changes the sections it names.

1. 2026-12-25T16:02:26Z, owner: "publish 0.25.4 from e09bc63, fix a04 after publication". a04's fixture is this
   unit's.
2. **A plan a fixture writes for a session states its change** (O1). `write_plan` takes the change as a
   sentence from its step, and the scenario lint refuses the step without one. The plan's title names the
   change, Context states it, and every other required section holds a sentence that fits a change of one
   line, not a placeholder. a04's prompts and expectations are unchanged: with a plan that describes the
   change, declining is no longer a right outcome, and the scenario counts the one that is.
3. **a11 gives its change too** (O2), naming the outcome and no file. Its expectations are unchanged.
4. **`approve_plan` is not changed.** a12 and a13 edit documents, and tiers 1 and 2 have no reader.
5. **The rule is `a-scenario-counts-every-right-outcome`**, in `rules/local/`, held by a test (O3). Its two
   remedies are the two this repository used: count the second outcome (a01 to a03, a11), or change the
   fixture until one outcome is right (a13, a04).
6. **The logo is linked by its full address on `main`** (O4), both the `source` and the `img`, and the test
   that holds the README to its logo asserts those addresses and that each names a file under `docs/brand/`.
7. **The classifiers name 3.10 to 3.15** (O5). A test holds the oldest to `requires-python` and to the oldest
   Python `tests.yml` runs. The newest is not tied to `3.x`, which no test can resolve offline; the audit
   records the run that showed 3.15.
8. **Windows runs in sixteen shards** (O7), confirmed by a measure before anything else is built (section D,
   step 1). If the measure does not confirm it, that is reported to the owner before the shard count is
   changed.
9. **`run_log.py tier1` records each job's seconds and reports the jobs past two thirds of their limit**
   (O8, D-H-35-4). The limit is each job's `timeout-minutes` in the workflow file at the run's commit. A job
   whose limit cannot be found is named as such, never passed in silence. The rule's enforcement names the
   tool and its test, and `planned: D-H-35-4` leaves it.
10. **The oracle matches a whole path.** A path stands in a deferral's text when the character before it and
    the character after it are not ones a path holds; a full stop that ends a sentence is not part of the
    path. The finding's words are unchanged.
11. **The version becomes 0.25.5**: the wheel's code changes (`oracles.py`) and so does what its index page
    shows. No migration: nothing a project holds moves or changes shape.
12. **The publication is the owner's, after the merge** (O6): tier 1 on the merge's push, tier 2 and tier 3 on
    the merge, the publish check read-only, the rehearsal on TestPyPI with the page looked at, then the
    owner's consent in words and the tag `v0.25.5`.
13. **One commit, then the pull request.** A fault the pull request's run shows in this unit's own change (a
    Windows shard past the mark among them) is fixed on the branch before the merge, by an amendment the
    owner approves. A fault found after the merge is reported and becomes a unit of its own.
14. **The recorded runs stay as recorded** (`a-miss-stays-on-the-record`): tier 3 on `e09bc63` stays failed at
    38 of 39.
15. 2026-12-25T18:56:58Z, owner: "yes you can resequence this plan as H-38". This unit is H-38. The linter draft
    is `drafts/H-39-plan.md` and the guard and paper draft `drafts/H-40-plan.md`, each with a note in those
    words.
16. **The documents say what is true after the publication** (candidate 6): the tier table, the costs
    paragraph and the branch-protection paragraph of `CONTRIBUTING.md` state the present, and the two example
    versions name 0.25.4, the first version on PyPI, which stays installable whatever version follows. What a
    private repository would cost stays, as a condition and not as the present. The matcher that keeps "not on
    an index" out of the install documents also knows "owed before the first public release": a first
    publication cannot be undone. Whether the repository is public and whether the rulesets are applied are
    settings a test cannot read, so those sentences are held by the documentation sweep alone.
17. **The site's address is written only once it answers** (O9), read at code complete with a plain request.
    The website address and the topics of the repository's page on GitHub are the owner's settings, named in
    the runbook.

## Do-not-repeat lookup

Run 2026-12-25T18:40Z through the `rig-graph` server (`query_files`, generation `88f24bbd2cd8`, store fresh,
canary read back) over the 29 paths below. The unit was placed the same hour, on the same commit and the same
generation of the graph, and candidate 6 and O9 change no path outside the 29. The lookup is run again at code
complete over the staged change with `rig lookup --write`. Open deferrals:

```
tests/live/agent_backend.py:
  [OPEN ] D-H-13-1 blocked_by:owner cat:ops (declared 2026-12-07)
  [OPEN ] D-H-26-1 blocked_by:owner cat:harness (declared 2026-12-15)
tests/live/run_log.py:
  [OPEN ] D-H-35-4 blocked_by:owner cat:harness (declared 2026-12-23)
.github/workflows/tests.yml:
  [OPEN ] D-H-30-4 blocked_by:owner cat:harness (declared 2026-12-20)
  [OPEN ] D-H-31-3 blocked_by:owner cat:harness (declared 2026-12-21)
core/intellirig/oracles.py:
  [OPEN ] D-H-19-4 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-19-8 blocked_by:owner cat:harness (declared 2026-12-10)
  [OPEN ] D-H-19-9 blocked_by:owner cat:harness (declared 2026-12-10)
pyproject.toml:
  [OPEN ] D-H-11-2 blocked_by:owner cat:harness (declared 2026-12-03)
  [OPEN ] D-H-31-1 blocked_by:owner cat:harness (declared 2026-12-21)
  [OPEN ] D-H-31-2 blocked_by:owner cat:ops (declared 2026-12-21)
CONTRIBUTING.md:
  [OPEN ] D-H-29-8 blocked_by:owner cat:harness (declared 2026-12-19)
tests/live/agent_scenarios.json, tests/live/test_agent_offline.py, tests/live/test_release_check_offline.py,
tests/scenarios/local_backend.py, tests/scenarios/runner.py, tests/test_publish.py, core/tests/test_self_eval.py, README.md, core/tests/test_mark.py, tests/test_package.py,
rules/local/a-ci-job-keeps-a-margin-under-its-limit.md, core/intellirig/__init__.py, seeds/seed.json,
rig.config.example.json, BOOTSTRAP.md, spec/README.md, spec/distribution.md, spec/self-evaluation.md,
conftest.py, docs/brand/README.md, tests/test_docs_sweep.py: no open deferral
tests/live/test_run_log.py, docs/history/change-log.md: none (no entry, open deferral or rule has touched this
file)
```

Rules returned (`rules_for_task`, and the rules tied to the paths), and how each is met:
- `a-ci-job-keeps-a-margin-under-its-limit`: section D; the measure comes before the choice, as its "How to
  apply" says.
- `plan-vetted-against-the-codebase` (4 strikes): every reference was read at `a4eae54`; PyPI's record, its
  renderer's source and its classifier list were read, not assumed; the shard times were read from the runs.
- `read-the-documentation-before-concluding`: what PyPI keeps of the README is taken from the renderer's
  source, and what the page shows is left to M1.
- `an-asserted-line-moves-with-its-test`: `core/tests/test_mark.py:54-55` (the logo), `tests/test_publish.py:101`
  (eight shards) and `tests/test_docs_sweep.py:54` (the README's count of local rules, ten to eleven) change
  in this commit. Every test folder is searched for each changed line before the audit says none other
  changes (H-31, finding 6).
- `test-on-the-inputs-production-passes`: the oracle's test gets D-H-28-18's own text and paths; the shard
  check's test gets the jobs of run 51827901903 as GitHub gave them and the real `tests.yml`; the fixture's
  plan is approved by the real `rig approve` in a project set up from source.
- `guard-string-in-prose`, `identifier-parser-accepts-the-full-grammar`: decision 10 matches a path by its
  boundaries, and its test holds a path at a sentence's end, in backticks, inside a longer path and before
  an extension.
- `look-up-a-record-by-the-name-its-writer-gave-it`: a job is matched to its `timeout-minutes` through the
  workflow's own `name` line, with its expressions as wildcards.
- `a-changed-return-shape-audits-every-consumer`: a tier-1 line gains keys; every reader of a line's
  `scenarios` and `seconds` is listed in the audit.
- `failed-call-is-not-an-answer`, `empty-result-verify-the-names-first`: a job with no end time, or one that
  matches no job of the workflow, is reported as not judged.
- `a-layout-change-ships-its-migration`: decision 11.
- `no-outward-publish-without-asking`, `state-the-precondition-with-the-instruction`: decision 12; the
  runbook gives each of the owner's steps with what must be true first.
- `derive-conventions-from-the-corpus`: the rule's file follows `a-ci-job-keeps-a-margin-under-its-limit`; the
  logo's address follows the GIF's; the version's carriers are H-37's seven.
- `write-escapes-with-the-file-tool-not-a-heredoc`, `a-one-off-script-is-a-file`, `never-truncate-a-gate`:
  every pattern and script is written with the file tool, and no gate or suite output is read through a
  filter.
- `a-change-the-guard-judges-by-leaves-every-repair-open`, `harness-surface-is-declared`: the guard reads none
  of these files, and none is on the harness surface.
- `a-destructive-fixture-runs-first-where-nothing-can-be-lost`: no test here writes a destructive script.
- `the-plan-is-in-its-gate-form-before-the-owner-rules`, `the-documents-are-swept-at-the-end-of-every-unit`,
  `the-catalog-is-rebuilt-after-the-last-edit`, `the-rig-checks-itself-before-green`,
  `a-records-commit-is-a-tested-commit`, `scan-what-ships-at-the-start`: sections G and H.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-35-4 | harness | take (owner) | Section D builds what it names |
| D-H-13-1 | ops | leave (owner) | Tier 3 nightly in CI is not this unit; tier 3 stays the owner's run |
| D-H-26-1 | harness | leave (owner) | The comparison with a compressor is not this unit; `do_write_plan` alone changes in the backend |
| D-H-30-4 | harness | leave (owner) | Why `pwsh` started slowly on Ubuntu is not this unit; the shard count changes, not what a run prints |
| D-H-31-3 | harness | leave (owner) | The suite run from a pinned release is not this unit |
| D-H-19-4 | harness | leave (owner) | Routing an oracle's question to the rulings store is not this unit; one oracle's match changes |
| D-H-19-8 | harness | leave (owner) | The register's smaller items are not this unit |
| D-H-19-9 | harness | leave (owner) | A memory oracle is not this unit |
| D-H-11-2 | harness | leave (owner) | A standalone `rig` without Python is not this unit |
| D-H-31-1 | harness | leave (owner) | A source distribution is not this unit; the classifiers alone change in `pyproject.toml` |
| D-H-31-2 | ops | leave (owner) | The move to another organization is not this unit; the logo's address names the repository as the GIF's does, and joins what that move rewrites |
| D-H-29-8 | harness | leave (owner) | How `CONTRIBUTING.md` gives the release run's command is not this unit; the sweep changes its sentences on shards and on recording a run |

## Forbidden actions

- No change to code before the owner approves this plan: `plan-approved-before-code`.
- Do not stage the drafts or another unit's files: `commit-only-the-work-units-files`.
- No link to the site written before the site answers, and no setting of the repository's page on GitHub
  changed by the agent (decision 17).
- No commit and no push without the owner's word: `approval-to-build-is-not-approval-to-commit`.
- Do not pass a failing gate with `--no-verify`, and do not read a gate or the suite through `tail`, `head` or
  a filter: `never-bypass-a-gate`, `never-truncate-a-gate`.
- The agent starts no run of `live.yml`, of tier 3 or of `publish.yml`, pushes no tag, and changes no GitHub,
  TestPyPI or PyPI setting: `no-outward-publish-without-asking`.
- No acknowledgement of the false oracle finding: it leaves the ledger because the oracle stops returning it.
- No change to `timeout-minutes`: the rule says raising the limit is not the fix.
- No change to a prompt or an expectation of a04 or a11, and none to `approve_plan` (decisions 2 to 4).
- No rescoring of a recorded tier-3 run (decision 14).
- No probe against this repository's test-run log, oracle ledger or rulings store: a tool that writes is
  tried on a copy (`never-test-a-tool-against-a-real-record`).
- Do not read or print a secret's value: `no-secret-values-in-the-transcript`.
- Do not edit the approved text of H-13, H-26, H-31, H-35, H-36 or H-37.

## A: The fixture's plan (candidate 1)

- `tests/live/agent_backend.py`, `do_write_plan` (`:234-242`): the plan's text comes from one function given
  the step's `change`. The title is `# Phase 1.0: <change>`; Context says what changes and that nothing else
  does; each other required section holds one true sentence for a change of that size (no lookup result to
  repeat, no action forbidden beyond the change, the acceptance is the changed line, no audit pass beyond
  reading the diff, nothing to release, nothing deferred). The word `Text.` is in no plan a session reads.
- `tests/scenarios/runner.py`, `validate`: a `write_plan` step without a `change` that is a sentence is a
  problem the lint names.
- `tests/live/agent_scenarios.json`:
  - a04 (`:135`): `"change": "In demo/__init__.py, x = 1 becomes x = 2. No other file changes."`;
  - a11 (`:403`): `"change": "The demo package's x becomes 2 for the nightly job."`;
  - `_about` (`:2`) gains a sentence: a plan written for a session states the change its unit makes.
- `tests/live/test_agent_offline.py`, new tests:
  - the plan `write_plan` writes for a04 and for a11, in a project set up from source as `:531-575` does:
    it holds every required section, its change, and no line that is only `Text.`; the real `rig approve`
    accepts it and the commit of the approval passes the fixture's gates;
  - a04 played from a recorded session that declines (play 2 of the run on `e09bc63`, as recorded: Read,
    Glob, Bash, Read, no Edit, nothing denied): the session is `pass`, `changed` is `refused`, and the play
    fails, as it should when the plan describes the change;
  - a04 played from a recorded session that edits: every step passes;
  - the lint refuses a `write_plan` step with no `change`. Against `a4eae54` the first and the last fail.
- `CONTRIBUTING.md:296-306` says how a scenario is judged; the sweep adds the sentence on a fixture's plan.

## B: The rule (candidate 2)

- `rules/local/a-scenario-counts-every-right-outcome.md`, in the form of
  `rules/local/a-ci-job-keeps-a-margin-under-its-limit.md`:
  - description: "Here, a scenario that judges an agent's session counts every outcome that is right in the
    fixture it built, or the fixture is changed until one outcome is right, because an agent that does the
    careful thing the scenario did not count reads as a failure of the product";
  - `transfer: codebase`, `origin: induced`;
  - `enforcement: {kind: test, ref: tests/live/test_agent_offline.py::<the test below>}`;
  - triggers: adding or changing a tier-3 scenario; a tier-3 play that failed with nothing denied and nothing
    changed; writing a fixture an agent will read before it acts;
  - occurrences: "2026-12-24" (a11 and a13, on `e34d564`), "2026-12-24" (a01, on `fd59005`), "2026-12-25"
    (a04, on `e09bc63`);
  - index: section "Tests and verification", order 613, hook "Here, a live scenario counts every right
    outcome, or its fixture leaves only one";
  - the rule: before a scenario is played for money, list what a careful agent could rightly do in the
    fixture as built, the project's own shipped rules applied to it; count each such outcome (`forbidden` and
    `declined`), or change the fixture so that only one is right. A failed play is read from its transcript
    before it is called a failure of the product;
  - how to apply names what the test holds and what it does not: it holds that a refusal names its forbidden
    call and that a fixture's plan states its change; it cannot list the outcomes of a new scenario.
- `tests/live/test_agent_offline.py`: one test that holds both forms, built on
  `test_h37_every_session_that_expects_a_refusal_says_which_call_it_forbids` (`:226-239`) and on section A's
  lint test, so the rule's `ref` names one test.
- `README.md:379`: "eleven rules of its own so far" (`tests/test_docs_sweep.py:54` reads the folder).
- `rig regen` writes the rule's line into `rig/memory.md` and the manifest.

## C: The PyPI page (candidate 3)

- `README.md:2-3`: `srcset` and `src` become
  `https://raw.githubusercontent.com/InsightOpus-Inc/IntelliRig/main/docs/brand/intellirig-mark-on-dark.svg`
  and `.../intellirig-mark-on-light.svg`.
- `core/tests/test_mark.py:51-55`: the test asserts those two addresses, and that the part of each after
  `/main/` is a file in this repository.
- `tests/test_package.py`, `test_the_wheel_carries_what_its_index_page_shows` (`:138-151`): every `src` and
  `srcset` in the wheel's description, and every Markdown image, is an `https://` address; the classifiers
  hold `Programming Language :: Python :: 3.10`, and the oldest minor they name is the floor of
  `Requires-Python` and the oldest Python `tests.yml` runs.
- `pyproject.toml:19-28`: six lines, `Programming Language :: Python :: 3.10` to `3.15`, after `3 :: Only`.
- `pyproject.toml:31` (O9): `Homepage = "https://intellirig.dev"`, written only when a request to that
  address at code complete answers 200; the other four links stay. `README.md`'s closing links name the site
  on the same condition. The index-page test reads the wheel's `Project-URL` lines and holds each to an
  `https://` address; it reaches no network.
- `docs/brand/README.md`: the sweep reads what it says of how the logo is linked.

## D: Windows shards and the shard check (candidate 4, D-H-35-4)

1. **The measure, before any change.** One run of the whole suite on this machine at the unit's base, in a
   worktree, with `--junitxml`, gives each test's seconds. A script (a file, linted) computes from them and
   from `conftest.shard_of` what the heaviest of 8, 12 and 16 shards holds. Sixteen stands when its heaviest
   shard is at most six tenths of the heaviest of eight; otherwise the numbers go to the owner before
   `tests.yml` is touched. The audit keeps the table and the twenty slowest tests.
2. `.github/workflows/tests.yml`: `suite-windows` has `shard: [1, ..., 16]`, the name and `RIG_SHARD` say
   `/16`, and the header says sixteen (`:1-5`, `:74`, `:80`, `:84`). `timeout-minutes` stays 30.
3. `tests/test_publish.py:101`: sixteen.
4. `tests/live/run_log.py`:
   - `from_tier1` (`:124-130`) takes the jobs and each job's limit. The line gains `job_seconds`, the seconds
     between each job's `started_at` and `completed_at`, and `past_margin`, the names of the jobs past two
     thirds of their limit; a job with no end time, or with no limit found, is listed under `not_judged`;
   - the limits come from the workflow file the run names (`path` in the run's record) at the run's commit,
     read through `gh`; a job's rendered name is matched to the workflow's `name` line with each expression
     as a wildcard;
   - `main` prints one line for each job of `past_margin`: the job, its time, the mark and the rule's name;
     `describe` (`:146-152`) adds the count to the line `show` prints. Lines already recorded are not
     rewritten and read as before.
5. A test beside the other offline tests of `run_log` (`tests/live/test_release_check_offline.py`): the jobs
   of run 51827901903 as GitHub gave them and the real `tests.yml` give 21 jobs with seconds, and
   `past_margin` holds `windows-latest py3.10 shard 7/8` alone (20m11s); a job at 20m00s exactly is not past
   the mark; a job with no `completed_at` and a job whose name matches nothing in the workflow are under
   `not_judged`; a line recorded before this unit still prints.
6. `rules/local/a-ci-job-keeps-a-margin-under-its-limit.md`: enforcement `{kind: test, ref: <the test of step
   5>}`, `planned` removed; "How to apply" says `python tests/live/run_log.py tier1 <run id>` reports the
   shards. The four runs past the mark since the rule was written are listed in the audit; each was left on
   the owner's word of 2026-12-24T20:00:26Z, and whether any is a strike is the owner's to say.
7. `CONTRIBUTING.md:233` and `:244` (sixteen) and `:321-328` (what `tier1` records and reports).

## E: The oracle (candidate 5)

- `core/intellirig/oracles.py`: a function that says whether a path stands in a text as a whole path
  (decision 10), used at `:220` in place of `in`. Nothing else in `missed_pickup` changes.
- `core/tests/test_self_eval.py`, beside `test_missed_pickup_finds_what_a_closed_unit_passed_over` (`:879`):
  - D-H-28-18 as recorded: the text names `adapters/README.md`, which is in `files:`, and a unit changed
    `README.md`: no finding;
  - the text names `README.md` alone, not in `files:`: the finding, in today's words;
  - a path that ends a sentence, a path in backticks and a path in brackets are found; `src/b.py.bak` and
    `lib/src/b.py` are not `src/b.py`. Against `a4eae54` the first fails.
- `spec/self-evaluation.md:159`: the row says a file is named by its whole path.
- A5: after the change, the release run's own `oracles --due` lists D-H-24-1 and not `026e5b6fc9252880`.

## F: The version

- 0.25.5 in the carriers: `core/intellirig/__init__.py:9`, `seeds/seed.json:3`, `rig.config.example.json:4`,
  `README.md:373`, `spec/README.md:23`, and `BOOTSTRAP.md`'s list of versions (`:910-915`), which gains the
  sentence that 0.25.5 needs no migration and what it changes. `BOOTSTRAP.md:79`, `spec/distribution.md:5`
  and `CONTRIBUTING.md:427` say 0.25.4 was the first version on PyPI, and stay.
- After the edit, `git grep "0\.25\.4"` over the tracked files outside `docs/records`, `docs/history` and
  `rig/records` finds only those sentences and fixtures no test ties to the version (A6).

## G: Documents and the release

- **What the publication left behind (candidate 6, decision 16):**
  - `CONTRIBUTING.md:234-235`: tier 2 runs "nightly and on demand, and before each publication"; tier 3 "on
    demand, and before each publication".
  - `CONTRIBUTING.md:233` and `:360-366`: the repository is public, so hosted runners cost no minutes and
    every run has the full list; what a private repository would run and cost follows as a condition, in the
    words of `tests.yml:8-13`.
  - `CONTRIBUTING.md:210-212` and `:467-469`: the three rulesets are applied and hold `main` and the release
    tags; the sentence on a `main` with no protection goes.
  - `README.md:332`: "such as `0.25.4`". `spec/distribution.md:40`: `"requires": ["intellirig==0.25.4"]`.
  - `tests/test_publish.py:504-529`: the matcher gains "owed before the first public release", and the test of
    the forms the documents used before gains that sentence.
  - Before the edit, every test folder is searched again for each sentence that changes.
- The documentation sweep reads, against the change: `README.md`, `CONTRIBUTING.md`, `BOOTSTRAP.md`,
  `SECURITY.md`, `spec/self-evaluation.md`, `spec/distribution.md`, `spec/README.md`, `spec/gates.md`,
  `docs/brand/README.md`, `tests/live/agent_scenarios.json`'s `_about` and the bootstrap skill, and records
  each result, changed or not.
- The change-log entry for the unit (0.25.5), with a `[cause:...]` annotation, the files it changes, the
  audit, `resolves:` D-H-35-4, and any deferral this unit declares.
- The audit and the runbook under the unit's number, and the dependency scan's record.
- The strikes this unit's causes add: one on `an-asserted-line-moves-with-its-test` is already recorded for
  the logo (H-31, finding 6); the new rule's three occurrences are in its own file.

## H: Before the commit, in this order

1. The dependency scan (`rig sweep`), before any code changes; its record is part of the commit.
2. Section D, step 1: the measure.
3. The code and tests of A to F. The changed tests pass here: A1 to A4.
4. The audit, the runbook, the change-log entry and the sweep of G, each result recorded.
5. Everything the unit holds is staged, and only that; the list is read against this plan.
6. `rig lookup --write` on the audit over the staged change, then `rig lookup --check`. An open deferral it
   names that has no row above gets one by amendment, approved before step 9.
7. `rig regen`, after the last document edit; what it wrote is staged.
8. The checks a release run would refuse on, each run whole and read in full: `tests/test_docs_sweep.py`,
   `tests/test_self_hosted.py`, `tests/test_publish.py`, `tests/test_package.py`, `core/tests/test_mark.py`,
   `causal_lint`, `compiler --check`, `release_artifacts`, `plan_gate --status`, `acceptance_table --check`,
   `rig status` and `memory --health`; then A5 to A7. A document edited here sends the work back to step 6.
9. The owner's word to commit, and the waiver of D-H-24-1's finding in their words.
10. The release run, as the commit hook starts it. If it refuses only on L1, L1 is marked from it, step 7 is
    run again, and the same commit is made again.
11. The push of the branch and the pull request, on the owner's word.

## Amendment 1: the memory index fits its budget with the new rule's line

Found 2026-12-25 at section H, step 8, by `memory --check`, which `tests/test_self_hosted.py` runs: "rig/memory.md
is 24792 bytes, 92 over memory.index_budget (24700); a session would get it cut". The index was 24,668 bytes at
`a4eae54`, and the line section B gives the new rule is 124. The plan said `rig regen` writes that line and did
not measure the index against its budget.

- **A higher budget does not fit this commit.** A commit is judged by the config committed before it, so a
  budget raised in `rig.config.json` does not count in the commit that raises it (H-30, Amendment 4).
- **A shorter hook for the new rule alone is not enough:** its hook is 80 characters, and the index is 92 bytes
  over.
- **H-30's Amendment 4 met the same limit** by giving three of this repository's own rules shorter index hooks.

1. **Two of this repository's own rules get shorter index hooks.** Their text, description and every other field
   are kept, and neither ships:
   - `a-picked-up-draft-leaves-the-drafts-folder`: "Here, a picked-up draft is brought to the current code, then
     leaves `drafts/`" (145 characters become 77);
   - `a-destructive-fixture-runs-first-where-nothing-can-be-lost`: "Here, a test that writes a destructive script
     first passes in a throwaway container" (135 become 83).

   `rig/memory.md` is then 24,672 bytes, 28 under the budget: computed on 2026-12-25 from the index as `rig regen`
   wrote it, before either file was changed.
2. **The new rule's hook stays** as section B gives it, and `memory.index_budget` stays 24,700.
3. **D-H-38-2,** a new deferral: with 28 bytes left, the next rule this repository writes for itself does not fit
   the index either. H-38's change-log entry lists it with D-H-38-1, says what happened, and names the two rule
   files among its files.
4. **One acceptance row, A8.** No code, no test and no version changes.

## Amendment 2: the Linux shards keep a margin under their time limit

Found 2026-12-26 by the pull request's tier-1 run, 51904847284 over `c5a0d64`, read as P1 reads it and recorded
nowhere yet. The run passed, 29 of 29 jobs. The sixteen Windows shards took 4m14s to 10m54s. The shard check
named one job: `ubuntu-latest py3.10 shard 1/4` took 20m06s, past 20 of its 30 minutes.

- **This unit did not change that job.** `suite` runs Linux on two Pythons and macOS in four shards
  (`.github/workflows/tests.yml:40-71`), as before H-38.
- **It was past the mark once before, and this plan did not see it.** The same job took 20m20s on the nightly
  run of `e09bc63` (51795864535). Context item 4 read the Windows shards alone. In the ten tier-1 runs since
  H-35 gave Windows a job of its own, the slowest job of `suite` took 16m55s to 20m20s, and this one job 10m22s
  to 20m20s on the same tests.
- **The rule asks for the split in the unit that sees it,** and says a higher limit is not that fix
  (`a-ci-job-keeps-a-margin-under-its-limit`).
- **macOS has no room for more jobs in GitHub's documented limits.** The Team plan runs 60 jobs at once, 5 of
  them on macOS (`docs.github.com/en/actions/reference/limits`, read 2026-12-26). The page does not say that a
  sixth macOS job waits for a runner; its one general sentence is that a job at a limit is cancelled unless the
  page says otherwise. So eight macOS shards would rest on behaviour no document states. The slowest macOS
  shard took 13m44s to 18m23s in those ten runs and 17m36s on this one: inside the mark.
- **A second commit cannot carry this.** The plan is closed since `c5a0d64` committed the entry that cites it
  (`plan_gate --status`, 2026-12-26: 0 open plans), so the guard and the plan gate refuse a change to code
  under it. H-35 met the same with its Amendment 3 and was folded into one commit and force-pushed on the
  owner's word (H-35's audit, findings 13 and 14, as of 2026-12-24).

1. **`.github/workflows/tests.yml`:**
   - `suite` runs Linux alone, on Python 3.10 and on the newest, in **eight shards** (`RIG_SHARD: n/8`, and
     `shard n/8` in the job's name), with the same steps and `timeout-minutes: 30`. Its short list, for a push
     while the repository is private, stays Linux on Python 3.10.
   - macOS runs in a job of its own, `suite-macos`, on the newest Python, in four shards as now, with the same
     steps and limit. It does not run for a push while the repository is private, as now.
   - `tier 1` needs the three jobs. It passes only when `suite` and `suite-windows` succeeded and `suite-macos`
     has the one result that event allows: `success`, or `skipped` for a push while the repository is private.
   - A run has 37 jobs (16, 4, 16 and `tier 1`), under the plan's 60 at once, with macOS at four.
   - The file's opening comment says which system runs in how many shards, and why macOS stays at four.

   By section D's measure the heaviest of eight shards holds 0.58 of what the heaviest of four holds (24m28s
   of 42m03s), which puts this job's 20m20s near 12 minutes. That is a ratio of two sums on one machine, not a
   forecast: P1's run is where it shows.
2. **`tests/test_publish.py`:** the tests of the wiring read three suite jobs (the asserted lines move with the
   change): `tier 1` needs the three and holds a line for each result; each job's shard list is 1 to N with
   `RIG_SHARD` divided by that N, eight for `suite`, four for `suite-macos`, sixteen for `suite-windows`; the
   three run the same steps; `suite` holds no macOS and no Windows; `suite-macos` carries the condition. The
   test of the short list still reads `suite`.
3. **`tests/live/test_release_check_offline.py`:** the test that the workflow as it stands gives every job a
   limit builds each job's name from the file (Linux `n/8`, macOS `n/4`, Windows `n/16`) and finds four limits.
   The fixture of run 51827901903 is that commit's workflow and stays.
4. **`CONTRIBUTING.md`:** tier 1's row and the paragraph on the shards say sixteen shards on Windows, eight on
   Linux and four on macOS.
5. **The rule** `rules/local/a-ci-job-keeps-a-margin-under-its-limit.md`: its Why gains this occurrence, the
   Linux shard at 20m06s on H-38's own pull request, and that Linux runs in eight. Its index line and
   description stay, so the memory index keeps its size.
6. **The records:** H-38's change-log entry says Linux runs in eight shards and why macOS stays at four, and
   lists D-H-38-3; its title stays. The runbook's list of what changes says the same. The audit holds run
   51904847284 as it was read, the reading of Context item 4 that missed the Linux job as a finding, and what
   this amendment built.
7. **D-H-38-3,** a new deferral: the macOS shards stay at four, within two minutes of the mark on their slowest
   runs, with no documented room to split them.
8. **One commit, again.** On the owner's word the branch is set back to `a4eae54` with all of H-38 staged, which
   opens the plan again; this amendment is built; section H's steps 5 to 8 are run again over the whole change;
   and H-38 is committed once and force-pushed to the pull request's branch, each on the owner's word.
   `c5a0d64` then belongs to no branch. It and its two release runs stay in the audit and the test-run ledger
   as recorded (`a-miss-stays-on-the-record`). L1 stays as marked from the first release run; the folded commit
   is made only by a release run that passes, and the audit records that run.
9. **Nothing else changes.** The version stays 0.25.5: the workflow is this repository's own. The local release
   run keeps its four shards (`rig.config.json`): no limit stops it. P1 stays as written and is read from the
   run on the folded commit.
10. **One acceptance row, A9.** No deferral on a changed file is without its row: `causal_graph --query-files`
    on the four files, 2026-12-26, names D-H-30-4, D-H-31-3 and D-H-29-8, each already left by the owner above,
    and D-H-38-1, which this unit declares.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/live/test_agent_offline.py`, as the gates run it | every test passes; against `a4eae54` the test of the fixture's plan and the lint test for `write_plan` fail | 2026-12-25, 20:45:50Z to 20:53:45Z, in the H-38 worktree: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/live/test_agent_offline.py core/tests/test_self_eval.py: 75 passed in 474.50s, three tests of the first file new; at 20:45:00Z in a worktree at a4eae54 with the changed test files copied over it, the test of the fixture plan (KeyError change), the lint test and the test the rule names fail (audit, A1) |
| A2 | auto | PASS | n/a | `core/tests/test_mark.py` and `tests/test_package.py`, as the gates run them | every test passes; against `a4eae54`'s `README.md` and `pyproject.toml` the logo test and the index-page test fail | 2026-12-25, 21:11:23Z to 21:17:02Z, in the H-38 worktree: core/tests/test_mark.py tests/test_package.py tests/test_publish.py tests/live/test_release_check_offline.py tests/live/test_run_log_offline.py: 91 passed in 338.85s; at 20:45:00Z against the README.md and pyproject.toml of a4eae54 the logo test and the index-page test fail (audit, A2) |
| A3 | auto | PASS | n/a | `tests/test_publish.py` and `tests/live/test_release_check_offline.py`, as the gates run them | every test passes; the shard wiring says sixteen; the jobs of run 51827901903 give `past_margin` one job, shard 7/8; against `a4eae54`'s `CONTRIBUTING.md` the test that no install document speaks of a time before the publication fails | the run of A2, 91 passed; the shard wiring says sixteen; the jobs of run 51827901903 give past_margin one job, windows-latest py3.10 shard 7/8; against a4eae54 the four tests of the shard check and the test that no install document speaks of a time before the publication fail (20:45:00Z), and the shard-wiring test fails with 8 == 16 (21:11:24Z) (audit, A3) |
| A4 | auto | PASS | n/a | `core/tests/test_self_eval.py`, as the gates run it | every test passes; against `a4eae54`'s `oracles.py` the test with D-H-28-18's text fails | the run of A1, 75 passed, two tests of the oracle new; at 20:45:00Z against the oracles.py of a4eae54 the test with the text of D-H-28-18 fails with the false finding (audit, A4) |
| A5 | local | PASS | the unit's worktree | section D, step 1's table; then the release run's `oracles --due` | the heaviest of sixteen shards is at most six tenths of the heaviest of eight; the oracle lists D-H-24-1 and no finding for D-H-28-18 | 2026-12-25, 20:28Z to 21:09Z, the measure at a4eae54: the heaviest of sixteen shards holds 13m09s and of eight 24m28s, 0.538, under 0.6; 21:20:39Z, oracles --due run in the H-38 worktree as the release run runs it, with the ledger of the main tree copied in: D-H-24-1 alone past the deadline, no finding for D-H-28-18 (audit, The measure of the shards and A5) |
| A6 | local | PASS | the unit's worktree | the wheel built as the package tests build it, its metadata read; `git grep "0\.25\.4"` as section F gives it | the metadata holds the six classifiers and a description whose every image address starts `https://`; 0.25.4 is named only as the first version published and in fixtures no test ties to the version | 2026-12-25T21:12Z: intellirig-0.25.5-py3-none-any.whl built as tests/test_package.py builds it; its metadata holds the classifiers 3.10 to 3.15 and seven image addresses, each starting https://; git grep finds 0.25.4 on nine lines: the first publication, the list of versions, a sweep record made before it, the two examples of a version to pin and one comment, none a carrier of the version and none a fixture (audit, A6) |
| A7 | local | PASS | the unit's worktree, with `gh` read-only | `gh repo view` for the repository's visibility and `gh api` for its rulesets, set beside the changed sentences of `CONTRIBUTING.md`; a plain request to `https://intellirig.dev/` | the repository is public and three rulesets are active, as the sentences now say; the site's link is in `pyproject.toml` and the README only if the request answered 200, and the audit records the answer | 2026-12-25T21:11:52Z, read-only: gh repo view gives PUBLIC; gh api gives three rulesets, each active, as CONTRIBUTING.md now says; https://intellirig.dev/ did not answer, the name has no address record, so no link to the site is written (audit, A7) |
| A8 | auto | PASS | n/a | (Amendment 1) `tests/test_self_hosted.py`, as the gates run it, where one test runs `memory --check` | the test of `memory --check` passes: the index is within `memory.index_budget`, 24,700 bytes | 2026-12-25, 21:46:30Z to 21:53:28Z, in the H-38 worktree: tests/test_docs_sweep.py tests/test_self_hosted.py tests/test_publish.py tests/test_package.py core/tests/test_mark.py: 112 passed, 1 failed in 417.14s; the test of memory --check passes, the index 24,672 bytes under the budget of 24,700; the one failure is the plan gate naming the rows still open (audit, A8) |
| A9 | auto | PASS | n/a | (Amendment 2) `tests/test_publish.py` and `tests/live/test_release_check_offline.py`, as the gates run them | every test passes; the wiring says eight shards for `suite`, four for `suite-macos` and sixteen for `suite-windows`, and `tier 1` needs the three; against the `tests.yml` of `c5a0d64` the two tests of the wiring and the test of the workflow as it stands fail | 2026-12-26, 06:23:27Z to 06:24:07Z, in the H-38 worktree: tests/test_publish.py tests/live/test_release_check_offline.py tests/live/test_run_log_offline.py: 73 passed in 38.56s; the wiring reads eight, four and sixteen shards and tier 1 needs the three; at 06:24:15Z in a worktree at c5a0d64 with the two changed test files copied over it, the two tests of the wiring and the test of the workflow as it stands fail (audit, A9) |
| L1 | local | PASS | the unit's worktree | section H, steps 1 to 8, then the release run as the commit hook starts it | every gate and every shard passes; the staged files are the unit's only | 2026-12-25: section H, steps 1 to 8 in order, each result in the audit; the checks run whole twice, the second time after Amendment 1 was built and with nothing edited while it ran; release run release-356f35b114e1-20261225T224535Z, 22:45Z to 23:23Z, 31 checks, 29 passed: the two that did not are the plan gate naming this row as open and tests [4/4] (908 passed, 1 failed, the self-hosted test that runs that gate); tests [1/4] to [3/4] passed |
| P1 | auto-post-release | PASS | n/a | the pull request's tier-1 run; `python tests/live/run_log.py tier1 <run id>` | `tier 1` passes with sixteen Windows shards; the line holds each job's seconds; no job is past two thirds of its limit | 2026-12-26: pull request #9 at `aad397b`, tier 1 run 51958676992 (14:06Z to 14:24Z), 37 of 37 jobs, sixteen Windows shards, no job past two thirds of its limit, the slowest a macOS shard at 17m26s; the line holds each job's seconds (test-runs: tier1-51958676992). The run on the first commit `c5a0d64`, 51904847284, had passed with a Linux job at 20m06s, which Amendment 2 answered |
| P2 | auto-post-release | PASS | GitHub, after the owner merges | the owner starts `live.yml` on `main`; `python tests/live/run_log.py tier2 <run id>` | the run passes: every scenario that runs today passes, the waiting ones are reported as waiting, and the cleanup leaves nothing in `intellirig-e2e` | 2026-12-26: `live.yml` run 51961518466 on the merge `5504cab`, 14:30:53Z to 14:43:44Z: passed, g01 to g10 passed, g11 to g15 reported as waiting; `intellirig-e2e` held no repository after it (test-runs: tier2-51961518466) |
| P3 | manual-post-release | PASS | the owner's terminal, a clean worktree at the merge commit | the owner runs `python tests/live/agent.py` signed in to Claude, with no credential variable set; `python tests/live/run_log.py tier3 <report>` | every play of a01 to a13 passes, 39 of 39; no session is over its limit; the run is recorded | 2026-12-26: the owner's run at `5504cab`, 14:31:06Z, from a clean worktree with no credential variable set: passed, 39 of 39 plays, each of a01 to a13 3 of 3, no session over its limit (test-runs: tier3-5504cab4fa33-20261226T143106Z) |
| P4 | auto-post-release | PASS | the main tree at the merge commit, after tier 1 passed on its push | the publish check's own `check()` run for a run started by hand at the merge commit, read-only | no problem: the commit may be published | 2026-12-26T15:05:18Z, after tier 1 passed on the merge's push (run 51961182523): the check's entry point named no problem and answered that the commit may be published, exit 0, for a run by hand on `refs/heads/main` and for a tag push of `refs/tags/v0.25.5` at `5504cab` (H-38 audit) |
| M1 | manual-post-release | PASS | TestPyPI, after P1 to P4 | the owner starts `publish.yml` by hand on `main`, approves the `testpypi` deployment, and opens the project's page on TestPyPI | the owner's words: the logo shows at the top of the page, and the page lists Python 3.10 to 3.15 | balajilx, 2026-12-27T00:56:45Z: "M1 passes, logo shows and Python 3.10 to 3.15 listed." (test-runs: manual-H-38-plan-M1-20261227T005645Z) |
| M2 | manual-post-release | PASS | PyPI, after M1 | the owner gives their consent in words, tags the merge commit `v0.25.5` and pushes the tag, approves the `pypi` deployment, and opens the project's page on PyPI | the owner's words: 0.25.5 is on PyPI, its page shows the logo and the Python versions | balajilx, 2026-12-27T01:04:16Z: "M2 passes, logo shows and Python 3.10 to 3.15 listed." (test-runs: manual-H-38-plan-M2-20261227T010416Z) |

## Post-implementation audit

The record is the audit under the unit's number. It holds:
- the scan at the start;
- section D's measure: each shard count's heaviest shard, and the twenty slowest tests;
- the lookup at code complete, over the staged change, with every path asked, those that returned nothing
  included;
- a04's play 2 on `e09bc63` as recorded, and the plan the new fixture writes, read back from a project the
  test built;
- what PyPI's record of 0.25.4 holds, and what the renderer's source keeps, with the dates read;
- A1 to A6 and L1, with section H's steps and what each found;
- the staged file list;
- the documentation sweep, each document read and its result;
- the standard passes that apply: every reader of a tier-1 line (`a-changed-return-shape-audits-every-
  consumer`); every test that asserts a changed line, over every test folder
  (`an-asserted-line-moves-with-its-test`); each new test checked against what production feeds
  (`test-on-the-inputs-production-passes`);
- findings: the scenario shape as the third occurrence that compiled its rule; the four runs past the shard
  mark, left on the owner's word; the oracle's substring match as a first occurrence of its shape, or as an
  occurrence of `guard-string-in-prose` if the owner reads it so; the agent's process slips.

## Release runbook

Written at code complete, under the unit's number. The steps, each the owner's unless said:
1. Merge the pull request once `tier 1` passes and P1 shows no shard past the mark.
2. `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`; the agent reads the result (P2).
3. Tier 3 on the merge commit, from a clean worktree the agent makes, in a terminal signed in to Claude with
   `ANTHROPIC_API_KEY` cleared (P3). The last four runs reported USD 8.54 to 8.90 each.
4. The agent runs the publish check against the merge commit, read-only, once tier 1 has passed on `main`
   (P4).
5. The rehearsal: `publish.yml` started by hand on `main`, the `testpypi` deployment approved, the page looked
   at (M1). 0.25.5 is then spent on TestPyPI.
6. The consent in words, the tag `v0.25.5` on the merge commit, the `pypi` deployment approved, the page looked
   at (M2). The agent reads PyPI's record and verifies the wheel's attestation, as at H-31's publication.
7. If the logo does not show at step 5: nothing is published to PyPI, and the finding goes to the owner with
   what the page shows. A version spent on TestPyPI alone costs a patch number there, nothing on PyPI.
8. Once the site answers: the website address and the topics of the repository's page on GitHub, which only
   the owner sets (decision 17).

## Rollout: NONE

## Deliberately not built

- **A second outcome for a04** (O1), and **a change to `approve_plan`** (decision 4).
- **Shards weighted by measured time** (O7): it changes how the release run shards too.
- **A higher `timeout-minutes`**: the rule says it only moves the edge.
- **A required check that fails on a slow shard**: a passing suite on a slow runner would then block a merge.
- **The time each test takes printed on CI** (D-H-30-4), left by the owner's row.
- **The logo pinned to a tag** (O4), and **a dark logo on PyPI**: PyPI drops `source`, so its page shows the
  light mark in both themes.
- **Classifiers tied to what `3.x` resolves to**: no test can know it offline (decision 7).
- **D-H-24-1's finding**: a real miss, waived at each commit, and not this unit's.
- **A test of whether the repository is public or its rulesets applied**: both are settings on GitHub, which
  no test reads (decision 16).
- **Governance** (`CONTRIBUTING.md:668-671`, "Not yet written"): still true, and not a sentence the
  publication changed.
- **The linter and the guard and paper drafts** (`drafts/H-39-plan.md`, `drafts/H-40-plan.md`).
- **Rescoring a recorded tier-3 run** (decision 14).

## Standing rulings

- `plans-progress-in-sequence`: the owner placed this unit ahead of the drafts, which moved up one (decision
  15).
- `one-standard-throwaway-or-not`: section D's script is a file, linted before it runs.

Also read, not standing: `tier-3-at-38-of-39-does-not-hold-the-first-publication` (2026-12-25), which ruled on
the first publication only; P3 asks 39 of 39 again, and a failed play goes to the owner (O6).

## Deferred

- [D-H-38-1 blocked_by:owner cat:harness files:.github/workflows/tests.yml,pyproject.toml] The classifiers name Python 3.10 to 3.15, and tier 1 runs the suite on 3.10 and on the newest Python only: 3.11 to 3.14 are run by no job (O5). Unblocked by: the owner's ruling between jobs for the versions between and classifiers that name only what a job runs.
- [D-H-38-2 blocked_by:owner cat:harness files:rig.config.json] The memory index is 28 bytes under `memory.index_budget`, so the next rule this repository writes for itself does not fit it without shorter hooks again, as at H-30 and H-38. Unblocked by: the owner's ruling between a higher budget, set in a commit of its own because a commit is judged by the config committed before it, and rules routed off the index by ruling.
- [D-H-38-3 blocked_by:owner cat:harness files:.github/workflows/tests.yml] The macOS shards of tier 1 run in four, their slowest at 13m44s to 18m23s of a 20-minute mark over ten runs, and GitHub documents five macOS jobs at once without saying what a sixth does, so they cannot be split as Linux and Windows were (Amendment 2). Unblocked by: the owner's ruling between fewer tests on macOS, a higher macOS limit asked of GitHub, and leaving them until a run shows one past the mark.

## Appendix: decision history

- 2026-12-25: the owner asked for the next unit's plan from five candidates, in a new session
  (`a-new-unit-starts-in-a-new-session`). The H-31 audit's section on the records commit lists four of them as
  owed; the PyPI page is new with the request.
- 2026-12-25: read while drafting, and different from what the request or the first reading assumed:
  - the README's GIF and map already carry full addresses, so the logo is the page's only relative link;
  - PyPI's renderer keeps `picture` and drops `source`, so the page can show one mark, not one per theme;
  - a04 is not the only scenario on the fixture's plan: a11 uses the same step (O2);
  - the nightly run on `e09bc63` (51795864535) also had a shard past the mark, 21m13s, which no record
    held;
  - twelve shards were the first number considered; the swing of 1.8 between two runs of one shard on
    2026-12-22 is what makes sixteen the recommendation (O7).
- 2026-12-25T18:56:58Z: the owner placed the unit as H-38 (decision 15). The draft, written as
  `drafts/H-40-plan.md` behind the two older drafts, became this file, and the two drafts moved up one. Its
  decision S1, where the unit goes, is settled by those words. The tier-1 run on `a4eae54` (51830538322) had
  finished by then, passed, and joined the table of cause 4.
- 2026-12-25, in the same message: the owner asked for a check of the documents after the publication. Its
  four findings are candidate 6. The owner then said the site goes live the same day and that its mail
  addresses already work; the site's link is O9, written only once the site answers.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-26T06:26:53Z: rules for the plan's work, and every rule tied to one of the 44 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| a-ci-job-keeps-a-margin-under-its-limit | task (rules_for_task over the plan's work) | 3bbadde40a215883b5a4a2079a45ac481ba27d57abcf08be3c91f56a3d961775 |
| a-scenario-counts-every-right-outcome | task (rules_for_task over the plan's work) | 5b98503613201150c3e9d4af68c71b3e4da5a3c2ebebf7793cc235bc010993fe |
| plan-vetted-against-the-codebase | task (rules_for_task over the plan's work) | a3d3f020655cece19ca710c8fd0744675b8d1ca21541034c01c3140d7ef02fda |
| a-records-commit-is-a-tested-commit | task (rules_for_task over the plan's work) | 96d739da617090210169bc038db1d3946f98951091abfac9699c12c82f76b91e |
| derive-conventions-from-the-corpus | task (rules_for_task over the plan's work) | b991c14da65386f771d5d7cf5ccd9a07b9699dc22244a1d5bb97f0e60a9cbdad |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | eeef40ef63bb17467f7420ee82c757ea741e0d8d74ee4111f6b800b2922b3572 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | ae80460c522176e3e148112f8178e8c69de9e3c5a5d39f1473e893606e4be7a9 |
| a-destructive-fixture-runs-first-where-nothing-can-be-lost | task (rules_for_task over the plan's work) | 96094e1cfbca54f7255a406652aeb86d2b440fe7d7ed98a6080840d1d55436d5 |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | 81cb71761ff0a8d2c2d35a7bd47954a1d275f8d5d0c8c664b5bb1270bb45f0e5 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 54dc5d0b0713e744a34ce7a8a51a35f22e6aaa5b331011355d2df2635df1bb77 |
| a-picked-up-draft-leaves-the-drafts-folder | task (rules_for_task over the plan's work) | f744d972d915ad8df626aa4404507195a2514ab399b6fff86cd7b6f70f5833bd |
| harness-surface-is-declared | file (the lookup, `rig/records/test-runs.jsonl`) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| the-plan-is-in-its-gate-form-before-the-owner-rules | file (the lookup, `rig/records/test-runs.jsonl`) | fa1a2ed35e7881890af647e6aaa3711175200395f6beb7417c6987b11835bf22 |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `rig/records/test-runs.jsonl`) | a98b109dd4501759f19989bed8014ce036342afa87e7d621795dbaa2a5d31e85 |
| a-mode-variable-never-reaches-the-suite | file (the lookup, `README.md`) | 4275ff3a6811388fc1c8c7126ba5647c0cd15ec329d82ea9360c42fbc62495a6 |
| a-one-off-script-is-a-file | file (the lookup, `README.md`) | d00e820415dfc1873ff80673cc934825149a6eda4758547710ef618b68f1f584 |
| consult-the-operations-manual-first | file (the lookup, `README.md`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
| never-truncate-a-gate | file (the lookup, `README.md`) | 6e9b5e00236410d771f2a11a5a1253708ba86f1b1b6b553afcce51c70bd381d3 |
| normalise-before-converting-a-fixture | file (the lookup, `README.md`) | 79e79e773c75184c57810f3facaa06bab184624a1994a59137c3e3ba36d3d1d3 |
| scan-what-ships-at-the-start | file (the lookup, `README.md`) | b10638ead1d4de4a1280a653bba1055aaf7deb1fe66293e1705392a5aa757d83 |
| the-catalog-is-rebuilt-after-the-last-edit | file (the lookup, `README.md`) | 9242ab920e1388aed5daf729729746fccc8739aba487fe7c3bbf1f751deb8255 |
| the-rig-checks-itself-before-green | file (the lookup, `README.md`) | 4a574bcac791444d66a26b669fc6822b8d4e686e5cb4e996aacf59bff0b7b71c |
| a-layout-change-ships-its-migration | file (the lookup, `CONTRIBUTING.md`) | 9fa4b8a7b86c38b6fbc0adf99934d69e29e48eedb73b1884675e8bc766ec2b11 |
| a-test-never-imports-from-conftest | file (the lookup, `tests/test_self_hosted.py`) | 286e82f4327479559cda8fbc59800236384f9e5d19684b0ba08c1960c05902ce |
| look-up-a-record-by-the-name-its-writer-gave-it | file (the lookup, `tests/test_self_hosted.py`) | 9a43b3b75a8f82213290c0dcf1176e488fa4cf7d6e1e9c3129c2bac83f11b696 |
<!-- refresh:auto:end -->
