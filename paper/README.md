# The Judgment Compiler paper

*Judgment Compiler: A First-Principles Architecture for AI-Native Software
Development*, by Balaji Lakshmanan. The paper is the model; the rest of this
repository is its reference implementation. They are versioned together, so a
change to the model and the change to the harness that follows from it can be
reviewed side by side.

## Files

| File | What it is |
|---|---|
| [`judgment-compiler.md`](judgment-compiler.md) | **The source.** Every change to the paper is a change to this file. |
| `dist/JudgmentCompiler_Balaji_Lakshmanan_v<version>.docx` | The Word copy for distribution. **Generated; never edit it.** |
| `build.py` | Builds the Word copy from the source, and checks that it is current. |
| `reference.docx` | Page setup, styles and footer for the Word copy. It holds no text. |

## Changing the paper

1. Edit `judgment-compiler.md`. One paragraph is one line, so a diff shows
   which paragraphs changed.
2. For a new version, change `version:` and `date:` in the front matter and
   add a row to the revision history in section 42.
3. Rebuild the Word copy and commit both files together:

   ```
   python paper/build.py
   python paper/build.py --check
   ```

The build needs [pandoc](https://pandoc.org). `--check` builds a fresh copy and
compares its words with the committed one; it exits 1 when the Word copy is
stale.

Section numbers are written into the headings and cross-referenced in the text
("Section 10.3"). Renumbering a section means updating its references. In a
table, the number of dashes under each column heading sets that column's
relative width in the Word copy.

When Word opens the built file it offers to update the fields. Accept, and the
table of contents fills in.

## How the paper and the harness relate

| Paper | Repository |
|---|---|
| The invariant core, and what is expected to vary | `principles/` |
| Section 10, the Judgment Compiler; section 11, the life cycle of a rule | `spec/judgment-compiler.md`, `core/intellirig/compiler.py` |
| Section 11.2, transfer scope; section 10.4, adopted rules | `spec/rule-format.md`, `rules/` |
| Section 12.1, two enforcement surfaces | `spec/gates.md`; session guard in `adapters/` |
| Sections 15 and 27 to 31, the causal graph and the deferral ledger | `spec/causal-grammar.md` |
| Section 24.1, functional bands of a working harness | the component map in `spec/README.md` |

Where the two disagree, that is a defect in one of them. Open an issue naming
both places.

## The working group

The paper is offered as a reference model to improve together, not a finished
standard. The group's process (how changes are proposed, who approves a change
to the invariant core, how versions are cut) has not been written yet.
