"""Build the distribution copy of the paper from its Markdown source.

    python paper/build.py            # writes paper/dist/JudgmentCompiler_Balaji_Lakshmanan_v<version>.docx
    python paper/build.py --check    # exit 1 if the Word file's text differs from the source

`judgment-compiler.md` is the source. The Word file is a build product: never
edit it by hand, because the next build overwrites it. `reference.docx` holds
only the page setup, styles and footer the Word file is built with.

Needs pandoc on PATH (https://pandoc.org).
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "judgment-compiler.md"
REFERENCE = HERE / "reference.docx"
DIST = HERE / "dist"
MD_FORMAT = "markdown+autolink_bare_uris"


def version() -> str:
    m = re.search(r'^version:\s*"?([0-9][0-9.]*)"?\s*$', SOURCE.read_text(encoding="utf-8"), re.M)
    if not m:
        sys.exit("judgment-compiler.md: no `version:` in the front matter")
    return m.group(1)


def target() -> Path:
    return DIST / f"JudgmentCompiler_Balaji_Lakshmanan_v{version()}.docx"


def pandoc(*args: str) -> str:
    if not shutil.which("pandoc"):
        sys.exit("pandoc is not on PATH; install it from https://pandoc.org")
    r = subprocess.run(["pandoc", *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        sys.exit(f"pandoc failed: {r.stderr.strip()}")
    return r.stdout


def build(out: Path | None = None) -> Path:
    out = out or target()
    out.parent.mkdir(exist_ok=True)
    pandoc(str(SOURCE), "-f", MD_FORMAT, "-o", str(out), "--toc", "--toc-depth=2",
           f"--reference-doc={REFERENCE}")
    return out


def docx_words(path: Path) -> list[str]:
    return re.findall(r"\w+", pandoc(str(path), "-f", "docx", "-t", "plain", "--wrap=none"))


def check() -> int:
    out = target()
    if not out.exists():
        print(f"missing: {out.relative_to(HERE.parent)} -- run python paper/build.py")
        return 1
    # A Word file is not byte-for-byte reproducible (it carries timestamps), so
    # build a fresh one and compare the words of the two.
    with tempfile.TemporaryDirectory() as tmp:
        fresh = docx_words(build(Path(tmp) / "fresh.docx"))
    built = docx_words(out)
    if fresh != built:
        print(f"stale: {out.name} does not match judgment-compiler.md "
              f"({len(built)} words against {len(fresh)}) -- run python paper/build.py")
        return 1
    print(f"current: {out.name} matches judgment-compiler.md ({len(fresh)} words)")
    return 0


def main() -> int:
    if sys.argv[1:] == ["--check"]:
        return check()
    if sys.argv[1:]:
        print(__doc__)
        return 2
    out = build()
    print(f"wrote {out.relative_to(HERE.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
