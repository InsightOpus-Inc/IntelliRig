# Data classification

What a project stores, whose each store is, and who decides when nobody
knows. The code is `core/intellirig/classification.py`; its docstring holds
the detail.

## Why it is part of the harness

The paper states the deterministic boundary as `T_allowed = T_possible ∩
T_classification ∩ T_judgement` (Section 12). The rules, rulings and gates
deliver the judgment term. This component is the classification term: an
action on data is allowed only where the data's class permits it, and data
with no class resolves to Escalate, a person's call, never a default.

## What a project takes

It is offered, never imposed. `rig init` asks (default no); `rig update`
offers it to a project that has not taken it, yes or no; with no terminal to
answer, nothing is added. `rig classify --adopt` takes it at any time. Taking
it writes:

| file | what it is |
|---|---|
| `rig/classification.json` | the bins, the `inventory` of globs that hold stored data, and the `stores`, each in one bin |
| `rig/data-ownership.md` | the guide a person decides a bin with: what each bin holds, a decision tree that ends in "ask the owner", exit and join, common misclassifications |
| an article in the constitution | added to a draft; where the constitution is ratified, or there is none yet, it is printed for a person to add and ratify, because an agent never ratifies |

and sets `classification.enforce`.

`rig/classification.json` is not code to the plan gate or the separation
gate: a commit may stage it with the harness, as an update that takes the
template does, or with a product change that adds a store. The
classification gate judges every change to it either way (H-30).

## The bins

| bin | the paper's classes | when a person leaves | consent |
|---|---|---|---|
| `institution` | Institutional, Attributed-Institutional | stays, reassigned; attribution frozen | not applicable |
| `shared-by-consent` | Shared-by-Consent | live copy leaves; a frozen snapshot stays only with consent given in the system, to a version of an agreement | in the system only |
| `personal` | Personal | removed | not needed |
| `never-transferable` | Inalienable | removed; never copied, with or without consent | none |
| `unclassified` | Unclassified | not permitted to stay | the owner decides (Escalate) |

A project may split a bin further. Each of the paper's six classes appears in
the template exactly once.

## The gate

`python -m intellirig.classification --check`, a line in the gates manifest,
passes while `classification.enforce` is off. On, it refuses a commit in which:

- `rig/classification.json` does not exist, or cannot be read;
- the file declares no `unclassified` bin;
- a store has no bin;
- a store is in a bin the file does not declare;
- a store is in `unclassified`: the message names the owner role, whose call
  it is;
- a tracked file matches `inventory` and no store claims it (the
  classification is exhaustive);
- a tracked file is claimed by two stores (the bins are disjoint);
- a store's bin differs from the committed one, unless the store names
  `ruled: <id>` and that ruling is in the rulings store. Moving data between
  bins changes whose it is: a constitutional change, not a fix. Classifying a
  store that was `unclassified` needs no ruling.

## Not yet built

- Context Rights: the session guard refusing to load a store's files into an
  agent's context by its bin (paper, Section 18). It needs every store mapped
  to paths, which the gate's `paths` begin; it is a deferral of H-19.
- Transition and portability flows (what runs when a person leaves or joins).
  The guide describes them; nothing executes them.
