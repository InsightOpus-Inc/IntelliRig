# The constitution

Status: implemented in `core/intellirig/constitution.py`. Rules that cite the
article they derive from, and enforcement at tool-call time, are pending.

## The idea

Every project that lets an agent write its code needs a constitution. The
agent is capable and does not know the owner's mind; without a constitution
the only limits on it are the ones somebody remembered to put in a prompt.

Rules are compiled from what went wrong. A constitution is the opposite end:
written first, short, and rarely changed. It says what the project will not
do however a task is worded, who owns what, when an agent must stop and ask,
and who may change these. Every rule, ruling and session instruction ranks
below it.

## Contract

1. **It is one file**, `rig/constitution.md`, read before any work. The
   instruction file the agents load says so first.
2. **An article is a numbered section** (`## Article 3: <title>`), a
   statement, and a `**Held by:**` line.
3. **Held by says what makes the article true**: `rule:<name>`,
   `gate:<text of a line in the gates file>`, `test:<path>`, `file:<path>`,
   or `judgment: <why nothing checks it yet>`. Each reference must exist. An
   article held by judgment alone is reported as such wherever the
   constitution is shown. Each article is shown with how firmly it is held,
   by the strongest thing that holds it: `enforced` (a gate or a test, or a
   rule that a hook, gate, test or oracle enforces), `written rule` (only
   rules an agent reads; nothing stops a breach) or `kept by people` (no rule
   or check at all).
4. **A draft binds nothing and blocks nothing.** Bootstrap writes a draft
   from the template and the agent presents it to the person. Status shows
   it as a draft until it is ratified.
5. **Ratifying ends the draft.** It removes the template's draft note itself
   and signs what is left; the person is not asked to edit the file first.
   **It is a person's signature**: `rig constitution --ratify
   --reason "<why>"`. It appends a row (text hash, who, when, why) to
   `rig/records/constitution-ratifications.json`. The signature is the vote;
   it is not recorded after the fact somewhere else.
6. **Once ratified, the text is protected.** The commit gate fails when the
   file is not a text with enough signatures. An amendment is an edit plus a
   new signature. Restoring the signed text needs none.
7. **Quorum.** Config `constitution.quorum` is the number of different people
   who must sign a text. One, until a second steward exists.
8. **The record of signatures only grows.** A committed row that is removed
   or changed fails the gate.
9. **An agent proposes and never ratifies.** The session guard refuses the
   signing command from an agent, with the commands that delegate and revoke
   an enforcer's authority (rule `a-person-makes-the-ruling`).
10. **A ratification is a ruling** on the bench, in the `decision` class.
11. **The file is harness machinery**: it changes in a harness commit with a
    harness-log entry.

`constitution.enforce` makes a missing or unratified constitution fail the
commit. It is off by default so that a project can bootstrap before its owner
has written one.

```
rig constitution                              the articles, what holds each and how firmly, and whether it is ratified
rig constitution --json                       the same, for programs
rig constitution --init [--template <file>]   write a draft, when there is no constitution
rig constitution --ratify --reason "<why>"    a person signs the text as it stands
rig constitution --check                      the commit gate
```

`--init` starts from the file `--template` names; without it, from the
project's own `docs/templates/constitution.md`, then from its seeds'
`templates/constitution.md`, and where there is neither from a bare form of
one article. It never touches a constitution that exists.

## The template

`seeds/templates/constitution.md` is a seed of nine articles that hold for any
project worked on by agents: the judgment is owned here; allow, deny or ask;
being able to is not being allowed to; no check is switched off by whoever it
checks; the record is not rewritten; people own what is theirs; standing is
earned; who may change the constitution; every commit that reaches the shared
branch is a tested commit. Its last section, **what this
project will never do**, is left for the owner: it is the part no template
can supply and the reason a project needs its own.

A project that takes the data-classification template gets one more article,
numbered after the last: added to a draft, and printed for a person where the
constitution is ratified or not yet written (`spec/classification.md`).

## Where it came from

The originating project wrote its ownership principles as a constitution once
it held more than one customer's data, and made each one an executable
invariant with a test that failed the build. A failing invariant there was
never treated as a bug to fix by editing the test: it was a proposed
amendment. That is the model here, without that project's articles, which
were about its own product.

## Pending

- A rule's metadata naming the article it derives from, so that every rule
  traces to the constitution.
- The guard reading the constitution at tool-call time.
- A failing `test:` reference treated as a proposed amendment, not only as a
  failed test.
- Proof that the person, and not an agent with the same shell identity,
  ratified: the check a plan's approval already has.
