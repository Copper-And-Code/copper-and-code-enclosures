# SPDX-License-Identifier: MIT
"""Small reusable shapes for the shells. Every size comes in as an argument: no part data here."""
from __future__ import annotations

import io
import math

from build123d import (Align, Axis, Box, Compound, Cylinder, Face, Part, Pos, RectangleRounded,
                       Shape, extrude, import_svg)


def box(x0: float, y0: float, z0: float, w: float, h: float, t: float) -> Part:
    """A box from its lower corner."""
    return Pos(x0, y0, z0) * Box(w, h, t, align=(Align.MIN, Align.MIN, Align.MIN))


def cyl(x: float, y: float, z0: float, d: float, h: float) -> Part:
    """A cylinder standing on ``z0``, ``h`` high (negative: going down)."""
    if h < 0:
        z0, h = z0 + h, -h
    return Pos(x, y, z0) * Cylinder(d / 2, h, align=(Align.CENTER, Align.CENTER, Align.MIN))


def rounded_slab(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float,
                 r: float) -> Part:
    """A slab with rounded vertical edges, between two corners and two heights."""
    w, h = x1 - x0, y1 - y0
    r = min(r, w / 2 - 1e-3, h / 2 - 1e-3)
    face = Pos((x0 + x1) / 2, (y0 + y1) / 2, z0) * RectangleRounded(w, h, r)
    return extrude(face, amount=z1 - z0)


def hex_grille(cx: float, cy: float, field_d: float, hole_d: float, pitch: float,
               z0: float, t: float) -> Part:
    """Round holes on a hexagonal grid, every hole wholly inside a circle ``field_d`` across.

    Returns the volume to cut, from ``z0`` through ``t``.
    """
    out = Part()
    rows = int(field_d / (pitch * math.sqrt(3) / 2)) + 2
    cols = int(field_d / pitch) + 2
    limit = field_d / 2 - hole_d / 2
    for j in range(-rows, rows + 1):
        y = j * pitch * math.sqrt(3) / 2
        shift = pitch / 2 if j % 2 else 0.0
        for i in range(-cols, cols + 1):
            x = i * pitch + shift
            if math.hypot(x, y) <= limit + 1e-9:
                out += cyl(cx + x, cy + y, z0, hole_d, t)
    return out


def svg_faces(svg: str, width: float, cx: float, cy: float, z: float) -> list[Face]:
    """The filled shapes of an SVG, scaled to ``width`` and centred on (cx, cy) at height ``z``."""
    faces = [s for s in import_svg(io.StringIO(svg)) if isinstance(s, Face)]
    k = width / Compound(children=faces).bounding_box().size.X
    # scale first, then move: a translated shape keeps its offset through ``scale``
    scaled = [f.scale(k) for f in faces]
    c = Compound(children=scaled).bounding_box().center()
    return [f.translate((cx - c.X, cy - c.Y, z - c.Z)) for f in scaled]


def svg_face_sets(svgs: dict[str, str], ref: str | None, width: float, cx: float, cy: float,
                  z: float) -> dict[str, list[Face]]:
    """Several SVGs drawn in register (same canvas): all moved and scaled by one transform, the
    one that makes ``svgs[ref]`` ``width`` wide and centres it on (cx, cy) at height ``z``.
    ``ref`` None: all the SVGs together."""
    sets = {k: [s for s in import_svg(io.StringIO(v)) if isinstance(s, Face)]
            for k, v in svgs.items()}
    ref_faces = sets[ref] if ref is not None else [f for fs in sets.values() for f in fs]
    k = width / Compound(children=ref_faces).bounding_box().size.X
    c = Compound(children=[f.scale(k) for f in ref_faces]).bounding_box().center()
    return {n: [f.scale(k).translate((cx - c.X, cy - c.Y, z - c.Z)) for f in faces]
            for n, faces in sets.items()}


def flip_face_down(shape: Shape) -> Shape:
    """Turn a part so its +Z face lies on the bed (rotated about Y), resting on z = 0."""
    turned = shape.rotate(Axis.Y, 180)
    return turned.translate((0, 0, -turned.bounding_box().min.Z))
