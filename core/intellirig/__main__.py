# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""The rig command: run a harness tool of the installed package against the project you stand in.

    rig <tool> [arguments]                 the console script the package installs
    python -m intellirig <tool> [arguments]   the same, through the interpreter that has the package
    rig help                               every tool, with what it does
    rig --version                          the package's version

The same as `python -m intellirig.<tool>`. Each tool finds the nearest rig.config.json upward from the
current folder.
"""
import ast
import runpy
import sys
from pathlib import Path

RIG = {
    "scope": "harness", "block": "integrity", "role": "tool",
    "summary": "the rig command: rig <tool> runs intellirig.<tool> against the project you stand in",
}

TOOLS = Path(__file__).resolve().parents[1]
# Short names for the two things done most often.
ALIASES = {"rule": ("rulings", []), "regen": ("join", ["--regen"]), "leave": ("join", ["--leave"]), "status": ("status", ["--open"])}
ALIAS_HELP = {"rule": "record the owner's ruling in their own words; open questions; --list",
              "regen": "rebuild every generated store; run before a commit",
              "leave": "undo join in this clone; --command also removes the rig command"}


# Shown first by `rig help`: what a person runs by hand.
COMMON = ("status", "story", "constitution", "join", "regen", "leave", "units", "approve", "rule", "bench", "enforcers", "verify", "contribute", "settlement", "scorecard", "oracles", "memory", "command")


def _summary(path: Path) -> str:
    """A tool's one-line summary, read from its RIG declaration without importing it."""
    try:
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "RIG":
                return str(ast.literal_eval(node.value).get("summary", ""))
    except (OSError, SyntaxError, ValueError):
        pass
    return ""


def described(path: Path, name: str) -> bool:
    """For `rig <tool> --help` on a tool with no options parser of its own: print its description and run nothing,
    so asking about a tool (`rig leave --help`) never does what the tool does. True when it answered."""
    if not any(a in ("-h", "--help") for a in sys.argv[2:]):
        return False
    text = path.read_text(encoding="utf-8")
    if "argparse" in text:
        return False                                  # the tool answers --help itself
    doc = ast.get_docstring(ast.parse(text)) or _summary(path) or "no description"
    print(f"rig {name}\n\n{doc}")
    return True


def pack_dirs() -> list[Path]:
    """The packs inside the package: intellirig/packs/<name>/."""
    root = Path(__file__).resolve().parent / "packs"
    return sorted(p for p in root.iterdir() if p.is_dir() and (p / "__init__.py").is_file()) if root.is_dir() else []


def usage(names: list[str]) -> str:
    here = Path(__file__).resolve().parent
    line = lambda n: f"  {n:<18} {_summary(here / (ALIASES.get(n, (n,))[0] + '.py')) if n not in ALIAS_HELP else ALIAS_HELP[n]}"   # noqa: E731
    common = [n for n in COMMON if n in names or n in ALIASES]
    rest = [n for n in names if n not in common and not n.endswith("_server")]
    packs = [f"  {p.stem:<18} {_summary(p)}" for d in pack_dirs() for p in sorted(d.glob("*.py"))
             if not p.stem.startswith("_") and "__main__" in p.read_text(encoding="utf-8", errors="replace")]
    return "\n".join(["usage: rig <tool> [arguments]      (or: python -m intellirig <tool> [arguments])", "",
                      "Run by hand:", *map(line, common), "", "Run by the gates, or for a closer look:", *map(line, rest), "",
                      *(["From installed packs:", *packs, ""] if packs else []),
                      "rig <tool> --help says what a tool accepts."])


def main() -> int:
    if str(TOOLS) not in sys.path:
        sys.path.insert(0, str(TOOLS))
    names = sorted(p.stem for p in Path(__file__).resolve().parent.glob("*.py") if not p.stem.startswith("_"))
    asked = sys.argv[1] if len(sys.argv) > 1 else ""                 # the name typed, before an alias is expanded
    if len(sys.argv) > 1 and sys.argv[1] in ALIASES and (sys.argv[1] not in names or len(sys.argv) == 2):
        tool, extra = ALIASES[sys.argv[1]]
        sys.argv[1:2] = [tool, *extra]
    if len(sys.argv) > 1 and sys.argv[1] in ("--version", "version", "-V"):
        from intellirig import __version__
        print(f"intellirig {__version__}")
        return 0
    if len(sys.argv) < 2 or sys.argv[1] in ("help", "--help", "-h"):
        print(usage(names))
        return 0 if len(sys.argv) > 1 else 2
    if sys.argv[1] not in names:
        # A pack is a subpackage of intellirig.packs; its tools answer to the same command.
        for pack in (p for p in pack_dirs() if (p / f"{sys.argv[1]}.py").is_file()):
            if described(pack / f"{sys.argv[1]}.py", sys.argv[1]):
                return 0
            tool = sys.argv.pop(1)
            module = f"intellirig.packs.{pack.name}.{tool}"
            sys.argv[0] = module
            runpy.run_module(module, run_name="__main__", alter_sys=True)
            return 0
        print(f"rig: no tool named {sys.argv[1]}\n\n{usage(names)}")
        return 2
    if described(Path(__file__).resolve().parent / f"{sys.argv[1]}.py", asked):
        return 0
    tool = sys.argv.pop(1)
    sys.argv[0] = f"intellirig.{tool}"
    runpy.run_module(f"intellirig.{tool}", run_name="__main__", alter_sys=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
