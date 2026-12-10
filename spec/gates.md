# Gates

The commit hook is the harness's only enforcement trigger. Reference:
`core/intellirig/gates.py`.

## Contract

1. **Two levels in one hook.** Level 1 runs on every commit: each command in
   the gates manifest. Level 2 runs on a release: level 1, then the runs in
   config `release.level2`.
2. **A release is detected, not declared.** A commit that stages one of
   `release.trigger_paths` is a release. Setting the `release.force_env`
   variable to `1` forces level 2. The plan gate uses the same test: at a
   release it holds the commit while any acceptance row is open, except the
   post-release kinds (`spec/plans.md`).
3. **A gate is any command** that exits non-zero on a violation and prints its
   reason on the last line. Adding one is one line in the manifest; the hook
   is never edited.
4. **Every gate runs.** A failure does not stop the remaining gates, so one
   commit attempt reports every failure.
5. **Every run is recorded** as one JSON line in the run log: timestamp, check,
   status, seconds, detail (the last output line), environment, runtime.
6. **A run says where it ran.** A level-2 run outside the host must declare a
   `runtime_cmd`; the config is refused without it.
7. **No fallback.** A level-2 run whose `requires` check fails is recorded as
   failed with the operator's next action. It is not run in another
   environment.
8. **Fail closed.** A config that cannot be read blocks the commit.
9. **No bypass.** `--no-verify` is not a remedy. A waiver is an explicit
   decision by the owner, recorded in the commit message.

10. **Level 2 can be shortened without checking less.** `release.parallel`
    is how many level-2 runs go at once. A run with `"shards": N` is started
    N times, each with `RIG_SHARD` set to `i/N`; its command runs only its
    share. Each shard is recorded as its own run, every run finishes even
    when another fails, and the shares must add up to everything. A release
    check that takes minutes gets skipped, so this is part of the contract
    and not a convenience.
11. **The manifest is read from the commit's parent,** as the config is
    (H-17). A commit that removes a gate's line is still judged by that gate.
    A commit that changes the manifest stages a log entry naming it, or the
    commit is refused (`manifest change`).
12. **A harness level.** A commit that stages the harness log
    (`paths.harness_log`) runs the runs in `release.harness_runs`, whether or
    not it is a release. `rig init` writes `rig verify` and `mcp_health`
    there. Unlike a level-2 run, a harness-level run keeps the commit's
    bindings and is judged by the committed config, as a level-1 gate is.
13. **A run names its waiver.** A level-2 run may carry `waiver`, the
    variable that lets it pass. When the run fails, the gate prints it, with
    the reminder that the owner's words go in the commit message. The run
    itself prints that it was waived.
14. **Every commit names its unit** when `commit_msg.unit` is on: the
    subject starts `H-<n>: ` or the product's `<Unit> 1.2: `, records-only
    commits included. Merges and reverts are exempt. `RIG_NO_UNIT=1` lets
    one commit through and writes `Unit-waived: yes` into its message. With
    several plans open, the commit-msg gate runs the plan gate against the
    plan the subject names (`spec/plans.md`).
15. **An annotation in a commit message is linted** (H-18). A standalone
    `[cause:...]` line in the message is a record the causal graph reads, so
    the commit-msg gate checks it with the grammar the logs use, and a
    `pattern:` strike in it must have the commit's date in the rule's
    `occurrences`, in the rule file staged with the commit. An annotation
    quoted mid-sentence is prose and is not read.
16. **A config the running IntelliRig cannot read is a message** (H-18).
    `rig` reads the project's config before it starts a tool and, when it
    cannot, prints what is wrong and what to do, and exits 1 with no
    traceback: for a key it does not know, that a newer IntelliRig wrote the
    config, the version running, the version the project requires, and in
    IntelliRig's own clone the source command. The key is still refused: a
    check an older reader skipped would be a check that never runs. `rig
    update` and `rig init` read the config themselves.

### The default runs

`rig init` writes these. `rig update` asks yes or no for each one a project
lacks, and for the unit check. With no terminal it adds nothing, and prints
what it offered.

| run | where | what fails it | waiver |
|---|---|---|---|
| `mcp_health` | level 2, harness level; only with an MCP server declared | a declared server that does not start, answer or deliver its canary | `RIG_ALLOW_MCP_DOWN` |
| `oracles --due` | level 2 | an oracle finding past its deadline | `oracles.allow_stale_env` |
| `release_artifacts` | level 2; not written by `rig init` nor offered by `rig update`: this repository runs it, and a project adds it when it keeps audit records | a release whose entry cites no audit, without its scan record (with images to scan), its audit's tools table, a probe row when settings, an image file or a dependency manifest change, or a parallel-paths row when a `release.shared_helpers` file is added or moved | none |
| `code_graph_fresh` | level 2; only with `code_graph.files` declared | an index that disagrees with the files git tracks under `code_graph.include` | none |
| `rig verify --harness` | harness level | a piece of the harness missing on this machine; a tool the project requires that this machine lacks is reported, not failed, since `rig join` said so and the gate that needs it refuses the work that does | none |

Level 1 also runs `ratchet`: an agent's instruction file grows only in a
commit that stages a log entry naming it. Shrinking it is free.

## What varies

The manifest's contents, the release trigger, the level-2 runs and their
environments. Level 1 should stay under about 30 seconds in total.

## Guidance

Keep the harness's own tests on the host and the product's tests in the
environment the product ships in. A host that holds no product dependency
cannot misreport product behaviour.
