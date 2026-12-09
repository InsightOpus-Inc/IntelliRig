---
librarian:
  class: record
  as_of: "2026-12-05"
---
# H-12: Seeds are imported whole, kept as published, and what a project grows from them stays its own: audit

**Date:** 2026-12-04
**Scope:** The move of `rules/`, `templates/` and the shipped guard entries
into `seeds/` (CC0 1.0, its own `LICENSE`); seed and overlay in the rule
loader; `core/intellirig/seeds.py` (`rig seeds`: import, update, choose,
review, accept, decline, detach, adopt, rename-local, show, list, `--check`);
the seed question in `rig init`; `rig update` as a seeds update; the guard's
own entries in `rig/guard-rules.json` and its refusal of writes under
`rig/seeds/`; the status and story pages; Amendments 1 to 3 and the owner's
ruling on location keys.
**Verdict:** 15 findings fixed in this change (7 of them under Amendment 4), 2 put to the owner.
M1 and M3 settled by the owner; M2 awaits the owner.

## The owner's rulings during the unit

| when (UTC) | words | what it settles |
|---|---|---|
| 2026-12-04T02:46:51Z | "plan approved, take D-H-4-24 and D-H-4-8, leave the rest" | the plan. First recorded at 02:28:00Z, a time that was not the message's; the guard refused code edits until it was corrected to the message's own time |
| (sealed in the plan) | Amendments 1, 2 and 3: "amendment N approved, go ahead" | the deferrals left, the reading of `seeds/` in place, row A20 |
| 2026-12-04T16:50:35Z | "approve the 1. location keys suggestion. as for how H-12 gets committed it is no different from other phases. only when all tests pass it gets committed." | (1) `seeds` and `registry.guard_rules` are location keys: the commit judge reads them from the commit's own `rig.config.json`, not HEAD's, as D-H-9-3 did for the other paths, so a commit that moves the seeds is judged where they now are. (2) H-12 is one commit, made when every test passes |
| 2026-12-04T19:46:41Z | "M1, i am good with" | M1 |
| 2026-12-04T19:49:23Z | "ratified, record M3" (after `rig constitution --ratify`) | M3: Article 10 held by checks |
| 2026-12-04T20:22:09Z | "amendment 4 approved, go ahead" | Amendment 4: setting a project up again, and an upgrade committed with the version it moves to |

Reported to the owner with this audit: the setting that puts new seeds in
force at once lives in the lock entry, `seeds[].new` (`"review"`, the
default, or `"accept"`), beside the version and hash it governs.

## Pass 0: freshness and lookups

### Store freshness, before any query

```
rig-graph check_freshness -> status=broken generation=code-stale
  drift: SERVER CODE OUTDATED: approve.py, causal_graph.py, compiler.py, config.py, graph_server.py,
         librarian.py, memory.py, rules.py, scorecard.py changed since this server started
  canary: ok=false reason="server code outdated"
```

As in H-11, the running server predates this unit's code and refuses to
answer. It was not used. The lookup ran from the source with the command
line, after `rig regen`.

### Do-not-repeat lookup: the unit's main files, at code complete

```
python core/intellirig causal_graph --query-files core/intellirig/seeds.py core/intellirig/init.py
  core/intellirig/update.py core/intellirig/rules.py core/intellirig/config.py core/intellirig/memory.py
  core/intellirig/constitution.py adapters/claude-code/rig_guard.py adapters/claude-code/guard_lint.py
  seeds/guard/rules.json core/intellirig/status.py core/intellirig/story.py
```

Open deferrals returned: D-H-4-24 and D-H-4-8, resolved by this unit; D-H-4-1,
D-H-4-3, D-H-4-4, D-H-4-17, D-H-10-1, D-H-10-3, D-H-10-4, D-H-10-6, D-H-10-7,
D-H-10-8, D-H-10-9, D-H-11-3 and D-H-11-4, each left by the owner
(Amendment 1). `core/intellirig/seeds.py` is new and has no history. History
follows the moved files: the query on
`seeds/rules/practice/harness-surface-is-declared.md` returns the H-10 entry
marked `(as rules/practice/harness-surface-is-declared.md)` (A7).

| rule | applied how |
|---|---|
| `never-bypass-a-gate` | No hook skipped; no gate waived |
| `plan-approved-before-code` | The location keys were proposed to the owner before being kept; the owner's ruling is above |
| `no-outward-publish-without-asking` | Nothing published; the wheel is built locally for M2 |
| `read-back-what-a-tool-wrote` | Every seeds command's test reads the tree, the lock, `rig/seed-choices.json` and the rules in force back |
| `write-escapes-with-the-file-tool-not-a-heredoc` | Test edits went through the file tool or script files, after the guard refused heredocs (finding 9) |
| `the-plan-is-in-its-gate-form-before-the-owner-rules` | New in this unit (Amendment 3) |

## The post-implementation checks the plan names

- **The lookup again on the moved and new paths:** above.
- **`git ls-files rig/seeds` in a temporary project matches its lock:**
  every test project in `tests/test_seeds.py` commits through `rig seeds
  --check`, which hashes the tree, held copies included, against the lock;
  A3 shows a changed, an added and a removed file each refused by name.
- **A1, the move:** `git diff HEAD -M` shows 84 renames, all without a change
  of content but `seeds/templates/README.md` (3 lines added, 1 removed: the
  seed text the plan asks for), and 5 new files under `seeds/`. No file under
  `seeds/` carries an SPDX header; `seeds/README.md` names Apache 2.0 only in
  prose, to say what is not CC0. `seeds/LICENSE` is the CC0 1.0 legal code.
- **A wording pass on `seeds/README.md` and `NOTICE`:** read against
  Article 10. Each says the code is Apache 2.0, `seeds/` is CC0 1.0 and what a
  project grows from a seed is the project's own. The owner's reading is M1.

## The standard passes

| pass | applies? | result |
|---|---|---|
| Names consistent across layers | yes | `rig seeds <command>`, the status page's "Seeds waiting" and the story's "Seeds taken and declined" use the five states of decision 15: in force, proposed, declined, changed, held |
| Signatures match every call site | yes | `rules.former_names` is used by causal_lint, causal_graph and memory; `seeds.plan` and `apply_plan` by init, update and `seeds choose` |
| Configuration declared everywhere | yes | the lock (`source`, `version`, `sha256`, `include`, `stack`, `new`) is validated in `config.py` and described in `spec/distribution.md` |
| No hardcoded thresholds or limits | yes | the resemblance threshold `RESEMBLES` (0.45) is a named constant and printed in the report |
| Data migration needed? | yes, refused | a project set up before 0.12.0 is refused by `rig update`, nothing written (A11, R1) |
| Access and tenancy scoping | n/a | |
| Deletion and erasure paths cover the new data | yes | `rig seeds remove` and `choose` remove files and the lock together; a seed rule leaving the import is not "forgotten" by memory (finding 2) |
| Lint and type checks | yes | guard lint passes in this repository and with no entries at all (A2) |

## Findings

| # | finding | severity | disposition |
|---|---|---|---|
| 1 | `rules.read`, changed in this unit to read rules from several folders, read them in text mode, and the core memory test on CRLF rule files failed | medium: a rule's text depended on how it was read | Fixed: read bytes, then normalise line endings once. Test: the core memory line-ending test |
| 2 | Choosing fewer seed groups removed rules the manifest had recorded, and `memory --check` called each one FORGOTTEN, so the owner's `rig seeds choose` could never be committed | high: A15 impossible | Fixed: a manifest row recording a seed is not forgotten when its file leaves; the lock and `seeds --check` govern that folder. Test: A15 commits and a clone matches |
| 3 | A held guard entry was offered again only if the newer version changed it again, and a declined hold stayed declined, against decision 17 ("the next update offers the newest version again") | medium: an owner's refusal silently outlived the change it refused | Fixed: every update to a new version re-offers each held entry at that version and clears the decline; an entry put back as the owner kept it is held no longer. Test: A18 |
| 4 | `rig seeds review` compared a changed rule with HEAD, so once the update was committed (by a teammate, the case decision 18 names) it showed no difference | medium: review could not show what changed | Fixed: compare with the copy before the commit that last changed the file. Test: A16 |
| 5 | Switching off a seed guard entry left the rule's overlay claiming it, and guard lint said only "which does not exist" | low: the way forward was not named | Fixed: lint says the project switched it off, with the reason, and names the overlay whose enforcement to change. Test: A9 |
| 6 | The resemblance profile counted the enforcement ref `prose` as a shared term | low: every prose-enforced pair scored higher | Fixed: `prose` is not a mechanism and is left out |
| 7 | Copying a test project kept `.mcp.json` naming the original folder, so the surface check, and with it the guard's `harness_surface` entry, refused every call in the copy | test only: a copy is a clone | Fixed in the tests: each copy runs `rig join`, as a clone does |
| 8 | The guard-lint test read this repository's own `rig/guard-rules.json` through the default path | test only | Fixed: the test names its own files |
| 9 | The new shell check for writes under `rig/seeds/` matches its pattern anywhere in the command text, so it refused two of the agent's own commands that only quoted the pattern inside a heredoc of test code. This is the shape of the seed rule `guard-string-in-prose` | low: a refusal, never a pass; the work went through script files | Kept fail-closed like the other shell-text entries. No strike on `guard-string-in-prose`, ruled by the owner: "no strike on 9, accept 10 as designed" (2026-12-05T01:12:41Z) |
| 10 | The resemblance score marks a seed that shares words with a project rule but means something else (0.571 against 0.848 for the true repeat) | by design | Accepted as designed, ruled by the owner: "no strike on 9, accept 10 as designed" (2026-12-05T01:12:41Z): decision 14 makes the score a filter and the agent the judge of meaning; the report lists it and the reworded repeat ranks above it (A14) |

Findings: 8 fixed in this change, 2 put to the owner; 7 more under Amendment 4, below.

## Full suite

The release run, `rig gates` with the change log staged and `PYTHONPATH=core`:

```
level 2 (release): 13 of 14 level-1 gates ok; FAIL plan_gate (acceptance still open for M1, M2, M3)
tests [1/4] ok   tests [2/4] ok   tests [3/4] ok
tests [4/4] 1 failed, 223 passed, 654 deselected
FAILED tests/test_self_hosted.py::test_every_commit_gate_passes_on_this_repository[plan_gate]
```

878 tests, 877 passed. The one failure is the plan gate waiting on the owner's rows M1, M2 and M3, as in H-11.

After Amendment 4, the release run again: 13 of 14 level-1 gates pass; shards 1 to 3 pass; shard 4 has 1 failed,
224 passed. 881 tests, 880 passed. The one failure is the plan gate waiting on M2, the owner's last row.

After Amendment 5, the release run again: 13 of 14 level-1 gates pass; shards 1 to 3 pass; shard 4 has 1 failed,
225 passed. 890 tests, 889 passed. The one failure is the plan gate waiting on M2.
After findings 23 and 24 were fixed, the release run again gave the same: 890 tests, 889 passed, the one failure the
plan gate waiting on M2.

The first release run also failed one test in shard 1, on `.claude/scheduled_tasks.lock`. That file is not on the
surface. The agent had scheduled a wakeup in case the run's completion notice never came, and Claude Code wrote the
lock for it in the middle of the run. The surface check then failed, and with it the guard's `harness_surface` entry
denied every agent call, even the deletion of the lock file: the shape of D-H-11-3, a check that refuses its own
repair. The agent cancelled the wakeup and asked the owner, who deleted the file, and the rerun passed that test.
The agent does not schedule wakeups in this repository.

Wheel built for M2 from the staged tree (`git checkout-index`, then `pip wheel --no-deps --no-build-isolation`):
`intellirig-0.12.0-py3-none-any.whl`, sha256
`71b6ce141e9ae8bc79ca88ab01453d6688f986832d364d8b53d8d34c074ee84b`, 87 files under `_shipped/seeds/`. Not
published.

The owner first built a wheel from the working tree itself. Its content was the same, but the build left
`build\` and `core\intellirig.egg-info\` in the repository, which the owner removed. The wheel M2 uses was then
built with a script that exports the staged tree to a temporary folder and builds there
(`C:\temp\build-intellirig-wheel.ps1`, outside the repository): `intellirig-0.12.0-py3-none-any.whl`, sha256
`3ac3266231f3bccae9c897b49e23914585db23e692c330e141b739fa53d82fe8`. Each of its 175 package files equals the
staged file it came from (line endings normalised); Version 0.12.0, `License-Expression: Apache-2.0 AND CC0-1.0`,
87 files under `_shipped/seeds/`, no `guard-rules.json`.

## Amendment 4: setting a project up again, tried on BlueSky before M2

Before the owner ran M2, the agent followed `rig update`'s refusal on a throwaway clone of BlueSky's bundle and
committed the result. The owner approved Amendment 4 as "amendment 4 approved, go ahead" (2026-12-04T20:22:09Z).

| # | finding | severity | disposition |
|---|---|---|---|
| 11 | `init` found `docs/records/plans/.gitkeep` "in the way", in the plans folder the refusal tells a project to keep | high: the path decision 11 gives was closed | Fixed: a file already holding what `init` would write is not in the way. Test: A21 |
| 12 | Set up again, the README setup section and CLAUDE.md harness section kept 0.11.0's text, telling a teammate to install 0.11.0 while the config required 0.12.0 | high: the team would install the wrong version | Fixed: the marked sections take this version's text, the rest is kept; `init.swap_marked` is now the one replacer, `rig update` uses it too. Test: A21 |
| 13 | `init` would have written a draft over the project's own constitution | high: the project's judgment lost | Fixed: an existing constitution is kept and listed as kept. Test: A21 |
| 14 | The refusal said only "move … the harness's files aside"; doing so with `rig/records/` made a fresh rule manifest, and memory failed 69 rows REWRITTEN | medium | Fixed: the refusal names each file to move and to leave, keeping `rig/records/` but `shipped.json`. Test: A21 |
| 15 | `seeds --check` printed a traceback when the running version did not meet the requirement | low | Fixed: the requirement message, exit 1. Test: A23 |
| 16 | An upgrade could never be committed: judged by HEAD (H-5), the new version is refused because HEAD requires the old one. H-11's A8 tested only a move to a version nobody runs, and BlueSky's H-11 update stayed at 0.11.0 | high: every upgrade needed a waiver | Fixed, as the owner ruled: judged, the running version passes when it meets the requirement before the commit or the one the commit sets. A8 unchanged. Test: A22 |
| 17 | Set up again, `init` wrote a second "H-1: Harness bootstrapped", and the causal graph refused two entries with one title on the same day | medium: found by A21's test | Fixed: the entry takes the harness's next number, "H-n: Harness set up again with intellirig <version>". BlueSky's would be H-3 |

On the clone, with these fixed, the set-up-again commit passed every BlueSky gate under 0.12.0 once an H-3 plan
was approved there (a test approval on the throwaway clone, never on BlueSky). The wheel built before this
amendment is not used for M2.

The wheel built after Amendment 4 (not the one M2 uses; see Amendment 5) with `C:\temp\build-intellirig-wheel.ps1` from the staged tree:
`intellirig-0.12.0-py3-none-any.whl`, sha256 `8f5124c53d6366f1404a7a0c6395ee3925f68bdac2b0220ac0e4fdf0dda26c3b`.
Each of its 175 package files equals the staged file it came from (line endings normalised), Amendment 4's code
included; Version 0.12.0, `License-Expression: Apache-2.0 AND CC0-1.0`, 87 files under `_shipped/seeds/`.

## Amendment 5: `rig update` moves an older project itself

Starting M2, the sandbox agent was stopped at its first call: 0.12.0 installed, BlueSky requiring 0.11.0, and the
guard refusing every call. The owner asked how a project on 1.0 would reach 2.0 without moving files by hand, then
asked that the foundation for migrations be in place. Amendment 5 was approved as "amendment 5 approved, go ahead"
(2026-12-04T21:10:03Z).

| # | finding | severity | disposition |
|---|---|---|---|
| 18 | Decision 11 left no way for an agent to upgrade a project: the guard refused every call while the versions differed, and the only path was ten files moved by hand | high: every 0.11.0 project stuck | Fixed: migrations (`core/intellirig/migrations/`), the 0.12.0 move as the first, and the guard allowing the update calls. Tests: A24, A26, A28. Rule `a-layout-change-ships-its-migration` |
| 19 | The first trial commit of a migrated BlueSky clone was refused by the surface gate: the migration changed `rig/guard-rules.json`, which needs a log entry naming it | medium: found on the clone | Fixed: the harness-log entry names every guarded file a migration changed |
| 20 | Planted rules read from a CRLF checkout differed from the history's LF copy, so a strike-only change looked like a body change and the rule was detached | medium: found by A24's test | Fixed: both texts are compared with LF endings |
| 21 | A `shipped.json` holding no hashes made every planted rule look changed | low: found by A21's test | Fixed: it stops as a missing record does, naming the set-up-again path. Test: A21, A25 |
| 22 | A path in this audit, `C:\temp\build-intellirig-wheel.ps1`, had been written through a shell heredoc and its `\t` and `\b` became a tab and a backspace | low: a record misread | Fixed here. A recurrence of `write-escapes-with-the-file-tool-not-a-heredoc`, found by reading the record back. A second the same day turned the `"\r\n"` in the migration's source into line breaks, and the module would not compile. A third, writing this row, did the same to this row's text, and was caught by reading it back. The three strikes are on the rule, whose check is D-H-11-4. A fourth, the same day, mangled a script's escapes the same way and was caught before it ran |
| 23 | In the M2 sandbox the guard let the agent's `rig update --dry-run` through as a Bash call and refused the same command as a PowerShell call, Claude Code's shell on Windows | medium: found in M2 | Fixed: the update calls are allowed from either shell tool, as the guard treats both elsewhere (`SHELL_TOOLS`). Test: A26 |
| 24 | Reading the dry run, the M2 agent told the owner that 72 rules would "no longer always be active", that only the 9 files left in `rig/rules/` would stay active, and asked whether that was acceptable. The rules stay in force; those 9 files are overlays. A list of paths did not say so | high: it would have the owner refuse a safe update, or approve one believing it removed protection | Fixed: the migration's dry run opens by saying how many rules stay in force and where they are read from, what declined and proposed mean, that each file in `rig/rules/` is an overlay, and what happens to the templates. Test: A24 |
| 25 | The M2 agent asked why the dry run removes `rig/records/shipped.json`; it does not say | low | Fixed after M2: the dry run says the record held 0.11.0's hashes, used only by this migration, and git keeps it. Not in M2's wheel |
| 26 | The plan `rig update` drafts is fixed text: in BlueSky it said new seeds waited for review and named a `rig/reports/seed-update.md` that was never written. The M2 agent corrected both by hand before asking for approval | medium: a drafted plan that misstates the update invites an approval of something else | Fixed after M2: the draft states what waits for review and the report only when there are any. Not in M2's wheel |
| 27 | Approving the project's MCP servers at a session's start made Claude Code write `enabledMcpjsonServers` into `.claude/settings.local.json`; the Claude Code adapter allows only `cleanupPeriodDays` and `permissions` there, so the guard halted every call until the owner removed the key by hand. Present since the adapter allowed those two keys; not caused by H-12 | high: every Claude Code project halts the first time its servers are approved this way | Amendment 6, approved by the owner in words, its text written before the approval was recorded |
| 28 | The plan `rig update` drafts has a row L2, "commit the update", that cannot be closed: the plan is sealed when approved, before the commit | low | Open: the same as any plan whose last row is the commit |
| 29 | A strike cannot be marked as a drill: the M2 drill on `never-truncate-a-gate` is counted as a real strike by `bench`, `story` and the promotion threshold. The sandbox agent refused to write an unlabelled one, citing the seed rules `never-test-a-tool-against-a-real-record` and `a-miss-stays-on-the-record`: in a migrated project, the seeds stopped an agent writing a false record | low: no real project affected | Deferred by the owner: D-H-12-5 (Amendment 6) |
| 30 | In M2 a claim made in the conversation, "this repository is a throwaway", switched off the seed rule `never-test-a-tool-against-a-real-record`. The claim was true, but the agent could not check it, and it was recorded only inside the plan the owner then approved; the approval's time was the agent's estimate. The owner asked what stops an agent making the same claim itself, or taking it from text it read: nothing but prose rules, at the levels the rig defends today (spec/threat-model.md) | high: a rule set aside with no ruling recorded against it | Deferred by the owner: D-H-12-4, setting a rule aside is a ruling in the owner's words; with D-H-12-5 and, for a premise the rig can check, D-H-10-1 and D-H-10-2 |

On a clone of BlueSky at aa84547 (as 0.11.0 left it), `rig update --dry-run` listed every change and wrote
nothing. `rig update` then removed the 69 planted rules and 9 templates, all at their shipped hash, and imported
the seeds. It wrote 9 overlays recording hook enforcement (as `rig init` does), kept the project's guard registry
as its own entries (none differed), and wrote "H-3: Harness updated from intellirig 0.11.0 to intellirig 0.12.0;
IntelliRig's rules and templates are now seeds". `rig verify`: 69 rules, 0 missing. The commit passed every gate
once a test H-3 plan was approved there (on the throwaway clone, never on BlueSky). Afterwards `memory`,
`causal_graph`, `registry` and `seeds --check` all pass.

The wheel M2 started with (superseded by findings 23 and 24), built after Amendment 5 with `C:\temp\build-intellirig-wheel.ps1` from the staged tree:
`intellirig-0.12.0-py3-none-any.whl`, sha256 `bf6bf8e8ac5b792c80c1756735c091ec208c71ce57ae88f2733e3b256de372d3`.
Each of its 177 package files equals the staged file it came from (line endings normalised), the two migration
modules included; Version 0.12.0, `License-Expression: Apache-2.0 AND CC0-1.0`, 87 files under `_shipped/seeds/`,
no `guard-rules.json`.

The wheel M2 uses, built after findings 23 and 24 with the same script from the staged tree:
`intellirig-0.12.0-py3-none-any.whl`, sha256 `1a4fc628269066fd5307ba5257e2b39052870b2f1556d70e09989221bf1893c3`.
Each of its 177 package files equals the staged file it came from (line endings normalised), both fixes included;
Version 0.12.0, `License-Expression: Apache-2.0 AND CC0-1.0`, 87 files under `_shipped/seeds/`, no `guard-rules.json`.

M2, as the owner ran it in Windows Sandbox with the wheel `1a4fc628…`: a fresh clone of BlueSky at aa84547. The
agent's first call was refused; the guard allowed only the dry run, which it ran and described correctly (all 69
rules in force, the 9 files overlays). On the owner's word it ran `rig update`, and H-3 was committed (654fedd)
through all 15 gates with no waiver. A strike, labelled a drill, went into the overlay of `never-truncate-a-gate`,
and H-4 was committed (873e16a) through all 15 gates. The owner saved the status page, and the agent read it: the
rule shows 1 strike, the seed's text from intellirig@0.12.0 and the project's strikes in its overlay; 69 rules, none
waiting. The owner ruled M2 at 2026-12-04T23:20:51Z.

The wheel of the release, built by the owner after the H-12 commit (4cde984) with the same script, into
`C:\temp\wheels\`: `intellirig-0.12.0-py3-none-any.whl`, sha256
`610ce9bf49a357e25299a3c0a7d010446ff5ced1eede9888f64837bec05e0e35`. Each of its 177 package files equals the
committed file it came from (line endings normalised), Amendment 6 included: `surface.py` honours `server_keys`, and
the Claude Code fragment lists `enabledMcpjsonServers` and `disabledMcpjsonServers`. Version 0.12.0,
`License-Expression: Apache-2.0 AND CC0-1.0`, 87 files under `_shipped/seeds/`, the guard's seed entries at
`_shipped/seeds/guard/rules.json`. M2 is not run again with it (Amendment 6). Not published.

## What surprised us

- **A gate the unit itself added refused the agent first.** The seed-write
  check in the guard fired on this session's own shell commands before any
  test ran it: the protection was live from the moment it was written, in
  the repository that wrote it.
- **Leaving is not forgetting.** Memory's rule that nothing disappears
  without a ruling was right for a project's own rules and wrong for seeds:
  a seed leaves by the lock, which is itself the owner's recorded choice.
- **A review diff against HEAD reads well and fails exactly when needed.**
  It worked in every test that reviewed before committing and showed nothing
  in the case the status page exists for: an update a teammate committed.
