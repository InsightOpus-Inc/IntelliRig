# Judgment compiler

How a failure becomes a rule and a rule becomes a check. The model is in the
paper (`paper/`, sections 10 and 11); this file states what the harness
enforces. Reference: `core/intellirig/compiler.py`.

## Rule origins

| Origin | Trigger |
|---|---|
| induced | The second occurrence of a rejected failure shape |
| ruled | A human judgment about a failure that produces no observable rejection |
| adopted | Craft or practice proven elsewhere, written in advance, carrying its evidence |
| contained | A failure found by deliberately probing the gates in a training range |

Only `practice` and `craft` rules can be adopted. Every rule shipped in
`seeds/rules/` is adopted by the project that takes it (H-12). A project never
edits a seed rule: a strike on one, and any enforcement or decision the
project records for it, go in its overlay, a file of the same name in the
project's own rules folder that `extends` the seed (`core/intellirig/rules.py`).

## Contract

1. **Strikes are counted from the record.** A rule's `occurrences` list holds
   one date per strike, added whenever the shape recurs or a human restates
   the rule. An attempt the rule's check refused, which the owner rules a
   strike, is a strike like any other: its date goes in `occurrences` and
   also in `refused` ([rule-format.md](rule-format.md)). The compiler counts
   `occurrences` alone, so a refused strike counts toward the threshold; the
   story and the scorecard read `refused` to tell it from a strike that got
   through.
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
8. **A rule's enforcement names something that exists** (H-18), under
   `compiler.resolve_refs`. A `test` ref is `<path>::<name>`, a file that
   defines that function or class (read, never imported); a `hook` ref is
   `guard:<id>`, an entry in force; a `gate` ref is a gates-manifest line that
   runs, or the label or command of a level-2 or harness-level run; an
   `oracle` ref is a built-in oracle or `command:<name>`. A prose rule at the
   threshold that is `planned` names a deferral that exists and is open; a
   planned deferral that was resolved, or is declared nowhere, fails naming
   it, and the open deferrals reach the ruling check too. Every rule's text
   carries a "How to apply" section. A seed rule's problems are reported, not
   failed: the seed source changes the seed, the project cannot.
9. **A seed's check the project does not run is not its backlog** (H-40). A
   seed rule whose `gate` ref the project does not run is printed under
   `seed:`, with where to switch the check on (a run named in
   `release.level2`), and counted apart. The gate's last line reads
   `<n> failing, <m> in backlog, <k> seed check(s) not run here`: the first
   number decides the exit code, the second is what the project brought with
   it (item 4, and a seed rule's other findings), and the third is what
   IntelliRig ships switched off. Up to 0.25.6 the third was counted in the
   second, so a project fresh from `rig init` read `1 in backlog`.

## What varies

The threshold, the adoption date, which enforcement kinds count as promoted,
and the owner role.

## Offering a rule to other projects

`rig contribute <rule>` (`core/intellirig/contribute.py`) prepares a
project's own rule for the harness it was bootstrapped from. It writes the
draft as `<name>.md`, and the steps for the person who sends it as
`SUBMISSION.md`, in `contributions/<name>/` beside the run log
(`paths.run_log`; by default under `rig/reports/`).
`--name <name>` gives the name the rule ships under, and
`rig contribute --list` lists the rules that are not adopted ones, with the
strikes of each and whether it qualifies.

1. **Only practice and craft rules qualify**, and an induced rule needs a
   recorded strike.
2. **The draft is the adopted form**: `origin: adopted`, no occurrences, no
   recall routes, no project rulings, and an evidence line that counts the
   strikes and is finished by a person. The tool drops `occurrences`,
   `refused`, `recall` and `pattern`, and `decided` and `planned` under
   `enforcement`. Every other field is copied as the project wrote it, the
   project's `index`, `roles`, `formerly` and `retired` among them
   (D-H-28-5). A problem with the draft's format is printed when it is
   written.
3. **The scan lists, by line, what may identify the project**: its name, its
   git identity and remote, paths that exist in it, addresses, ids, dates,
   and any term in config `contribute.private_terms`. It never reports a
   draft as clean.
4. **Nothing is sent and the project's rule is unchanged.** Strikes stay with
   the project that took them.

## Pending

A check that a rule declaring an evidence marker left one. (The check that a
rule surfaced before work began was answered in the work's record shipped in
H-18: the causal lint's lookup block and the scorecard's
`rules_read_answered`.)
