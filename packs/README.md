# Packs

A pack is an optional addition for one language, platform or toolchain: craft
rules that only apply there, checks that need its tools, or the wiring for an
external tool such as a code graph.

The core and the rules in `seeds/rules/` are generic. Anything that is true
only of one stack belongs in a pack, so a project is offered it only when
bootstrap finds that stack.

| Pack | For | Holds |
|---|---|---|
| [`supply-chain/`](supply-chain/README.md) | Projects that build container images or have dependency manifests | Pinned scanners, a release scan that gates, a dependency sweep with its commit gate, liveness and currency reports, an inventory of native code |

## What a pack contains

```
core/intellirig/packs/
  __init__.py              makes `intellirig.packs` a package; it holds no code
  <name>/                  the pack's code: its tools and gates
packs/<name>/
  README.md                when bootstrap should offer this pack, and what it installs
  surface.fragment.json    what the pack adds to a project's declared surface
  <name>.example.json      an example of the pack's settings file, showing every key
  tests/                   the pack's tests
```

A pack's code ships inside the `intellirig` package, as the subpackage
`intellirig.packs.<name>` (a hyphen in the pack's name is an underscore there:
`intellirig.packs.supply_chain`). No code is copied into a project. Switching
a pack on is configuration: its name goes in `packs` in `rig.config.json`.
`rig init` writes it when the person takes the pack at install, and
`rig update --add-pack <name>` switches one on later.

A pack's tools answer to the `rig` command as the core's do (`rig sweep`), and
`rig help` lists them under "From installed packs". Its gates are lines in the
project's gates manifest, written by `rig init` and added by `rig update`.

`surface.fragment.json` lists what the pack adds to the project's surface
(`rig/surface.json`, see `spec/surface-and-registry.md`): for the supply-chain
pack, the two files that may change only with a log entry naming them (the
harness log's, since the pack's files are classed as harness).
`rig init` and `rig update` merge the fragment of each pack the project has
switched on; `python -m intellirig.surface --merge <fragment>` does it by
hand. A merge adds and never removes.

## What does not belong in a pack

Rules about one vendor's product or one organization's codebase. Nobody
outside holds the evidence for them, so they cannot be adopted. They are
compiled locally, in the project where they were earned.
