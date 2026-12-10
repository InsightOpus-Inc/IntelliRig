---
librarian:
  class: record
  as_of: "2026-12-10"
---
# Gap register: the paper against IntelliRig, 2026-12-10

**The owner's bar (2026-12-10):** "make sure we are not behind on what paper
states. we could be ahead on some aspects". The paper,
`paper/judgment-compiler.md`, is IntelliRig's foundational document; where
IntelliRig has moved past it ("paper could be behind on some of the new
implementations like how we are planning to seal"), the paper "will get next
version updated later".

**How it was made.** Five read-only reviews, run in parallel, each compared
one area of the paper with the product (`core/intellirig/`, `core/hooks/`,
`adapters/`, `seeds/`, `spec/`) at 0.15.0 (commit 71ed062): foundations and
data classification (Sections 1 to 9, 18's Context Rights, 22); the judgment
compiler and governance (10, 11, 19 to 21); the deterministic harness,
escalation and integrity (12 to 14, 16, 17); the causal graph, context and
memory (2's memory axioms, 15, 18, 23, 33); the scorecard, deferrals,
architecture and the paper's claims (24 to 38). The coordinating agent
checked every high row against the code before it was written here. Paper
references are section and line; target references are paths in this
repository.

**Kinds.** MISSING: nothing implements it. PARTIAL: part is built; the row
says which part is missing. DIVERGES: IntelliRig does something else.
AHEAD: IntelliRig has something the paper does not describe, or improves on
it; these are changes for the paper's next version, not gaps here. PAPER:
the paper states as built or measured something that is true of the
originating harness and not of IntelliRig.

**Severity.** **H**: undermines a foundational claim (the determinism of
Section 12, `T_allowed = T_possible ∩ T_classification ∩ T_judgement`; the
definition of code in 3.1; a structural claim in 38.1). **M**: weakens an
enforced mechanism. **L**: a refinement, or what the paper itself labels a
hypothesis (38.3).

## Summary

IntelliRig enforces the judgment term of the paper's determinism claim and
is ahead of the paper in how an approval, a ruling and a deferral are bound
to evidence. It is behind on six foundations:

1. **No classification term.** There is no data classification at all, so
   the boundary IntelliRig enforces is `T_possible ∩ T_judgement` (K1 to K8).
2. **No Escalate.** The session guard denies or warns; an operation no entry
   recognises is allowed, where the paper's unknown resolves to Escalate (E1).
3. **Judgment code and prompts are not code.** Every `.md` file, rules and
   agent prompts included, is outside the plan gate (G1, G2).
4. **Rules change without a ruling.** An agent can write, weaken or retire a
   rule inside a product commit (G3).
5. **Approval proof stops at the session.** The commit gate cannot prove a
   person typed an approval, and the transcripts it would be proven from are
   writable by the agent (E2).
6. **The graph holds no authority.** Approvals, rulings, ratifications and
   delegations are not nodes, so a transition cannot be traced to what
   authorised it (R1).

## 1. Data classification (Sections 1, 9, 12, 18, 22)

| # | Paper | Gap | Here | Kind | Sev |
|---|---|---|---|---|---|
| K1 | 1 l.21; 9 l.220-243; 12 l.354 | No ownership classification of represented state: the `T_classification` term is absent | Not found: `classif`, `ownership`, `inalienable`, `consent` across `core/`, `adapters/`, `seeds/`, `spec/`; the only classifier is of documents, `core/intellirig/librarian.py:403` | MISSING | H |
| K2 | 9 l.222-229 | No class taxonomy (the paper's six classes, or a project's bins) in config, schema or spec | Not found | MISSING | H |
| K3 | 9 l.233 | No inventory of stores, so no invariant that every store is in exactly one class (exhaustive and disjoint) | Not found; the documents' analogue is `spec/librarian.md:27-28` | MISSING | H |
| K4 | 9 l.229, 235 | No default to Escalate: a new store is not Unclassified until a person assigns it | Not found | MISSING | H |
| K5 | 9 l.237 | A failing classification invariant is not a proposed constitutional amendment | `spec/constitution.md:80-81` (pending) | MISSING | M |
| K6 | 9 l.243; 18 l.572 | Context Rights: nothing decides by class what may enter an agent's context. The guard refuses a list of secret file names; Article 6 is held by two prose rules | `seeds/guard/rules.json` (`secret_file_read_by_tool`); `seeds/templates/constitution.md:61-66` | PARTIAL | H |
| K7 | 9 l.243 | Portability Rights: nothing governs what crosses a subsystem, organisation or agent boundary beyond the naming gate | `core/intellirig/privacy.py:3-16` | PARTIAL | M |
| K8 | 9 l.220; 22 l.685-697 | Nothing happens when an actor leaves: no reassignment, frozen attribution, consent snapshot or removal; no in-system consent bound to an agreement's version | Not found | MISSING | M |
| K9 | 22 l.691; 23.3 l.769 | The bench and the rulings store keep a per-person record of how a person decides, in the institution's repository, unclassified; in the paper's terms it is close to the Inalienable class | `rig/constitution.md:66-76`; `core/intellirig/bench.py` | DIVERGES | M |
| K10 | 38.1 l.1123; 21 l.677 | The paper's structural claim that classification governs transition, portability and context rights, and its list of what an institution owns, include the taxonomy; the product carries neither | `spec/constitution.md:68-73` | DIVERGES | H |

**The originating harness's practice, read for the template (2026-12-10).**
Its ownership reference is a living, constitutional document with a source
of truth in code and invariants tested in CI. It sorts every store into
bins: work the institution paid for (reassigned at exit); methodology a
person authored (the institution keeps a snapshot only with consent given
inside the system); personal data (deleted at exit); and learned
representations of how a person decides (never transferable, with or
without consent). A decision tree classifies a new data type and defaults
to escalation to the owner, never to the institution's bin. The invariants:
bins are disjoint; the hardline store is in the never-transferable bin; the
principles are present in their exact words; a constitutional violation is
its own error type. A failing invariant is a constitutional change needing
the owner's approval, not a bug fix. Exit and join flows and a list of
common misclassifications complete it. The paper's six classes generalise
these bins. The owner's direction (2026-12-10): a template a project may
take or leave, never imposed, added to H-19.

## 2. The deterministic boundary and escalation (Sections 12 to 14, 16, 17)

| # | Paper | Gap | Here | Kind | Sev |
|---|---|---|---|---|---|
| E1 | 12 l.356-362; Axiom 7; 9 l.235 | The guard's verdicts are `deny` and `warn`; an operation no entry matches is allowed. Unknown does not resolve to Escalate, and Claude Code's `ask` is never used. (14.2 allows a Deny that carries its escalation, which the refusals do.) | `adapters/claude-code/rig_guard.py:92, 171-172, 644-647` | DIVERGES | H |
| E2 | 14.4 l.448 | Approval proof: the commit gate checks the record's form and that `by` is the local git identity, and says it cannot prove a person typed the words. The proof runs only in the Claude Code guard, against transcripts the agent's own account can write: the shell-write entry exempts `.claude/projects/` | `core/intellirig/plan_gate.py:38-40`; `seeds/guard/rules.json` (`harness_file_written_by_shell`, `(?!projects…)`); `spec/threat-model.md:42, 84` | PARTIAL | H |
| E3 | 14.4 l.448 | "Who" is the git identity when the record is written, not tied to the person in the transcript | `plan_gate.py:191-192, 209`; `approve.py:306` | PARTIAL | M |
| E4 | 12.2 l.392; 17 l.516 | Tool calls are typed for edit tools; a shell command is judged by regular expressions over its text, so code written from the shell (`>`, `sed -i`, an interpreter) is not an edit to code | `rig_guard.py:349-364, 403-414` | PARTIAL | M |
| E5 | 12.3 l.396 | Paths around the session's plan check: shell writes (E4); the Codex and Cursor adapters skip `plan_approved`; `RIG_DISABLE_GUARD`. The commit gate is the backstop, without approval provenance (E2) | `adapters/codex/codex_guard.py:57, 107-108`; `adapters/cursor/cursor_guard.py:56`; `rig_guard.py:95, 768-769` | PARTIAL | M |
| E6 | 12.3 l.396 | Approval to build, to commit and to release are separated by a proxy: blocking acceptance rows must be settled. Nothing records the owner's instruction to commit or to release | `plan_gate.py:30-31, 563-581`; rule `approval-to-build-is-not-approval-to-commit` (prose) | PARTIAL | M |
| E7 | 12.4 l.404; 17 l.500; 14.4 l.452; 28.1 l.946 | No expiry anywhere: approvals, rulings, waivers, gate passes, and deferrals against an external fact. Waivers have no scope either, and are not checked against the transcript | searched `expir`, `valid_until`, `shelf`: not found; `core/intellirig/commit_msg.py:8-23, 112` | MISSING | M |
| E8 | 14.2 l.436-438 | Warn becomes Deny after an observed false-positive rate: nothing counts warnings or their false positives | `rig_guard.py:10-14, 737-753` | PARTIAL | M |
| E9 | 17.1 l.536-544; 37 l.1086 | Isolation: level 1 (declared surface, same-commit record) is built; pinned digests only for the supply-chain pack; the harness files' integrity manifest, the pinned core, admin-managed policy and a second signature are designed in `spec/sealed-mode.md`, not built. The paper (l.1072) also calls sealing the next step | `core/intellirig/surface.py:1-33`; `spec/sealed-mode.md:3` | PARTIAL | M |
| E10 | 14.4 l.454 | A plan approval cites no evidence of what was examined | `approve.py:304` | PARTIAL | L |
| E11 | 14.1 l.424-430 | No escalation tiers (a specialist agent before a person), and backfill is strike counting rather than "a person's resolution becomes a rule" | not found | MISSING | L |
| E12 | 14.3 l.442; 14.5 l.458 | A ruling records no assumption and nothing invalidates it; decisions are not batched by shared assumption | `core/intellirig/rulings.py:156-182` | PARTIAL | L |
| E13 | 17.2 l.550 | The policy is visible to the agent it governs (the memory index, rule text); the paper's opacity is "a design direction" | `rig/memory.md`; `seeds/guard/rules.json` | DIVERGES | L |
| E14 | 17.3 l.556-558; 12.2 l.384-390 | No watchdog on denial spikes or probing; no runtime typed actuators. The paper labels both as next steps or extrapolation | not found | MISSING | L |

## 3. What counts as code, and who changes judgment (Sections 3, 10, 11, 19 to 21)

| # | Paper | Gap | Here | Kind | Sev |
|---|---|---|---|---|---|
| G1 | 3.1 l.117-126; Axiom 11 | Code is decided by file format: `**/*.md` and `*.md` are not code, so prompts an agent loads (a shipped `SKILL.md`, `AGENTS.md`, `CLAUDE.md`) need no plan. The default ships to every project | `core/intellirig/config.py:213-214`; `plan_gate.py:99-105`; `rig_guard.py:424` | DIVERGES | H |
| G2 | 3.1 l.126; 3.2 l.133-138 | Judgment code is not code: `rules/**`, the seed rules and the constitution templates are outside the plan gate (the constitution has its own ratification gate) | `config.py:213`; `rig.config.json` (`code.not_code`); `spec/constitution.md:38-40` | DIVERGES | M |
| G3 | 10 l.267; 19 l.638; 21 l.652-663 | Nothing governs a change to a rule: an agent can write, weaken (to `prose` with `decided:`) or retire a rule alone, inside a product commit. `decided:` is matched as text, `<owner>, YYYY-MM-DD`, not tied to a proven ruling | `core/intellirig/separation.py:18-19`; `core/intellirig/compiler.py:53, 67` | DIVERGES | H |
| G4 | 3.1 l.129 | The code set is everything minus a hand-listed exclusion, not derived from what enters the published artifact; it fails open for whatever a glob excludes (G1) | `spec/plans.md:12-13`; `config.py:211-214` | DIVERGES | M |
| G5 | 21 l.660-663 | A ratification can be written without the command: the guard refuses `--ratify`, the gate counts `by` strings and checks the record only grows. No transcript proof of a signer | `seeds/guard/rules.json:113-118`; `core/intellirig/constitution.py:164-193` | PARTIAL | M |
| G6 | 21 l.654-665; Axiom 14 | The tiers of principals (reader, contributor, steward pair, constitutional authority) are not built; standing is measured by the bench and never enforced | `core/intellirig/bench.py:14-24`; `seeds/templates/constitution.md:74` | PARTIAL | M |
| G7 | 11 l.312-321; 31 l.994 | No Demoted state, and rules record no assumptions or shelf life: a rule whose assumption fails cannot fall back to Escalate | `core/intellirig/rules.py:57-84, 134, 272` | MISSING | M |
| G8 | 10.3 l.293-298 | A ruled rule need not carry an unattended gate or a scored duty that makes a violation visible | `rules.py:57-84` | MISSING | M |
| G9 | 1 l.23; 10 l.263; 20 l.646 | A rule does not name the constitution article it derives from | `spec/constitution.md` (pending) | MISSING | M |
| G10 | 10.1 l.271; 11 l.316, 322; 11.3 l.348 | Refinements of the rule life cycle: no Observed state for a first occurrence; triggers not required; `supersedes` leaves the superseded rule in force; no executable rung on the ladder | `core/intellirig/causal_lint.py:84-95`; `rules.py:30-31, 57-84` | PARTIAL | L |
| G11 | 6 l.191; 20 l.648 | One plan approval stands for business and engineering approval; no onboarding in which a successor accepts responsibility | `plan_gate.py:5-16` | PARTIAL | L |

## 4. The causal record and memory (Sections 2, 15, 18, 23, 33)

| # | Paper | Gap | Here | Kind | Sev |
|---|---|---|---|---|---|
| R1 | 15 l.462-468; 38.1 | The graph's nodes are entries, ideas, deferrals, rules and commits. Rulings, plan approvals, ratifications, delegations, classifications and transitions are not nodes, so a transition cannot be traced to the approval or ruling that authorised it | `core/intellirig/causal_graph.py:15-27, 139-193` | PARTIAL | H |
| R2 | 15 l.468 | No forward traversal: what depends on a rule or ruling if it changes | `core/intellirig/graph_server.py:85` | MISSING | M |
| R3 | Axiom 12 l.89-91 | A retired rule's file is deleted after its ruling; no recall route delivers it afterwards | `spec/memory.md:131, 204-208` | DIVERGES | M |
| R4 | Axiom 12 l.89 | Only rules have a hashed, append-only manifest under a gate; the rulings store is append-only by its writer's convention, and the change log and records by git alone | `core/intellirig/memory.py:116, 180`; `rulings.py:51-52` | PARTIAL | M |
| R5 | 18.2 l.588-591 | No consolidation pass that proposes keep, consolidate or reactivate for each memory, and no reconsolidation when a consolidated rule strikes again. Nothing has been consolidated here | `spec/memory.md:167-170`; `memory.py:349-373` | MISSING | M |
| R6 | 18.1 l.578; 18 l.570 | Recall at code completion covers file history, not the task-cued rules, and records no route or hash; a plan's forbidden actions are not checked to cite their rule, and the template has no platform-policies section | `core/intellirig/lookup.py:1-15`; `seeds/templates/plan.md:95-104` | PARTIAL | L |
| R7 | 18 l.568; 18.3 l.600, 618-620 | The index budget is fixed, not ratcheted; health is not run at planning time; checks 9 and 10 compare against one date and one baseline, not each memory or storage change | `memory.py:578-592`; `spec/memory.md:190-197` | PARTIAL | L |
| R8 | 15.1 l.478 | Deferrals are predictions, but nothing scores how many came true as a whole | `core/intellirig/settlement.py:22-25` | PARTIAL | L |
| R9 | 23 l.701-775 | Succession: no judgment frontier, training range, shadow rulings or vindicated dissent; bench depth is not a scored duty, and the bench does not count the rulings store. The paper labels most of this a hypothesis | `spec/bench.md:78-83`; `bench.py:117-181` | MISSING | L |

## 5. Duties and deferrals (Sections 26 to 32, 34 to 36)

| # | Paper | Gap | Here | Kind | Sev |
|---|---|---|---|---|---|
| S1 | 31 l.976-994 | No assumption topology: no concentration or exposure per assumption, no deferral-to-deferral dependency, no maturity cascade. The paper calls correlated deferrals the most dangerous risk | searched `concentration`, `cascade`, `exposure`, `assumption`, `depends_on`: only the bench's class concentration | MISSING | M |
| S2 | 27 l.919; 29 l.952-958; 30 l.970 | A deferral records `blocked_by`, `cat` and `files`; accepted risk, assumptions and reason are prose. A roadmap idea carries no reactivation condition and nothing wakes it; no edge from a duty or idea to a deferral | `core/intellirig/causal_grammar.py:68-69, 83-86` | PARTIAL | M |
| S3 | 28 l.935 | Deferral states are CALLED, WAITING, LISTED and UNCONSTRAINED, not the paper's six; there is no Aging threshold and no Escalated state. Deferrals blocked on the owner with no trigger in the repository stay LISTED, and only the pickup duty on a touched file moves them | `settlement.py:22-25, 54, 211-213` | DIVERGES | M |
| S4 | 26 l.846-862 | A duty is a fixed name with a true, false or null bit; it has no owner, deadline, severity or escalation, and null covers both "does not apply" and "could not be measured". A violated duty does not stop a release: the scorecard runs by hand | `core/intellirig/scorecard.py:60, 91-93, 191-197`; `rig.config.json` (level 2) | PARTIAL | M |
| S5 | 32 l.998-1002 | The release review is not one review: settlement, the scorecard and the compiler's due list are not run together at a release | `rig.config.json` (level 2); `core/intellirig/status.py:182, 384` | PARTIAL | M |
| S6 | 26.2 l.892, 901 | A receipt's integrity figure comes from the local run log, which is not committed, so another machine cannot recompute it | `core/intellirig/receipts.py:27-29, 37-38` | PARTIAL | M |
| S7 | 36 l.1060-1062 | Maturity is not measured per decision class, nor the decision queue against the work | `scorecard.py:557` (`origin_mix` only) | PARTIAL | L |
| S8 | — | Documentation drift: `spec/README.md:31` says the scorecard's audit-record and pickup duties are pending; both are built | `scorecard.py:297, 310-334` | DIVERGES | L |

## 6. Where the paper states as built what is true of the originating harness

These are corrections for the paper's next version, not code gaps.

| # | Paper | What the paper says | Here | Kind |
|---|---|---|---|---|
| P1 | 14.4 l.448 | Every approval field is verified against the original turn, as a property | True only in the Claude Code guard, against an agent-writable transcript (E2) | PAPER |
| P2 | 18.2 l.594; 18.3 l.622; 38.2 | Consolidation without loss is demonstrated; the index at 97% of budget | Never consolidated here; no canaries named (health check 5 WARN); index 79% of budget | PAPER |
| P3 | 37.1; 38.2 l.1129 | 44 weeks, 128 production releases | Evidence of the originating harness; IntelliRig governs its own repository | PAPER |
| P4 | 37 l.1086 | An integrity manifest for harness files and a pinned toolchain | The surface is declared, not hash-pinned; the manifest is designed in sealed mode (E9) | PAPER |

## 7. Ahead of the paper: changes for its next version

| # | Paper | What IntelliRig has | Here | Built |
|---|---|---|---|---|
| A1 | 17, 17.1; 36 l.1072 | Threat levels L0 to L3 with their honest limits; sealed mode: a seal root with a tree hash, a policy floor that only tightens, signature-backed authority, transcript-directory protection | `spec/threat-model.md`; `spec/sealed-mode.md` | designed |
| A2 | 12.3; 14.4 | An approval is sealed to a fingerprint of the plan; later requirements are numbered amendments with their own rulings; acceptance rows fingerprinted; resealing refused | `core/intellirig/approve.py:1-45, 304-341` | built |
| A3 | 12.3 l.398; 27 | Every open deferral on the path gets a `take`, `leave` or `propose` row; a leave counts only when a ruling records it | `plan_gate.py:268-340, 591-625` | built |
| A4 | 28.1 | A deferral closes only on evidence of its category; a deferred amendment stays owed; a trigger per constraint kind | `plan_gate.py:403-431`; `settlement.py:10-22` | built |
| A5 | 14.3; 20 | The rulings store: the owner's exact words proven against the transcript, or marked `unproven`; superseded, never edited; a Stop hook refuses a message calling a settled ruling open | `rulings.py:1-25`; `rig_guard.py:709-732` | built |
| A6 | 18; 18.1 | A memory index under a byte budget, a recall refresh hash-gated by the plan gate, truncation read from transcripts, `rig lookup` written by a tool with every rule answered | `spec/memory.md`; `core/intellirig/lookup.py` | built |
| A7 | 10; 10.2 | A rule's enforcement must name a real test, guard entry, gate or oracle; guard entries graduate warn to deny by the owner; backlog separated from new strikes by an adoption date; a rule's own triggers must rank it | `compiler.py:83-87, 190-247`; `memory.py:740-743` | built |
| A8 | 10.4 | Adopted rules imported as unedited seeds, with overlays, decline and detach; contributing a rule back limited to practice and craft, with a privacy scan | `rules.py:109-174`; `spec/judgment-compiler.md:63-78` | built |
| A9 | 21.1 | Leased enforcers pinned by engine and policy hash, with delegation, revocation and an exit code for Escalate | `core/intellirig/enforcers.py:1-43, 205-236` | built |
| A10 | 21 | Each constitution article names what holds it, and its strength is reported | `constitution.py:21-28, 129-140` | built |
| A11 | 8 l.214 | The harness is a subsystem of its own: a commit cannot change machinery and product together, a machinery change needs a harness-log entry, the surface is declared | `separation.py:3-22`; `surface.py` | built |
| A12 | 12.2; 14.4 | Publishing refused unless the person's last message asked for it; the guard reads the committed config and fails closed except along its own repair path | `rig_guard.py:22-25, 586-596, 616-647` | built |
| A13 | 15.1; 23.4 | Reversals declared with `overturns:` and `because:judgment` or `because:world`, linted; a moves record keeps history across renames | `spec/bench.md:47-54`; `causal_graph.py:69-97` | built |
| A14 | 26.1; 32 | Scorecard rows fingerprinted, with local bits outside the fingerprint; oracle findings with deadlines and triage; release artifacts; test tiers | `scorecard.py:21-23, 61, 639`; `core/intellirig/oracles.py:11-22`; `core/intellirig/release_artifacts.py` | built |
| A15 | 9; 18 | Every document classified (living, record, generated, template), and an unclassified one fails the gate: a working exhaustiveness invariant the paper can cite as the seed of K3 | `librarian.py:3-7, 403` | built |

## Met

Read as met by the reviews, with evidence in their reports: the governing
tier of code (tests, migrations, hooks, guard registries) and an unknown
file treated as code; an approved plan before any code, size never a
criterion, a plan deferral owed; records before the transition; the
committed config judged; the docket of rulings as precedent, never edited;
recording is not approving; fail closed and halt on a missing tool; the
two-strike threshold, due rules, rulings checked against their rules,
strikes fed from the record; four transfer scopes, four origins, typed
relations, retrieval by trigger; a rule retired only by a ruling; an agent
cannot ratify, delegate or revoke; ratifications append-only with a quorum;
cause as data compiled into a generated graph with a staleness gate;
deferrals with due conditions and stable ids; the closed vocabulary of
maturity conditions in two scopes; roadmap kept apart from debt; one
authority per topic, probes for runtime state, retrieval not residence;
health checks 1 to 10; bench depth and reversal rate; receipts that name
what they cannot measure; the rejection channel measured moving upstream.

## How to read the order

Deferrals are not scheduled (`deferrals-are-not-scheduled`), and the
drafts are worked in number order (ruling `plans-progress-in-sequence`).
This register is the pool a plan draws from. The owner has placed the
classification template in H-19 (2026-12-10). The rows that bear on the
determinism claim, K1 to K6 with E1 and G1, belong together: the template
is a project's taxonomy, and what makes it deterministic is the guard and
the gates reading it, including an Escalate for what is unclassified.
