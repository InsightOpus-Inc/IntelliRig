# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""Run a harness tool by path, with nothing to set first.

    rig <tool> [arguments]                       once the rig command is installed (join does it)
    python rig/tools/rig <tool> [arguments]      always works, with nothing installed
    rig help                                     every tool, with what it does

The same as `python -m rig.<tool>` with `rig/tools` on the module path. This
form needs no environment variable, so one command line works in every shell
on every platform.
"""
import ast
import runpy
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool",
    "summary": "launcher: python rig/tools/rig <tool> runs rig.<tool> with no environment to set",
}

TOOLS = Path(__file__).resolve().parents[1]
# Short names for the two things done most often.
ALIASES = {"regen": ("join", ["--regen"]), "leave": ("join", ["--leave"]), "status": ("status", ["--open"])}
ALIAS_HELP = {"regen": "rebuild every generated store; run before a commit",
              "leave": "undo join in this clone; --command also removes the rig command"}


# Shown first by `rig help`: what a person runs by hand.
COMMON = ("status", "story", "constitution", "join", "regen", "leave", "units", "approve", "bench", "enforcers", "verify", "contribute", "settlement", "scorecard", "oracles", "memory", "command")


def _summary(path: Path) -> str:
    """A tool's one-line summary, read from its RIG declaration without importing it."""
    try:
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "RIG":
                return str(ast.literal_eval(node.value).get("summary", ""))
    except (OSError, SyntaxError, ValueError):
        pass
    return ""


def usage(names: list[str]) -> str:
    here = Path(__file__).resolve().parent
    line = lambda n: f"  {n:<18} {_summary(here / (ALIASES.get(n, (n,))[0] + '.py')) if n not in ALIAS_HELP else ALIAS_HELP[n]}"   # noqa: E731
    common = [n for n in COMMON if n in names or n in ALIASES]
    rest = [n for n in names if n not in common and not n.endswith("_server")]
    packs = [f"  {p.stem:<18} {_summary(p)}" for d in sorted(TOOLS.glob("rig_*")) for p in sorted(d.glob("*.py"))
             if not p.stem.startswith("_") and "__main__" in p.read_text(encoding="utf-8", errors="replace")]
    return "\n".join(["usage: rig <tool> [arguments]      (or: python rig/tools/rig <tool> [arguments])", "",
                      "Run by hand:", *map(line, common), "", "Run by the gates, or for a closer look:", *map(line, rest), "",
                      *(["From installed packs:", *packs, ""] if packs else []),
                      "rig <tool> --help says what a tool accepts."])


def main() -> int:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    names = sorted(p.stem for p in Path(__file__).resolve().parent.glob("*.py") if not p.stem.startswith("_"))
    if len(sys.argv) > 1 and sys.argv[1] in ALIASES and (sys.argv[1] not in names or len(sys.argv) == 2):
        tool, extra = ALIASES[sys.argv[1]]
        sys.argv[1:2] = [tool, *extra]
    if len(sys.argv) < 2 or sys.argv[1] in ("help", "--help", "-h"):
        print(usage(names))
        return 0 if len(sys.argv) > 1 else 2
    if sys.argv[1] not in names:
        # A pack installs beside the core as rig_<pack>; its tools answer to the same command.
        for pack in sorted(p for p in TOOLS.glob("rig_*") if (p / f"{sys.argv[1]}.py").is_file()):
            tool = sys.argv.pop(1)
            sys.argv[0] = f"{pack.name}.{tool}"
            runpy.run_module(f"{pack.name}.{tool}", run_name="__main__", alter_sys=True)
            return 0
        print(f"rig: no tool named {sys.argv[1]}\n\n{usage(names)}")
        return 2
    tool = sys.argv.pop(1)
    sys.argv[0] = f"rig.{tool}"
    runpy.run_module(f"rig.{tool}", run_name="__main__", alter_sys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
