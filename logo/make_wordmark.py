# SPDX-License-Identifier: MIT
"""Write the wordmark "COPPER & CODE" as three SVGs in register, one per colour, from a font.

Owner, 2026-12-09: the YouTube banner's words between the speaker grille and the logo, in
Barlow ExtraBold (SIL Open Font License 1.1, https://fonts.google.com/specimen/Barlow):
COPPER in copper, & in light copper, CODE in blue. The SVGs hold the glyph outlines, so the
build needs no font.

    uv run --no-project --with fonttools python -I logo/make_wordmark.py Barlow-ExtraBold.ttf

Words are set with the font's advance widths and one space between them, no kerning (the
approved preview had none). Coordinates: font units, y down.
"""
from __future__ import annotations

import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).parent
WORDS = [("COPPER", "copper", "#c87a3e"), ("&", "light", "#edae78"), ("CODE", "blue", "#3fa9f5")]


def main(font_path: str) -> None:
    font = TTFont(font_path)
    glyphs = font.getGlyphSet()
    cmap = font.getBestCmap()
    asc = font["hhea"].ascent
    height = asc - font["hhea"].descent
    space = glyphs[cmap[ord(" ")]].width
    x = 0
    paths = []
    for word, name, colour in WORDS:
        pen = SVGPathPen(glyphs)
        for ch in word:
            g = cmap[ord(ch)]
            glyphs[g].draw(TransformPen(pen, (1, 0, 0, -1, x, asc)))
            x += glyphs[g].width
        paths.append((word, name, colour, pen.getCommands()))
        x += space
    width = x - space
    for word, name, colour, d in paths:
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
               f'width="{width}" height="{height}">\n'
               f'<!-- Copper and Code wordmark, "{word}". Barlow ExtraBold (SIL OFL 1.1), '
               f'logo/make_wordmark.py. -->\n'
               f'<path fill="{colour}" fill-rule="evenodd" d="{d}"/>\n</svg>\n')
        (HERE / f"wordmark-{name}.svg").write_text(svg)
        print(f"wordmark-{name}.svg: {word}, {len(d)} chars")


if __name__ == "__main__":
    main(sys.argv[1])
