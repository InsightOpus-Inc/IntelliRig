# Surface and registry

The harness polices its own files, and catalogues its own tools. Reference:
`core/intellirig/surface.py`, `core/intellirig/registry.py`.

## Surface

The surface file (config `paths.surface`, by default `rig/surface.json`)
declares what the files that run the harness may contain.

### Contract

1. **Listed directories hold only listed entries.** The git hooks directory,
   and each agent settings directory an adapter adds.
2. **Git runs only the declared hooks.** In a project, where `git_hooks` is
   `"rig join"`, the hooks are git's own in `.git/hooks`, each written by
   `rig join`: `core.hooksPath` must be unset, and a live hook `rig join` did
   not write is refused. This repository, which runs from source, declares
   `git_hooks_path` (`core/hooks`) instead: `core.hooksPath` must match it, and
   a live hook in `.git/hooks` is refused.
3. **A settings file holds only listed keys, hook events and exact hook
   commands.** Any other key can run code or change what runs. A key listed
   under `server_keys` (such as `enabledMcpjsonServers`) may only name servers
   the project's MCP files declare. A hook's Windows command (`commandWindows`
   or `command_windows`, which Codex runs in place of `command` on Windows) is
   held to the same list. A hook that starts a session guard and is `async` is
   refused, whatever the list says: in the background it can refuse nothing
   (H-41).
4. **An MCP registration file launches only what config declares.** Each
   server must be in `rig.config.json` under `mcp_servers`, with the same
   command and arguments. A command declared as `{PYTHON}` is met by any
   Python interpreter, by its name (`python`, `python3.12`, `py`, with or
   without `.exe`), because `rig join` writes the one each machine has.
5. **No editor task runs on folder open**, unless the surface allows it.
6. **The surface moves only with a record.** A staged change to a file listed
   under `record_required_for` needs an entry that names the file, in the
   same commit, in the harness log or the change log (`paths.harness_log`,
   `paths.change_log`). In project mode the CI workflow,
   `.github/workflows/intellirig.yml`, is on that list (H-20).
7. **An undeclared surface is a failure.** A missing or unreadable surface
   file refuses the commit; it is never read as "nothing to check".
8. **The role skills are the only skills in `.claude/skills/`** (H-25,
   `spec/roles.md`). While the project declares roles, the check allows that
   folder when every folder in it is `intellirig-<role>` for a declared role,
   and names any other; what they hold is checked by `rig skills --check`.
   With no roles, the folder is refused like any other undeclared entry.
9. **The repair stays possible.** Where a session guard runs this check, an
   edit to a file the surface covers is allowed while everything else is
   refused.

It is not tamper-proof. Whoever can edit the repository can edit the surface
and the check together. It makes a silent change cost a visible one.

In personal mode (H-20) the surface covers only what the person owns, from
`core/surface.personal.json` and the Claude Code adapter's
`surface.personal.json`: `.claude/settings.local.json`, the hooks `rig join`
wrote, and `.mcp.json` when the project does not track one. The team's shared
settings, folders and editor tasks are not checked, except that a
`disableAllHooks` key in `.claude/settings.json` is refused (`forbidden_keys`),
since it would switch the person's hooks off too.

An adapter or a pack ships a fragment, merged with
`python -m intellirig.surface --merge <fragment>`. A merge only adds, at
every depth: a list is united, a mapping is merged key by key down to its
lists, and a value that is neither is taken from the fragment. `rig update`
merges IntelliRig's own fragments the same way, so what a project added to
its surface (a hook command it allowed, a key of a settings file) is still
there after an update. An entry IntelliRig no longer ships is taken out by a
migration, never by a merge (H-39).

## Registry

Every harness file declares what it is, beside its code, and the registry is
generated from those declarations.

```python
RIG = {
    "scope": "harness",            # harness | product
    "block": "gates",              # gates, session, causality, memory, librarian, self-eval,
                                   # artifacts, supply-chain, integrity, compiler
    "role": "gate",                # gate, hook, oracle, mcp-server, library, tool, report, viewer, test
    "fires": ["commit-l1"],        # plan, edit, tool-call, turn-end, commit-msg, commit-l1,
                                   # commit-l2, push, release, learn, on-demand
    "reads": ["rules"], "writes": ["run-log"],
    "requires": [{"tool": "docker", "unavailable": "Start the container engine, then re-commit."}],
    "network": "what it reaches, and that the project's record is not sent",   # only a tool that opens a connection
    "summary": "one line on what it does",
}
```

A file that is not Python carries the same mapping as JSON on a header line,
`# RIG: {...}` or `// RIG: {...}`, within its first ten lines.

### Contract

1. **Every file in scope declares itself.** In a project, which runs the
   installed package, the scope is the package's own modules and those of
   each pack the project switched on or whose gate its manifest names, plus
   any files the globs of config `registry.scope` match. In this repository,
   which runs from source, it is those globs alone. A new tool is refused
   until it says what it is.
2. **A declaration is parsed, never executed.** Reading it does not import the
   file or need its dependencies.
3. **The registry is generated and never edited.** `--check` is a commit gate
   that fails when the stored registry differs from a fresh build.
4. **Declarations and manifests agree.** A file in the gates manifest declares
   itself a commit gate; a declared commit gate is in the manifest; a file that
   config launches as an MCP server declares itself one. Two gates are the
   exception, because a project is asked about each and may leave it out:
   the role-skills gate and the script gate (`rig init` and `rig update`
   ask). One a project has not taken is listed under `level1_not_taken` and
   is not a problem.
5. **A gate is switched off on the record.** A manifest line
   `# off: <command>  # <reason>` keeps the gate in the registry, marked off
   with its reason. A reason is required.
6. **A registry of undeclared tools is not written.** `--write` refuses while
   any problem stands.
7. **A tool that opens a connection says so.** A Python file in scope that
   imports a module which opens a connection (`socket`, `urllib.request`,
   `requests`, `httpx` and the like) declares `network`: what it reaches,
   and that the project's record is not sent. A `network` on a file that
   imports none is refused too.

### What the registry holds

`python -m intellirig.registry --write` writes it (config `paths.registry`),
`--check` is the gate, and `--list` prints one line per tool and any
problem. Only `tools` comes from the declarations alone; the other sections
are read from the manifests named under `sources`, or worked out from the
two together:

| section | from |
|---|---|
| `tools` | each file's declaration |
| `level1` | the gates manifest, a gate switched off included, with its reason |
| `level1_not_taken` | the offered gates the project has not taken |
| `level2` | config `release.level2` |
| `mcp_servers` | config `mcp_servers`: each server's file and tools |
| `mcp_servers_not_launched` | files that declare themselves an MCP server and that config does not launch; recorded, not refused |
| `session_rules` | the guard entries in force, each with its rule and decision |
| `oracles` | the built-in oracles, and the project's under config `oracles.commands` |
| `scanner_pins` | the scanners the supply-chain pack pins, where the pack is set up |
| `counts`, `sources` | the totals, and where each section was read from |

## What varies

The surface's lists, the registry's scope, and which settings files and
registration files exist, which depends on the agents a project uses.

## Pending

Counts spliced into a design document, and reading each MCP server's tool list
from its source instead of from config.
