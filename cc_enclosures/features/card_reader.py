# SPDX-License-Identifier: MIT
"""A card reader through a side wall on the W (-X) side, and the channel that holds it.

Owner, 2026-12-09: the SD extension's reader has no ears; it goes through a rectangular hole in
the case's left side and rests on a support behind it, ``stand_out`` out of the case.

The channel runs along +X from the wall's inner face to the reader's inner end:

- a floor under the reader (towards -Z, the back face) and a rail on each side (+-Y);
- a small lip along the top of each rail, so the reader cannot lift towards the display;
- a stop at the inner end, with a window for the flat cable and its plug;
- under the floor, a solid pedestal down to the back face (the caller clips it to the back's
  outer solid): no overhang to print, whatever the back face's slope.

The reader goes in from outside, cable and plug first: the plug passes through the hole, the
channel and the stop's window, then the reader slides in under the lips up to the stop.

Frame: the front's; (yc, zc) is the reader's centre on the wall.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import Part, Polyline, extrude, make_face

from ..model import CardReader
from ..profile import PrintProfile
from .basic import box


@dataclass(frozen=True)
class ReaderSettings:
    rail: float = 2.0          # floor, rails and stop
    lip: float = 1.0           # over the reader's top edge, each side (a short overhang)
    # the stop's cable window, centred on the reader's face: about 3 high in the middle of the
    # 12 (owner, 2026-12-10); 31 wide, so the 20 wide cable passes anywhere within 5.5 of the
    # middle, and the reader still stops on 4.5 above and below it
    window_h: float = 3.0
    window_w: float = 31.0


@dataclass(frozen=True)
class ReaderPlace:
    x_out: float               # the side wall's outer face
    wall: float
    yc: float
    zc: float


def _bounds(r: CardReader, P: ReaderPlace, profile: PrintProfile):
    c = profile.clearance_fit
    x_end = P.x_out - r.stand_out + r.body_l + c       # the reader's inner end, plus clearance
    return (c, x_end, P.yc - r.body_w / 2 - c, P.yc + r.body_w / 2 + c,
            P.zc - r.body_h / 2 - c, P.zc + r.body_h / 2 + c)


def cable_exit(r: CardReader, P: ReaderPlace) -> tuple[float, float]:
    """(y, z) of the cable's centre where it leaves the reader (centred if not given)."""
    cy = (P.yc - r.body_w / 2 + r.cable_edge + r.cable_w / 2
          if r.cable_edge is not None else P.yc)
    cz = P.zc + r.body_h / 2 - r.cable_face if r.cable_face is not None else P.zc
    return cy, cz


def reader_body(r: CardReader, P: ReaderPlace) -> Part:
    """The reader itself, standing ``stand_out`` out of the wall (for the checks)."""
    return box(P.x_out - r.stand_out, P.yc - r.body_w / 2, P.zc - r.body_h / 2,
               r.body_l, r.body_w, r.body_h)


def reader_hole(r: CardReader, P: ReaderPlace, profile: PrintProfile) -> Part:
    """The hole through the wall and the room the reader slides in (cut from the back)."""
    c, x_end, y0, y1, z0, z1 = _bounds(r, P, profile)
    return box(P.x_out - 1, y0, z0, x_end - (P.x_out - 1), y1 - y0, z1 - z0)


def reader_support(r: CardReader, P: ReaderPlace, profile: PrintProfile,
                   s: ReaderSettings = ReaderSettings(), floor_to: float = -1000.0) -> Part:
    """Floor, rails, lips, stop and pedestal (down to ``floor_to``; the caller clips it)."""
    profile.require("clearance_fit", "clearance_board")
    c, x_end, y0, y1, z0, z1 = _bounds(r, P, profile)
    x_in = P.x_out + P.wall
    t = s.rail
    length = x_end + t - x_in
    out = box(x_in, y0 - t, floor_to, length, y1 - y0 + 2 * t, z0 - floor_to)   # pedestal, floor
    out += box(x_in, y0 - t, z0, length, t, z1 + s.lip - z0)                     # rails
    out += box(x_in, y1, z0, length, t, z1 + s.lip - z0)
    for edge, sign in ((y0, 1), (y1, -1)):                                       # lips
        tri = Polyline((x_in, edge, z1), (x_in, edge + sign * s.lip, z1),
                       (x_in, edge, z1 + s.lip), (x_in, edge, z1))
        out += extrude(make_face(tri), amount=length, dir=(1, 0, 0))
    stop = box(x_end, y0 - t, z0, t, y1 - y0 + 2 * t, z1 + s.lip - z0)
    cb = profile.clearance_board
    if s.window_w < r.cable_w + 2 * cb or s.window_w > r.body_w - 2 * t:
        raise ValueError(f"window {s.window_w} wide: the cable needs {r.cable_w + 2 * cb}, "
                         f"the reader must still stop on it")
    stop -= box(x_end - 1, P.yc - s.window_w / 2, P.zc - s.window_h / 2, t + 2, s.window_w,
                s.window_h)
    return out + stop
