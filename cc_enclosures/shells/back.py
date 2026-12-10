# SPDX-License-Identifier: MIT
"""The desk back (E2): a wedge behind the front that stands the case on a desk at a tilt.

Frame: the front's (display outline coordinates, glass face at z = 0, Z towards the viewer).
The back meets the front's rim at ``F.z_back``; its outline there is the front's. Seen from the
side (the Y-Z plane) it is a quadrilateral:

- A, B: the top wall, from the joint back to the top of the back face;
- B, C: the back face, upright on the desk (vertical in the world);
- C, D: the desk face, flat on the desk;
- D: the front rim's lower back edge, the front pivot of the case on the desk.

The case leans back by ``tilt`` (degrees from upright): the world's up is
(y, z) = (cos tilt, sin tilt) in the front frame. The front's lower edge stands a little off the
desk (``sin(tilt) * rim depth``).

Owner's choices: the back screws into the tray (2026-12-05: the front has no room for screws at
its top corners), through wells in the back so that short M3 screws reach the tray's bosses.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from build123d import Axis, Part, Plane, Polyline, extrude, make_face

from ..model import CardReader, DataConflict, PanelPart
from ..profile import PrintProfile
from ..features.basic import box, cyl, rounded_slab
from ..features.card_reader import ReaderPlace, ReaderSettings, reader_hole, reader_support
from .front import FrontLayout
from .tray import TrayLayout


@dataclass(frozen=True)
class BackSettings:
    tilt: float = 20.0          # degrees from upright; E-D4: 20, owner, 2026-12-05
    well_wall: float = 2.0      # wall of the screw wells
    well_floor: float = 2.0     # the well's floor, under the screw head
    head_room: float = 7.0      # well bore: an M3 head and a screwdriver (ISO 4762 head 5.5)
    socket_y: float = -30.0     # power socket centre on the W side, lower half (owner)
    socket_depth: float = 30.0  # its centre behind the glass face
    # owner, 2026-12-07: a well for each USB-C plug of the core board, 13 along the board's edge
    # and 10 across it, through the E wall (the receptacles are flush with the PCB's edge)
    usb_well: tuple[float, float] = (13.0, 10.0)
    # the tray screws' heads, on the tray's back face: ISO 4762 M3, head 5.5 across, 3.0 high
    head_d: float = 5.5
    head_h: float = 3.0
    # inner corners seen from the front: 1.0 on the printed back (open corners, kept by the
    # owner, 2026-12-07); corner_r - wall (concentric) on the final one, with the taller front
    inner_corner_r: float = 1.0
    # the SD reader through the W wall (2026-12-09): centre (y, z), in the wedge's deep part
    # above the power socket, clear of the tray, the boards and the cables
    sd_y: float = 30.0
    sd_z: float = -42.0         # lips 1.4 behind the amplifier (at -40 they touched it)
    reader: ReaderSettings = ReaderSettings()


@dataclass(frozen=True)
class BackLayout:
    tilt: float
    poly: tuple[tuple[float, float], ...]        # outer side profile A, B, C, D as (y, z)
    inner_poly: tuple[tuple[float, float], ...]
    z_joint: float
    wells: tuple[tuple[float, float], ...]       # x, y
    well_d: float
    z_well_floor: float                          # front face of a well's floor (on the boss)
    socket: tuple[float, float] | None           # y, z centre of the power socket cut
    usb: tuple[tuple[float, float], ...] = ()    # y, z centres of the USB-C wells, E wall
    heads: tuple[tuple[float, float], ...] = ()  # x, y of the tray screws' heads
    z_heads: float = 0.0                         # their back end
    sd: ReaderPlace | None = None                # the SD reader, W wall


def _up(tilt: float) -> tuple[float, float]:
    t = math.radians(tilt)
    return math.cos(t), math.sin(t)


def _height(p, up) -> float:
    return p[0] * up[0] + p[1] * up[1]


def _meet(p, d, q, e):
    """Where the line p + s d meets the line q + r e (2D)."""
    den = d[0] * e[1] - d[1] * e[0]
    if abs(den) < 1e-12:
        raise DataConflict("parallel faces in the back's profile")
    s = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / den
    return p[0] + s * d[0], p[1] + s * d[1]


def _profile(y_top: float, y_bot: float, z_joint: float, z_top_back: float, tilt: float):
    up = _up(tilt)
    A = (y_top, z_joint)
    B = (y_top, z_top_back)
    D = (y_bot, z_joint)
    down = (-up[0], -up[1])
    desk_dir = (up[1], -up[0])                    # along the desk, going back
    C = _meet(B, down, D, desk_dir)
    return A, B, C, D


def back_layout(F: FrontLayout, T: TrayLayout, deepest: float, profile: PrintProfile,
                s: BackSettings = BackSettings(), socket: PanelPart | None = None,
                usb: tuple[tuple[float, float], ...] = (),
                reader: CardReader | None = None) -> BackLayout:
    """``deepest``: the lowest z of anything inside (boards, parts), in the front frame.
    ``usb``: the (y, z) centres of the core board's USB-C on the E wall."""
    profile.require("wall", "clearance_board", "screw_clear_d")
    w, c = profile.wall, profile.clearance_board
    if not 0 < s.tilt < 60:
        raise DataConflict(f"tilt {s.tilt} out of range")
    x0, y0, x1, y1 = F.outer
    z_in_top = deepest - c
    outer = _profile(y1, y0, F.z_back, z_in_top - w, s.tilt)
    # inner: each face moved in by the wall; the joint stays open (moved out)
    ix0, iy0, ix1, iy1 = F.inner
    up = _up(s.tilt)
    A, B, C, D = outer
    inner_B = (iy1, z_in_top)
    back_dir = (-up[0], -up[1])
    desk_dir = (up[1], -up[0])
    # desk face moved up by the wall
    D_in = (D[0] + up[0] * w, D[1] + up[1] * w)
    C_in = _meet(inner_B, back_dir, D_in, desk_dir)
    D_in = _meet(D_in, desk_dir, (0.0, F.z_back + 1), (1.0, 0.0))
    inner = ((iy1, F.z_back + 1), inner_B, C_in, D_in)

    # screw wells: from the back face to each closure boss of the tray
    well_d = s.head_room + 2 * s.well_wall
    z_floor = T.z_close
    for x, y in T.closures:
        z_wall = _z_on(inner_B, back_dir, y)
        if z_wall > z_floor - s.well_floor:
            raise DataConflict(f"closure boss at ({x}, {y}) reaches past the back wall")
    sock = None
    if socket is not None:
        sock = (s.socket_y, -s.socket_depth)
    sd = ReaderPlace(x0, w, s.sd_y, s.sd_z) if reader is not None else None
    return BackLayout(s.tilt, outer, inner, F.z_back, T.closures, well_d, z_floor, sock,
                      tuple(usb), T.screws, T.z_plate[0] - s.head_h, sd)


def _z_on(p, d, y: float) -> float:
    """z of the line p + s d at height y."""
    s = (y - p[0]) / d[0]
    return p[1] + s * d[1]


def _prism(poly, x0: float, x1: float) -> Part:
    """The side profile (y, z) extruded across X."""
    pts = [(x0, y, z) for y, z in poly] + [(x0, poly[0][0], poly[0][1])]
    face = make_face(Polyline(*pts))
    return extrude(face, amount=x1 - x0, dir=(1, 0, 0))


def back_shell(F: FrontLayout, B: BackLayout, profile: PrintProfile, s: BackSettings,
               corner_r: float, socket: PanelPart | None = None,
               reader: CardReader | None = None) -> Part:
    x0, y0, x1, y1 = F.outer
    ix0, iy0, ix1, iy1 = F.inner
    lo = min(z for _, z in B.poly) - 5
    outer = rounded_slab(x0, y0, x1, y1, lo, B.z_joint, corner_r) & _prism(B.poly, x0 - 1, x1 + 1)
    # inner corners: s.inner_corner_r. At r 1 (the printed back) the wall runs out at the
    # corners against the outer r 8; concentric (r 6) with the taller front.
    inner = (rounded_slab(ix0, iy0, ix1, iy1, lo, B.z_joint + 1, s.inner_corner_r)
             & _prism(B.inner_poly, ix0 - 1, ix1 + 1))
    back = outer - inner
    bore = s.head_room
    for x, y in B.wells:
        far = lo - 1
        back += cyl(x, y, B.z_well_floor, B.well_d, far - B.z_well_floor) & _prism(B.poly, x0, x1)
        back -= cyl(x, y, B.z_well_floor - s.well_floor, bore, far - B.z_well_floor)
        back -= cyl(x, y, B.z_well_floor + 1, profile.screw_clear_d, -s.well_floor - 2)
    if B.socket is not None and socket is not None:
        yc, zc = B.socket
        # long side across the wall's depth (Z), short side along Y
        back -= box(x0 - 1, yc - socket.cut_h / 2, zc - socket.cut_w / 2,
                    profile.wall + 2, socket.cut_h, socket.cut_w)
    wy, wz = s.usb_well
    for yc, zc in B.usb:
        back -= box(ix1 - 1, yc - wy / 2, zc - wz / 2, x1 - ix1 + 2, wy, wz)
    if reader is not None and B.sd is not None:
        back += reader_support(reader, B.sd, profile, s.reader) & outer
        back -= reader_hole(reader, B.sd, profile)
    return back


def on_bed(back: Part, tilt: float) -> Part:
    """Print orientation: the back face on the bed, the open joint up."""
    turned = back.rotate(Axis.X, -tilt)
    bb = turned.bounding_box()
    return turned.translate((-bb.min.X, -bb.min.Y, -bb.min.Z))


def world(shape, tilt: float):
    """The case as it stands on the desk: Z up, the front facing -Y."""
    return shape.rotate(Axis.X, 90 - tilt)
