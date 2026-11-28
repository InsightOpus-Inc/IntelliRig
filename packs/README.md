# Packs

A pack is an optional addition for one language, platform or toolchain: craft
rules that only apply there, checks that need its tools, or the wiring for an
external tool such as a code graph.

The core and the rules in `rules/` are generic. Anything that is true only of
one stack belongs in a pack, so a project is offered it only when bootstrap
finds that stack.

| Pack | For | Holds |
|---|---|---|
| [`supply-chain/`](supply-chain/README.md) | Projects that build container images or have dependency manifests | Pinned scanners, a release scan that gates, a dependency liveness report |

## What a pack contains

```
packs/<name>/
  README.md        when bootstrap should offer this pack, and what it installs
  rules/           craft rules with applies_to set
  gates.txt        manifest lines to append, if any
  ...              tools the gates call
```

A pack is self-contained and declares its own dependencies. It does not change
files in `core/`.

## What does not belong in a pack

Rules about one vendor's product or one organization's codebase. Nobody
outside holds the evidence for them, so they cannot be adopted. They are
compiled locally, in the project where they were earned.
