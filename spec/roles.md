# Roles: people in every role ask the codebase, and their rulings hold the merge

Status: implemented in `core/intellirig/roles.py` and `core/intellirig/skills.py` (H-25).

A project's decisions are not all engineering decisions. Whether a headline
can say "fastest" is marketing's call; whether a colour is final is design's.
Those calls are usually carried by hand: a message in a channel, a screenshot,
an approval nobody can find later. Roles put them where the rest of the
project's judgment already is. People in each role ask Claude in Slack and get
an answer led by what their role acts on, read from the committed record. Their
ruling is a GitHub review that holds the merge, and it comes back into the
rulings store.

## Declaring a role

`rig.config.json`, `roles` (empty by default):

    "roles": {
      "marketing": {
        "holders": ["<GitHub login>"],
        "paths": ["site/copy/**"],
        "leads_with": ["which claims can be made, and what backs each one", "..."],
        "checks": ["a superlative (\"best\", \"fastest\", \"only\") is flagged", "..."],
        "channel": "#marketing"
      }
    }

| field | |
|---|---|
| `holders` | the GitHub logins whose review is the role's ruling |
| `paths` | globs of the files the role rules on; empty: the role reads and never rules |
| `leads_with` | what an answer for the role leads with, in order; at least one |
| `checks` | optional: what such an answer flags |
| `channel` | optional: a note of the role's Slack channel |

A role's name is lower-case letters and hyphens; a holder is a GitHub login,
listed once; a glob must match a tracked file. `rig roles --add
<product|marketing|design>` writes a role with its default questions and
checks, no holders and no paths; any other name needs `--leads-with "a; b"`.
`--checks "a; b"` gives the role's checks in place of the default ones.
The defaults follow published practice for each role; H-25's plan names the
sources. `rig roles --list` prints each declared role with its holders and
paths.

A rule names the roles it concerns in its frontmatter, `roles: [marketing]`
(an overlay may set it on a seed rule); a deferral, with the token
`role:marketing,design` (`spec/causal-grammar.md`). A rule naming a role the
configuration does not declare is refused by the rule gate.

## The role skills

`rig skills --write` compiles, for each declared role,
`.claude/skills/intellirig-<role>/SKILL.md` and `record.json`. `rig regen`
runs it last, so they are rebuilt with everything else before a commit, and
`rig skills --check`, a commit gate, refuses a skill that is not what the
record compiles to. A role removed from the configuration has its folder
removed; a folder `rig skills` did not write is never touched.

`record.json` holds the role's rules, its open deferrals (tagged with the
role, or naming a file under its paths), its recorded rulings, the change-log
entries of the 30 days before the newest one that changed its files, and
`path_index`: for each of the role's globs, the rules and deferrals on it.
It is compiled only from what a clone holds (the configuration, the rule files,
the causal graph and the rulings store), carries the SHA-256 of its inputs, and
never a time or a commit.

`SKILL.md` tells the session to read the record and run no script, to lead
with the role's questions in order, to name the source of every point, to
apply the role's checks without ever saying whether a claim is lawful, and
that a ruling is a holder's GitHub approval once it is recorded, never a
message in Slack.

The surface (`spec/surface-and-registry.md`) allows `.claude/skills/` only
while every folder in it is `intellirig-<role>` for a declared role.

## In Slack

Claude in Slack reads committed files and loads a repository's skills once the
repository is registered in the session; it cannot run IntelliRig or a skill's
script. `rig skills --channel <role>` prints the instruction a channel member
pastes into the channel's instructions: answer as the role, using its skill,
and register the repository before answering. An organization admin grants the
repository to the channel; without a grant, the session falls back to the
asker's own GitHub account.

## The merge held to the role's ruling

`rig roles --ci <base> <head> <pull request>` runs in the workflow `rig init`
writes, on pull requests and on reviews (`spec/gates.md`). For each role with
holders and paths whose paths the pull request changes:

- each holder's standing review is their latest approval or request for
  changes that was not dismissed; a comment-only review leaves it as it was;
- the role is satisfied when a holder's standing review is an approval on a
  commit after which nothing under the role's paths changed, and no holder's
  standing review asks for changes;
- otherwise the step fails, naming the role, the paths, and why: no approval
  from a holder, an approval made stale by a later change to the role's files
  (naming the commit approved), or changes requested. A review by anyone else
  is named and never counts.

With no roles declared it passes, saying so.

## Recording a ruling

`rig roles --record <pull request>` reads the pull request's reviews with
the first token it finds, never printed (`GITHUB_TOKEN`, then `GH_TOKEN`,
then the one `gh auth token` gives), and writes, for each role satisfied,
one ruling to the rulings store (`spec/rulings.md`):

| field | |
|---|---|
| `id` | `<role>-pr<number>-<review id>` |
| `by`, `words`, `at` | the reviewer's login, their words, when they submitted it |
| `role`, `pull_request`, `commit` | what was ruled on |
| `paths`, `paths_sha256` | the role's files the pull request changed, and a hash of their content at the approved commit |
| `proof` | `github-review`; `proof_detail` is the review's address |

A review already recorded is skipped; an approval by someone who holds no role
is refused, by name. `rig rule` is unchanged: a ruling proven by a review needs
no transcript.

## Status

The status page lists each role, its holders and paths, whether its skill is
current, its newest rulings, and the merged pull requests of the last 30 days
that changed its files with no ruling recorded. The last needs a GitHub token;
without one it says "not checked: no GitHub token".
