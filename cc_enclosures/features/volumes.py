# SPDX-License-Identifier: MIT
"""The room the parts take, built from their part files, for the interference checks."""
from __future__ import annotations

from build123d import Part

from ..model import Board, Display, Speaker
from .basic import box, cyl


def display_volume(d: Display) -> Part:
    """Display seen from the front, glass face at z = 0, Z towards the viewer.

    Everything between the glass face and the back of its board, over the whole outline, minus
    the mounting holes; behind the board, the parts on the back over the body's width only.
    The ears are taken as bare on the back: the fit jig's standoffs sat on them (2026-12-04).
    """
    o, b = d.outline, d.body
    vol = box(0, 0, -o.thickness, o.w, o.h, o.thickness)
    for h in d.mount_holes or []:
        vol -= cyl(h.x, h.y, -o.thickness - 1, h.d, o.thickness + 2)
    vol += box(b.x, 0, -d.max_thickness, b.w, o.h, d.max_thickness - o.thickness)
    return vol


def speaker_volume(s: Speaker, x: float, y: float) -> Part:
    """Speaker face on z = 0, centred on (x, y), going back."""
    return cyl(x, y, 0, s.outer_d, -s.depth)


def board_volume_back(b: Board, x0: float, y0: float, z_comp: float, at,
                      clear: list[tuple[float, float, float]]) -> Part:
    """A board with its component side to -Z, its outline's lower-left corner at (x0, y0) in the
    front frame; ``at(u, v)`` maps board coordinates to the front frame (the board is turned
    over, about X or Y).

    PCB, the component side's height over the whole outline, and the solder side's height over
    the whole outline minus the circles in ``clear`` ((u, v, d) in board coordinates): the
    standoffs' footprint. For the STM32H7_CORE V1.3 the owner checked it with the caliper
    (2026-12-05): nothing on the solder side within 3.6 of a hole centre.
    """
    w, h = b.pcb.w, b.pcb.h
    t = b.pcb.thickness
    vol = box(x0, y0, z_comp - b.max_height_top, w, h, b.max_height_top + t)
    under = box(x0, y0, z_comp + t, w, h, b.max_height_bottom)
    for u, v, d in clear:
        x, y = at(u, v)
        under -= cyl(x, y, z_comp + t - 1, d, b.max_height_bottom + 2)
    vol += under
    for hl in b.mount_holes:
        x, y = at(hl.x, hl.y)
        vol -= cyl(x, y, z_comp - b.max_height_top - 1, hl.d, b.max_height_top + t + 2)
    return vol


def placed_board_volume(x0: float, y0: float, x1: float, y1: float, z_near: float, z_far: float,
                        near_h: float, far_h: float, holes=(), near_circles=(),
                        near_squares=()) -> Part:
    """A small board lying flat behind the tray: ``z_near`` is its face towards the tray (the
    higher z), ``z_far`` the other. ``near_h`` and ``far_h``: parts on each side, over the whole
    outline, minus ``near_circles`` (x, y, d) and ``near_squares`` (x0, y0, x1, y1) on the near
    side, the room of the standoffs or ledges it rests on; ``holes`` (x, y, d) go through all.
    """
    w, h = x1 - x0, y1 - y0
    vol = box(x0, y0, z_far - far_h, w, h, z_near - z_far + far_h)
    near = box(x0, y0, z_near, w, h, near_h)
    for x, y, d in near_circles:
        near -= cyl(x, y, z_near - 1, d, near_h + 2)
    for a0, b0, a1, b1 in near_squares:
        near -= box(a0, b0, z_near - 1, a1 - a0, b1 - b0, near_h + 2)
    vol += near
    for x, y, d in holes:
        vol -= cyl(x, y, z_far - far_h - 1, d, z_near - z_far + far_h + near_h + 2)
    return vol
