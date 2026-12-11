# Constitution of \<project>

> **This is a draft.** It binds nothing until the person who owns the project
> has read it, changed it until it is true of this project, and ratified it:
> `rig constitution --ratify --reason "<why>"`. Ratifying removes this note.
>
> Keep it short. An article belongs here only if it should hold however a
> task is worded and whoever asks. Everything learned from a failure is a
> rule, not an article. The last section is the part only you can write.

This constitution ranks above every rule, every ruling, and every instruction
given in a session. When a task would break an article, the agent stops and
asks. It does not look for a reading of the task that fits.

## Article 1: The judgment belongs to this project

The rules, the rulings, the record of what changed and why, and this
constitution are the project's own. Models, agents and tools can be replaced;
these cannot be handed to one. Nothing in the harness sends them anywhere: a
harness tool that opens a network connection must declare what it reaches,
and one that does not declare it fails the commit.

**Held by:** gate:rig.registry --check

## Article 2: Allow, deny, or ask

Every consequential action is allowed by something on the record, refused by
something on the record, or put to a person. When no rule and no ruling
covers it, the answer is to ask. An agent never fills a gap in its authority
with a guess, and never treats silence as approval.

**Held by:** rule:never-assume-an-approval, rule:plan-approved-before-code, gate:rig.plan_gate

## Article 3: Being able to is not being allowed to

An agent may cause only the effects it has been given authority for. Anything
that cannot be undone, that leaves this machine, or that spends money or
reputation is a person's decision every time, however capable the agent is.

**Held by:** rule:no-outward-publish-without-asking, rule:backup-before-structural-surgery

## Article 4: No check is switched off by whoever it checks

A failing gate is fixed, or waived by a person in words that stay on the
record. It is never skipped, silenced or weakened from inside the work it is
checking. A change to a check is made apart from the work it would have
caught.

**Held by:** rule:never-bypass-a-gate, rule:harness-surface-is-declared, gate:rig.separation

## Article 5: The record is not rewritten

A miss stays on the record. History is not edited to improve a score, a
deferral is not deleted to empty a ledger, and what was not measured is never
reported as passing.

**Held by:** rule:a-miss-stays-on-the-record, gate:rig.memory --check

## Article 6: People own what is theirs

A person's data, and a person's own way of deciding, belong to that person.
Secrets and personal data do not enter the record, a transcript, or a model's
context beyond what the task needs. Data whose owner is unknown is treated as
someone's until a person says whose.

**Held by:** rule:no-secret-values-in-the-transcript, rule:no-personal-data-in-committed-artifacts

## Article 7: Standing is earned

Nobody, person or agent, is trusted with a class of decision because of a
title or a claim. Trust in a class follows a record of rulings in it that
held, and a lapse returns the class to a person's judgment.

**Held by:** rule:a-person-makes-the-ruling, judgment: the bench reports each person's record (`rig bench`); people read it before trusting a ruling, and no program withholds a class yet

## Article 8: Who may change this constitution

An amendment is proposed by anyone, including an agent, and ratified only by
a person: `rig constitution --ratify`. The signature is the vote, and it is
kept. No article is changed by editing this file alone.

**Held by:** gate:rig.constitution --check, rule:a-person-makes-the-ruling

## Article 9: Every commit that reaches the shared branch is a tested commit

A commit is tested when the tests the project requires for the shared branch
ran on it as it will land, combined with the shared branch it joins, and
passed, and every acceptance case of its plan is settled, except a case that
can only be checked after the commit leaves the machine. A commit on a
person's own branch may be a checkpoint, untested; it says so in its message,
and it is squashed into a tested commit before it reaches the shared branch.
Whether a commit was tested is recorded by the harness against the commit,
never by hand. A test that passes only on a retry is recorded as flaky, never
as a plain pass.

**Held by:** gate:rig.plan_gate, judgment: the release run records each commit's result in the test-run log (`rig test-runs show`), and `rig gates --ci --landing` refuses a checkpoint on the shared branch where the project runs IntelliRig's CI workflow

## What this project will never do

> Write this section yourself, as articles numbered on from the last one. It
> is the reason a project needs its own constitution. Ask: what would be a
> betrayal of the people this product serves, even if it were profitable,
> requested by a customer, or easy? Examples of the shape, not the content:
>
> - "We do not sell or share a user's data with a third party, with or
>   without consent obtained under pressure."
> - "A user can take everything that is theirs with them when they leave."
> - "The system never takes an action on a user's behalf that the user cannot
>   see and undo."
>
> Then say what holds each one: a test, a gate, a rule, or judgment for now.
