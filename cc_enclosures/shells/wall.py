# SPDX-License-Identifier: MIT
"""The wall back (E2): a flat back behind the front, to hang the case on a wall.

Frame: the front's (display outline coordinates, glass face at z = 0, Z towards the viewer).
The back meets the front's rim at ``F.z_back``; its outline there is the front's, its back face
is flat and parallel to the glass, as close as the parts inside allow.

Owner, 2026-12-07: the case hangs flat on a wall; the power socket in the bottom wall, the core
board's USB-C on the E wall (right, seen from the front), the TF on the W wall, no buttons.
The SD extension's reader (2026-12-09) goes through the W wall, low, on the
back face, behind the speaker: the one place on that side with room for it.

- Inner corners concentric with the outer ones (radius ``corner_r - wall``), so the wall keeps
  its thickness round the corners (the first printed desk back's corners were open).
- The back screws into the tray's closure bosses through wells, as the desk back does.
- Two keyholes in the back face for two pan head screws in the wall. Each keyhole: an entry hole
  for the screw head, a slot above it for the shank, and behind the slot a pocket for the head,
  closed by a hood inside the case. The case goes over the heads and drops onto the shanks.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import Part

from ..model import CardReader, DataConflict, PanelPart
from ..profile import PrintProfile
from ..features.basic import box, cyl, rounded_slab
from ..features.card_reader import ReaderPlace, ReaderSettings, reader_hole, reader_support
from .front import FrontLayout
from .tray import TrayLayout


@dataclass(frozen=True)
class WallSettings:
    well_wall: float = 2.0      # wall of the screw wells
    well_floor: float = 2.0     # the well's floor, under the screw head
    head_room: float = 7.0      # well bore: an M3 head and a screwdriver (ISO 4762 head 5.5)
    # owner, 2026-12-07: a well for each USB-C plug of the core board, 13 along the board's edge
    # and 10 across it, through the E wall (the receptacles are flush with the PCB's edge)
    usb_well: tuple[float, float] = (13.0, 10.0)
    # the tray screws' heads, on the tray's back face: ISO 4762 M3, head 5.5 across, 3.0 high
    head_d: float = 5.5
    head_h: float = 3.0
    socket_x: float | None = None   # power socket centre in the bottom wall; None: the middle
    # wall screws: pan head tapping screw ISO 7049 ST4.2 (dk max 8.0, k max 3.1), in a wall plug
    hang_head_d: float = 8.0
    hang_head_k: float = 3.1
    hang_shank_d: float = 4.2
    hang_pitch: float = 100.0   # between the two keyholes (design choice: a round number to drill)
    hang_y: float = 85.0        # keyholes' entry holes, front frame (free room behind the tray)
    slot_len: float = 10.0      # entry hole centre to slot end centre: the drop onto the shanks
    hood_wall: float = 2.0
    reader: ReaderSettings = ReaderSettings()


@dataclass(frozen=True)
class WallLayout:
    z_joint: float
    z_face: float                                # outer back face
    inner_r: float
    wells: tuple[tuple[float, float], ...]       # x, y
    well_d: float
    z_well_floor: float                          # front face of a well's floor (on the boss)
    socket: tuple[float, float]                  # x, z centre of the power socket cut
    usb: tuple[tuple[float, float], ...]         # y, z centres of the USB-C wells, E wall
    heads: tuple[tuple[float, float], ...]       # x, y of the tray screws' heads
    z_heads: float                               # their back end
    keyholes: tuple[tuple[float, float], ...]    # x, y of the entry holes
    sd: ReaderPlace | None = None                # the SD reader, W wall


def wall_layout(F: FrontLayout, T: TrayLayout, deepest: float, profile: PrintProfile,
                s: WallSettings, socket: PanelPart, corner_r: float, inner_corner_r: float,
                usb: tuple[tuple[float, float], ...] = (),
                reader: CardReader | None = None) -> WallLayout:
    """``deepest``: the lowest z of anything inside (boards, parts), in the front frame.
    ``usb``: the (y, z) centres of the core board's USB-C on the E wall.
    ``reader``: the SD reader, through the W wall as low as its flat part allows, on the back
    face."""
    profile.require("wall", "clearance_board", "screw_clear_d")
    w, c = profile.wall, profile.clearance_board
    if abs(inner_corner_r - (corner_r - w)) > 1e-9:
        raise DataConflict(f"inner corners r {inner_corner_r} not concentric with the outer "
                           f"r {corner_r} and the wall {w}")
    # the back face: behind the deepest part, and a wall past the USB-C wells
    z_face = deepest - c - w
    for _, zc in usb:
        z_face = min(z_face, zc - s.usb_well[1] / 2 - w)
    x0, y0, x1, y1 = F.outer
    well_d = s.head_room + 2 * s.well_wall
    z_floor = T.z_close
    for x, y in T.closures:
        if z_face + w > z_floor - s.well_floor:
            raise DataConflict(f"closure boss at ({x}, {y}) reaches past the back wall")
    sx = s.socket_x if s.socket_x is not None else (x0 + x1) / 2
    sock = (sx, (F.z_back + z_face) / 2)
    xm = (x0 + x1) / 2
    keys = ((xm - s.hang_pitch / 2, s.hang_y), (xm + s.hang_pitch / 2, s.hang_y))
    sd = None
    if reader is not None:
        profile.require("clearance_fit")
        cf = profile.clearance_fit
        sd = ReaderPlace(x0, w, y0 + corner_r + cf + reader.body_w / 2,
                         z_face + w + cf + reader.body_h / 2)
    return WallLayout(F.z_back, z_face, inner_corner_r, T.closures, well_d, z_floor, sock,
                      tuple(usb), T.screws, T.z_plate[0] - s.head_h, keys, sd)


def _stadium(x: float, y0: float, y1: float, d: float, z0: float, h: float) -> Part:
    """A slot along Y, ``d`` wide, between the centres y0 and y1."""
    return cyl(x, y0, z0, d, h) + cyl(x, y1, z0, d, h) + box(x - d / 2, y0, min(z0, z0 + h),
                                                             d, y1 - y0, abs(h))


def keyhole_hood(K: WallLayout, s: WallSettings, profile: PrintProfile) -> tuple[Part, Part]:
    """The material added inside (hood) and the room cut (entry, slot, pocket), for all keyholes."""
    w, c = profile.wall, profile.clearance_board
    head = s.hang_head_d + 2 * c
    pocket_h = s.hang_head_k + c
    z_in = K.z_face + w
    hood, cut = None, None
    for x, y in K.keyholes:
        y1 = y + s.slot_len
        h = _stadium(x, y, y1, head + 2 * s.hood_wall, z_in - 0.5, pocket_h + s.hood_wall + 0.5)
        k = (cyl(x, y, K.z_face - 1, head, w + pocket_h + 1)                     # entry hole
             + _stadium(x, y, y1, s.hang_shank_d + 2 * c, K.z_face - 1, w + 2)   # slot
             + _stadium(x, y, y1, head, z_in, pocket_h))                         # pocket
        hood = h if hood is None else hood + h
        cut = k if cut is None else cut + k
    return hood, cut


def wall_shell(F: FrontLayout, K: WallLayout, profile: PrintProfile, s: WallSettings,
               corner_r: float, socket: PanelPart, reader: CardReader | None = None) -> Part:
    x0, y0, x1, y1 = F.outer
    ix0, iy0, ix1, iy1 = F.inner
    w = profile.wall
    back = rounded_slab(x0, y0, x1, y1, K.z_face, K.z_joint, corner_r)
    back -= rounded_slab(ix0, iy0, ix1, iy1, K.z_face + w, K.z_joint + 1, K.inner_r)
    for x, y in K.wells:
        back += cyl(x, y, K.z_well_floor, K.well_d, K.z_face - K.z_well_floor)
        back -= cyl(x, y, K.z_well_floor - s.well_floor, s.head_room,
                    K.z_face - 1 - (K.z_well_floor - s.well_floor))
        back -= cyl(x, y, K.z_well_floor + 1, profile.screw_clear_d, -s.well_floor - 2)
    hood, cut = keyhole_hood(K, s, profile)
    back = back + hood - cut
    # power socket in the bottom wall: long side along X, short side across the depth (Z)
    sx, sz = K.socket
    back -= box(sx - socket.cut_w / 2, y0 - 1, sz - socket.cut_h / 2,
                socket.cut_w, w + 2, socket.cut_h)
    wy, wz = s.usb_well
    for yc, zc in K.usb:
        back -= box(ix1 - 1, yc - wy / 2, zc - wz / 2, x1 - ix1 + 2, wy, wz)
    if reader is not None and K.sd is not None:
        outer = rounded_slab(x0, y0, x1, y1, K.z_face, K.z_joint, corner_r)
        back += reader_support(reader, K.sd, profile, s.reader) & outer
        back -= reader_hole(reader, K.sd, profile)
    return back


def on_bed(back: Part) -> Part:
    """Print orientation: the back face on the bed, the open joint up (no turn needed)."""
    bb = back.bounding_box()
    return back.translate((-bb.min.X, -bb.min.Y, -bb.min.Z))
