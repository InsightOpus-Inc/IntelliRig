# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
"""IntelliRig's mark, for the pages the package shows (H-13 Amendment 6).

The drawing is the one in docs/brand/, inlined so a page needs no file of
its own in a project's tree. It follows the page's light or dark colours:
the light mark by default, the dark one under `prefers-color-scheme: dark`.

    mark.icon_link()   a <link rel="icon"> holding the mark as a data URI
    mark.inline()      the mark as an inline <svg>, to stand beside a title
"""
from __future__ import annotations

from urllib.parse import quote

RIG = {
    "scope": "harness", "block": "self-eval", "role": "library",
    "summary": "IntelliRig's mark, inlined in the pages the package shows",
}

LIGHT = {"ink": "#0B1220", "mute": "#A9B2C4", "accent": "#3F7A00"}
DARK = {"ink": "#FFFFFF", "mute": "#5B6B8C", "accent": "#B6F23A"}

DRAWING = (
    '<g fill="none" stroke-linecap="round" stroke-linejoin="round">'
    '<path class="i" d="M40 18 C28 18 26 24 26 34 L26 46 C26 54 22 60 14 60 C22 60 26 66 26 74 L26 86 C26 96 28 102 40 102" stroke-width="9"/>'
    '<path class="i" d="M80 18 C92 18 94 24 94 34 L94 46 C94 54 98 60 106 60 C98 60 94 66 94 74 L94 86 C94 96 92 102 80 102" stroke-width="9"/>'
    '<path class="m" d="M51 31 L47 31 Q43 31 43 35 L43 52" stroke-width="5"/>'
    '<path class="a" d="M69 31 L73 31 Q77 31 77 35 L77 52" stroke-width="5"/>'
    '<path class="a af" d="M60 22 L69 31 L60 40 L51 31 Z" stroke-width="3"/>'
    '<circle class="if" cx="43" cy="59" r="7"/>'
    '<circle class="af" cx="77" cy="59" r="7"/>'
    '<path class="i" d="M50 84 L70 84" stroke-width="8"/>'
    '</g>'
)


def _style(scope: str) -> str:
    def rules(c: dict) -> str:
        return (f"{scope} .i{{stroke:{c['ink']}}}{scope} .m{{stroke:{c['mute']}}}{scope} .a{{stroke:{c['accent']}}}"
                f"{scope} .af{{fill:{c['accent']}}}{scope} .if{{fill:{c['ink']}}}")
    return f"{rules(LIGHT)}@media(prefers-color-scheme:dark){{{rules(DARK)}}}"


def svg(scope: str = "", size: int | None = None, label: str = "IntelliRig", standalone: bool = False) -> str:
    """The mark as SVG. Inside an HTML page it needs no namespace; a standalone image (the tab icon) does."""
    ns = ' xmlns="http://www.w3.org/2000/svg"' if standalone else ""
    dims = f' width="{size}" height="{size}"' if size else ""
    return (f'<svg{ns} viewBox="0 0 120 120"{dims} role="img" aria-label="{label}">'
            f'<style>{_style(scope)}</style>{DRAWING}</svg>')


def icon_link() -> str:
    """The tab icon: the mark as an SVG data URI. Its own style follows the system's light or dark setting."""
    uri = quote(svg(standalone=True), safe="")
    return f'<link rel="icon" type="image/svg+xml" href="data:image/svg+xml,{uri}">'


def inline(size: int = 32) -> str:
    """The mark beside a page's title. Its classes are scoped, so they touch nothing else on the page."""
    return f'<span class="rig-mark">{svg(".rig-mark", size)}</span>'


HEAD_CSS = (".rig-head{display:flex;align-items:center;gap:12px}"
            ".rig-mark{display:inline-flex;flex:none}")
