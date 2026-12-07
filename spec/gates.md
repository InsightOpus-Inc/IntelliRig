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

## What varies

The manifest's contents, the release trigger, the level-2 runs and their
environments. Level 1 should stay under about 30 seconds in total.

## Guidance

Keep the harness's own tests on the host and the product's tests in the
environment the product ships in. A host that holds no product dependency
cannot misreport product behaviour.
