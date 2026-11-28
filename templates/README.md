# Templates

Templates for the artifacts a unit of work leaves behind: the implementation
plan, the audit record and the acceptance table.

| Template | Use |
|---|---|
| [`plan.md`](plan.md) | The implementation plan. Carries the approval record and the acceptance table. |
| [`acceptance-table.md`](acceptance-table.md) | The definition of the acceptance table, with an example. |
| [`audit-record.md`](audit-record.md) | The evidence of the audit run before commit. |

Bootstrap copies these to the project's `docs/templates/`. The plan gate
(`spec/plans.md`) reads plans written from `plan.md`, and a test in `core/`
keeps the template and the gate in agreement.
