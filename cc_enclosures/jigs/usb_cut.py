# SPDX-License-Identifier: MIT
"""A marking jig for cutting the core board's USB-C opening by hand into a printed desk back.

Owner, 2026-12-07: the printed back of the prototype is kept; the USB-C opening is cut into it
by hand. The jig sits on the back's E side face and locates on two printed references:

- the open rim (the joint with the front): a flange lies on it and a lip goes down inside the
  wall, so the jig cannot slide off sideways;
- the outer face of the top wall: a stop tab rests on it, past the rounded corner.

A window in the plate is the opening's outline: trace it with a pen, or file up to it.

Frame: the front's (see ``shells.back``). Print orientation: the plate's outer face on the bed.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import Axis, Part

from ..features.basic import box
from ..shells.back import BackLayout, BackSettings
from ..shells.front import FrontLayout


@dataclass(frozen=True)
class UsbJigSettings:
    plate_t: float = 3.0     # plate on the side face
    margin: float = 8.0      # plate past the window, round it
    flange_t: float = 2.0    # flange on the rim
    lip_t: float = 1.5       # lip inside the wall
    lip_h: float = 4.0       # lip below the rim
    stop_t: float = 3.0      # stop tab on the top wall's outer face
    stop_in: float = 14.0    # stop tab reaches this far in from the side face (corner r 8)
    stop_h: float = 15.0     # stop tab, below the rim
    lip_clear_corner: float = 12.0  # lip ends this far from the top face (the rounded corner)


def usb_jig(F: FrontLayout, B: BackLayout, s_back: BackSettings, clear: float,
            s: UsbJigSettings = UsbJigSettings()) -> Part:
    """The jig in the front frame, on the E side face. ``clear``: gap at the lip."""
    if not B.usb:
        raise ValueError("no USB-C opening to mark")
    x_out = F.outer[2]                # the side face
    x_in = F.inner[2]                 # the wall's inner face
    y_top = F.outer[3]                # the top wall's outer face
    zj = B.z_joint                    # the rim
    wy, wz = s_back.usb_well
    ys = [y for y, _ in B.usb]
    zs = [z for _, z in B.usb]
    wy0, wy1 = min(ys) - wy / 2, max(ys) + wy / 2
    wz0, wz1 = min(zs) - wz / 2, max(zs) + wz / 2

    py0 = wy0 - s.margin
    pz0 = wz0 - s.margin
    pz1 = zj + s.flange_t
    plate = box(x_out, py0, pz0, s.plate_t, y_top - py0, pz1 - pz0)
    flange = box(x_in - s.lip_t - clear, py0, zj, x_out + s.plate_t - (x_in - s.lip_t - clear),
                 y_top - py0, s.flange_t)
    lip_y1 = y_top - s.lip_clear_corner
    lip = box(x_in - s.lip_t - clear, py0, zj - s.lip_h, s.lip_t, lip_y1 - py0, s.lip_h)
    stop = box(x_out - s.stop_in, y_top, zj - s.stop_h, s.stop_in + s.plate_t, s.stop_t,
               s.stop_h + s.flange_t)
    jig = plate + flange + lip + stop
    jig -= box(x_out - 1, wy0, wz0, s.plate_t + 2, wy1 - wy0, wz1 - wz0)
    return jig


def on_bed(jig: Part) -> Part:
    """The plate's outer face (+X) down on the bed."""
    turned = jig.rotate(Axis.Y, 90)
    bb = turned.bounding_box()
    return turned.translate((-bb.min.X, -bb.min.Y, -bb.min.Z))
