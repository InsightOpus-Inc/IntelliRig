# Librarian

Status: implemented in `core/intellirig/librarian.py`, with an MCP server in
`core/intellirig/docs_server.py`. The gate reports only until a project sets
`librarian.enforce`.

## The problem it answers

A session needs a fact and finds three documents that state it, written at
different times. Nothing on the page says which is current. The librarian
makes the documentation a classified corpus with one authority per topic, so
the question "which document do I trust" has a mechanical answer.

## Contract

A variant may change the storage and the language. It keeps these.

1. **Every corpus document has a class.**

   | Class | Meaning |
   |---|---|
   | `living` | Current truth. Kept current. |
   | `record` | True as of a stated date. Never updated. |
   | `generated` | Built from code or data by a tool. |
   | `template` | A form to copy. |

   The class is on the document, in a `librarian:` block in its frontmatter.
   A document that cannot carry frontmatter is classified by path in the
   configuration. An unclassified document fails the gate.

2. **A record states when it was true.** A `record` or `template` classified
   in frontmatter carries `as_of`, a date. A reader cites a record with that
   date and never as current truth.

3. **A topic has one authority.** The topic map names, for each topic, a
   document, a code file or a probe. Two authorities for one topic fail the
   gate. So do an authority that does not exist and a document authority
   that is a record or a template.

4. **Runtime state is probed.** Whether something is deployed, enabled or
   healthy is answered with the probe command, the latest snapshot and its
   age. It is never answered from a document.

5. **Writes go through the catalogue.** The catalogue is generated, one card
   per document, and each card carries a digest of the document. Any edit
   makes the stored catalogue stale, and a stale catalogue fails the gate, so
   a document cannot change without being re-read by the librarian.

6. **A settled conflict stays on the record.** A ruling in the rulings file
   whose `id` matches a conflict's id moves it from open to settled. It is
   still listed, with the ruling and its date.

7. **Unreadable is an error.** Frontmatter that does not parse, or a topic map
   that is not valid, is a failure. It is never skipped.

## Frontmatter

```yaml
---
librarian:
  class: record
  as_of: "2026-03-01"       # required for record and template
  topics: [deploys]         # optional, used by search
  authority: [deploys]      # only where this document IS the answer
  supersedes: docs/old.md   # optional; superseded_by likewise
---
```

Unknown keys in the block fail the gate, so a misspelled `class` cannot read
as an unclassified document that happens to pass elsewhere.

Three kinds of document are classified by the harness itself, where neither
frontmatter nor `librarian.declared` gives a class: the change log and the
harness log are `living`, every file under the plans folder is a `record`, and
every file under the scorecards folder is `generated`.

## Configuration

The `librarian` section of `rig.config.json`:

| Key | Default | Meaning |
|---|---|---|
| `enforce` | `false` | When true the gate fails; when false it prints what would fail and passes |
| `adopt_requested` | `false` | Set by `rig init` when the person chose to classify documents. It switches nothing on: `rig status` says the adoption is owed until `enforce` is set |
| `include` | `["docs/**/*.md", "*.md"]` | The corpus: globs from the repository root |
| `exclude` | `[]` | Globs of documents left out of the corpus. A glob ending in `/**` covers everything under that folder |
| `declared` | `README.md`, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md` and `CHANGELOG.md`, each `living` | Glob to class, for a document that cannot carry frontmatter |
| `propose` | `docs/records/**` and `docs/history/**` as `record`, `docs/templates/**` as `template` | Glob to class: what `--classify` proposes. Anything else is proposed `living` |
| `probe_max_age_days` | `7` | A probe snapshot older than this is reported stale |

An excluded document has no card: it is not classified, not searched and not
served. `exclude` is for documents that are in the working tree and belong to
no commit, such as a folder of untracked drafts. With them in the corpus the
catalogue one person builds is not the one a fresh clone builds, and the gate
fails there.

## Topic map

`rig/records/topics.json` (config `paths.topics`):

```json
{
  "deploys": {
    "aliases": ["how to deploy", "release steps"],
    "authority": {"kind": "doc", "ref": "docs/deploy.md#how-a-deploy-runs"}
  },
  "feature-flags": {
    "aliases": ["flags", "is it on"],
    "authority": {"kind": "probe", "ref": "flagctl list --json", "snapshot": "flags"}
  },
  "routes": {
    "aliases": ["endpoints"],
    "authority": {"kind": "code", "ref": "src/routes.py"}
  }
}
```

For a probe, `ref` is the command to run and `snapshot` is the name of its
dated files in the probes folder (`flags-2026-03-09.json`). These are the same
snapshot files the settlement schedule reads. A snapshot older than
`librarian.probe_max_age_days` is reported as stale.

A question resolves to a topic on word boundaries only: the alias `gates`
does not fire inside `aggregates`. When several topics match, the one with
more independent alias hits wins.

## Commands

```
python -m intellirig.librarian --check         the gate
python -m intellirig.librarian --write         regenerate the catalogue
python -m intellirig.librarian --ask "..."     one authoritative answer
python -m intellirig.librarian --locate "..."  ranked documents
python -m intellirig.librarian --authority T   who answers topic T
python -m intellirig.librarian --conflicts     open and settled contradictions, and every ruling
python -m intellirig.librarian --classify      propose classes for unclassified documents
python -m intellirig.librarian --backfill      show what the reviewed proposal would write
python -m intellirig.librarian --backfill --apply
```

`rig regen` rebuilds the catalogue as well, last, after the other generated
stores, because it writes documents the catalogue hashes. It does so where a
catalogue is already stored or `librarian.enforce` is on, and creates none
elsewhere; when the catalogue changed it says to stage it. `--write` rebuilds
the catalogue alone.

`--ask` on a question about lessons or gotchas is answered from the rules,
because compiled lessons live there and not in the documentation. The rules
are matched on their names and descriptions.

`--conflicts` also lists every ruling in the store (`spec/rulings.md`), each
with its words, what it closes and whether it is standing or superseded, and
reports a record that still lists as open a question a ruling has since
closed. That report is history, not a defect: it never fails the gate. A
project registers the topic `current-state` with the memory index as its
authority, so "what is open" and "what is decided" are answered from the
index, never from a dated handoff.

A plan's `as_of` is the day of its approval. A date `--classify` proposes from
git is the UTC day of the last commit that touched the file, as every date the
harness records is.

## What the gate fails on

With `librarian.enforce` false it prints what would fail and passes. With it
true it fails on:

- an unclassified document, an unknown class, an unknown key in the block;
- a record or template without a valid `as_of`;
- `supersedes` or `superseded_by` naming a file that does not exist;
- a topic with two authorities, an authority that does not exist, a document
  authority that is a record or template, a claim for an unregistered topic;
- a broken relative link in a **living** document (records are history and
  may cite what no longer exists);
- a stored catalogue that is missing or not a fresh build.

In a release run a failing catalogue gate stops the run before its tests:
every level-1 gate still runs and is reported, no level-2 run is started,
each is recorded as failed with `not started`, and the run exits 1.
`release.stop_before_runs` names the gates that stop a run this way, by their
manifest lines. Its default is this gate's line,
`python -m intellirig.librarian --check`; an empty list lets the runs start
whatever the gates said. A librarian that only reports passes, so it never
stops a run. The stop is the commit hook's alone: `rig gates --ci` and
`rig gates --pre-push` judge a commit already made, and start its runs
whatever this gate said (`spec/gates.md`, rule 25).

## Adopting it in an existing project

An established project has documents with no class. Turning the gate on would
fail every commit, so adoption is a reviewed step.

1. `--classify` writes a proposal to `rig/records/doc-classification.json`.
   It proposes `living` unless a `librarian.propose` glob says otherwise, and
   for a record proposes the date of the last commit that touched the file.
2. The owner reviews and corrects the proposal. Class is a judgment: a
   document everyone treats as current may be a record of one release.
3. `--backfill --apply` writes each entry into its document's frontmatter.
   It never rewrites a document that already has a `librarian:` block, and it
   skips a record whose date is missing.
4. `--write`, then set `librarian.enforce` to true, in a commit of its own.

## MCP server

`rig-docs`, started from the package: `python -m intellirig.docs_server <repo>`. It
follows the [MCP lifecycle contract](mcp-lifecycle.md).

| Tool | Returns |
|---|---|
| `discover` | The classes, the lifecycle, when to use each tool |
| `check_freshness` | `fresh`, `stale` or `broken`, the generation, a canary |
| `rebuild` | Regenerates the stored catalogue |
| `ask` | One authoritative answer |
| `locate` | Ranked document cards |
| `authority` | The authority pointer for a topic |
| `read_doc` | One catalogued document, headed by its class and, for a record, its date |
| `conflicts` | Open and settled contradictions |

The canary reads the most-linked document back through the query path and
checks that the topic map is valid, that every document or code authority
exists, and that the first topic, in name order, resolves to itself.
`read_doc` serves only catalogued paths.

## Differences from the originating harness

- The corpus, the path-declared classes and the classification proposal come
  from configuration. In the original they were tables in the code.
- One command is the gate. The original ran a lint and a drift check as two
  gates.
- A card carries a digest of its document where the original carried its
  size, so the catalogue is the same on a checkout with Windows line endings.
- "A document authority must not be a record" is new here. It follows from
  the definitions, and a ruling can settle a case where it is wrong.

## Pending

- Generated index pages spliced into the documentation tree (a main index, a
  per-folder index, a records index).
- Generated registries built from code, such as an endpoint list or a
  settings reference, with their own drift gates. These are specific to a
  codebase's frameworks and belong in packs.
- A disputes docket: a factual disagreement between two documents, recorded
  with each claim and its evidence for the owner to rule on. Today a ruling
  can settle only a conflict the librarian detects itself.
- A session-guard entry that warns when a document is read directly while a
  topic authority exists for the question.
