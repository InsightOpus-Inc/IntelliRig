---
name: a-ci-job-keeps-a-margin-under-its-limit
description: "Here, a CI job that has run past two thirds of its time limit on any run is split, or made cheaper, in the unit that sees it, because GitHub's runners vary in speed between runs and a job that fits on a fast one is cancelled on a slow one; raising the limit alone is not that fix"
transfer: codebase
origin: induced
enforcement:
  kind: test
  ref: "tests/live/test_release_check_offline.py::test_h38_a_tier_1_line_holds_each_jobs_seconds_and_names_the_jobs_past_two_thirds_of_their_limit"
trigger:
  - "a tier-1 job cancelled with \"The job has exceeded the maximum execution time\""
  - "reading a tier-1 run and a shard took more than 20 of its 30 minutes"
  - "adding tests that build projects and commit through the hooks, or a step to the commit hook"
  - "about to raise `timeout-minutes` in a workflow"
relates:
  - {to: two-strike-compile, kind: see-also}
  - {to: reproduce-in-the-shipping-runtime, kind: see-also}
occurrences:
  - "2026-12-22"
  - "2026-12-23"
  - "2026-12-24"
  - "2026-12-30"
index: {section: "Tests and verification", order: 612, hook: "Here, a CI job past two thirds of its time limit is split or made cheaper in the unit that sees it"}
---

**The rule.** In this repository, a CI job keeps a margin under its time
limit. When any run shows a job past two thirds of its `timeout-minutes`, the
unit that reads that run splits the job into more shards, or makes the slow
part cheaper, before it merges. Raising the limit is not that fix on its own:
it moves the edge, and the next tests find it again.

**Why.** GitHub's Windows runners vary in speed between runs of the same
commit. On 2026-12-22 (H-31, pull request #1) `windows-latest py3.10 shard
3/4` was cancelled at the 30-minute limit with every test passed, after
28m48s of tests; its re-run took about 16 minutes. On 2026-12-23 the nightly
run on `cb109d0` was cancelled the same way, at 30m08s. On 2026-12-24 (H-35,
pull request #5) shards 3/4 and 4/4 were both cancelled and shard 1/4 took 29
minutes. H-35 had added about 4 % to a shard, timed locally side by side; the
limit had had no margin before it. The rule was owed at the second
occurrence and written at the third (H-35 Amendment 3), which split Windows
into eight shards. With eight, four of the next eight runs still had a shard
past 20 minutes, the slowest at 21m13s. H-38 timed every test on one machine:
the heaviest of sixteen shards held 0.54 of what the heaviest of eight held,
and Windows runs in sixteen. H-38's own pull request then showed a Linux
shard of four at 20m06s, which had taken 20m20s on a nightly run no unit had
read for Linux: Linux runs in eight (H-38 Amendment 2). macOS stayed at four,
because GitHub documents five macOS jobs at once and not what a sixth does.
On 2026-12-30 H-40's own pull request showed `macos-latest py3.x shard 1/4`
at 20m53s, after 17.4 and 18.6 minutes on the two units before it: macOS runs
in five (H-40 Amendment 3), the most that documented limit lets one run use.

**How to apply.**

- Recording a tier-1 run reads every job's time, not only the run's
  conclusion: `python tests/live/run_log.py tier1 <run id>` writes each
  job's seconds into the run's line and prints every job past two thirds of
  its `timeout-minutes`, taken from the workflow file at the run's commit
  (H-38, which closed D-H-35-4). It also names every job it could not
  compare with a limit, and why. The run is recorded either way; the printed
  line is the finding.
- A shard past 20 of its 30 minutes is a finding of the unit reading it, even
  when it passed.
- The test in the enforcement above holds the reading: the jobs of a real
  run give the one shard that was past the mark, and a job with no end time
  or no limit is named. Nothing fails a pull request for a slow shard: a
  passing suite on a slow runner would then block a merge.
- Before choosing the fix, time the slow shard before and after the change
  side by side on one machine, with `--junitxml`, so the cost is measured
  rather than guessed.
- More shards cost no minutes while the repository is public; they count
  against the plan's concurrent jobs (Team: 60 at once, 5 on macOS).
