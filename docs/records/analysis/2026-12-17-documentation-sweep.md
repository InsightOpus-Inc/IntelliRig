---
librarian:
  class: record
  as_of: "2026-12-17"
---
# Documentation sweep: the living documents against IntelliRig 0.21.0, 2026-12-17

**The owner's bar (2026-12-17):** "lets make sure documentation is pefect based
on whatever work has been done so far. i suspect readme and such could have
gaps due to lack of consistent doc sweep".

**What this is.** A read-only audit of the 35 living documents (5,957 lines)
against the code at commit `6ab7553` (0.21.0). Five reviewers each read a
group of documents line by line against the code and reported only what they
could cite in code. Nothing in the repository was changed. This record is
true as of its date; the unit that corrects the documents is H-28, and what
that unit did with each line is in its audit, not here.

**How to read a line.** `number kind | document:line | what the document says
| what the code does (file:line) | the correction`. Kinds: wrong, stale,
missing, broken, inconsistent; `(small)`, `(low)` and `trivial` mark a line of
little consequence. `[v]` marks a line the session's agent checked against the
code again after the reviewer reported it; all fourteen so marked held. Line
numbers are those of commit `6ab7553`.

**Totals.** 150 findings: 68 missing, 45 wrong, 19 stale, 11 inconsistent, 2
broken, 5 of the smallest kind. Group A 24, B 34, C 26, D 33, E 33.

## Structural cause

- release.docs_describe ties 71 of 104 code files to a document; 33 are tied to none: config.py, roles.py, skills.py, sessions.py,
  testmap.py, oracles.py, privacy.py, ratchet.py, units.py, verify.py, command.py, contribute.py, moves.py, mark.py,
  code_graph_fresh.py, graph_server.py, mcp_server.py, mcp_stdio.py, __init__.py, nine seeds/templates files,
  the three workflows, rig.config.example.json, product.json.
- Documents with no map entry: SECURITY.md, CLAUDE.md, seeds/templates/README.md, packs/supply-chain/README.md, spec/README.md,
  spec/roles.md, spec/sealed-mode.md.

## Group D: adapters and the guard

Seed table: 25 rows = 25 entries, ids/kinds/decisions all match.

1 wrong [v] adapters/claude-code/README.md:21 | mcp.example.json "filled in as .mcp.json by rig join" | nothing reads it; join builds .mcp.json from mcp_servers (join.py:111-115); two servers rig-graph, rig-docs (init.py:427-434) | "not copied: an illustration"

2 stale adapters/claude-code/README.md:6,140-142 | "the graph server" | two servers declared (init.py:430-434); cursor README says both | name both, give rig-docs line

3 wrong [v] adapters/claude-code/README.md:240-241 | version mismatch "blocks everything" | when project requires older than running, `rig update [--dry-run]` let through (guard.py:135,176-190); SessionStart/PreCompact never refused (172-175)

4 missing [v] adapters/claude-code/README.md:184-189 | kinds list omits script_check | KINDS (rig_guard.py:106-107), needs language (214-215)

5 inconsistent adapters/codex/README.md:30-33 | `codex mcp add rig-graph -- <python> -m intellirig.graph_server <REPO>`, same for rig-docs, "install prints the exact line" | init prints rig-graph line with no repo arg and no rig-docs line (init.py:1228-1230); code question too

6 missing adapters/claude-code/README.md:270-276,56 | plan check = approval message in a user turn | also plan_problems: approved.by, required sections, seal, acceptance table, Standing rulings, recall refresh (plan_gate.py:212-246); deferral record also allows

7 missing adapters/claude-code/README.md | built-in seed_write refusal (rig/seeds/) not described (rig_guard.py:475-505, 803-805)

8 stale spec/memory.md:126,210 | replay needs = pattern tags; Pending: needs from rules-read | replay already takes rules-read (memory.py:1144-1150); health check 7 still tags only (860-876)

9 stale [v] spec/surface-and-registry.md:69-70 | fires list lacks `push` | registry.py:47

10 missing spec/surface-and-registry.md:63-78 | `network` key and rule not described | registry.py:48,51-53,236-244

11 missing adapters/cursor/README.md:46-90 | no "no turn-end check" bullet (codex has it :105-107) | cursor hooks.example.json:4-25; cursor_guard.py:100

12 missing/inconsistent adapters/codex/README.md:72-81 | bare PowerShell on Windows read as shell not stated; neither README cites D-H-27-6 | script_check.py:936-937,1046-1055

13 missing spec/threat-model.md:45-50,9-11 | levels table omits: commit/push/remote ask entries, unasked publish, script check, roles --ci; workflow also on pull_request_review (workflow.py:95-100)

14 wrong(small) adapters/claude-code/README.md:218-222 | sessions log line fields | also agent, transcript path, source/trigger; CC model at SessionStart only; version not written by this guard (rig_guard.py:952-976,1013-1021)

15 missing spec/memory.md:19-22,213-218 | forgotten rule cases | `formerly` (memory.py:184-190; rules.py:299-305) and gone seeds (169-172) do not fail

16 missing spec/memory.md:71-77 | --json, --limit flags; personal mode --replay note (memory.py:1222-1226,1256-1258)

17 missing spec/surface-and-registry.md:58-61,80-99 | registry sections level1, level2, mcp_servers, session_rules, oracles, scanner_pins, mcp_servers_not_launched; --list (registry.py:325-344,381)

18 wrong(small) spec/rulings.md:46-47 | unproven "every listing says so" | only `rule --list` (rulings.py:212-217); memory index does not (memory.py:462-463) | doc or code, owner's call

19 missing(small) spec/rulings.md:16-31 | role rulings' extra fields; `by` = reviewer login (roles.py:340-344)

20 wrong(small) spec/rulings.md:31 | claims, evidence optional | no flag writes them (rulings.py:251-260,278)

21 missing(small) [v] spec/roles.md:104-105 | token: GITHUB_TOKEN read first (roles.py:244-248); --list, --checks not named

22 stale(small) adapters/codex/README.md:21 | "writes both" above a list of three

23 missing(small) adapters/codex/README.md:108-113 | agent version `unknown` for Codex (codex_guard.py:161-162; sessions.py:274-277)

24 missing(small) adapters/claude-code/README.md:255-266 | script over 1 MiB refused; unreadable named script refused (script_check.py:988-997)

25 missing(small) adapters/claude-code/README.md:184-185 | path entries: `outside`, `tools` (rig_guard.py:216-218,743-745)

26 stale(small) adapters/claude-code/README.md:15 | rig_guard.py "a PreToolUse hook" | also Stop; records SessionStart, PreCompact (1011-1018)

27 missing(small) adapters/claude-code/README.md:278-280 | script check also imports the core (rig_guard.py:670-682)

28 missing(small) adapters/claude-code/README.md:202-207 | trace = tool calls only; in-source trace path adapters/claude-code/.trace

29 small spec/surface-and-registry.md:25-27 | {PYTHON} matches any interpreter (surface.py:64-72)

30 small spec/surface-and-registry.md:29-31,77-78,82 | record in either log; `// RIG:` too, first 10 lines; scope in a project = package modules + packs

31 small spec/memory.md:14,112-113 | manifest row also seed, overlay; retention fails when unset too (memory.py:1020-1028)

32 small spec/threat-model.md:71 | Read/Grep on secrets refused: Claude Code only; cursor cites only D-H-13-2, codex only D-H-10-10

33 trivial adapters/claude-code/README.md:74,57 | live_system_probe omits mongo; gate_bypass omits `rig join --leave`

Unverified: shellcheck-py platforms; "not run in a live Codex/Cursor session"; contract "as read on 2026-11-28"; deferrals open per change log only.

## Group B: install and update

1 wrong BOOTSTRAP.md:244-247,292-295 | hook manager: add one entry, don't change hooksPath | rig join refuses when hooksPath set by another or foreign hook present (join.py:85-97); verify MISSING (verify.py:78-86); surface gate fails (surface.py:165-171)

2 missing BOOTSTRAP.md:572,640-656; SKILL.md:139-141 | "rig update asks yes or no" | offers asked only at a terminal; by an agent all declined and listed (update.py:356-364,710-712,777)

3 wrong BOOTSTRAP.md:69-72; spec/distribution.md:158-161 | wheel folder "never written into a file the project commits" | kept out of manifests only; written into Development setup and CLAUDE.md/AGENTS.md section (init.py:365-369,386,560-562,611-612)

4 stale BOOTSTRAP.md:350-353 | memory.enforce "can be set to true" | install sets it (init.py:472-475)

5 missing BOOTSTRAP.md:414-418,483-490; distribution.md:82-83 | rig remove | guard refuses it from an agent (rules.json:123-129 person_only_rulings)

6 missing BOOTSTRAP.md:113-115,404-412; SKILL.md:48-55; distribution.md:76-83 | personal mode: Claude Code only (init.py:209-214); requirement must be auto/none (215-217) while suggested_answers carries one (1381-1384)

7 wrong BOOTSTRAP.md:590,661-662 | update changes only requires/packs/seed lock/accepted offers | also release.docs_sweep_from and docs_describe (update.py:346-353,519); separation.harness with the pack (520-523)

8 wrong BOOTSTRAP.md:276-277,392-394; distribution.md:110 | join registers servers "with each agent" | only .mcp.json and .cursor/mcp.json (join.py:49,101-116); Codex by hand + /hooks trust; personal mode with tracked .mcp.json prints claude mcp add lines (103-110)

9 wrong BOOTSTRAP.md:396-397 | before install "git refuses every commit" | no hooks until rig join (githooks.py:3-11,92-104)

10 broken BOOTSTRAP.md:39-40 | `python preflight.py` | not in the wheel (setup.py:19-20)

11 stale BOOTSTRAP.md:212-214,436-437; SKILL.md:131-133; distribution.md:107,173-178 | workflow triggers | also pull_request_review, pull-requests: read, `rig roles --ci` step (workflow.py:94-104,135-144)

12 missing BOOTSTRAP.md:640-652 | update's offers list omits skills_gate, harness-level runs (verify, mcp health), code graph fresh (update.py:262-265,278-282; init.py:452-453); offered gates asked not added

13 wrong BOOTSTRAP.md:476-479 | CI installs "from the wheel or index the project names" | pip install intellirig==<v> from default index (workflow.py:44-66)

14 missing BOOTSTRAP.md:159-165,229-285,364-367,664-665 | by-hand install lacks: constitution --init, config keys init writes, .gitattributes/.gitignore lines, pack files, classify --adopt, the record format update needs (update.py:68-78)

15 missing SKILL.md:84-85; BOOTSTRAP.md:138-139 | suggested_answers lacks classify_data, script_gate keys (init.py:1381-1384,1484,1494)

16 missing BOOTSTRAP.md:375-377 | regen: stage rig/records/ | also rig/memory.md, AGENTS.md markers, .claude/skills/ (memory.py:414-420,547-553; join.py:189-213)

17 inconsistent BOOTSTRAP.md:577-581 vs SKILL.md:156-160 | seed-update choices | code gives SKILL's three: keep both, seeds adopt, seeds decline (seeds.py:309-313)

18 stale BOOTSTRAP.md:223-225 | answers file "cannot express level-2 runs in a container" | config answer merges release.level2 (init.py:495-496,507-509)

19 wrong BOOTSTRAP.md:119-120; distribution.md:66,137 | Development setup "in the README" | CONTRIBUTING.md when present, else README; or the agent file (init.py:410-411,1115,1126)

20 missing BOOTSTRAP.md:201-221 | what init writes omits git init, harness section in CLAUDE.md/AGENTS.md, .gitignore/.gitattributes lines, rig/rules/local/, plans folder, change log, rig/memory.md, overlays, classification files

21 missing spec/distribution.md:54-70,85-89 | "these and only these": lacks rig/memory.md, classification files; lists test-run log init does not write; no sessions ledger, no role skills; status stops at H-20

22 wrong spec/distribution.md:86-87 | ratifications under docs/records/ | rig/records/constitution-ratifications.json (config.py:50)

23 wrong BOOTSTRAP.md:84; SKILL.md:40 | questions JSON "four parts" | five, with for_the_agent (init.py:1525-1541)

24 inconsistent BOOTSTRAP.md:103-104; SKILL.md:43-44,48 | batch = no kind | no kind and no ask_when (init.py:1528-1533); order of mode question differs

25 inconsistent SKILL.md:18-36 vs BOOTSTRAP.md:29-40 | SKILL omits Python 3.10+, PowerShell 7 on Mac/Linux

26 wrong SKILL.md:147-148 | update refuses with uncommitted changes | only when a migration is due (update.py:738,753-758)

27 missing BOOTSTRAP.md:420-425 | promote also declares requirement, sets mode and unit check, gitignore lines, log entry, runs join+verify; refusals (promote.py:55-67,79-150,177)

28 wrong BOOTSTRAP.md:487-489 | remove --all "removes those too" | all but the harness log (remove.py:19-20,258-274)

29 inconsistent BOOTSTRAP.md:455-461 | CODEOWNERS block order/content vs workflow.py:174-184

30 missing BOOTSTRAP.md:329-336; SKILL.md:118-124 | harvest --dropped form; Claude Code memory only (harvest.py:7,28,104-124)

31 inconsistent BOOTSTRAP.md:397-399 | after update "installs it and carries on" | and runs rig join again (update.py:699-701)

32 wrong(small) spec/distribution.md:135-136 | requirement detection order: mise.toml before bare Python files (init.py:269-279)

33 missing(small) spec/distribution.md:29 | shipped data list (product.json:5-18; setup.py:24-32)

34 missing(small) spec/distribution.md:173-174 | rig update writes the workflow too (update.py:258-261,545-569)

Unverified: hashed pip step without --no-deps may fail on a runner (workflow.py:54-58); scanner "missing" text; transcripts claims; ShellCheck licence.

Text in code with the same errors: init.py:870 "dev dependency group" (writes harness group, :284); init.py:877 and join.py:99 omit pre-push; init.py:52-54 docstring on policy switches; init.py:392-393 "git refuses the commit"; rig.config.example.json:105 rig-graph tools lack rules_for_task; init.py:1381-1384 suggested_answers lacks two keys and offers a requirement personal mode refuses.

seeds/templates/README.md: no discrepancy.

## Group E: the remaining specifications and the pack

1 stale+missing packs/supply-chain/README.md:3,6-12 | "Five tools" | seven: + native (native.py:248-250), runners (runners.py:13,107-109) | "Seven tools", two rows

2 stale+inconsistent spec/bench.md:20-27 | a ruling is "one of four things" | six + amendments: delegated, ratified (bench.py:35-36,149-164); enforcers.md:103-104 and constitution.md:48 already say so

3 wrong spec/enforcers.md:94-96 | changed policy "takes effect when someone delegates again" | state refused, gate fails every commit until re-delegated (enforcers.py:157-161,222-223)

4 stale+inconsistent spec/enforcers.md:113-115 | "an agent with a shell could run --delegate" | guard entry person_only_rulings refuses it (rules.json:123-128); NOTE possible guard gap: pattern may not match `python -m intellirig.enforcers --delegate` / `intellirig.constitution --ratify` (read from regex, not run)

5 stale spec/librarian.md:71-72 | "Two kinds" classified by the harness | both logs living, plans record, scorecards generated (librarian.py:134-139)

6 wrong spec/causal-grammar.md:69-72 | lint failures list | also: no audit: token; audit path missing (causal_lint.py:114,120-125)

7 missing spec/causal-grammar.md | `plan:` token not described (causal_grammar.py:82; causal_lint.py:95-102); `files:` on the cause annotation

8 wrong(small) spec/causal-grammar.md:33-34 | legacy entries never failed | duplicate deferral id always fails (causal_lint.py:58-65); lookup keys on grammar.lookup_from (104-108)

9 wrong(small) spec/causal-grammar.md:103 | consent=ID | also ruling whose `closes` is ID; superseded never (settlement.py:187-192)

10 missing spec/causal-grammar.md:52,60-61,75-83,91 | lookup --check, causal_lint --report, causal_graph --write/--open, settlement --scope/--json

11 stale(small) spec/causal-grammar.md:87-89 | regen rebuilds... | also moves record and role skills (join.py:189-213)

12 wrong(small) spec/causal-grammar.md:47-48 | entry start | `* **` accepted too (changelog.py:29)

13 broken(small) spec/causal-grammar.md:116 | `intellirig/graph_server.py` | core/intellirig/graph_server.py

14 missing packs/supply-chain/README.md:191-193 | pins --propose, pins --pin (pins.py:292-293)

15 missing packs/supply-chain/README.md:210-211,46-49 | --allow-showstopper "<reason>", --out, record path, per-service baseline (release_scan.py:503-507)

16 wrong(small) packs/supply-chain/README.md:136-138 | answered "in an open plan" | any plan in the folder, open or closed (sweep.py:371,377-380) | doc or code

17 wrong(small) packs/supply-chain/README.md:144-145 | lockfiles read | also npm-shrinkwrap.json (sweep.py:144)

18 missing(small) packs/supply-chain/README.md | sweep --show/--json, exit 3; liveness settings and section; exempt, lockfile_root (settings.py:31,35,55-58; sweep.py:463-464,491)

19 missing spec/constitution.md contract 3,4 | labels enforced / written rule / kept by people (constitution.py:126-146,348-350)

20 missing spec/constitution.md:34 | only --ratify shown | --init, --template, --check, --json; template search order (constitution.py:305-313,329,357-363)

21 missing(small) spec/constitution.md:58 | nine articles (right) | + one when classification taken (classification.py:194-199)

22 missing spec/classification.md:46-57 | four more refusals (classification.py:100-105,143-149)

23 wrong(small) spec/classification.md:26 | article printed on a ratified constitution | also when there is no constitution (classification.py:202-206)

24 missing spec/rule-format.md:6-28,64-72 | fields formerly, retired (own rule); commands seeds adopt, rename-local (rules.py:289,299-305; seeds.py:753)

25 wrong(small) spec/rule-format.md:13 | rule_kind | read by no code

26 wrong(small) spec/rule-format.md:8 | name "equals the file stem" | nothing checks it

27 missing(small) spec/rule-format.md:52-54 | index.hook limit 240 chars (rules.py:103,119-120)

28 inconsistent seeds/templates/rule.md:4 | transfer "or one of the project's own scopes" | TRANSFER fixed to four (rules.py:28) | fix the template (shipped seed file)

29 inconsistent(small) seeds/templates/rule.md:36 vs spec/judgment-compiler.md:14 | `contained` defined two ways

30 missing(small) spec/enforcers.md:33-37,57-67 | --fires, --check, --json; `class` in descriptor (enforcers.py:270,341-347)

31 missing(small) spec/judgment-compiler.md:68 | contribute --list, --name (contribute.py:187-188)

32 missing(small) spec/librarian.md | config keys include, exclude, declared, adopt_requested (librarian.py:129-131); canary checks first topic (docs_server.py:127-131)

33 stale(small) spec/sealed-mode.md:241-242 | workflow triggers | also pull_request_review (workflow.py:95-98); workflow.py:7 docstring same omission

Map notes: settlement.py mapped to self-evaluation.md though specified in causal-grammar.md; rule-format.md maps rules.py only, not seeds.py.

Code, not a document: librarian.py:528 reads meta.get('triggers') though the field is `trigger`; contribute.py:44 keeps index, roles, retired, formerly in a draft.

Unverified: classification offer with no terminal; what `packs` switches; guard reading the constitution (pending, fits); the guard regex note.

Right (leads disproved): `rig classify` is an alias (__main__.py:25); "nine articles" is right.

## Group A: the overview documents

1 wrong README.md:210-215 | licence: Apache 2.0, every file has a header, LICENSE+NOTICE, nothing written into a project's tree | Apache-2.0 AND CC0-1.0, three licence files (pyproject.toml:15-16); seeds CC0 with no header; seeds ARE copied into the project (init.py:1423-1424)

2 stale README.md:106 | update "moves a project set up before IntelliRig was a package" | removed; pre-0.11.0 layout refused (update.py:171-185; tests/test_update.py:194-197); new seeds/guard entries arrive proposed (update.py:18-23)

3 wrong README.md:50-51 | until installed "their commits are refused" | no hook until rig join (githooks.py:3; join.py:10-12); CI holds

4 missing spec/README.md:13-43 | no rows: script check (H-27), sessions ledger (H-26), tests on every commit (H-23), status and story pages, naming gate (no spec text anywhere), commit-message gate, release artifacts + doc sweep, lookup tool, approve/units, ratchet, contribute, seeds, the pack, the skill; row 22 module list

5 stale spec/README.md:17 | code graph "pending" | code_graph_fresh.py ships the freshness check (H-17; config.py:393-396; spec/gates.md:168)

6 stale README.md:147-152 | init asks "a few" (6 named) | 14 questions, 15 with manifests (init.py:1389-1524)

7 missing README.md:80 | pack row omits sweep + its gate, native, runners; sweep runs for real here (rig/supply-chain.json:5)

8 wrong README.md:99 (and spec/README.md:32) | harvest "Implemented" | Claude Code only (harvest.py:28)

9 missing README.md:67-112,100 | no rows: story page, seeds (review/accept/decline/import), release artifacts + doc sweep gate, ratchet, sign-off/waiver; row 100 omits story, approve, units, verify, command, settlement, scorecard, oracles, memory, update, init, seeds; `rig approve` named nowhere

10 missing CLAUDE.md:35-36 | before a commit: regen | also librarian --write after the last edit (join.py:189-213; librarian.py:452); rule struck four times

11 missing CLAUDE.md:16-42 | short version lacks: unit + sign-off in subject, commit/push put to the person, selected tests on every commit and uncovered file refused, script check, pip install -r requirements-harness.txt once per clone

12 missing README.md:186-187 | suite also needs setuptools>=77 (tests/test_package.py:86; tests.yml:56)

13 missing AGENTS.md:33-45 | no rule "never commit or push on your own" (rules.json:92; BOOTSTRAP.md:541-543)

14 missing AGENTS.md:49-61 | map lacks skills/ (product.json:10), tests/, docs/, rig/, product.json, CONTRIBUTING.md

15 wrong AGENTS.md:61 | rig.config.example.json "every setting a project can vary" | 14 of 32 top-level keys (config.py:31-410)

16 missing AGENTS.md:27-28 | own files list lacks .claude, .github, .mcp.json, conftest.py, rig_store_guard.py, requirements-harness.txt (product.json:39-54)

17 wrong README.md:93 | regen rebuilds "every generated store" | not the document catalogue

18 wrong SECURITY.md:34-35 | findings answered "on the record (rig/supply-chain.json)" | that is the settings file; records in docs/records/supply-chain/ (settings.py:20,25; sweep.py:355,384-388)

19 inconsistent README.md vs spec/README.md statuses | librarian and memory "reports only" (README, right per fast-gates.txt:15,18) vs "off"; plans; enforcers; bench; constitution; classification pending notes differ; README:114-115 calls spec/README "the full component map" though it lacks rows

20 wrong README.md:78 | script commit gate "reports only until scripts.enforce" | the gate is offered, default no (init.py:1494-1504; config.py:635-638)

21 inconsistent README.md:178 vs :31,:133 vs BOOTSTRAP.md:48,56-57 | pip install "intellirig[shellcheck]" vs uv tool install without the extra

22 wrong(small) README.md:100 | `rig help` (every tool) | omits *_server modules and the aliases classify, test-runs (__main__.py:25-26,34,71) | doc, or code adds aliases to help

23 inconsistent(small) README.md:90; spec/README.md:24 | read gap named for Cursor only | Codex too (D-H-10-10)

24 missing(small) AGENTS.md:15-21 | no task row for a teammate's clone (BOOTSTRAP.md:382)

Unverified: README.md:112 bootstrap skill "run once" (a second live run recorded 2026-12-07); README.md:78 "linted when an agent writes it" holds fully for Claude Code only; SECURITY.md:14-16 and CODE_OF_CONDUCT.md:40 change when the repository goes public.

Right (leads disproved): `rig classify`, `rig test-runs`, `rig help` are accepted aliases; ../adapters/README.md exists; counts 111/63/48, six rules, fifteen overlays right.

CODE_OF_CONDUCT.md: no finding.

## Group C: contributing, gates, plans, self-evaluation and teams

1 wrong+inconsistent CONTRIBUTING.md:259; spec/plans.md:33 | --settle proves words "as `rig approve` does" | approve proves nothing against a transcript (approve.py:366-371; plans.md:129-131); --settle uses rulings.prove (test_runs.py:265-275) | "as `rig rule` does"; same text in test_runs.py:17 docstring

2 missing CONTRIBUTING.md:114-143 | "To commit" steps | lack: open approved plan (rig.config.json:179; plan_gate.py:547-550), Standing rulings + recall refresh (236-246), audit: citation, tools table, Documentation sweep (release_artifacts.py:297-306), sign-off (git commit -s)

3 missing CONTRIBUTING.md:129-132 | release "runs the whole test suite" | six level-2 runs: tests (4 shards), guard lint, memory health, mcp health (RIG_ALLOW_MCP_DOWN), oracles due (RIG_ALLOW_STALE_ORACLES), release artifacts (rig.config.json:106-118)

4 wrong spec/plans.md:21 | "A plan deferral is the only exemption" | dependency bot commit of manifests/locks only (plan_gate.py:711,727-729,776-779); install commit (plans.md:76-77); bot exemption in no document

5 missing spec/gates.md:62-68 rule 14 | unit check exemptions | dependency bot too (commit_msg.py:93-97)

6 missing spec/gates.md:36-37,62-74 | commit-msg gate | three switches sign_off, waiver_words, unit (commit_msg.py:50,110-122); defaults off (config.py:360); init turns unit on (init.py:499); unreadable config = all on (228-229); no spec describes sign_off/waiver_words

7 wrong spec/gates.md:127-128 rule 21 | personal --check "passes in project mode" | runs the removal check (personal.py:244-252); a commit deleting rig.config.json judged by it alone (gates.py:464-485); fast-gates.txt:55 same wording

8 missing spec/gates.md:129-147,235-238 | test selection | code file = tests.code globs, default empty (config.py:278); tests.set undocumented

9 missing spec/plans.md:54-58,92-95 | free sections lack Recall refresh (config.py:243-244); checks standing_from / refresh_from undescribed (plan_gate.py:236-246); env var RIG_ALLOW_UNVERIFIED (config.py:259); keys sealed_from, pickup_max

10 missing spec/gates.md:11-13,171-172 | level-1 gates: names 3 of 20 (fast-gates.txt:7-56); privacy --check in no spec

11 wrong(low) spec/plans.md:38-42 rule 10 | which checks run together | standing rulings, seal, unruled amendment stop first (plan_gate.py:212-228,553-571)

12 missing spec/self-evaluation.md:199-206 | status sections: Constitution, Plans, Setup on this machine, Leased enforcers, Bench, Recent changes (status.py:691-746); --no-open, --out

13 wrong(low) spec/self-evaluation.md:172,175,177 | receipts: rulings include approvals+amendments (receipts.py:179-187); corrections is a count (105,234); N/A rows excluded (117)

14 wrong(low) spec/self-evaluation.md:38-39,119-125 | "an oracle sweep never writes" | --open, --due, --acknowledge stamp first-seen (oracles.py:400-414); --only, --json unlisted

15 missing(low) spec/self-evaluation.md:54-60,98-104 | scorecard --json; card C compiled, recurrences_after_compile (scorecard.py:557-558,838); receipts.integrity_window_minutes, scorecard.gate_window_minutes

16 wrong(low) spec/gates.md:183-190 | script gate: pwsh shebang = PowerShell (script_check.py:614-618); dialect ksh/dash/bash (622-628); "no child process" not true of git (1156,1163)

17 wrong(low) CONTRIBUTING.md:99-102,93-95 | sandbox: "repository mapped read-only" | a copy of the tree + Python and Git folders read-only + ShellCheck folder (tests/isolated/run.py:214-238); options --shellcheck, image --remove (285-286)

18 missing(low) CONTRIBUTING.md:174-179 | suite env: RIG_SHARD kept; GITHUB_TOKEN, GH_TOKEN, GITHUB_REPOSITORY removed; store guard plugin (conftest.py:34-37,77-78)

19 wrong(low) CONTRIBUTING.md:164,269 | tier 1 matrix | hand-started run adds macOS; PR/nightly/manual add Linux newest Python; push = 3.10 only (tests.yml:15-21,39-41); diagnose-windows.yml unmentioned

20 wrong(low) CONTRIBUTING.md:168-172 | local tier 1 "the same way the release run starts it" | release adds -p no:cacheprovider, PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, 4 shards (rig.config.json:109-110)

21 missing(low) CONTRIBUTING.md:232-235 | run_log.py tier3, manual (tests/live/run_log.py:158-165)

22 missing(low) spec/plans.md:26-27,97-106 | acceptance kinds, statuses, settling set; --check, --set, --add; approve --at (acceptance_table.py:41-43,239-241)

23 missing(low) spec/teams.md:62-68 | exclude block also .claude/settings.local.json, CLAUDE.local.md, .mcp.json; attributes block (personal.py:32-34,110-117); remove flags (remove.py:347-350)

24 stale(low) spec/gates.md:6-7; self-evaluation.md:3-4; plans.md:4-6 | Reference/Status header module lists behind

25 stale(partly) spec/plans.md:230-232 | Pending: artifacts lint | release_artifacts checks audit, tables, sweep; per-identifier check still pending

26 missing(low) spec/gates.md:83-94 rule 17 | first commit not judged (ci.py:93-95); range for a missing base (62-66) [reviewer did not re-open; verify]

Unverified: CONTRIBUTING.md:314-315 release_check joins the release run "after tiers 2 and 3 first pass" (tier 2 never recorded); CONTRIBUTING.md:277-284,297 "a release is two commits" vs practice (one commit + records commit); tier 3 details; teams.md leave/separation parts.

Text in code with the same errors: test_runs.py:17; fast-gates.txt:55; rig.config.json:2 _about (guard lint "at release" though level 1 too); docs_describe gaps (teams.md lacks workflow.py; self-evaluation.md lacks oracles.py, sessions.py; gates.md lacks testmap.py); status "Enforcement switches" shows six, not scripts.enforce, classification.enforce, tests.select, commit_msg.

## Totals

Group A 24, B 34, C 26, D 33, E 33 = 150 findings in 35 documents. Clean: CODE_OF_CONDUCT.md, seeds/templates/README.md, docs/brand/README.md (not read by a reviewer).

## Found after the sweep, 2026-12-18

- **The guard's person-only entries miss most ways to start a rig command.**
  Matching strings only, with nothing run: `person_only_rulings` (ratify,
  delegate, revoke, remove) matched 6 of 14 ways to write the command, and
  `gate_bypass` (leave) matched 4 of 14. Not matched for the first: the
  `.exe` name, `py -3 -m intellirig`, the dotted module
  (`python -m intellirig.<tool>`), a leading variable assignment, `uv run`
  and `uvx`. The second also misses `python -m intellirig leave`, the form
  the command's own help gives. Group E line 4 noted the possibility from
  reading the pattern.
- **The same entry refuses prose.** A read-only search whose pattern holds
  the words of a person-only command behind `python` is refused (open as
  D-H-20-11); the audit's own commands met it twice.
- **Two rules read wrong on the story page.** Both show "Happened again
  after the check". For `write-escapes-with-the-file-tool-not-a-heredoc` the
  one strike after the guard began refusing (2026-12-16) was an attempt the
  guard refused, with nothing written; the sessions ledger counts 6 such
  refusals in four commits. The page does not tell a refused attempt from a
  mistake that got through. For `the-catalog-is-rebuilt-after-the-last-edit`
  the label is true: the catalog gate detects a stale catalog in the first
  seconds of a release run, and the run goes on to its test shards anyway,
  so each of the two strikes after the check cost a run of about twenty
  minutes.
