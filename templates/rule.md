---
name: <the-rule-as-a-short-phrase>
description: "<One sentence: what to do or not do, and the consequence that makes it a rule. This line decides whether the rule is recalled, so write the situation into it.>"
transfer: <practice | craft | or one of the project's own scopes>
origin: induced
enforcement:
  kind: prose
  ref: "prose: <why no check can see this yet>"
trigger:
  - "<the moment the rule applies, as the person doing the work would describe it>"
occurrences: [<the date of the failure this rule was compiled from>]
---

> Copy to the project's local rules folder as `<name>.md`. The file name is
> the rule's name. Delete these notes.
>
> Write a rule when something went wrong, or when the owner rules. One fact
> per rule. Format: `spec/rule-format.md` in the harness's source.

**The rule.** \<What is done, stated so that someone can tell whether they did it.>

**Why.** \<What happened. Describe the incident by its shape: what was assumed,
what was true, what it cost.>

**How to apply.** \<The concrete action at the moment in `trigger`. If there is
a command, give it.>

> **Fields to change later**
>
> - A recurrence adds its date to `occurrences`, and the change-log entry that
>   records it carries `pattern:<name>`.
> - At the strike threshold the rule is promoted to a check (`kind: gate`,
>   `hook`, `test` or `oracle`, with `ref` naming it), or the owner rules that
>   it stays prose (`decided: "<owner>, <date>"`).
> - `origin` is `induced` (from a failure), `ruled` (the owner said so) or
>   `contained` (a known gap, fenced). `adopted` is for rules received from
>   elsewhere.
> - To offer the rule to other projects: `python rig/tools/rig contribute <name>`.
