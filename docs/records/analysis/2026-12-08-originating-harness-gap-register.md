---
librarian:
  class: record
  as_of: "2026-12-08"
---
# Gap register: the originating harness against IntelliRig, 2026-12-08

**The owner's bar (2026-12-08):** IntelliRig may improve on the originating
harness, but must not be behind it as it stands today. (The owner's words name
the originating project, which this repository does not name; they are in the
session transcript of 2026-12-08.) A difference made on purpose is still a gap
if IntelliRig does less.

**How it was made.** Five read-only reviews, run in parallel, compared the
originating harness as it stands today (its harness log to 2026-12-05, units
H-1 to H-31) with this repository. The areas were memory and recall; the
librarian, records and rulings; the causal record, deferrals, scorecard and
oracles; gates, plans, the guard and the supply chain; and the generic lessons
in its 218 memory files. Each row names its source and the evidence here. The
coordinating agent spot-checked the high rows against the code. Source paths
are relative to the originating repository; target paths to this one.

**Not counted as source capability:** the originating harness's memory
rollout step 2 (D-H-20-1 to D-H-20-5: consolidation, index tiers, the file
cue, facts moved to the librarian, pointer lines). It was deferred there and
never built.

Severity: **H** high, **M** medium, **L** low.

## 1. Recall: what a session holds, and when

| # | Gap | Source | Here | Sev |
|---|---|---|---|---|
| R1 | No always-loaded index. "Resident", the default route, counts as delivered, but nothing loads it, and health check 4 passes it | generated `MEMORY.md`, one key line per memory, sections and "Unfiled" (`causality_dag.py:170-200`); decisions 4, 5, 11 of its H-20 | `memory.py:393`; D-H-4-17 | H |
| R2 | No budget on the index or the instruction file, and no check for truncation notices in transcripts | `MEMORY_INDEX_BUDGET` (`causality_dag.py:733`); health check 6 | `spec/memory.md` Pending | H |
| R3 | No recall refresh after approval: nothing writes the recalled rules into the plan with their hashes, and the plan gate does not require it before code | decisions 6, 7; `memory_refresh.py`; `plan_gate.py:216-263` | prose only, `init.py:475`; D-H-4-16 | H |
| R4 | Rules carry no index line (the "retrieval key"), and no duty to write one | frontmatter `index: {section, order, hook}`; duty 4 of its instruction file | `rules.py` | M |
| R5 | The memory-folder channel is blocked, and nothing replaces what it delivered | junction from the agent's memory folder to the repository's `memory/` | `seeds/guard/rules.json:90-104` | M |
| R6 | A route needs no owner ruling, and the replay's "stays resident" verdict is enforced nowhere | health check 3; decisions 8, 12 | `memory.py:204-235, 584` | M |
| R7 | Health checks 7 to 10 missing: refresh against need, a dated record with every tier change ruled, scorecard deviation, equivalence with a baseline (with H-27's chain walk) | `memory_health.py` | `spec/memory.md` Pending; `memory.baseline` is `None` by default and bootstrap never sets it (`config.py:80`) | M |
| R8 | A canary that is "resident" passes automatically | `memory_health.py:190-202` | `memory.py:448-456` | M |
| R9 | Nothing tells the agent what to re-read after compaction | instruction file: "primary context refresher after conversation compacting" | `CLAUDE.md`, `init.py:455-540` | M |
| R10 | The replay counts needs from `pattern:` tags only, not the audit's rules-read rows | `memory_replay.py:62-69` | `spec/memory.md` Pending | L |
| R11 | No memory oracle with a deadline; `memory_health` is not an MCP tool | `harness_oracles.py:454-472`; `harness_graph_server.py:219-280` | `oracles.py`, `graph_server.py` | L |

## 2. Rulings, records and the current state

| # | Gap | Source | Here | Sev |
|---|---|---|---|---|
| D1 | A dated handoff is named "the state of the work". Handoffs carry no class and no `as_of` | handoffs are records: "cite them WITH their `as_of`, never as current truth" | `CLAUDE.md:12` | H |
| D2 | No store of rulings that agents are told to write, with the owner's words, the evidence and who ruled, and no duty "never re-litigated" | `docs/librarian/adjudications.json`; its instruction file on disputes | `rig/records/rulings.json` named in `config.py:55` but absent; only writer `seeds.py:729` | H |
| D3 | No living authority for the current state ("what is open now") | topic `phase-status`; ruling "no doc states a phase number as current (numbers rot)" | no `topics.json` | H |
| D4 | The librarian gate is off in this repository, so the decision note of 2026-12-01 was never classified | `librarian_lint.py` and `librarian.py --check` on every commit | `config.py:156`; `rig.config.json` has no `librarian` key | H |
| D5 | Standing rulings have no page that plans are checked against | platform policies P1-P18, each citing the ruling's date and words; every plan has a `## Platform policies` section | Article 12 names no place | H |
| D6 | `--conflicts` shows a ruling only when the tool itself detected the conflict | `settled_by_founder` lists every ruling | `librarian.py:354-357` | M |
| D7 | No generated records index saying records are true as of their date | `librarian.py:423-436` | `spec/librarian.md` Pending | M |
| D8 | A document's class need not match its folder | `phase_artifact_lint.py:1284-1296` | `config.py:168` (proposal only) | M |
| D9 | Oracle findings that ask the owner have no route to the rulings store | ASK goes to the adjudications docket | `paths.oracle_acks` only | M |
| D10 | A ruling has no field for the owner's words | `deferral-triage.json` reasons quote the founder | `settlement.py:97-101` | L |
| D11 | No generated registries with human notes, no safe document move, no generated current-state section in the instruction file | `gen_registries.py`, `doc_reorg.py`, `split_history.py` | "belongs in packs"; none built | M |
| D12 | No ruled probe policy or guard for when an agent may probe live systems | topic `probe-policy`; guard `prod_probe` | — | L |

## 3. The causal record, deferrals, scorecard and oracles

| # | Gap | Source | Here | Sev |
|---|---|---|---|---|
| C1 | The do-not-repeat lookup is pasted by hand, and no gate checks it covers every changed path | H-14: `pass0.py`, `--pass0` writes it between markers; the entry commit is refused without it ("unmet on 24 releases") | template asks for a paste; `spec/plans.md` Pending | H |
| C2 | A rule the lookup surfaces need not be answered in the audit's rules-read table | H-18, H-26: `promotion.surfaced_unanswered` | `spec/judgment-compiler.md` Pending | H |
| C3 | A unit that strikes a rule whose check was ruled but not built need not carry that check's deferral | H-30: `struck_unbuilt` | — | H |
| C4 | A rule's enforcement reference is not checked to exist (a test that is real, a hook that is registered) | H-18: `birth_certificate_problems` | `rules.py:72-75` | H |
| C5 | Settling a deferral needs no evidence for its category | H-15: `pickup_audit` | `plan_gate.py:404-415` | H |
| C6 | The duties that leave only a document are not scored: audit record, lookup, rules read and others | duty bits of card A | `spec/self-evaluation.md` Pending | H |
| C7 | An oracle finding past its 7-day deadline does not block a release by default (H-9's failure reproduced) | `harness_oracles.py --due` at every release, with a waiver variable | `config.py:225` `level2: []`; not in this repository's runs | H |
| C8 | No `propose` disposition for a deferral | H-19 E | `plan_gate.pickup` | M |
| C9 | Only eligible deferrals on the path get rows; the table is not rebuilt from the code-complete lookup or after an amendment | H-15 bit; H-31 | `_named` | M |
| C10 | The plan, the runbook and `resolves:` are not checked to hold one taken set; an entry may resolve a deferral the plan never listed | H-15 D2 | `plan_gate.py:404-415` | M |
| C11 | No missed-pickup oracle with its text-only candidates for the owner | `missed_pickup` | `duty_vs_artifact` only | M |
| C12 | Card C counts recurrence after the first strike, not after the rule was compiled | `scorecard_c` | `scorecard.py:477` | M |
| C13 | A commit's `pattern:` and `resolves:` are never grammar-checked, and its strike need not be in the rule's occurrences | causality lint over every annotation | `causal_lint.py:5-14` | M |
| C14 | No scorecard MCP server (trend, scorecard, sweep, due) and no session telemetry | `harness_scorecard_server.py`; `session_telemetry.py` | `spec/self-evaluation.md` Pending | M |
| C15 | Smaller: the pickup cap is not an upper limit; no owed/not-owed rulings per unit; legacy deferral tagging; card D chains; prose mining of bare names; the `interpreter_equivalence` and parser oracles; `approval_recorded` checks presence, not order | various | various | L |

## 4. Gates, plans, the guard and the supply chain

| # | Gap | Source | Here | Sev |
|---|---|---|---|---|
| G1 | A commit message need not name its unit, and the scorecard attributes commits by window | H-26: `commit_subject_lint.py`; "it has to become harness rule that each commit should be named by its phase" | `commit_msg.py:9-20`; `scorecard.py:151` | H |
| G2 | MCP health and code-graph freshness are not release runs by default, here or in a new project | H-17: "A release does not ship on an MCP server that does not work" | `config.py:225`; `rig.config.json` | M |
| G3 | No level for a harness change that runs the harness suite and MCP health | H-17 G, H-21 | `gates.py` two levels | M |
| G4 | No check that a release has its scan record | `_scan_problems` | the pack leaves it to a release script | M |
| G5 | The rule "halt when a required tool is unavailable" is a template table, not a check | `tools_used_problems` | `seeds/templates/audit-record.md:24` | M |
| G6 | Artifact checks missing: probe row when settings or manifests change, a parallel-paths row for a new shared helper | `phase_artifact_lint` | — | M |
| G7 | The plan gate judges a change against the newest-modified open plan, a defect the source recorded | harness entry 2026-11-07: "the gate should take the plan the change belongs to" | `plan_gate.py:155, 334-336` | M |
| G8 | The instruction section tells the agent to present a plan and stop only for amendments | "Present it and STOP" | `init.py:482` | M |
| G9 | No code-graph freshness tool at code complete | H-17 A: `code_graph_fresh.py` | "pending / external tool" | M |
| G10 | Smaller: no line ratchet on the instruction file; no test that every subprocess sets stdin; no guard that tests never change a committed store; guard rules for plan narration, production probes and unasked publishing by agent tools; the registry does not read oracles or pins | H-14, H-21, H-22, `rules.json` | various | L |

## 5. Lessons not shipped

Counts: of 76 practice and craft lessons, 68 shipped, 1 partly, 7 missing.
About 30 more generic lessons sit in memories tagged otherwise.

| # | Lesson (generic) | Strikes | Here |
|---|---|---|---|
| L1 | An offline evaluation is fed the values production passes at that step, never values corrected later | 12 | missing |
| L2 | A new read surface carries human labels, not internal ids | 6 | missing |
| L3 | A committed config file is history; read the live value first | 4 | missing |
| L4 | A line a test asserts word for word changes in the same commit as the test | 3 | missing |
| L5 | Run every check that can reject an item before its first durable write | 2 | missing |
| L6 | The deferral table is rebuilt from the files changed at code complete, one id per row | 2 | local rule only, not shipped |
| L7 | Other missing: report only what was observed; the owner's own dev-loop steps are handed to them; a style rule needs a lint over every copy surface; scanners run by pinned digest only; two-step confirmation enforced on the server; both token-scope forms; forwarded host for signatures; case-insensitive `git add`; naive datetimes; `llms.txt`; return-shape changes audit every consumer; a reservation is settled on every exit; consent is never re-bound; never edit a repository another agent holds; one config key never means two things; persisted generated output is frozen; one-to-many needs two limits; a tenant key passed at every write and job | 0-2 each | missing |
| L8 | Partial: a server checks its own code and reports broken, never rebuilds from stale code (in code, not in the rule); the scanner half of the attack-surface rule; the broad shell lesson (content with quotes goes through a scratch file); the release-level key-alignment check; the approval time is the message's time; a host port may be a stale instance | — | partial |

## Where IntelliRig is ahead (kept)

Approvals sealed to the plan's text, amendments as rulings, acceptance rows as
requirements, every row settled at a release (Article 19); `leave (owner)`
counted only when sealed; commit annotations that do not invalidate their own
store; the guard's wider protections (hooks path, secrets, seeds, harness files
by shell, Read and Grep); the dependency sweep as a commit gate; transcript
retention set at bootstrap; retiring a rule by ruling; rules a project declined
never recalled; an authority that is a record is flagged; catalogue cards
hashed; the bench and reversal rate; the story and status pages; project oracle
commands; eight shipped rules the source never compiled.

## The incident that led here

On 2026-12-08 the agent raised as open a ruling the owner gave on 2026-12-01
and that was recorded in `docs/records/decisions/2026-12-01-publishing.md`.
D1, D2, D3, D4 and D5 each would have prevented it in the source; R1 would
have put it in front of the agent.
