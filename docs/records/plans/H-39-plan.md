---
name: H-39-plan
approved:
  by: balajilx <balajilx@gmail.com>
  at: '2026-12-28T02:18:31Z'
  message: H-39 plan approved as written. go with recommendation on decision table items.
  fingerprint: d3ec046e69ec355816d47a49c5c920f9
  left:
  - D-H-10-2
  - D-H-10-7
  - D-H-11-2
  - D-H-16-1
  - D-H-19-10
  - D-H-19-4
  - D-H-20-3
  - D-H-20-6
  - D-H-20-7
  - D-H-20-9
  - D-H-22-3
  - D-H-24-1
  - D-H-24-2
  - D-H-25-5
  - D-H-27-5
  - D-H-28-10
  - D-H-28-2
  - D-H-28-7
  - D-H-29-2
  - D-H-29-8
  - D-H-31-1
  - D-H-31-2
  - D-H-35-1
  - D-H-35-3
  - D-H-38-1
  - D-H-4-3
  proposed: []
  acceptance:
    A1: 929260.a683c5.4e3aa0.760a4e
    A2: 929260.a683c5.3cde40.a50490
    A3: 929260.a683c5.0ee55b.aefb84
    A4: 929260.a683c5.65b0ef.41bc58
    A5: 929260.a683c5.0d39ad.ced145
    A6: 929260.a683c5.63fd44.2d38fc
    A7: 929260.a683c5.32fd9f.519972
    A8: 929260.a683c5.1e4a3c.774610
    A9: 929260.a683c5.836a52.3425c4
    L1: 25bf8e.9be530.d12ddc.88dcce
    L2: 25bf8e.8e4a5b.c6997d.13ba24
    L3: 25bf8e.9be530.73ce2a.613612
    P1: 7085ce.a683c5.82f2a0.c70979
    P2: 7085ce.a30d4e.b0679b.9063db
    P3: a823b9.eff8cc.0e7237.5b4f2e
    P4: 7085ce.3e1959.231798.3bf209
    M1: 36bde6.0607ce.ba9236.1d466c
    M2: a823b9.8c445e.22b5e9.aa70ce
    M3: a823b9.24d46c.cc3348.0c1e26
amendments:
  '1':
    by: balajilx <balajilx@gmail.com>
    at: '2026-12-28T14:24:26Z'
    message: Amendment 1 approved as written
    fingerprint: 8c32b434176b3c991be962c118230e93
    left:
    - D-H-10-2
    - D-H-10-7
    - D-H-11-2
    - D-H-16-1
    - D-H-19-10
    - D-H-19-4
    - D-H-20-3
    - D-H-20-6
    - D-H-20-7
    - D-H-20-9
    - D-H-22-3
    - D-H-24-1
    - D-H-24-2
    - D-H-25-5
    - D-H-27-5
    - D-H-28-10
    - D-H-28-2
    - D-H-28-7
    - D-H-29-2
    - D-H-29-8
    - D-H-31-1
    - D-H-31-2
    - D-H-35-1
    - D-H-35-3
    - D-H-38-1
    - D-H-4-3
    proposed: []
    acceptance:
      A1: 929260.a683c5.4e3aa0.760a4e
      A2: 929260.a683c5.3cde40.a50490
      A3: 929260.a683c5.0ee55b.aefb84
      A4: 929260.a683c5.65b0ef.41bc58
      A5: 929260.a683c5.0d39ad.ced145
      A6: 929260.a683c5.63fd44.2d38fc
      A7: 929260.a683c5.32fd9f.519972
      A8: 929260.a683c5.1e4a3c.774610
      A9: 929260.a683c5.836a52.3425c4
      A10: 929260.a683c5.81910d.155080
      L1: 25bf8e.9be530.d12ddc.88dcce
      L2: 25bf8e.8e4a5b.c6997d.13ba24
      L3: 25bf8e.9be530.73ce2a.613612
      P1: 7085ce.a683c5.82f2a0.c70979
      P2: 7085ce.a30d4e.b0679b.9063db
      P3: a823b9.eff8cc.0e7237.5b4f2e
      P4: 7085ce.3e1959.231798.3bf209
      M1: 36bde6.0607ce.ba9236.1d466c
      M2: a823b9.8c445e.22b5e9.aa70ce
      M3: a823b9.24d46c.cc3348.0c1e26
---
# H-39: A requirement whose program is missing is a requirement not met, a log entry can overturn another plan, the commit that sets the starting point holds what its hook adds, the story's bars stay inside their chart, a queued message is named wherever a person's words are proven, an update says what it replaces in the workflow and keeps what a project added to its surface, and the package names the site (0.25.6)

**Status: placed as H-39 by the owner on 2026-12-28 with all eight candidates (decisions 19 and 20), and not yet
approved. It was written that day (UTC) in a new session, at the owner's request for the next unit's plan from
five handoff documents of a downstream project and one fault the owner saw on the story page. Nine decisions
are still the owner's ("Decisions for the owner"). The body is written as recommended there, so approving it as
written accepts each recommendation; an answer that differs changes the sections it names before the approval.
Every file and line below was read at `ab70887` on 2026-12-28; what is reasoned and not run is marked so.**

## Deferrals taken: 1 (owner)

| id | cat | taken by | what changes | tested by | regression surface |
|---|---|---|---|---|---|
| D-H-29-6 | harness | owner | `surface.merge` unites at every depth, so `rig update` and `rig surface --merge` keep what a project's surface says of an agent's settings file (section G) | A8 | every caller of `surface.merge`: `rig init`, `rig update`, `rig surface --merge`, the personal surface; an entry IntelliRig stops shipping now stays until a migration takes it out |

D-H-29-6 (2026-12-19): `rig update` replaces what a project's surface says of an agent's settings file with the
adapter's fragment, though `surface.merge` says nothing is ever removed. Whether an update keeps what a project
added is the owner's to decide (O7).

## Context

`intellirig` 0.25.5 is on PyPI since 2026-12-27 (ruling `2026-12-27-publish-release`). `main` is at `ab70887`,
the merge of H-38's records commit. A downstream project that takes IntelliRig as a development requirement
sent five handoff documents, dated 2026-12-23 to 2026-12-26 and written against 0.25.1 to 0.25.4.

**What the five documents are, set beside this repository's record.**

| handoff | what it reports | where it stands here |
|---|---|---|
| 2026-12-23, a bootstrapped repository cannot push its history | the hook reads the checkout; no way to settle history made before a first push | Answered by H-35 (0.25.3). On record as `docs/records/handoff-2026-12-23-unpushed-history.md`. Its three side notes: PyPI (published, 0.25.4), a person's address in committed records (D-H-35-3, open), a workflow and a setup that install from two places (`rig verify` warns, H-35). **A duplicate: nothing new** |
| 2026-12-24, the sweep counts files git ignores | the copy kept as `drafts/sweep-handoff-as-received.md` | Answered by H-37 (0.25.4). On record as `docs/records/handoff-2026-12-24-sweep-reads-ignored-files.md`, with D-H-37-1 and D-H-37-2 open. **A duplicate: nothing new.** The copy is removed (decision 21) |
| 2026-12-23, product links | eleven numbered requests | Mixed: the table below |
| 2026-12-25, the sessions ledger | the hook adds the ledger to the one commit that may not hold it | **New.** Candidate 3 |
| 2026-12-25, overturning a plan | the lint refuses what the grammar accepts | **New.** Candidate 2 |
| 2026-12-26, a requirement's program is missing | `rig verify` ends in a traceback | **New.** Candidate 1 |

**The eleven requests of the product-links handoff, one by one.**

| § | request | where it stands |
|---|---|---|
| 1, 2 | `pyproject.toml` links and a README line name the site | H-38 decision 17 left it until the site answers. It answers now: candidate 8 |
| 3 | the repository page's website field and social preview | The owner's settings (runbook) |
| 4 | a job in `publish.yml` that tells the site of a release, with a new secret | Not built here (O9) |
| 5 | the story's figures published without people | Not built here; proposed deferral |
| 6 | PyPI answered 404 | Answered: 0.25.4 was published on 2026-12-25 |
| 7 | the term "judgment commons" defined in the README and `spec/roles.md` | Not built here: the words are the owner's (O9) |
| 8 | one GitHub issue for each roadmap item | The owner's, outside the repository (O9) |
| 9 | Cursor is now Grok Build | The record knows it (D-H-16-2's text, 2026-12-09); 71 lines in 17 tracked files of the documents and the adapters still say Cursor. Not built here (O9) |
| 10 | six findings from running beside another tool | 10.2 is D-H-29-6 by another route: candidate 7. 10.6 is candidate 1's second half. 10.1, 10.3, 10.4, 10.5: not built here; proposed deferral |
| 11.1 to 11.3 | the sweep, commits already refused, judging a commit before it is made | Answered by H-35 and H-37 |
| 11.4 | `rig release_artifacts` is not among the runs `rig init` installs | D-H-37-2, open: a second and third sighting |
| 11.5 | `rig approve` and the commit's plan gate refuse what `--status` does not report | D-H-31-5, open: a third and fourth sighting, one of a new kind (a deferral the unit declares itself, with no row under `## Deferrals on the path`) |

**The candidates, each read in the code at `ab70887`.**

1. **A program that cannot be started.**
   - `core/intellirig/verify.py:143-148`: each machine requirement's check is started with `rig_gates._run`,
     and nothing catches the `OSError` a missing program raises (`core/intellirig/gates.py:100`,
     `subprocess.run`). `rig verify` ends in a traceback and exit 1; no row is written and the `install` hint is
     never printed. With `--harness` a requirement the machine fails is an advisory (`verify.py:148`), so the
     machine that lacks the program is treated more harshly than the one that has it and fails the check.
   - The harness level runs `rig verify --harness` for every commit that stages the harness log, and
     `rig gates --ci` replays it. The reporting project's check starts with a program GitHub's runner does not
     carry, so every such commit was refused on the server with a traceback.
   - Every other place a command from the config is started already names the failure:
     `gates.py:288-290` (`_execute`), `:335-338` (`blocked`), `:353-356`,
     `core/intellirig/code_graph_fresh.py:41-46`, `core/intellirig/oracles.py:245-251`.
   - `gates.py:288-290` says `could not start: [Errno 2] ...` for a line of the gates manifest whose program is
     gone, and names neither the manifest nor the line. The manifest that judges a commit is its parent's
     (`gates.py:126-137`), so the commit that deletes the line is refused too (the handoff's 10.6: seen with
     another tool's program removed; read here, not run).
2. **Overturning another plan.**
   - `core/intellirig/causal_grammar.py:252-256` accepts after `overturns:` a declared deferral, `rule:<name>`,
     or a path with a `/` that is a file. `spec/causal-grammar.md:29-32`, `spec/bench.md:53-56`,
     `seeds/templates/log-entry.md:36` and `core/intellirig/init.py:731` say the same.
   - `core/intellirig/causal_lint.py:95-102` searches the entry's whole text, annotation included, for
     `<paths.plans>/<name>.md` and refuses the first match that is not the value of `plan:` and is a file. So an
     entry that cites its own plan cannot name another plan after `overturns:`. The advice it prints, to put
     `plan:` with that path in the brackets, would close a plan the entry did not carry out.
   - `core/intellirig/bench.py:140-141` reads the token, and `:189-192` lands it on the latest ruling whose
     `ref` equals it. A plan's approval has the plan's path as its `ref` (`bench.py:147`); an amendment has
     `<path>#amendment-<n>` (`:152`). So `overturns:<plan path>` lands on the plan's approval, never on an
     amendment. The handoff read it as landing on the last amendment; the code does not do that.
   - No entry in this repository's logs uses `overturns:` with a plan's path, and
     `core/tests/test_causal_graph.py:204-216` is the lint's one test of a plan named in prose.
3. **The commit that sets `ci.judged_after`.**
   - `core/intellirig/ci.py:247-253` (`start_problems`) allows that commit four files: the config, the harness
     log, and the two stores rebuilt from the log.
   - `gates.py:517-520`: once the gates have passed, the hook writes the sessions ledger and stages it
     (`log_sessions`, `:402-420`; `core/intellirig/sessions.py:476-488`), and after a release run the test-run
     log (`log_release`, `:422-434`). An agent's hook leaves a pending row before every tool call.
   - So the commit passes its hook with four files, then holds five, and `rig gates --ci` refuses it: "holds
     nothing else but its harness-log entry; it also changes rig/records/sessions.jsonl". H-35 moved the gates
     onto the staged snapshot; what the hook adds after the gates is outside it. Each half was observed by the
     reporting project; the test-run log's half is read here, not run.
   - `ci.py:271-275`: on a replay the range's base stands for what the remote held. For a range a person gives
     by hand that is an assumption, and a base that is a local commit gives "which the remote already had".
   - `core/intellirig/personal.py:281-283`: with a valid key staged, `rig personal --check` prints "no file of a
     personal harness to check, no removal staged, and no starting point set".
   - `BOOTSTRAP.md:134-138` and `spec/gates.md:163-167` describe the commit and do not mention the ledger.
4. **The story page's bars.** `core/intellirig/story_page.html:117-132`, `modelBands`: a day's bar is
   `bw = max(4, pw/N)` wide and centred on the day's tick (`x(i)-bw/2`), so the bar of the last day reaches
   `bw/2` past the plot's right edge, where each row's label starts at `L+pw+10`, and the bar of the first day
   starts `bw/2` left of the plot. On a record of five days `bw` is 182 of the 1100 units, and the bar covers
   the model's name: the owner's screenshot shows "2" where `claude-fable-5-2` stands. On this repository's
   record of about thirty days the bar passes the edge by 15 units. `core/tests/test_story.py` holds the page
   by sentences of its script (`:291-305`); no test runs the script, and `testmap` calls the page "not code".
5. **A queued message.**
   - `adapters/claude-code/transcripts.py:53-88`, `find_approval`, is the one reader. Its two callers are
     `core/intellirig/rulings.py:137` (`rig rule`) and `adapters/claude-code/rig_guard.py:615` (the guard's
     check of a plan's approval).
   - `core/intellirig/test_runs.py:265-275` (`acceptance_table --settle`) alone tells a message the person
     queued while the agent worked (`queued`, `:278-308`) from words that are missing, and says to send them
     again. `rig rule` and the guard give the reader's general sentence.
   - `rulings.py:139-140` puts "the ruling's words" in place of "the approval message", which gives "the
     ruling's words appears in the transcripts".
   - The reporting project met D-H-16-1 on 2026-12-25 with Claude Code 2.1.358: the instruction was kept as a
     `queue-operation` record and an `attachment` of type `queued_command`, both with the time it was typed.
     That is the form `queued` reads.
6. **The workflow an update writes.** `core/intellirig/workflow.py:150-158`, `write`, replaces the file
   whenever its text differs from the generator's. `core/intellirig/update.py:603-605` then says "wrote
   .github/workflows/intellirig.yml for <version>". A step a project added, as the file's own header invites
   with a harness-log entry, leaves without a word, and `--dry-run` does not name the file among what would
   change. Read here, not run.
7. **The surface merge (D-H-29-6).** `core/intellirig/surface.py:239-256`, `merge`: a list is united one
   level down, and anything deeper is replaced. `settings_files` is a mapping of files to mappings of lists
   (`rig/surface.json`), so the fragment's entry for `.claude/settings.json` replaces the project's.
   `update.py:577-578` merges IntelliRig's fragment into the project's surface at every update, and
   `rig surface --merge` (`surface.py:265-273`) does the same with a project's own fragment: there the
   reporting project lost IntelliRig's own hooks from its surface and the guard refused every call.
   `spec/surface-and-registry.md:58-59` says "A merge only adds", and
   `core/tests/test_surface_registry.py:138-145` tests one level only.
8. **The site.** `https://intellirig.dev/` and `https://intellirig.dev/docs/` each answered 200 to a plain
   request at 2026-12-28T01:29:16Z. `pyproject.toml:37-38` gives GitHub for Homepage and Documentation, and no
   document names the site outside the two mail addresses (`SECURITY.md:12`, `CODE_OF_CONDUCT.md:40`).
   `tests/test_package.py:147-148` reads the wheel's five `Project-URL` lines.

**What already exists, and is not built here.**
- The staged snapshot's worktree and the replay (`ci.snapshot`, `ci.judge`); `set_start` and the tests of the
  starting point (`tests/test_ci.py:735-748`, `:751`, `:856`, `:923`); a commit made through the real hook
  with a session row pending (`tests/test_sessions_commit.py:64`).
- `queued` and its sentence (`test_runs.py:56-58`, `:278-308`) and its test (`tests/test_test_runs.py:208-216`).
- The update's journal, `--undo` and `--dry-run` (H-30).
- The version's carriers (H-37, section D) and the publish workflow and its check.

## Decisions for the owner

| id | decision | options | recommendation |
|---|---|---|---|
| O1 | A requirement whose program cannot be started | (a) the same row as a failed check: MISSING, or an advisory at the harness level, with the program's name and the `install` hint; (b) always MISSING, at the harness level too | (a). It is the same fact: the machine does not meet the requirement. (b) keeps refusing every harness commit on a runner that lacks the program |
| O2 | What an overturning may name | (a) a plan's path, whether or not the entry cites that plan; (b) also `<plan path>#amendment-<n>`, the `ref` the bench already gives an amendment's ruling; (c) also `ruling:<id>` from the rulings store | (a), with (b) and (c) declared as one deferral. The bench holds no ruling of the store today, so (c) is a new kind of ruling there, and (b) is its smaller half: both are the bench's design, not this defect |
| O3 | The hook and the gate on the commit that sets the starting point | (a) the gate allows the two files the hook itself stages, the sessions ledger and the test-run log; (b) the hook holds the ledger back from that commit | (a). The ledger's line says which model made the commit; held back, it would be written into a later commit as that commit's work. H-35's Amendment 1 allowed the two rebuilt stores for the same reason: the commit's own making changes them |
| O4 | How the bars are kept in the chart | (a) each bar is cut at the plot's two edges, and stays centred on its day's tick; (b) the bars are drawn narrower so that none reaches an edge | (a). The ticks stay where the chart above has them, which is what the caption says. With (b) a day's bar no longer sits on its date |
| O5 | What an update does with a workflow that differs | (a) it writes the file as now, and names each line of the file it found that the file it wrote does not hold; the dry run names the same lines; (b) it stops and asks; (c) a place in the config for steps of the project's own | (a), with (c) declared as a deferral. (b) would stop every update, since the pinned version changes each time. With candidate 1 built the reporting project no longer needs its step |
| O6 | The package's links | (a) Homepage is the site and Documentation the site's `/docs/`; (b) Homepage alone; (c) no link | (a): both answered on 2026-12-28. Each is written only if it answers 200 again at code complete |
| O7 | D-H-29-6: what an update keeps of a project's surface | (a) everything: the merge unites at every depth; (b) left as it is | (a). It is what the specification and the function's own text say, and what every other key of the surface already gets. The cost is stated: an entry IntelliRig stops shipping stays in a project's surface until a migration takes it out |
| O8 | The version and its publication | (a) 0.25.6, published on the owner's tag after tiers 1 to 3 on the merge, rehearsed on TestPyPI; (b) released and not published by this unit | (a). The reporting project's three deferrals each wait on a release |
| O9 | The four requests that are not code | each in or out: the job that tells the site of a release; "judgment commons"; an issue for each roadmap item; Grok Build in the documents | All out of this unit. The job needs a secret in a workflow that reads none; the definition's words are the owner's; the issues are made on GitHub by a person; the renaming touches 17 files and the adapter's claims, and is a unit of its own. Three are declared under "Deferred" (D-H-39-5 to D-H-39-7); the issues are not a deferral |

## Locked decisions

Written as recommended above; an answer that differs changes the sections it names.

1. **A program that cannot be started is a requirement not met** (O1). `rig verify` writes the row it writes
   for a failed check, with the program's name, why it could not start and the `install` hint. It never ends
   in a traceback for this.
2. **A manifest line whose program cannot be started says where it is and what to do.** The failure names the
   gates manifest, the line, and that the committed manifest judges this commit: the program is installed
   again for the commit that takes the line out.
3. **An entry may overturn a plan it does not cite** (O2). The lint does not read the value of an `overturns:`
   token as prose that names a plan. A plan's path anywhere else in the entry, the sentence included, is
   refused as today.
4. **The documents say where a plan's overturning lands:** on that plan's approval.
5. **The commit that sets or moves `ci.judged_after` may hold the sessions ledger and the test-run log**
   (O3). Any other file is refused as today. A test makes the commit through the real hook with a session row
   pending and replays it.
6. **Every gate that limits what a commit holds is tested through the hook.** The removal commit
   (`remove.removal_problems`) gets the same test. If it shows a second defect, that goes to the owner as an
   amendment before it is fixed.
7. **A replay's refusal of a pushed starting point names the base it judged against,** and says that a range
   given by hand takes the remote's tip as its base. The refusal stays.
8. **`rig personal --check` says a staged starting point passed,** when one is staged and nothing is wrong
   with it.
9. **The story's bars and marks are cut at the plot's edges** (O4). The label column is not changed.
10. **One reader names a queued message.** `find_approval` says so itself, so `rig rule`, the guard's check and
    `acceptance_table --settle` give one sentence. The sentence is worded so that naming "the ruling's words"
    in it reads as English.
11. **D-H-16-1 stays open.** The sighting of 2026-12-25, with the record's form at Claude Code 2.1.358, goes in
    the handoff's record.
12. **An update names what it replaces in the workflow** (O5), in the real run and in the dry run.
13. **A merge only adds, at every depth** (O7, D-H-29-6). A scalar is taken from the fragment, as today.
14. **The package and the README name the site** (O6), each address only if it answers at code complete.
15. **The version becomes 0.25.6.** No migration: nothing a project holds moves or changes shape.
16. **The publication is the owner's, after the merge** (O8), as H-38's was: tier 1 on the merge's push, tiers 2
    and 3 on the merge, the publish check, the rehearsal, then the owner's consent in words and the tag.
17. **Four records, restated in this repository's terms** (section I), and after the publication a handoff
    written here that tells the reporting project's agent what shipped. This repository never edits that
    project.
18. **One commit, then the pull request.** A fault the pull request's run shows in this unit's own change is
    fixed on the branch before the merge, by an amendment the owner approves.
19. 2026-12-28T02:04:57Z, owner: "placement is next plan so H-39, you can resequence to bring it to front". This
    unit is H-39. The linter draft is `drafts/H-40-plan.md` and the guard and paper draft
    `drafts/H-41-plan.md`, each with a note in those words.
20. In the same message, owner: "all 8 candidates". Sections A to H are all in.
21. In the same message, owner: "once you place it and create deferrals, you can cleanup the drafts folder of
    any duplicate content in the drafts". `drafts/sweep-handoff-as-received.md` is removed: it is the handoff
    H-37 answered, restated in `docs/records/handoff-2026-12-24-sweep-reads-ignored-files.md`, and it was never
    a draft plan. The draft this plan was written as left `drafts/` when it became this file.
22. **Seven deferrals are declared** (D-H-39-1 to D-H-39-7, under "Deferred"), on the same words: what the
    handoffs ask for that this unit does not build. The change-log entry declares them.

## Do-not-repeat lookup

Run on 2026-12-28 between 01:17Z and 01:30Z through the `rig-graph` server (`query_files`, generation
`8e8b8662fea5`, store fresh, canary read back) over 50 paths. Four of them left the plan afterwards
(`core/intellirig/bench.py`, `core/intellirig/init.py`, `core/intellirig/story.py`,
`adapters/claude-code/rig_guard.py`: none is changed). The unit was placed at 02:04Z, on the same commit and
the same generation of the graph, read again then. The lookup is run again at code complete over the staged
change with `rig lookup --write`. Open deferrals on the 46 that stay:

```
core/intellirig/verify.py:        D-H-29-2
core/intellirig/gates.py:         D-H-19-10, D-H-20-6, D-H-20-7, D-H-22-3, D-H-24-1, D-H-29-8, D-H-35-1
core/intellirig/ci.py:            D-H-20-9, D-H-22-3, D-H-24-2
adapters/claude-code/transcripts.py: D-H-10-2, D-H-16-1, D-H-20-3
core/intellirig/rulings.py:       D-H-16-1, D-H-19-4, D-H-25-5, D-H-28-10, D-H-28-2, D-H-35-3
core/intellirig/test_runs.py:     D-H-24-1, D-H-24-2
core/intellirig/update.py:        D-H-29-6, D-H-4-3
core/intellirig/workflow.py:      D-H-20-9, D-H-27-5, D-H-28-7
core/intellirig/surface.py:       D-H-10-7, D-H-29-6
pyproject.toml:                   D-H-11-2, D-H-31-1, D-H-31-2, D-H-38-1
CONTRIBUTING.md:                  D-H-29-8
core/intellirig/causal_lint.py, core/intellirig/causal_grammar.py, core/intellirig/personal.py,
core/intellirig/story_page.html, README.md, BOOTSTRAP.md, skills/intellirig-bootstrap/SKILL.md,
spec/causal-grammar.md, spec/bench.md, spec/gates.md, spec/surface-and-registry.md, spec/self-evaluation.md,
spec/distribution.md, spec/README.md, seeds/templates/log-entry.md, seeds/seed.json, rig.config.example.json,
core/intellirig/__init__.py, core/tests/test_gates.py, core/tests/test_story.py, core/tests/test_rulings.py,
core/tests/test_surface_registry.py, adapters/claude-code/tests/test_plan_check.py, tests/test_ci.py,
tests/test_sessions_commit.py, tests/test_personal.py, tests/test_test_runs.py, tests/test_update.py,
tests/test_package.py, tests/test_bootstrap.py, core/tests/test_causal_graph.py, tests/test_remove.py: no open
deferral
core/tests/test_causal_grammar.py, core/tests/test_bench.py, docs/history/change-log.md: none (no entry, open
deferral or rule has touched this file)
```

Rules returned (`rules_for_task`, and the rules tied to the paths), and how each is met:
- `check-the-environment-the-person-runs`: candidate 1's tests name a program by a word no machine has, and the
  row says which word could not be started.
- `plan-vetted-against-the-codebase`: every reference above was read at `ab70887`; where a handoff's reading and
  the code differ, the code is given (candidate 2, where an overturning lands).
- `test-on-the-inputs-production-passes`: the starting-point commit is made through the real hook with a row
  the agent's hook writes; the queued message is the record Claude Code keeps, as the existing fixture has it;
  the workflow test starts from a file an older version wrote with a step added.
- `guard-string-in-prose`: decision 3 exempts a path by its place in the annotation, never by its text; the
  test holds the same path in the sentence, which is still refused.
- `a-change-the-guard-judges-by-leaves-every-repair-open`: the guard here runs from source and imports
  `transcripts` inside its plan check (`rig_guard.py:593`). `transcripts.py` is changed in one edit that leaves
  it importable, `find_approval` keeps its three positional arguments, and `rig_guard.py` is not edited.
- `signature-sweep-resolves-aliases`: `find_approval`'s two callers were found by import, not by name
  (`rulings.py:126-137` loads the adapter's module by path).
- `an-asserted-line-moves-with-its-test`: the sentences that change (`could not start`, the reader's two
  sentences, `wrote .github/workflows/intellirig.yml`, the personal check's line, the page's band code) are
  searched for in every test folder before the audit says which tests move.
- `a-changed-return-shape-audits-every-consumer`: no return shape changes; `workflow.write` keeps its boolean.
- `a-layout-change-ships-its-migration`: decision 15. Decision 13 changes what an update leaves in a file a
  project holds, never its shape.
- `harness-surface-is-declared`: no file of this repository's own surface changes.
- `never-test-a-tool-against-a-real-record`: every probe of `rig rule`, the ledger, the surface and the
  starting point runs in a project a test builds.
- `no-personal-data-in-committed-artifacts`: the records name "a downstream project" and hold none of its
  commit ids, addresses or people.
- `derive-conventions-from-the-corpus`: the records follow `handoff-2026-12-24-sweep-reads-ignored-files.md`;
  the plan follows H-38's.
- `a-destructive-fixture-runs-first-where-nothing-can-be-lost`: no test here writes a destructive script.
- `write-escapes-with-the-file-tool-not-a-heredoc`, `a-one-off-script-is-a-file`, `never-truncate-a-gate`,
  `the-plan-is-in-its-gate-form-before-the-owner-rules`, `the-documents-are-swept-at-the-end-of-every-unit`,
  `the-catalog-is-rebuilt-after-the-last-edit`, `the-rig-checks-itself-before-green`,
  `a-records-commit-is-a-tested-commit`, `scan-what-ships-at-the-start`,
  `no-outward-publish-without-asking`: sections I and J.

## Deferrals on the path

| id | cat | take / leave / propose | reason |
|---|---|---|---|
| D-H-29-6 | harness | take (owner) | Section G builds what it names |
| D-H-16-1 | harness | leave (owner) | Accepting a queued message as the person's words is not this unit; the refusal names it (decision 11) |
| D-H-29-2 | harness | leave (owner) | Naming code-graph tools is not this unit; one loop of `verify.py` changes |
| D-H-19-10 | harness | leave (owner) | A check for asserted lines is not this unit |
| D-H-20-6 | harness | leave (owner) | GitLab and Bitbucket are not this unit |
| D-H-20-7 | harness | leave (owner) | Repository shapes and lifecycle are not this unit |
| D-H-22-3 | harness | leave (owner) | Which git configuration a replay drops is not this unit |
| D-H-24-1 | harness | leave (owner) | An amended commit's release record is not this unit |
| D-H-29-8 | harness | leave (owner) | How `CONTRIBUTING.md` gives the release run's command is not this unit |
| D-H-35-1 | harness | leave (owner) | Level-2 runs in the snapshot's worktree are not this unit |
| D-H-20-9 | harness | leave (owner) | A source a project names for CI's install is not this unit |
| D-H-24-2 | harness | leave (owner) | A commit made with `--no-verify` is not this unit |
| D-H-10-2 | harness | leave (owner) | Signed approvals are not this unit |
| D-H-20-3 | harness | leave (owner) | A proof kept at approval is not this unit |
| D-H-19-4 | harness | leave (owner) | Routing an oracle's question to the rulings store is not this unit |
| D-H-25-5 | harness | leave (owner) | A strike recorded when a ruling is overturned is not this unit; candidate 2 changes the lint, not what a reversal records |
| D-H-28-10 | harness | leave (owner) | A ruling's `claims` and `evidence` are not this unit |
| D-H-28-2 | harness | leave (owner) | Marking an unproven ruling is not this unit |
| D-H-35-3 | sensitive | leave (owner) | Which identity a record holds is not this unit |
| D-H-4-3 | decision | leave (owner) | What an update switches on is not this unit |
| D-H-27-5 | harness | leave (owner) | ShellCheck in the generated workflow is not this unit |
| D-H-28-7 | harness | leave (owner) | `--no-deps` in the hashed install is not this unit |
| D-H-10-7 | sensitive | leave (owner) | Secrets are not this unit |
| D-H-11-2 | harness | leave (owner) | A standalone `rig` is not this unit |
| D-H-31-1 | harness | leave (owner) | A source distribution is not this unit; two links change in `pyproject.toml` |
| D-H-31-2 | ops | leave (owner) | The move to another organization is not this unit; the Source, Issues and Changelog links stay as they are |
| D-H-38-1 | harness | leave (owner) | The Python versions between are not this unit |

## Forbidden actions

- No change to code before the owner approves this plan: `plan-approved-before-code`.
- No edit of the reporting project, and none of its commit ids, addresses or people in a committed file.
- Do not stage the drafts or another unit's files: `commit-only-the-work-units-files`.
- No draft plan removed or discarded: decision 21 covers the duplicate handoff alone.
- No edit of `adapters/claude-code/rig_guard.py`, and no edit of `transcripts.py` in steps that could leave it
  unable to load.
- No probe against this repository's rulings store, sessions ledger, surface or config: a tool that writes is
  tried in a project a test builds.
- No link to an address that does not answer at code complete, and no setting of the repository's page on
  GitHub changed by the agent.
- No commit and no push without the owner's word: `approval-to-build-is-not-approval-to-commit`.
- Do not pass a failing gate with `--no-verify`, and do not read a gate or the suite through `tail`, `head` or
  a filter.
- The agent starts no run of `live.yml`, of tier 3 or of `publish.yml`, pushes no tag, opens no issue, and
  changes no GitHub, TestPyPI or PyPI setting.
- Do not read or print a secret's value.
- Do not edit the approved text of H-16, H-29, H-35, H-37 or H-38.

## A: A program that cannot be started (candidate 1)

- `core/intellirig/verify.py:143-148`: the start of each check is inside a `try`. An `OSError` gives the row
  not met, its detail "`<program>` could not be started (<why>)" followed by the `install` hint, with
  `advisory=harness` as for a failed check.
- `core/intellirig/gates.py`: `gate` (`:292-330`) takes an optional hint, printed under a failure whose process
  never started (`code is None`). `level1` (`:436-455`) gives each manifest gate the hint: the manifest's path,
  the line, and "the committed manifest judges this commit, so the program is needed for the commit that takes
  the line out too". `_execute`'s `could not start:` names the program.
- Tests:
  - `tests/test_ci.py`, beside `test_h35_a12_...` (`:904`): a project whose `requires` holds
    `{"name": "a program this machine lacks", "check": "no-such-program-h39 --version", "install": "..."}`.
    `rig verify` exits 1 with the row `MISSING`, the program's name and the hint, and no traceback;
    `rig verify --harness` exits 0 with the row `advisory`; a commit that stages the harness log passes its
    harness level and its replay. Against `ab70887` the first assertion fails on `FileNotFoundError`.
  - `core/tests/test_gates.py`: a manifest holding `no-such-program-h39 --staged`. The commit is refused, the
    output names the manifest, the line and the way out, and holds no traceback.
- `BOOTSTRAP.md` and `spec/gates.md`: the sweep reads what each says of a requirement's check and of a gate
  that cannot start.

## B: Overturning another plan (candidate 2)

- `core/intellirig/causal_lint.py:95-102`: plan paths are looked for in the entry's text with each value of
  the annotation's `overturns:` token left out, at its place inside the annotation's brackets
  (`causal_grammar.ANNOT_BLOCK`, `:75`). The message for a plan named elsewhere is unchanged.
- Tests, beside `core/tests/test_causal_graph.py:204-216`:
  - an entry with `plan:` for the plan it closes, and `overturns:` with another plan's path and
    `because:judgment`: no failure;
  - the same entry with the second plan's path also in its sentence: refused, in today's words;
  - an entry whose sentence names another plan's path and carries no token for it: refused, as today.
- `core/tests/test_bench.py`, beside `:89-135`: the first entry above gives the second plan's approval one
  overturning, `because:judgment`, in `rig bench`'s report.
- `spec/causal-grammar.md:29-32`, `spec/bench.md:53-56`, `seeds/templates/log-entry.md:36`: the plan after
  `overturns:` may be another than the one the entry cites, and the overturning lands on that plan's approval.
  `init.py:731` already says "plan path" and stays.

## C: The commit that sets the starting point (candidate 3)

- `core/intellirig/ci.py:247-253`, `start_problems`: the set of files the commit may hold gains
  `paths.sessions` and `paths.test_runs`. The sentence of the refusal says what the commit may hold.
- `ci.py:271-275`: the replay's refusal reads "... which <base>, the base of the range judged, already holds:
  a starting point over pushed history is never needed. For a range given by hand, the base is the remote's
  tip".
- `ci.py`, a small function that says whether the staged config changes `ci.judged_after` (the comparison
  `start_problems` makes at `:234-240`), used by `start_problems` and by
  `core/intellirig/personal.py:278-283`, which prints "starting point: the commit sets ci.judged_after as it
  may" when one is staged and nothing is wrong, and its old line only when none is.
- Tests:
  - `tests/test_ci.py`, beside `:923`: `set_start` staged, one row that is not a `Written` marker put into
    the local sessions log, and the commit made through the hook `rig join` wrote. The commit lists five
    files, the ledger among them, and `rig gates --ci <the remote's tip>..HEAD` passes. Against `ab70887` the
    replay refuses.
  - the same commit with an unrelated file staged: refused at the hook and on replay (`:856` holds the hook's
    half today);
  - `start_problems` with the test-run log staged beside the four: no problem;
  - a replay whose base is a local commit: the refusal names the base and the remote's tip;
  - `tests/test_personal.py`: `rig personal --check` with a valid key staged, and with none.
  - `tests/test_remove.py`: the removal commit `rig remove --branch` makes, with a session row pending,
    replayed (decision 6).
- `BOOTSTRAP.md:134-138`, `spec/gates.md:163-167` and the bootstrap skill (`SKILL.md:49`): the commit may also
  hold the sessions ledger and the test-run log, which the hook writes.

## D: The story's bars (candidate 4)

- `core/intellirig/story_page.html:117-132`, `modelBands`: a bar's left edge is the larger of `L` and
  `x(i)-bw/2`, and its right edge the smaller of `L+pw` and `x(i)+bw/2`; a release's or a rule change's mark
  is held inside the same two edges. Nothing else in the function changes.
- `core/tests/test_story.py`, beside `:291`: the page's script holds the two limits for the bars and for the
  marks, and no bar is drawn from `x(i)-bw/2` unlimited. This holds the sentences, as the page's other tests
  do; M1 is where the drawing is looked at.
- The agent writes two pages for M1 with `rig story --out <file> --no-open`: this repository's, and one from a
  project a script builds with sessions on five days and a session on its last day, the record the owner's
  screenshot came from in shape.

## E: A queued message (candidate 5)

- `adapters/claude-code/transcripts.py`: `queued` moves here from `test_runs.py:278-308`, unchanged in what it
  reads. `find_approval` (`:53-88`) takes an optional name for what is being proven (default "the approval
  message"), builds its two sentences so that the name is their object ("the transcripts hold <what>, but not
  in a user turn timestamped <at>"), and returns the queued sentence when the words are in a queued record.
- `core/intellirig/rulings.py:137-140` passes "the ruling's words" and drops its `replace`.
  `core/intellirig/test_runs.py:265-275` passes "the person's words" and keeps one sentence, `QUEUED`
  (`:56-58`), reworded to "send them again as an ordinary message, and give that message's time".
- Tests: `core/tests/test_rulings.py` (`rig rule` on words that are only in a queued record: refused, naming
  the queued message; on words in no record: the general sentence, with "the ruling's words" as its object);
  `adapters/claude-code/tests/test_plan_check.py` (the guard's check of an approval that was queued says so);
  `tests/test_test_runs.py:208-216` passes as written.

## F: The workflow an update writes (candidate 6)

- `core/intellirig/workflow.py`: a function that returns the lines of the workflow file on disk that the file
  about to be written does not hold, in the file's order, each once.
- `core/intellirig/update.py:603-605`: after "wrote ... for <version>", when that list is not empty: "it
  replaced <n> line(s) the new file does not hold:" and the lines. The dry run prints the same under "would
  replace". A step a project added is therefore named each time, with the pinned version's own lines.
- The generated file's header (`workflow.text`, `:82`) says that `rig update` writes the file again and names
  what it replaces.
- Tests, in `tests/test_update.py`: a project whose workflow was written for the version before and holds one
  added step: the update's output names the step's lines and the old pin; the dry run names them and writes
  nothing; a workflow that already equals the new text is not mentioned.
- `BOOTSTRAP.md`, "Updating", says what the update prints for the workflow.

## G: A merge only adds (candidate 7, D-H-29-6)

- `core/intellirig/surface.py:239-256`, `merge`: a mapping is merged key by key at every depth; a list is
  united; a scalar is taken from the fragment. The function's text already says this.
- Tests: `core/tests/test_surface_registry.py:138-145` gains `settings_files` on both sides, each with keys
  and commands the other lacks: the result holds all of them. `tests/test_update.py`: a project that added a
  hook's command to its surface keeps it through an update, and the surface check passes after it.
  `tests/test_remove.py:508` is read before the change: it holds a neighbouring merge.
- `spec/surface-and-registry.md:58-59` keeps "A merge only adds" and gains: at every depth; an entry no longer
  shipped is taken out by a migration.

## H: The site's address and the version (candidate 8)

- `pyproject.toml:37-38`: `Homepage = "https://intellirig.dev/"` and
  `Documentation = "https://intellirig.dev/docs/"`, each only if a plain request at code complete answers 200.
  Source, Issues and Changelog stay.
- `README.md`, under the headline at `:12`: one line linking to the site, on the same condition.
- `tests/test_package.py:147-148` reads the five links from the wheel and reaches no network; the two
  addresses are asserted there.
- 0.25.6 in the carriers: `core/intellirig/__init__.py:9`, `seeds/seed.json:3`, `rig.config.example.json:4`,
  `README.md:373`, `spec/README.md`, and `BOOTSTRAP.md`'s list of versions (`:922`), which gains the sentence
  that 0.25.6 needs no migration and what it changes.

## I: Records, documents and the release

- Four records under `docs/records/`, class `record`, in the form of
  `handoff-2026-12-24-sweep-reads-ignored-files.md`: what happened, the finding, what this unit decided, and
  what the reporting project runs after the release.
  - `handoff-2026-12-26-requirement-program-missing.md` (candidate 1);
  - `handoff-2026-12-25-overturning-another-plan.md` (candidate 2, with the sighting of D-H-16-1);
  - `handoff-2026-12-25-starting-point-commit-and-the-ledger.md` (candidate 3);
  - `handoff-2026-12-23-product-links.md`: each of the eleven requests with where it stands, as the table
    under Context, the sightings of D-H-31-5 and D-H-37-2 among them.
- The documentation sweep reads, against the change: `README.md`, `BOOTSTRAP.md`, `CONTRIBUTING.md`,
  `spec/gates.md`, `spec/causal-grammar.md`, `spec/bench.md`, `spec/surface-and-registry.md`,
  `spec/self-evaluation.md`, `spec/distribution.md`, `spec/README.md`, `seeds/templates/log-entry.md` and the
  bootstrap skill, and records each result, changed or not.
- The change-log entry (0.25.6), with its annotation, `resolves:D-H-29-6`, the files, the audit, the runbook,
  and the deferrals this unit declares.
- The audit and the runbook under the unit's number, and the dependency scan's record.

## J: Before the commit, in this order

1. The dependency scan (`rig sweep`), before any code changes.
2. The code and tests of A to H, section by section, each section's tests passing before the next starts, and
   the audit's pass after each.
3. The records, the audit, the runbook, the change-log entry and the sweep of I.
4. Everything the unit holds is staged, and only that; the list is read against this plan.
5. `rig lookup --write` on the audit over the staged change, then `rig lookup --check`. An open deferral it
   names that has no row above gets one by amendment, approved before step 8.
6. `rig regen`, after the last document edit; what it wrote is staged.
7. The checks a release run would refuse on, each run whole and read in full, as H-38's section H lists them;
   then `rig status` and `memory --health`. A document edited here sends the work back to step 5.
8. The owner's word to commit, and the waiver of any oracle finding past its deadline in their words.
9. The release run, as the commit hook starts it.
10. The push of the branch and the pull request, on the owner's word.

## Amendment 1: after an update a project's surface goes on allowing `PreCompact`, and the test and the guide say so

Found 2026-12-28 at section J, by the first run of the whole suite. One test of an earlier unit fails:
`tests/test_remove.py`, `test_h29_a24_an_update_moves_the_guard_from_precompact_to_postcompact`, in project
mode, at its last line. After `rig update` on a project laid out as 0.20.0 to 0.22.0 wrote it, the surface's
allowed events are `PostCompact`, `PreCompact`, `PreToolUse`, `SessionStart` and `Stop`, and the test expects
`PreCompact` gone. Nothing was changed for it: the test, the guide and the merge are as they were when it
failed.

- **Why.** H-29's Amendment 2 recorded that an update replaced everything a surface says of a settings file
  with the adapter's fragment, so an event the fragment no longer named went with it. Decision 13 of this plan
  ends that replacement, and O7 stated its cost in general: "an entry IntelliRig stops shipping stays in a
  project's surface until a migration takes it out". `PreCompact` is such an entry. The guard's command as
  0.19.0 wrote it is another: read in `surface.merge`, and `tests/test_remove.py:437-457` asserts only that
  the new commands are there.
- **What the plan missed.** It named no entry that stays, and it did not say that this test asserts the
  opposite or that `BOOTSTRAP.md:886-889` says it. Section G says of this file only that line 508 "is read
  before the change" (`plan-vetted-against-the-codebase`).
- **What does not change.** The settings: the guard is registered under `PostCompact` and no longer under
  `PreCompact`, in both modes, and the test's lines on that pass. Personal mode: its surface is written whole
  and does not hold `PreCompact`. A project that updated at any version from 0.23.0 to 0.25.5 no longer holds
  the entry, because that update replaced it.

1. **What is true from 0.25.6, in project mode.** After `rig update` on a project of 0.20.0 to 0.22.0 the
   surface allows `PostCompact` and goes on allowing `PreCompact`, with nothing registered there, and
   `rig surface` passes. This is what H-29's Amendment 1 first said of project mode (its item 4).
2. **The test says so, by mode.** In project mode it expects both events allowed; in personal mode
   `PostCompact` and not `PreCompact`, as today. Its text names this amendment. No other line of it changes.
3. **`BOOTSTRAP.md`'s note on 0.23.0** keeps what was true of that version and gains what is true from 0.25.6:
   an update keeps what a project added to its surface, and `PreCompact` stays allowed in a project that
   updates from 0.20.0 to 0.22.0.
4. **No migration,** as decision 15 says: nothing a project holds moves or changes shape.
5. **D-H-39-8,** a new deferral, listed under "Deferred" and declared in the unit's change-log entry: nothing
   takes an entry IntelliRig no longer ships out of a project's surface.
6. **One acceptance row, A10.** No code that ships changes, and no version.

Considered, and not what this amendment does:

- **A migration in this unit that takes `PreCompact` out** of a project's surface where its settings register
  nothing under it. It would be the first migration that edits a surface, with its registry line, its test and
  its sentence in the guide, and decision 15 would be reversed. What it removes is an allowance nothing uses,
  in a project that has not updated since 0.22.0.
- **Section G left out of this unit,** with D-H-29-6 open again: the reporting project goes on losing its own
  hook's command at every update.

## Acceptance

| id | kind | status | workspace | steps | expected | evidence |
|---|---|---|---|---|---|---|
| A1 | auto | PASS | n/a | `tests/test_ci.py`, as the gates run it: the tests of a requirement whose program no machine has | `rig verify` exits 1 with the row MISSING, the program's name and the install hint, and no traceback; `rig verify --harness` exits 0 with the row advisory; a commit that stages the harness log passes its harness level and its replay; against `ab70887` the test fails on FileNotFoundError | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/test_ci.py in four shards at once, 15:09:03Z to 15:22:04Z, each exit 0: 33 passed (10, 8, 9, 6); against ab70887 with the changed test files over it, 03:23:30Z, the row's test fails by a traceback, FileNotFoundError (audit, A1 to A10) |
| A2 | auto | PASS | n/a | `core/tests/test_gates.py`, as the gates run it: a gates manifest with a line whose program no machine has | the commit is refused; the output names the manifest, the line and that the committed manifest judges the commit; no traceback | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_gates.py, 36 passed in 78.91s; against ab70887 the manifest-line test fails and the test of a gate that ran and failed passes (audit, A1 to A10) |
| A3 | auto | PASS | n/a | `core/tests/test_causal_graph.py` and `core/tests/test_bench.py`, as the gates run them | an entry that cites its plan and overturns another plan's path passes the lint, and the bench gives that plan's approval one overturning; the same path in the entry's sentence is refused in today's words; against `ab70887` the first fails | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_causal_graph.py, 23 passed in 5.19s, and core/tests/test_bench.py, 13 passed in 6.63s; against ab70887 the first test fails and the two refusals and the bench's pass (audit, A1 to A10) |
| A4 | auto | PASS | n/a | `tests/test_ci.py`, `tests/test_personal.py` and `tests/test_remove.py`, as the gates run them | a starting-point commit made through the hook with a session row pending holds the ledger and passes its replay; with an unrelated file it is refused at the hook and on replay; the test-run log beside the four files is no problem; a replay from a local base names the base and the remote's tip; `rig personal --check` says a staged starting point passed; the removal commit made with a row pending passes its replay; against `ab70887` the first fails | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/test_ci.py in four shards at once, 15:09:03Z to 15:22:04Z, each exit 0: 33 passed (10, 8, 9, 6); tests/test_personal.py, 21 passed in 357.94s; tests/test_remove.py, 22 passed in 386.41s; against ab70887 the five tests of the starting point fail and the removal commit's passes, with no second defect (audit, A1 to A10 and the removal commit's test) |
| A5 | auto | PASS | n/a | `core/tests/test_story.py`, as the gates run it | the page's script limits each bar and each mark to the plot's two edges; against `ab70887`'s page the test fails | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_story.py, 15 passed in 171.45s; against ab70887 the test fails, the page's script having no cut (audit, A1 to A10) |
| A6 | auto | PASS | n/a | `core/tests/test_rulings.py`, `adapters/claude-code/tests/test_plan_check.py` and `tests/test_test_runs.py`, as the gates run them | `rig rule`, the guard's check of an approval and `acceptance_table --settle` each name a queued message in one sentence; words in no record give the general sentence with its subject and verb agreeing; against `ab70887` the first two fail | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_rulings.py, 14 passed in 4.63s; adapters/claude-code/tests/test_plan_check.py, 12 passed in 16.45s; tests/test_test_runs.py, unchanged, 10 passed in 369.07s; against ab70887 the eight tests of the first two files fail (audit, A1 to A10; finding 4 on where the sentence lives) |
| A7 | auto | PASS | n/a | `tests/test_update.py`, as the gates run it: a workflow written for the version before, with one added step | the update names the step's lines among what it replaced; the dry run names them and writes nothing; a workflow equal to the new text is not mentioned; against `ab70887` the first fails | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/test_update.py, 23 passed in 677.66s; against ab70887 both tests of the row fail (audit, A1 to A10) |
| A8 | auto | PASS | n/a | `core/tests/test_surface_registry.py` and `tests/test_update.py`, as the gates run them | a merge keeps both sides' entries of one settings file; a project's own hook command is in its surface after an update, and the surface check passes; against `ab70887` both fail | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest core/tests/test_surface_registry.py, 27 passed in 46.21s, and tests/test_update.py, 23 passed in 677.66s; against ab70887 both tests of the row fail (audit, A1 to A10) |
| A9 | auto | PASS | n/a | `tests/test_package.py`, as the gates run it | the wheel's Homepage and Documentation links are the two addresses of the site, and the other three are unchanged | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/test_package.py, 13 passed in 382.64s; against ab70887 the test fails on the two links (audit, A1 to A10) |
| A10 | auto | PASS | n/a | (Amendment 1) `tests/test_remove.py`, as the gates run it: `rig update` on a project of 0.22.0 whose settings hold the guard under `PreCompact`, in project mode and in personal mode | in both modes the settings register the guard under `PostCompact` and not under `PreCompact`, and `rig surface` passes; in project mode the surface allows both events, in personal mode `PostCompact` and not `PreCompact`; with the test as it was, the project-mode case fails | 2026-12-28, on the unit's tree after Amendment 1 was built, the file run whole: PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=core python -m pytest tests/test_remove.py, 22 passed in 386.41s, both modes of the row's test among them; on its own at 14:26:07Z, 3 passed; against ab70887 with this test file, 14:28:12Z, project mode fails and personal mode passes (audit, Amendment 1 and A1 to A10) |
| L1 | local | PASS | the unit's worktree | section J, steps 1 to 7, then the release run as the commit hook starts it | every gate and every shard passes; the staged files are the unit's only | 2026-12-28: section J, steps 1 to 7 in order, each result in the audit; the checks run whole after the rows were marked and the stores rebuilt, with nothing edited while the tests ran; release run release-6a3755204b81-20261228T154958Z, 15:49Z to 16:32Z, 31 checks, 29 passed: the two that did not are the plan gate naming this row as open and tests [4/4] (915 passed, 1 failed, the self-hosted test that runs that gate); tests [1/4] to [3/4] passed; the staged files are the unit's fifty-four and the two ledgers the hook writes |
| L2 | local | PASS | three throwaway projects set up from the unit's worktree | each handoff's own reproduction: the requirement added to `requires` and `rig verify --harness` run; a starting-point commit made through the hook with a row pending, then `rig gates --ci`; a log entry that cites its plan and overturns another, then `rig causal_lint` and `rig bench` | the row is an advisory and the command exits 0; the commit passes its replay; the lint prints 0 failing and the bench lists the reversal against the other plan's approval | 2026-12-28: one script, linted, three throwaway projects set up with rig init and driven through the command line; against the tree of ab70887, finished 03:37:01Z, exit 1: the traceback, the replay's refusal of the ledger, and causal_lint 1 failing; against the unit's tree, finished 03:40:09Z, exit 0, every step as expected (audit, Each handoff's reproduction; finding 12 on the third step's first form) |
| L3 | local | PASS | the unit's worktree | a plain request to `https://intellirig.dev/` and to `https://intellirig.dev/docs/` at code complete | each answers 200, or the link to it is left out and the owner is told | 2026-12-28: a plain request to each address answered 200 at 02:52:39Z, when the links were written, and again at 03:51:32Z; both links are written (audit, L3) |
| P1 | auto-post-release | PASS | n/a | the pull request's tier-1 run; `python tests/live/run_log.py tier1 <run id>` | `tier 1` passes; no job is past two thirds of its limit | run 52359089611 on pull request #11 at bca8316, 2026-12-28T18:33Z to 18:52Z: passed, 37 of 37 jobs, no job past two thirds of its limit and none not judged, the slowest a macOS shard at 18m33s of a 20-minute mark (tier1-52359089611); again on the push of the merge a782626, run 52368274326, 19:25Z to 19:42Z: 37 of 37, the slowest 16m27s (tier1-52368274326) |
| P2 | auto-post-release | PASS | GitHub, after the owner merges | the owner starts `live.yml` on `main`; `python tests/live/run_log.py tier2 <run id>` | the run passes: every scenario that runs today passes, and the cleanup leaves nothing behind | run 52368583049 on a782626, started by the owner, 2026-12-28T19:27:18Z to 19:42:03Z: passed, g01 to g10 passed and g11 to g15 reported as waiting, the same five as at H-38; the cleanup left nothing behind: intellirig-e2e held no repository after it (tier2-52368583049) |
| P3 | manual-post-release | PASS | the owner's terminal, a clean worktree at the merge commit | the owner runs `python tests/live/agent.py` signed in to Claude, with no credential variable set; `python tests/live/run_log.py tier3 <report>` | every play of a01 to a13 passes, 39 of 39; the run is recorded | the owner's run from a clean worktree at a782626, 2026-12-28T19:27:55Z, 1952 seconds, signed in to Claude with no credential variable in the environment: passed, 39 of 39 plays, each of a01 to a13 3 of 3; 42 sessions, none over its limit; the run's own ledger line carried byte for byte into the main tree's ledger (tier3-a7826264ed72-20261228T192755Z) |
| P4 | auto-post-release | PASS | the main tree at the merge commit, after tier 1 passed on its push | the publish check's own `check()` for the merge commit, read-only | no problem: the commit may be published | 2026-12-28T19:43:32Z, in the main tree at a782626, after tier 1 had passed on its push: .github/publish/check.py answered may be published, exit 0, for a run by hand on refs/heads/main and for a tag push of refs/tags/v0.25.6, and changed nothing in the tree |
| M1 | manual | PASS | the owner's browser | the owner opens the two story pages the agent wrote (section D) and looks at the chart "Which model did the work, by day" | the owner's words: every model's name at the right reads in full, and no bar passes either end of its row's line, on the five-day page and on this repository's | balajilx, 2026-12-28T14:40:46Z: "ok checked both story html files. M1 passes" (test-runs: manual-H-39-plan-M1-20261228T144046Z) |
| M2 | manual-post-release | PASS | TestPyPI, after P1 to P4 | the owner starts `publish.yml` by hand on `main`, approves the `testpypi` deployment, and opens the project's page on TestPyPI | the owner's words: the page's Homepage and Documentation links open the site | balajilx, 2026-12-28T20:13:04Z: "verified home page and documentation links on testpypi for 0.25.6" (test-runs: manual-H-39-plan-M2-20261228T201304Z) |
| M3 | manual-post-release | PASS | PyPI, after M2 | the owner gives their consent in words, tags the merge commit `v0.25.6` and pushes the tag, approves the `pypi` deployment, and opens the project's page on PyPI | the owner's words: 0.25.6 is on PyPI and its links open the site | balajilx, 2026-12-28T20:16:38Z: "pypi lists 0.25.6 now and verified documentation and homepage links that lead to intellirig.dev" (test-runs: manual-H-39-plan-M3-20261228T201638Z) |

## Post-implementation audit

The record is the audit under the unit's number. It holds:
- the scan at the start;
- the lookup at code complete, over the staged change, with every path asked, those that returned nothing
  included;
- each handoff's reproduction as L2 ran it, before and after the change;
- what the removal commit's test showed (decision 6);
- A1 to A9 and L1 to L3, with section J's steps and what each found;
- the two addresses' answers at code complete;
- the staged file list;
- the documentation sweep, each document read and its result;
- the standard passes that apply: every test that asserts a changed sentence, over every test folder
  (`an-asserted-line-moves-with-its-test`); every caller of `surface.merge` and of `find_approval`, found by
  import (`signature-sweep-resolves-aliases`); each new test checked against what production feeds
  (`test-on-the-inputs-production-passes`);
- findings: the hook staging a file after the gates as the first occurrence of its shape; the lint and the
  grammar disagreeing about one token, and `rig verify` alone not catching a program that cannot start, each
  as an occurrence of a shape the audit names or of a rule the owner reads it under; the agent's process
  slips.

## Release runbook

Written at code complete, under the unit's number. The steps, each the owner's unless said:
1. Merge the pull request once `tier 1` passes and P1 shows no job past the mark.
2. `gh workflow run live.yml -R InsightOpus-Inc/IntelliRig --ref main`; the agent reads the result (P2).
3. Tier 3 on the merge commit, from a clean worktree the agent makes (P3).
4. The agent runs the publish check against the merge commit, read-only (P4).
5. The rehearsal on TestPyPI, the page's links looked at (M2).
6. The consent in words, the tag `v0.25.6`, the `pypi` deployment approved (M3). The agent reads PyPI's record
   and verifies the wheel's attestation.
7. The records commit: the publication's rows, and the handoff that tells the reporting project what shipped
   and what it runs (`rig update --to 0.25.6`, then its own three acceptance lists).
8. The repository page's website address and social preview on GitHub, which only the owner sets.

## Rollout: NONE

## Deliberately not built

- **A queued message accepted as the person's words** (D-H-16-1): left by its row.
- **An overturning that names an amendment or a ruling's id** (O2): D-H-39-1.
- **The hook holding the ledger back** (O3), and **an update that stops for a changed workflow** (O5).
- **Steps of a project's own in the generated workflow** (O5): D-H-39-2.
- **Narrower bars, or a wider label column** (O4), and **plotting a short record by order of events**
  (D-H-4-1): the bars are cut at the edges and nothing else on the page moves.
- **A test that runs the page's script**: it needs a JavaScript runtime the suite does not have; M1 is where
  the drawing is checked.
- **Removing a stale entry from a project's surface** (the handoff's 10.5): a migration's work when an entry
  stops shipping.
- **What `--status` does not report before `rig approve` and the commit's plan gate** (D-H-31-5), and
  **`rig release_artifacts` at `rig init`** (D-H-37-2): open, with their new sightings recorded.
- **The other four findings of running beside another tool** (D-H-39-3), **the story's figures without
  people** (D-H-39-4), and **the four requests of O9** (D-H-39-5 to D-H-39-7, and the roadmap's issues).
- **The linter and the guard and paper drafts** (`drafts/H-40-plan.md`, `drafts/H-41-plan.md`).

## Standing rulings

- `plans-progress-in-sequence`: the owner placed this unit ahead of the drafts, which moved up one (decision
  19).
- `one-standard-throwaway-or-not`: the script that builds section D's five-day project is a file, linted
  before it runs.

Also read, not standing: `what-the-drafts-folder-is-for` (2026-12-20), under which this plan was first written
as a draft and the two older drafts were renumbered.

## Deferred

- [D-H-39-1 blocked_by:owner cat:harness files:core/intellirig/causal_grammar.py,core/intellirig/bench.py] An overturning can name a plan, a deferral or a rule, and lands on a plan's approval; it cannot name one amendment of a plan (`<plan path>#amendment-<n>`, the form the bench already gives an amendment's ruling) or a ruling of the rulings store, which the bench does not hold (O2). A downstream project reversed one decision of a plan with twenty-one amendments and could not say which. Unblocked by: the owner's ruling on which of the two forms an overturning takes, and on whether the rulings store's rulings are the bench's.
- [D-H-39-2 blocked_by:owner cat:harness files:core/intellirig/workflow.py,core/intellirig/config.py] A step a project adds to the CI workflow IntelliRig writes is replaced at every `rig update`, which names it since H-39 and does not keep it (O5). Unblocked by: the owner's ruling on a place in the config for steps the workflow runs before the judging.
- [D-H-39-3 blocked_by:owner cat:harness files:core/intellirig/init.py,core/intellirig/surface.py,core/intellirig/join.py] Four findings of a downstream project's trial of IntelliRig beside six other tools (2026-12-24, 0.25.2): `rig init` says nothing of an agent's skills folder another tool wrote, and the guard then refuses every call until a person declares it; a block another tool appends after the git hook's last `exit` never runs, and the next `rig join` drops it, with no word of either; a plugin installed for the user changes what runs in a session and is outside the surface check, which the documents do not say; a declaration stays in the surface after its tool is gone, admits whatever is put there later, and `rig surface` does not report it. Unblocked by: a reproduction of each here, and the owner's ruling on which the setup finds and offers to declare and which the documents state.
- [D-H-39-4 blocked_by:owner cat:harness files:core/intellirig/story.py] `rig story --json` holds people's addresses, so a site that shows a project's story makes its figures by hand in a throwaway clone. Unblocked by: the owner's ruling on a form of the story's facts with no person in it, and on whether a release publishes it.
- [D-H-39-5 blocked_by:owner cat:harness files:adapters/cursor/README.md,README.md,BOOTSTRAP.md] Cursor was renamed Grok Build (the record has it since 2026-12-09, in D-H-16-2), and 71 lines in 17 tracked files of the documents and the adapters still say Cursor; nothing says that the adapter is for the desktop app, or whether the terminal tool of the same name can use it (O9). Unblocked by: the vendor's documentation read for both tools' hooks, and the owner's word on the names of the adapter's folder and command.
- [D-H-39-6 blocked_by:owner cat:ops files:.github/workflows/publish.yml] The site learns of a release when a person runs its own script; a last job in `publish.yml` could tell it the tag, with a secret that reaches the site's repository alone, where the workflow reads none today (O9). Unblocked by: the owner's ruling on whether that secret is worth it.
- [D-H-39-7 blocked_by:owner cat:harness files:README.md,spec/roles.md] The site names a row "Judgment commons", a term the owner approved for it on 2026-12-23, and no document here defines it, so the site has no definition to cite (O9). Unblocked by: the owner's words for the definition, where roles are described.
- [D-H-39-8 blocked_by:owner cat:harness files:core/intellirig/surface.py,core/intellirig/update.py] From 0.25.6 an update keeps everything a project's surface holds, so an entry IntelliRig no longer ships stays allowed in a project that updates from before it was dropped: `PreCompact` among the events of a Claude Code settings file (0.20.0 to 0.22.0), and the guard's command as 0.19.0 wrote it (Amendment 1). Unblocked by: the owner's ruling between a migration for each such entry and an update that drops an allowance the fragment no longer names and the settings no longer use.

Not a deferral: one issue for each roadmap item (O9) is made on GitHub by a person, and is named in the
runbook only if the owner asks.

## Appendix: decision history

- 2026-12-28 (UTC): the owner asked for the next unit's plan from five attached handoffs and a screenshot of
  the story page, saying one or two of the handoffs might repeat what earlier units took. Two do: the handoff
  of 2026-12-23 on unpushed history (H-35) and the sweep handoff of 2026-12-24 kept in `drafts/` (H-37).
- Read while drafting, and different from what a handoff or the first reading assumed:
  - an overturning that names a plan's path lands on the plan's approval, not on its last amendment
    (`bench.py:147`, `:189-192`);
  - the surface merge the product-links handoff reports (10.2) is D-H-29-6, open since 2026-12-19;
  - `rig verify` is the only place a config command is started with no catch: the five others name the
    failure already;
  - the record already holds the renaming of Cursor (D-H-16-2's text), though no document uses it;
  - the site answers, which H-38's decision 17 waited on;
  - the bars pass the plot's edge on this repository's own page too, by 15 units of 1100.
- 2026-12-28T02:04:57Z: the owner placed the unit as H-39 with all eight candidates, asked for the deferrals
  to be created and for the duplicate content in `drafts/` to be cleaned up (decisions 19 to 22). The draft,
  written as `drafts/H-41-plan.md` behind the two older drafts, became this file, and the two drafts moved up
  one. Its decisions S1 (where the unit goes), S2 (which candidates) and S3 (the duplicate handoff) are
  settled by those words. The owner asked for the remaining decisions to be presented; they are O1 to O9.
- The first option considered for candidate 5 was a second `queued` call in `rig rule` and in the guard. It is
  dropped: three callers would each word the same refusal, and the guard would be edited.

## Recall refresh

<!-- refresh:auto:start -->
Written by `rig memory --refresh` at 2026-12-28T02:18:54Z: rules for the plan's work, and every rule tied to one of the 45 paths it names. Hash: the rule's latest manifest row.

| rule | route | sha256 |
|---|---|---|
| plan-vetted-against-the-codebase | task (rules_for_task over the plan's work) | a3d3f020655cece19ca710c8fd0744675b8d1ca21541034c01c3140d7ef02fda |
| a-records-commit-is-a-tested-commit | task (rules_for_task over the plan's work) | 96d739da617090210169bc038db1d3946f98951091abfac9699c12c82f76b91e |
| derive-conventions-from-the-corpus | task (rules_for_task over the plan's work) | b991c14da65386f771d5d7cf5ccd9a07b9699dc22244a1d5bb97f0e60a9cbdad |
| a-destructive-fixture-runs-first-where-nothing-can-be-lost | task (rules_for_task over the plan's work) | 96094e1cfbca54f7255a406652aeb86d2b440fe7d7ed98a6080840d1d55436d5 |
| a-change-the-guard-judges-by-leaves-every-repair-open | task (rules_for_task over the plan's work) | 54dc5d0b0713e744a34ce7a8a51a35f22e6aaa5b331011355d2df2635df1bb77 |
| the-documents-are-swept-at-the-end-of-every-unit | task (rules_for_task over the plan's work) | ae80460c522176e3e148112f8178e8c69de9e3c5a5d39f1473e893606e4be7a9 |
| an-asserted-line-moves-with-its-test | task (rules_for_task over the plan's work) | eeef40ef63bb17467f7420ee82c757ea741e0d8d74ee4111f6b800b2922b3572 |
| a-layout-change-ships-its-migration | task (rules_for_task over the plan's work) | 9fa4b8a7b86c38b6fbc0adf99934d69e29e48eedb73b1884675e8bc766ec2b11 |
| a-ci-job-keeps-a-margin-under-its-limit | task (rules_for_task over the plan's work) | 3bbadde40a215883b5a4a2079a45ac481ba27d57abcf08be3c91f56a3d961775 |
| a-requirement-added-after-approval-is-an-amendment | task (rules_for_task over the plan's work) | 81cb71761ff0a8d2c2d35a7bd47954a1d275f8d5d0c8c664b5bb1270bb45f0e5 |
| state-the-precondition-with-the-instruction | task (rules_for_task over the plan's work) | 375d880dce0d72e60dee77ae478ac224983157d224371b2cbaf9fd8b5731319d |
| the-plan-is-in-its-gate-form-before-the-owner-rules | task (rules_for_task over the plan's work) | fa1a2ed35e7881890af647e6aaa3711175200395f6beb7417c6987b11835bf22 |
| write-escapes-with-the-file-tool-not-a-heredoc | file (the lookup, `pyproject.toml`) | a98b109dd4501759f19989bed8014ce036342afa87e7d621795dbaa2a5d31e85 |
| scan-what-ships-at-the-start | file (the lookup, `spec/roles.md`) | b10638ead1d4de4a1280a653bba1055aaf7deb1fe66293e1705392a5aa757d83 |
| a-mode-variable-never-reaches-the-suite | file (the lookup, `core/intellirig/gates.py`) | 4275ff3a6811388fc1c8c7126ba5647c0cd15ec329d82ea9360c42fbc62495a6 |
| a-one-off-script-is-a-file | file (the lookup, `core/intellirig/gates.py`) | d00e820415dfc1873ff80673cc934825149a6eda4758547710ef618b68f1f584 |
| consult-the-operations-manual-first | file (the lookup, `core/intellirig/gates.py`) | 42edaf73101034b5c49808bcd4d78add176e79f51d2c4d5fb187684bc339135c |
| harness-surface-is-declared | file (the lookup, `core/intellirig/gates.py`) | 0b6e89e866b689ec509b04d5c927f2da9d733a7ff0acdf9cf2782860a4707867 |
| never-truncate-a-gate | file (the lookup, `core/intellirig/gates.py`) | 6e9b5e00236410d771f2a11a5a1253708ba86f1b1b6b553afcce51c70bd381d3 |
| the-catalog-is-rebuilt-after-the-last-edit | file (the lookup, `core/intellirig/gates.py`) | 9242ab920e1388aed5daf729729746fccc8739aba487fe7c3bbf1f751deb8255 |
| the-rig-checks-itself-before-green | file (the lookup, `core/intellirig/gates.py`) | 4a574bcac791444d66a26b669fc6822b8d4e686e5cb4e996aacf59bff0b7b71c |
| normalise-before-converting-a-fixture | file (the lookup, `core/intellirig/init.py`) | 79e79e773c75184c57810f3facaa06bab184624a1994a59137c3e3ba36d3d1d3 |
<!-- refresh:auto:end -->
