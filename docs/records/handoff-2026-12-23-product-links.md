---
librarian:
  class: record
  as_of: "2026-12-23"
---
# Handoff, 2026-12-23: eleven requests from the project that builds the site

True as of 2026-12-23 and IntelliRig 0.25.1 to 0.25.4, the versions the reporting project ran while it wrote
the document. A downstream project that takes IntelliRig as a development requirement, and builds the site
`intellirig.dev`, sent eleven numbered requests in a handoff of its own. This record keeps each request with
where it stood when H-39 was planned, on 2026-12-28, restated in this repository's terms. Nothing in that
project's repository was changed from here.

## The requests, one by one

| § | request | where it stood on 2026-12-28 |
|---|---|---|
| 1, 2 | The package's links and a line of the README name the site | H-38 left it until the site answered. Both addresses answered 200 on 2026-12-28, and H-39 writes them (0.25.6) |
| 3 | The repository page's website field and its social preview | The owner's settings on GitHub; a step of H-39's runbook |
| 4 | A job in `publish.yml` that tells the site of a release, with a new secret | Not built: the workflow reads no secret today. Declared as D-H-39-6 |
| 5 | The story's figures published with no person in them | Not built. Declared as D-H-39-4 |
| 6 | PyPI answered 404 for the package | Answered: 0.25.4 was published on 2026-12-25 |
| 7 | The term "judgment commons" defined in the README and `spec/roles.md` | Not built: the words are the owner's. Declared as D-H-39-7 |
| 8 | One GitHub issue for each roadmap item | The owner's, on GitHub, outside the repository. Not a deferral |
| 9 | The agent named Cursor is now named Grok Build | The record knew it (D-H-16-2, 2026-12-09); 71 lines in 17 tracked files of the documents and the adapters still say Cursor. Declared as D-H-39-5 |
| 10.1, 10.3, 10.4, 10.5 | Four findings from running IntelliRig beside another tool | Not built. Declared together as D-H-39-3 |
| 10.2 | A merge of a fragment into the surface took out IntelliRig's own hook entries, and the guard then refused every call | D-H-29-6 by another route. H-39 takes it: a merge only adds, at every depth |
| 10.6 | A gate whose program was removed refused the commit that took its line out, and did not say why | H-39: the failure names the manifest and the line and says what to do (`handoff-2026-12-26-requirement-program-missing.md`) |
| 11.1 to 11.3 | The sweep, commits already refused, judging a commit before it is made | Answered by H-35 (0.25.3) and H-37 (0.25.4) |
| 11.4 | `rig release_artifacts` is not among the runs `rig init` installs | D-H-37-2, open. A second and a third sighting |
| 11.5 | `rig approve` and the commit's plan gate refuse what `plan_gate --status` does not report | D-H-31-5, open. A third and a fourth sighting, one of a new kind: a deferral the unit declares itself, with no row under `## Deferrals on the path` |

## What H-39 decided

- **The package and the README name the site,** each address only if it answers at code complete: Homepage is
  `https://intellirig.dev/`, Documentation is `https://intellirig.dev/docs/`. Source, Issues and Changelog stay
  on the repository.
- **A merge only adds, at every depth** (D-H-29-6). An entry IntelliRig no longer ships is taken out by a
  migration, never by a merge.
- **An update names what it replaces in the CI workflow,** in the real run and in the dry run. A place in the
  config for a project's own workflow steps is not built, and is declared as D-H-39-2.
- **The four requests that are not code stay out of the unit:** three are deferrals (D-H-39-5 to D-H-39-7),
  and the issues are the owner's to open.

## What the reporting project runs after the release

1. `rig update` to 0.25.6, and its commit. The update's output names each line of the CI workflow it replaces.
2. `rig surface`, after merging its own fragment again: IntelliRig's entries and its own are both there.
3. Its three deferrals that waited on a release of IntelliRig are looked at again against 0.25.6.
