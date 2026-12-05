# Principles

The harness exists to make judgment survive. A team accumulates lessons that
would otherwise live in someone's head. The harness turns each into an
artifact that outlives the session, and enforces the ones that cost something.

## The constitution

Every project an agent works on needs one: a short, ratified list of what the
project holds whatever a task says, ranking above every rule. This
repository's own is `rig/constitution.md`; the seed every bootstrapped
project starts from is `seeds/templates/constitution.md`; the mechanism is in
`spec/constitution.md`.

## The invariant core

Every variant of the harness is expected to keep these. They come from the
Judgment Compiler paper; the paper is the authority and this is a summary.

1. **The judgment plane is owned; the execution plane may be rented.** Models,
   agents and enforcement tools can be replaced. The rules, rulings and record
   belong to the project.
2. **Every consequential action resolves to Allow, Deny or Escalate.**
   Escalate is the boundary where a human decides.
3. **Local rules are compiled from rejections and rulings.** Craft and
   practice the wider community has proven can be adopted in advance.
4. **Every allowed effect traces back** to a rule, a ruling and the
   constitution.
5. **The harness forgets nothing, and recall is proven, not trusted.**
6. **Autonomy is earned**, one decision class at a time, by evidence.

## Working properties

These shape every tool in `core/`.

- **A finding becomes a rule, and a rule becomes a gate.** Prose that nothing
  enforces decays. Every component either produces evidence or refuses a
  change.
- **Generated over asserted.** Anything derivable from the system is generated
  from it and checked for drift, so documentation cannot quietly diverge from
  reality.
- **A check that cannot say what it checked is worth nothing.** A record of a
  passing suite carries the environment and runtime it ran on.
- **One source, one reader.** Each fact has one place it is written and one
  parser that reads it. Two paths drift.
- **Fail closed, except for the repair.** A guard that cannot run blocks the
  work, and leaves open only what is needed to fix the guard.
- **No fallback that restores the blindness.** When a required environment is
  unavailable, the check fails with the next action. It does not run somewhere
  easier.
- **A miss stays on the record.** History is not edited to improve a score.

## What is expected to vary

A bootstrap tailors these to the project; they are settings, not principles.

- Scale: one builder with agents, a team, an enterprise.
- Risk and regulation: how much is ruled straight to a gate and how much is
  learned by recurrence.
- Thresholds: when a rule compiles, when a warning becomes a refusal.
- Where enforcement sits: development harness only, or runtime actuators too.
- Governance: who may change judgment.
- Vocabulary: the approver's role, the name of a unit of work, the cause and
  constraint classes.

## The compiler, in one table

| Compiler stage | Judgment Compiler counterpart |
|---|---|
| Source | A rejection (by production, a human or an audit), a direct ruling, or an adopted rule |
| Parse | The rejection written as one fact per record |
| Intermediate representation | Typed metadata on every rule: origin, transfer scope, occurrences, relations, triggers |
| Optimiser | The recurrence threshold: the second occurrence makes compilation mandatory |
| Code generation | The rule becomes a check that can exit non-zero |
| Linker | The check is wired into an event that cannot be skipped: session guard, commit gate, release gate |
| Runtime | The next session of work, which produces the next rejection |

A rule climbs a ladder of enforcement: **prose** (a model reads it and chooses
to follow it), **executable** (someone starts it), **unattended** (an event
fires it). Judgment compounds only when it climbs.
