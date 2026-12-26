# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""IntelliRig's mark in the pages and the README (H-13 Amendment 6, row A16)."""
import re
from pathlib import Path
from urllib.parse import unquote

from intellirig import mark, status, story
from test_status import repo  # noqa: F401

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "docs/brand"


def drawing(svg_text: str) -> list[str]:
    return re.findall(r'\bd="([^"]+)"', svg_text)


def test_the_inlined_mark_is_the_drawing_in_docs_brand_in_both_colourings():
    for name, colours in (("intellirig-mark-on-light.svg", mark.LIGHT), ("intellirig-mark-on-dark.svg", mark.DARK)):
        text = (BRAND / name).read_text(encoding="utf-8")
        assert drawing(text) == drawing(mark.DRAWING) and len(drawing(mark.DRAWING)) == 6, name
        for colour in colours.values():
            assert colour.lower() in text.lower(), (name, colour)
    style = mark.svg()
    light, dark = style.split("@media(prefers-color-scheme:dark)")
    assert all(c in light for c in mark.LIGHT.values()) and all(c in dark for c in mark.DARK.values())


def test_the_tab_icon_is_a_standalone_svg_that_fetches_nothing():
    link = mark.icon_link()
    uri = re.search(r'href="data:image/svg\+xml,([^"]+)"', link).group(1)
    assert '"' not in uri and "http://" not in link
    assert unquote(uri).startswith('<svg xmlns="http://www.w3.org/2000/svg"')


def test_each_page_carries_the_mark_as_its_icon_and_beside_its_title_and_adds_no_file(repo):  # noqa: F811
    root, cfg = repo
    before = {p for p in root.rglob("*") if ".git" not in p.parts}
    path, _ = status.write(root, cfg)
    pages = {"status": path.read_text(encoding="utf-8"), "story": story.render(story.example())}
    for name, page in pages.items():
        assert mark.icon_link() in page, name
        assert re.search(r'<div class="rig-head"><span class="rig-mark"><svg[^>]*aria-label="IntelliRig"', page), name
        assert "__MARK" not in page and "__ICON__" not in page, name
        assert "http://" not in page and "https://" not in page, name
    after = {p for p in root.rglob("*") if ".git" not in p.parts}
    assert {p.relative_to(root).as_posix() for p in after - before} <= {"rig", "rig/reports", "rig/reports/status.html"}


RAW_MAIN = "https://raw.githubusercontent.com/InsightOpus-Inc/IntelliRig/main/"


def test_the_readme_opens_with_the_mark_for_each_theme():
    """H-38, decision 6: each mark is linked by its full address on `main`, as the README's other images are, so
    the page PyPI shows from the README finds it; a relative path points nowhere there. What follows `/main/` is a
    file of this repository."""
    head = (ROOT / "README.md").read_text(encoding="utf-8").split("\n# ", 1)[0]
    assert "<picture>" in head
    dark = re.search(r'<source media="\(prefers-color-scheme: dark\)" srcset="([^"]+)"', head).group(1)
    light = re.search(r'<img [^>]*src="([^"]+)"[^>]*alt="IntelliRig"', head).group(1)
    assert dark == RAW_MAIN + "docs/brand/intellirig-mark-on-dark.svg"
    assert light == RAW_MAIN + "docs/brand/intellirig-mark-on-light.svg"
    for address in (dark, light):
        assert (ROOT / address.removeprefix(RAW_MAIN)).is_file(), address
    assert not re.search(r'(?:src|srcset)="(?!https://)', head)


def test_the_brand_readme_names_each_file_and_the_license_and_reserves_the_name():
    text = (BRAND / "README.md").read_text(encoding="utf-8")
    for p in BRAND.iterdir():
        if p.name != "README.md":
            assert f"`{p.name}`" in text, p.name
    assert "Apache-2.0" in text and "section 6, Trademarks" in text and "does not grant permission" in text
