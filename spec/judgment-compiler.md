# Judgment compiler

How a failure becomes a rule and a rule becomes a check. The model is in the
paper (`paper/`, sections 10 and 11); this file states what the harness
enforces. Reference: `core/rig/compiler.py`.

## Rule origins

| Origin | Trigger |
|---|---|
| induced | The second occurrence of a rejected failure shape |
| ruled | A human judgment about a failure that produces no observable rejection |
| adopted | Craft or practice proven elsewhere, written in advance, carrying its evidence |
| contained | A failure found by deliberately probing the gates in a training range |

Only `practice` and `craft` rules can be adopted. Every rule shipped in
`rules/` is adopted by the project that takes it.

## Contract

1. **Strikes are counted from the record.** A rule's `occurrences` list holds
   one date per strike, added whenever the shape recurs or a human restates
   the rule.
2. **The strike threshold compiles.** At `compiler.strike_threshold`
   occurrences of a shape (default 2), writing the rule is mandatory.
3. **A rule at the threshold has a promotion state:**

   | State | Meaning |
   |---|---|
   | promoted | `enforcement.kind` is gate, hook, oracle or test |
   | decided | prose, with `decided: "<owner_role>, YYYY-MM-DD"` and the reason in `ref` |
   | planned | prose, with `planned: D-...` naming an open deferral |
   | due | none of the above |

4. **A due rule that takes a new strike blocks the commit.** "New" means dated
   on or after `compiler.promotion_adopted`. Earlier strikes are backlog:
   reported at every commit, triaged once.
5. **A ruling is checked against the rule it names.** The triage file records
   a proposal and the owner's ruling per rule; a ruled row whose rule file
   does not show the ruling fails the commit. A ruling on file does not build
   its check.
6. **A ruling carries its reason and date.** Without a reason it is
   indistinguishable from a waiver.
7. **Malformed rule metadata fails the commit.** A reader that skips what it
   cannot parse stays green while rules go missing.

## What varies

The threshold, the adoption date, which enforcement kinds count as promoted,
and the owner role.

## Offering a rule to other projects

`python rig/tools/rig contribute <rule>` (`core/rig/contribute.py`) prepares a
project's own rule for the harness it was bootstrapped from.

1. **Only practice and craft rules qualify**, and an induced rule needs a
   recorded strike.
2. **The draft is the adopted form**: `origin: adopted`, no occurrences, no
   recall routes, no project rulings, and an evidence line that counts the
   strikes and is finished by a person.
3. **The scan lists, by line, what may identify the project**: its name, its
   git identity and remote, paths that exist in it, addresses, ids, dates,
   and any term in config `contribute.private_terms`. It never reports a
   draft as clean.
4. **Nothing is sent and the project's rule is unchanged.** Strikes stay with
   the project that took them.

## Pending

Checks that a rule surfaced to the agent before work began was answered in the
work's record, and that a rule declaring an evidence marker left one.
