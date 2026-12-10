# SPDX-License-Identifier: MIT
from pathlib import Path

from cc_enclosures.logo_svg import SVG


def test_embedded_logo_equals_the_svg_file():
    assert SVG == (Path(__file__).parent.parent / "logo" / "logo-mono.svg").read_text()


def test_colour_svgs_are_the_traced_files():
    from cc_enclosures.logo_svg import COLOUR_SVGS
    for name, (svg, _) in COLOUR_SVGS.items():
        assert svg == (Path(__file__).parent.parent / "logo" / f"logo-{name}.svg").read_text()


def test_wordmark_svgs_are_the_written_files():
    from cc_enclosures.logo_svg import WORDMARK_SVGS
    for name, (svg, _) in WORDMARK_SVGS.items():
        assert svg == (Path(__file__).parent.parent / "logo" / f"wordmark-{name}.svg").read_text()
