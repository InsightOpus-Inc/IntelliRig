---
librarian:
  class: record
  as_of: "2026-12-21"
---
# Gap register: the paper against IntelliRig, 2026-12-21

**The owner's ask (2026-12-21):** "another sweep againts the paper as to what
gaps exist. it feels like since last sweep the project codebase is ahead of
paper. this means paper can get update to 0.9 possibly." Then: "what about
conflicts with the paper 0.8, anything truly conflicts with paper?"

**How conflicts are judged.** Three rulings of the owner, recorded:
`implementation-may-be-narrower-than-the-paper` ("in general paper is
allowed to keep broad terms while implementation can choose narrow version
of definition on paper"), `a-conflict-with-the-paper-is-raised-not-retrofitted` ("paper 0.8 has been
reviewed, like i said before implementation can be narrower which is ok, we
cannot take implementation and retrofit paper into it. conflicts need to be
brought up like today to discuss and resolve.") and
`a-title-is-a-start-trust-needs-proof` (on Axiom 14: "everyone has to start
somewhere in title/position, i wouldnt hold that against axiom but if truly
the code starts trusting that without proof it becomes a conflict"). The
first was first sent while the agent worked, as a queued message the proof
cannot read (N11), and was recorded when the owner sent it again. So a
narrower implementation
is named here and is not a defect; a conflict, where the implementation does
the opposite of the paper, is raised and resolved in the implementation.

**How it was made.** Four read-only reviews re-read the rows of the register
of 2026-12-10 (`docs/records/analysis/2026-12-10-paper-gap-register.md`,
0.15.0) against the working tree at 0.24.0, H-30 staged on `04b818d` and
since committed as `1af9c36`: data classification (K); the deterministic
boundary and escalation (E, P1, P4); code, governance and memory (G, R, P2);
duties, deferrals, the paper's evidence and the ahead rows (S, P3, A, and
Section 40). The coordinating agent checked each conflict against the code
and its history. The paper, `paper/judgment-compiler.md`, is at 0.8,
unchanged since the initial commit `b6c4c1a`. Paper references are section
and line.

**Statuses.** CLOSED: the gap is gone. NARROWED: part of it is now built,
or it holds in a narrower form; the row says which. UNCHANGED: as on
2026-12-10. WIDER: the gap has grown. Kinds and severities are the earlier
register's.

## Summary

Since 2026-12-10, 2 of the 56 rows closed (K2, S8), 19 narrowed and 35 are
unchanged or wider. IntelliRig is ahead of the paper in mechanism: about 25
things are built that the paper does not describe (section 8). Of the six
foundations the earlier register named, two moved and none closed:

1. **Classification** (K1 to K10): built in H-19 as a template a project may
   adopt, off by default (`core/intellirig/config.py:122-128`), enforced at
   commit only, and not adopted in this repository. Narrowed.
2. **Escalate** (E1): `ask` is a real verdict, but an operation no entry
   matches is still allowed. Narrowed; and a conflict (C1).
3. **Prompts and judgment code are not code** (G1, G2): unchanged.
4. **Rules change without a ruling** (G3): unchanged.
5. **Approval proof stops at the session** (E2): unchanged, its scope wider.
6. **The graph holds no authority** (R1): unchanged.

Three findings truly conflict with the paper (section 7). They are taken up
by the draft `docs/records/plans/drafts/H-33-plan.md`.

## 1. Data classification

| # | Status | What holds now | Evidence |
|---|---|---|---|
| K1 | NARROWED | The term exists as a commit gate, opt-in and off by default, not adopted here | `classification.py:138-153`; `config.py:122-128` |
| K2 | CLOSED | Five bins carry all six of the paper's classes, each once | `seeds/templates/classification.json:4-35`; `spec/classification.md:37-46` |
| K3 | NARROWED | Exhaustive and disjoint are checked over the tracked files `inventory` patterns match; the template ships `inventory: []`, and a database table is invisible unless listed | `classification.py:83-90, 111-121` |
| K4 | NARROWED | A declared store with no bin, or in `unclassified`, is refused and names the owner; an undeclared store goes unseen; the escalation is a commit refusal, not a docket entry | `classification.py:102-110, 119-121` |
| K5 | NARROWED | A bin move needs a `ruled:` id; shrinking `inventory`, deleting a store or deleting the `unclassified` bin is not compared with the committed file | `classification.py:122-134` (a deleted store is skipped at 124) |
| K6 | UNCHANGED | Context Rights: deferred (D-H-19-2); no guard entry reads a bin | `spec/classification.md:69-71` |
| K7 | UNCHANGED | Portability Rights: nothing by class | `spec/classification.md:72-73` |
| K8 | NARROWED | Leave and join are described in a guide; nothing runs them or records consent against a versioned agreement | `seeds/templates/data-ownership.md:35-47` |
| K9 | UNCHANGED | The bench and the rulings store have no class | `core/intellirig/bench.py`; `core/intellirig/sessions.py:38-39` |
| K10 | NARROWED | The taxonomy ships as a template with a constitution article; of the three rights only transition, at commit | `spec/constitution.md:84-86` |

## 2. The deterministic boundary and escalation

| # | Status | What holds now | Evidence |
|---|---|---|---|
| E1 | NARROWED | `ask` is used for commit, push, GitHub and MCP repository writes, the session boundary and the script check's second failure. An operation no entry matches still falls through to allow; see C1 | `adapters/claude-code/rig_guard.py:976-980, 1150-1157`; `seeds/guard/rules.json:92-94, 191-195` |
| E2 | UNCHANGED, scope wider | Transcript proof now also covers rulings and manual rows; the shell-write entry still exempts `.claude/projects/`, and the commit gate cannot prove a person typed the words | `seeds/guard/rules.json:174`; `plan_gate.py:38-40`; `rulings.py:131-140` |
| E3 | UNCHANGED | `by` is the git identity when the record is written | `approve.py:305, 386` |
| E4 | NARROWED | Scripts a shell call runs are parsed; code written from the shell is still not an edit to code | `script_check.py:1101-1157` |
| E5 | NARROWED | `rig gates --ci` re-runs the commit gates off the machine; Codex and Cursor still skip `plan_approved`; `RIG_DISABLE_GUARD` remains | `ci.py:3-13`; `codex_guard.py:61`; `cursor_guard.py:59` |
| E6 | NARROWED | Each commit and push is put to the person; nothing records the answer, and there is no release approval apart from the commit | `seeds/guard/rules.json:92-93`; `sessions.py:303` |
| E7 | UNCHANGED, kind corrected | Approvals, rulings and waivers never expire; age limits on external facts predate 0.15 (H-11), so the row is PARTIAL, not MISSING | `packs/supply_chain/settings.py:50`; `oracles.py:18, 326` |
| E8 | UNCHANGED | Warnings are not counted, nor their false positives | `rig_guard.py:967, 972`; `sessions.py:271-274` |
| E9 | NARROWED | Level 3, the CI re-run, is built for projects; this repository does not run it (D-H-20-9); sealed mode is design only | `spec/sealed-mode.md:3`; `spec/threat-model.md:156` |
| E10 | UNCHANGED | An approval holds by, at and message | `approve.py:305` |
| E11 | NARROWED, marginally | The script check's second tier and role holders route work to people; no specialist-agent tier | `script_check.py:13-16, 1141-1147` |
| E12 | UNCHANGED | `claims` and `evidence` exist in the format; no flag writes them | `rulings.py:179-182` |
| E13 | WIDER | The threat model now lists the command forms the guard does not read | `spec/threat-model.md:88-104` |
| E14 | UNCHANGED | No watchdog; per-session refusal counts exist | `sessions.py:302` |

## 3. What counts as code, and who changes judgment

| # | Status | What holds now | Evidence |
|---|---|---|---|
| G1 | UNCHANGED | `**/*.md` is not code by default; role skills (`SKILL.md`) are a new prompt surface, generated and drift-gated but outside the plan gate | `config.py:229`; `plan_gate.py:99-110`; `spec/roles.md:52-57` |
| G2 | WIDER | Rules are not code; H-30 also takes the classification file out of code | `rig.config.json:16`; `plan_gate.py:100-106` |
| G3 | UNCHANGED | `decided:` is matched as text; no guard entry on writes to rule files or the rulings store; harvest drafts rules with no gate | `compiler.py:53, 67`; `harvest.py:14-18` |
| G4 | WIDER | A second hand-written list, `tests.code`, defines code for the test refusal (new gap N1) | `config.py:228-231`; `testmap.py:62-63` |
| G5 | NARROWED | `{rig:NAMES}` refuses ratify in every listed form of starting it; the ratifications file can still be written directly (D-H-28-13) | `seeds/guard/rules.json:127` |
| G6 | UNCHANGED | Roles are not the paper's tiers; standing is measured and never enforced | `bench.py:25`; `spec/roles.md:30` |
| G7 | UNCHANGED | No Demoted state, assumptions or shelf life | `rules.py:28-31` |
| G8 | UNCHANGED | A ruled rule need not carry a gate or a scored duty | `rules.py:73-101` |
| G9 | UNCHANGED | A rule names no constitution article | `seeds/templates/rule-format.md:6-31` |
| G10 | UNCHANGED | Triggers optional; `supersedes` only a relation | `rules.py:31, 73-101` |
| G11 | NARROWED | A role holder's review on the role's paths holds the merge beside the plan approval: at merge, not before the work; no onboarding | `spec/roles.md:86-100` |

## 4. The causal record and memory

| # | Status | What holds now | Evidence |
|---|---|---|---|
| R1 | UNCHANGED | Rulings, approvals and role rulings are not nodes | `causal_graph.py:15-26, 141-186` |
| R2 | UNCHANGED | No forward traversal from a ruling | `graph_server.py:85-86` |
| R3 | UNCHANGED, read as a narrowing | `forgotten:` still deletes the rule's file; git history is the recall route. Under the owner's ruling this narrows "recall route" and is not a conflict | `spec/memory.md:228-230` |
| R4 | UNCHANGED | The rulings store is append-only by convention | `rulings.py:51-52` |
| R5 | UNCHANGED | Nothing consolidates | no hits for consolidation in `core/intellirig/` |
| R6 | UNCHANGED | Not re-verified; the files are unchanged since 2026-12-10 | |
| R7 | WIDER | The budget was raised from 24,400 to 24,700 bytes in H-30 instead of ratcheted | `rig.config.json:200-201` |
| R8 | UNCHANGED | Not re-verified | |
| R9 | UNCHANGED | The bench reads neither the rulings store nor role rulings | `bench.py:27-36` |

## 5. Duties and deferrals

| # | Status | What holds now | Evidence |
|---|---|---|---|
| S1 | UNCHANGED | No assumption topology | |
| S2 | NARROWED, slightly | A deferral may carry a `role:`; assumptions and reactivation conditions are prose | `causal_grammar.py:68-72` |
| S3 | WIDER | Same four states; 93 of the 95 deferrals written since H-19 are blocked on the owner with no trigger, so they stay LISTED | `settlement.py:24-25, 54, 213`; `docs/history/change-log.md` |
| S4 | NARROWED | The documentation sweep and cover stop a release; untested code is refused at every commit; duties have no owner, deadline or severity | `release_artifacts.py:23-36`; `gates.py:314-322` |
| S5 | UNCHANGED | Settlement, the scorecard and the due list are not run at a release | `rig.config.json:108-118` |
| S6 | NARROWED | `rig/records/test-runs.jsonl` is committed and judges each change; the receipt's integrity figure still reads the local run log | `test_runs.py:5-13, 183`; `receipts.py:27-29, 129-153` |
| S7 | NARROWED | `story.model_cost` measures decisions per change, per model, not per decision class | `story.py:412-427` |
| S8 | CLOSED | `spec/README.md` now reads as built | `spec/README.md:44` |

## 6. Where the paper states as built what is not true here

| # | Status | Paper | Here |
|---|---|---|---|
| P1 | UNCHANGED | 14.4 l.448: every approval field verified against the human turn | Only in the Claude Code guard; without transcripts a ruling or manual row is `unproven` |
| P2 | NARROWED | 18.2, 38.2: consolidation without loss; index at 97% | The index is at 98.7% of 24,700 bytes; nothing consolidated; no recall canaries |
| P3 | UNCHANGED | 37.1, 38.2: 44 weeks, 128 releases | The originating harness's figures; a second body of evidence exists here (section 8) |
| P4 | UNCHANGED | 37: an integrity manifest at level 1 | The surface is declared, not hashed (`surface.py:29-30`) |

More statements the sweep found to be true only in a narrower form here:
the formula `T_allowed = T_possible ∩ T_classification ∩ T_judgement` (12)
holds with the classification term only where a project adopts it, and only
at commit; "approval to commit is not approval to release" (12.3) has no
separate release approval; "a verdict about an external fact carries an
expiry" (17 l.500) holds for some facts only; "the commit gate reads the
ruling" when judgment changes (21 l.660) holds nowhere; "fail closed" (17)
has advisory exceptions: the session-boundary check answers nothing when its
log cannot be read, and a ruling without transcripts falls back to
`unproven`. Under the owner's ruling none of these is edited in the paper
to fit; each is either a narrowing or a gap.

## 7. Conflicts: the implementation does the opposite

**C1. What no guard entry recognises is allowed.** Paper 12 (ALLOW: "existing
authority and compiled judgment conclusively permit"; otherwise ESCALATE)
and Axiom 7. The guard's loop falls through to allow
(`rig_guard.py:980`); `for_the_hook` turns it into silence and the host's
permission mode decides (`rig_guard.py:1150-1157`). Since the initial commit
`b6c4c1a` (2026-11-28); H-13 Amendment 5 (`a884f5f`, 2026-12-07) changed an
explicit allow into silence; H-20 added `ask` for entries that match. Row E1
of 2026-12-10, never taken up.

**C2. Data that is never transferable moves with any ruling.** Paper 9
("Removed; never transferred … this boundary holds with or without it") and
22. A bin move passes when `ruled:` names any id in the rulings store,
whatever the bins (`classification.py:122-134`); a store deleted and added
again is not seen as a move (`classification.py:124`). Since H-19
(`e35b0a5`, 2026-12-10), decision 8, while the same plan's table,
`spec/classification.md:42` and `seeds/templates/data-ownership.md:16` state
the line. Reach: only a project that adopts classification.

**C3. A role's ruling counts outside its role.** Axiom 14 and 21 l.665, read
with the owner's ruling `a-title-is-a-start-trust-needs-proof`: a role
holder's review releasing the role's own hold (H-25) is a start, not a
conflict. But `rig roles --record` writes the review into the one rulings
store (`roles.py:340-344`), and two consumers accept any id there: the
classification gate's `ruled:` (`classification.py:133, 151`) and the
quarantine of a test (`test_runs.py:330-335`). A holder's approval of a pull
request can be cited to move a store between bins or to settle a
quarantine. Since H-25 (`267e774`, 2026-12-14).

**Small conflicts, raised for the owner and not taken up:** guard entries
that enter at deny or ask, where 14.2 says new rules enter at Warn (the H-20
commit and push entries, the H-27 script entries); this repository's memory
budget raised where 18 says "bounded and ratcheted" (R7).

**Narrowings, not conflicts:** code decided by file type (G1, 3.1); git
history as the recall route for a forgotten rule (R3); advisory checks that
fail open (section 6).

**Candidates that are neither:** Codex delivering `ask` as a deny (14.2
allows a deny carrying its escalation); refused attempts counting toward a
rule's threshold only when the owner rules them a strike; the policy visible
to the agent (17.2 calls opacity a design direction); four deferral states
against six (S3, a vocabulary difference).

## 8. New gaps, not in the earlier register

| # | Gap | Evidence |
|---|---|---|
| N1 | Two definitions of code disagree: the plan gate counts everything outside `not_code`, the test refusal only `tests.code`; hooks, the PowerShell checker and the guard registry need a plan but no test (3.1 l.129, "governed identically") | `rig.config.json:27-32`; `config.py:228-231` |
| N2 | A manual row can be set PASS without the person: `acceptance_table --set` bypasses `--settle` (D-H-29-10) | `acceptance_table.py:240`; `plan_gate.py:421, 592` |
| N3 | The person's answer to an ask leaves no record (14.4, "the vote is the record") | no PostToolUse hook; `sessions.py:303` |
| N4 | One verdict means different things per agent: Codex delivers ask as deny; Cursor delivers warn as ask before a shell or MCP call | `codex_guard.py:124-133`; `cursor_guard.py:133-146` |
| N5 | Role rulings sit outside the graph and the bench; an overturned one records no strike (D-H-25-5) | `causal_graph.py:15-26`; `bench.py:27-36` |
| N6 | An unproven ruling looks settled in the memory index (D-H-28-2) | `rig/memory.md` |
| N7 | The classification gate has no error type of its own for a constitutional violation (12.2 l.388), does not check that the hardline store is in the never-transferable bin, and nothing refuses an agent switching `classification.enforce` off | `classification.py:240-244`; `seeds/guard/rules.json:127` |
| N8 | The committed scorecard series ends at H-9 (2026-11-30), so the receipt's discipline figure rests on H-1 to H-9 (D-H-26-11) | `docs/records/scorecards/adherence.jsonl` |
| N9 | `git commit --amend` records the wrong change (D-H-24-1); `--no-verify` escapes the checkpoint marker (D-H-24-2) | |
| N10 | The sessions ledger has tokens for Claude Code only (D-H-26-2, D-H-26-3) | `sessions.py:10-28` |
| N11 | A ruling's proof cannot read a message the person queued while the agent worked; the manual-row proof recognises one and says so (found while recording this sweep's rulings) | `rulings.py:131-140`; `test_runs.py:276-310` |

## 9. Ahead of the paper

The earlier rows A1 to A15 all hold; A5, A12 and A3's line references have
moved (`rig_guard.py:1042-1064`, `893-903`; `plan_gate.py:288-343, 374`), and
A11 and A14 have widened (H-30's `dev` list; the sweep and cover checks).
Built since, and not in the paper:

| Item | Paper section | Evidence |
|---|---|---|
| `ask` degraded per agent by declaration (`cannot_ask`) | 12, 14.2 | `rig_guard.py:85-87, 964-965` |
| CI as an off-machine enforcement point judging each commit by its parent's config | 12.1, 17.1 | `ci.py:3-13` |
| Script check tiers: refuse; refuse once, then ask; warn, with hash-pinned exceptions | 14.1, 14.2, 14.4 | `script_check.py:13-16, 1136-1156` |
| The session boundary as a guard kind | 12.3, 18 | `rig_guard.py:77-83` |
| A manual row settled by the person's words proven against the transcript | 14.4 | `test_runs.py:16-19` |
| Role holders' reviews as rulings that hold the merge, made stale by a later change to the role's files | 6, 14.4, 20, 21 | `spec/roles.md:86-121` |
| Role skills compiled from the record, drift-gated, for people who read judgment | 18, 21, 24 | `spec/roles.md:50-74` |
| `{rig:NAMES}` structural matching of person-only commands | 17 | `spec/threat-model.md:68-108` |
| Classification offered, never imposed: six classes in five bins, a bin move needs a ruling, an agent drafts the constitution article and never ratifies it | 9, 21 | `spec/classification.md`; `classification.py:195-208` |
| `rig harvest`: an agent's memory kept outside the repository brought into it | 18, Axiom 12 | `harvest.py:1-27` |
| Refused attempts counted apart from strikes | 10.1, 10.2 | `scorecard.py:556-570` |
| Seed rules restated generically, with local strikes in overlays | 10.4, 11.2 | `seeds/templates/rule-format.md:85-103` |
| Code no test covers, and code no document describes, refused by name | 3.1, 26, 40 | `gates.py:314-322`; `release_artifacts.py:31-36` |
| Tested-commit discipline: a checkpoint marked `Rig-Tested: no`, a pass on retry recorded as flaky | 26.2 | `ci.py:137-156`; `gates.py:239-260` |
| A second body of evidence: 117 commits from 2026-11-28, 30 units, 73 test-run lines (49 release runs, 20 passed), 8 induced local rules and 112 adopted seeds, 14 session-ledger lines with 5,162 tool calls, 16 refusals and 13 asks | 12.5, 37.1, 38.2 | `git log`; `rig/records/test-runs.jsonl`; `rig/records/sessions.jsonl` |

Under the ruling `a-conflict-with-the-paper-is-raised-not-retrofitted`, these
are not written into the paper's 0.9 unless the owner decides otherwise
(H-33 draft, decision P3).

Section 40's open questions, partly answered by what is built: silent duties
found systematically (the cover and test refusals); recurrence counted
without selection bias (refused apart from struck); the minimum evidence for
Satisfied (a proven manual row); a minimum harness at Stage 0 (personal
mode, H-20). Not answered: severity thresholds, IOU against permanent
condition, shelf life, autonomy per decision class, runtime measurement, a
model as a quorum principal.

## How to read the order

Deferrals are not scheduled (`deferrals-are-not-scheduled`), and drafts are
worked in number order (`plans-progress-in-sequence`). The three conflicts
are drafted as H-33, behind H-31 and H-32 unless the owner places it. The
rest of this register is the pool later plans draw from.
