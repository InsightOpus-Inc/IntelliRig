# Codex adapter

A session guard for Codex. It reuses the Claude Code adapter's guard, registry
and lint, and adds a translator for Codex's hook contract.

**Status: written against Codex's hooks documentation as read on 2026-11-28,
and tested against fakes. It has not been run in a live Codex session.** Check
the points under "Verify before relying on it" in the first session.

## What it installs

```
.codex/hooks.json                 from hooks.example.json
.codex/hooks/codex_guard.py       this adapter's translator
.codex/hooks/rig_guard.py         from adapters/claude-code/
.codex/hooks/guard-rules.json     from adapters/claude-code/
.codex/hooks/guard_lint.py        from adapters/claude-code/
```

Then:

1. Merge `surface.fragment.json` into the project's surface:
   `PYTHONPATH=rig/tools python -m rig.surface --merge <this folder>/surface.fragment.json`
2. Add the lint to the gates manifest: `python .codex/hooks/guard_lint.py`
3. In `rig.config.json`, point the registry at the guard's rules:
   `"registry": {"guard_rules": ".codex/hooks/guard-rules.json"}`
4. **Have the person review and trust the hook** with `/hooks` in the Codex
   CLI. Codex does not run a project hook until it is trusted, and a changed
   hook is skipped until it is trusted again.
5. Register the MCP servers at user level, so the project needs no
   `.codex/config.toml`:
   `codex mcp add rig-graph -- python <REPO>/rig/tools/rig/graph_server.py`
   and the same for `rig-docs` with `docs_server.py` if the librarian is used.

A project that uses both agents installs both adapters. Each has its own copy
of the guard files in its own directory; keep the two `guard-rules.json`
files identical.

## What the translator does

| Codex call | Checked as |
|---|---|
| `Bash` | A shell command, from `tool_input.command` |
| `apply_patch` | One edit per file the patch names, with the lines it adds as the new text |
| `mcp__<server>__<tool>` | The same MCP call |
| Any other tool | Itself, by name |

| Verdict | Sent to Codex as |
|---|---|
| deny | `hookSpecificOutput.permissionDecision: "deny"` with the reason |
| warn | `hookSpecificOutput.additionalContext`; the call proceeds |
| allow | Nothing. Exit 0 with no output |

## What Codex's contract cannot enforce

These are limits of the hook contract as documented, not of the guard.

- **A warning cannot pause the call.** Codex does not support
  `permissionDecision: "ask"`, and an unsupported output lets the call run.
  A `warn` entry reaches the model as context and does not stop for the
  person. In Claude Code the same entry does.
- **The guard does not run until the person trusts the hook,** and stops
  running when the hook file changes until it is trusted again. Nothing in
  the repository can detect that from inside. After any update to
  `.codex/hooks.json`, re-trust it.
- **A hook that errors or times out can let the call run.** The guard answers
  `deny` whenever it cannot decide, and the hook command exits 2, which
  blocks, when Python cannot start. There is no setting that makes a failed
  hook block in general.
- **Plan approval is not proven in the session.** The proof reads an agent's
  session transcripts, and Codex's are not handled. The `plan_approved` entry
  is skipped, and an edit under an enforced plan carries a note. The commit
  gate still refuses code without an approved plan.
- **A project `.codex/config.toml` is refused by the surface check.** It can
  define hooks and MCP servers, and the surface check reads JSON only. Keep
  hooks in `hooks.json` and register servers at user level.
- **Hosted tools do not pass through hooks,** so a rule cannot see a web
  search.

## Verify before relying on it

1. With a file named `.trace` in `.codex/hooks/`, run one shell command and
   one file edit, and confirm a line appears for each. A matcher of `*` is
   documented to match every tool.
2. Run `git commit --no-verify` and confirm Codex refuses it with the rule's
   reason.
3. Confirm the edit's `tool_name` is `apply_patch` and its patch is in
   `tool_input.command`, in the `*** Update File:` form. If the patch arrives
   in another form, the guard denies every edit, by design, until
   `patch_files` is updated.
4. On Windows, confirm the hook runs at all. The documentation describes a
   Windows-specific command override; this adapter ships a POSIX shell command
   only.

## Tests

```
python -m pytest adapters/codex/tests -q
```
