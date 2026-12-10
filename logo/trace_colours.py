# SPDX-License-Identifier: MIT
"""Trace ``logo.png`` into the SVGs of the three-colour inlay (owner, 2026-12-08).

Not part of the library and not a project dependency: run it by hand when the logo changes,
then copy the SVGs into ``cc_enclosures/logo_svg.py`` (a test keeps them equal)::

    uv run --no-project --with potracer --with pillow --with numpy python logo/trace_colours.py

Each pixel goes to the nearest of the logo's four colours (dark, copper, light copper, blue).
Three shapes come out:

- ``logo-all.svg``: everything that is not dark, the whole inlay;
- ``logo-light.svg``: the light copper traces;
- ``logo-blue.svg``: the blue half and its pixels.

The light and blue shapes are grown a few pixels into the dark only (never into the copper),
so that, cut by the whole inlay's outline, they leave no copper sliver along the outer edge.
The library then splits the inlay exactly: blue = all & blue, light = all & light - blue,
copper = all - light - blue.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import potrace
from PIL import Image

HERE = Path(__file__).parent
PALETTE = {"dark": (28, 28, 30), "copper": (200, 118, 58), "light": (237, 174, 120),
           "blue": (63, 169, 245)}
GROW = 3   # pixels, into the dark only


def classify(path: Path) -> dict[str, np.ndarray]:
    rgb = np.asarray(Image.open(path).convert("RGB"), dtype=float)
    names = list(PALETTE)
    cols = np.array([PALETTE[n] for n in names], dtype=float)
    d = ((rgb[:, :, None, :] - cols[None, None, :, :]) ** 2).sum(axis=3)
    idx = d.argmin(axis=2)
    return {n: idx == i for i, n in enumerate(names)}


def grow_into(mask: np.ndarray, room: np.ndarray, n: int) -> np.ndarray:
    out = mask.copy()
    for _ in range(n):
        g = out.copy()
        g[1:, :] |= out[:-1, :]
        g[:-1, :] |= out[1:, :]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = out | (g & room)
    return out


def to_svg(mask: np.ndarray, fill: str, note: str) -> str:
    h, w = mask.shape
    # potracer fills the False pixels: hand it the complement
    paths = potrace.Bitmap(~mask).trace(turdsize=4, alphamax=1.0, opticurve=True,
                                       opttolerance=0.2)
    d = []
    for curve in paths:
        p = curve.start_point
        d.append(f"M{p.x:.2f},{p.y:.2f}")
        for seg in curve.segments:
            if seg.is_corner:
                d.append(f"L{seg.c.x:.2f},{seg.c.y:.2f}L{seg.end_point.x:.2f},{seg.end_point.y:.2f}")
            else:
                d.append(f"C{seg.c1.x:.2f},{seg.c1.y:.2f} {seg.c2.x:.2f},{seg.c2.y:.2f} "
                         f"{seg.end_point.x:.2f},{seg.end_point.y:.2f}")
        d.append("Z")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" '
            f'height="{h}">\n<!-- Copper and Code logo, {note}. Traced from logo.png '
            f'(logo/trace_colours.py). -->\n<path fill="{fill}" fill-rule="evenodd" '
            f'd="{"".join(d)}"/>\n</svg>\n')


def main() -> int:
    m = classify(HERE / "logo.png")
    dark = m["dark"]
    shapes = {
        "all": (~dark, "#c87a3e", "three-colour inlay, whole outline"),
        "light": (grow_into(m["light"], dark, GROW), "#edae78",
                  "three-colour inlay, light copper traces"),
        "blue": (grow_into(m["blue"], dark, GROW), "#3fa9f5", "three-colour inlay, blue"),
    }
    for name, (mask, fill, note) in shapes.items():
        (HERE / f"logo-{name}.svg").write_text(to_svg(mask, fill, note))
        print(f"logo-{name}.svg: {mask.sum()} px")
    return 0


if __name__ == "__main__":
    sys.exit(main())
