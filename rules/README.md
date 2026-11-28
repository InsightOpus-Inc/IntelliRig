# Rules

Rules a project can adopt at bootstrap, before it has compiled any of its own.

| Folder | Transfer scope | Bootstrap takes |
|---|---|---|
| `practice/` | How work is done: planning, verifying, reporting, recording | All of them |
| `craft/` | How software is built: failure shapes that recur across codebases | Those whose `applies_to` matches the project, and those with none |

Each rule here is distilled from a strike in real practice, with everything
specific to the originating project removed. The format is in
[`../spec/rule-format.md`](../spec/rule-format.md), and the bar for a new rule
is in [`../CONTRIBUTING.md`](../CONTRIBUTING.md).

There are 67 rules: 42 practice and 25 craft. All but two were distilled from
the originating practice's rules tagged with those two transfer scopes. The
other two, `never-bypass-a-gate` and `harness-surface-is-declared`, come from
its gate and surface documentation. Six of
those were left out as house style, project-specific or design notes, and
two pairs that stated one rule twice were merged.

Every rule here starts as prose in the project that adopts it, except where
its `enforcement.ref` names a check this repository already ships. The `ref`
says how the originating practice enforced the rule, as a starting point for
promoting it.
