# SPDX-License-Identifier: MIT
"""The tray (E2): carries the core board behind the display, screwed to the front.

Owner's choices, 2026-12-04: the tray is fixed to the front, through the
four display clamps: a printed spacer on each clamp, a longer M3 screw through tray, spacer
and clamp into the clamp's insert. No new boss in the front. The core board sits with its
component side to the back, its display connector towards the display's cable side, on
standoffs ``standoff_h`` high (the printed tray's); the cable's minimum rise
(``FlatCable.min_rise``) is checked, not used to place the board (2026-12-09: the board was placed from the rise, and the printed tray went on without its
spacers).

Owner, 2026-12-05: the Pico W and the LM386 amplifier go on the tray too, upright on its E half
(seen from the front). The Pico W faces the tray with its component side, header pins to the
back, its antenna end down and past the display's lower edge (R7: the display's body is metal);
it sits on printed pegs through its four holes (heat-staked or glued). The amplifier has no
holes: four printed corner pieces hold it, component side to the back, header up, and hot glue
fixes it.

Owner, 2026-12-07: the core board goes to the E side, its E edge (the two USB-C) against the
E wall, so the USB-C are reached through the back's E wall with no extension; its display
connector faces the middle, towards the cable. The cable goes straight back along the W wall
(through the notch), turns once and runs across, behind the W half's boards, straight into the
connector. The amplifier and the Pico W move to the W half, packed from the W side, clear of
the closure boss; the amplifier first, so that the Pico W's antenna stays clear of the
speaker's metal (R7). The amplifier goes down to the tray's lower edge (owner). No window in
the plate: it served only to save material.

Frame: the front's (display outline coordinates, glass face at z = 0, Z towards the viewer).
The board's own coordinates are seen from its component side; here that side faces -Z, so the
board is turned over about X: front X = ``board_x + u``, front Y = ``board_y + h - v``
(``TrayLayout.at``), with (board_x, board_y) the outline's lower-left corner.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import Part

from ..model import Board, DataConflict, Display, Edge, HeatSetInsert, require
from ..printed import PrintedPart
from ..profile import PrintProfile
from ..features.basic import box, cyl, flip_face_down, rounded_slab
from .front import FrontLayout


@dataclass(frozen=True)
class TraySettings:
    plate_t: float = 2.0       # tray plate
    display_gap: float = 2.0   # plate to the display's tallest back part (owner, 2026-12-05)
    cable_room: float = 3.0    # notch at the display cable: plate edge this far from the W wall
    bar_w: float = 8.0         # tray's top and bottom bars (closure bosses, Pico's tabs)
    band_margin: float = 3.0   # free room round the core board
    part_gap: float = 6.0      # between the boards on the E half
    pico_standoff_d: float = 4.0
    pico_peg_past: float = 1.0  # peg tip past the Pico's solder face, to stake or glue
    tab_margin: float = 3.0    # tray past the Pico's antenna-end standoffs
    cradle_leg: float = 5.0    # corner pieces: length of each leg along the board's edge
    cradle_ledge: float = 2.0  # corner pieces: the board's corner rests on a ledge this wide
    cradle_lip: float = 1.0    # corner pieces: wall past the board's component face
    close_in: float = 14.5     # closure bosses (the back screws into them): from the side edges
    close_boss_h: float = 8.0  # closure bosses: behind the plate
    # core board standoffs, plate's back face to the board's solder face: the printed tray's
    # (computed 8.45 until 2026-12-09; the owner measured 8.6 on it, 2026-12-09)
    standoff_h: float = 8.45


@dataclass(frozen=True)
class Placed:
    """A small board on the tray: its outline in the front frame and its faces' z."""
    x0: float
    y0: float
    x1: float
    y1: float
    z_near: float      # face towards the tray
    z_far: float       # the other face


@dataclass(frozen=True)
class TrayLayout:
    z_plate: tuple[float, float]          # back and front face of the plate
    z_board: tuple[float, float]          # component face, solder face
    board_x: float                        # front-frame lower-left corner of the board's outline
    board_y: float
    board_w: float
    board_h: float
    outline: tuple[float, float, float, float]
    standoffs: tuple[tuple[float, float], ...]
    boss_d: float
    spacer_z: tuple[float, float]         # spacer: clamp back, plate front
    screws: tuple[tuple[float, float], ...]   # clamp bosses, front frame
    fpc_xy: tuple[float, float]           # far side of the board's connector, cable centre
    pico: Placed | None = None
    pico_holes: tuple[tuple[float, float, float], ...] = ()   # x, y, d in the front frame
    amp: Placed | None = None
    closures: tuple[tuple[float, float], ...] = ()   # closure bosses, front frame
    z_close: float = 0.0                              # their back end
    cable_notch: tuple[float, float, float] = (0.0, 0.0, 0.0)  # x1, y0, y1 of the notch

    def at(self, u: float, v: float) -> tuple[float, float]:
        """Board coordinates (seen from its component side) to the front frame."""
        return self.board_x + u, self.board_y + self.board_h - v


def tray_layout(board: Board, display: Display, insert: HeatSetInsert, profile: PrintProfile,
                F: FrontLayout, s: TraySettings = TraySettings(),
                pico: Board | None = None, amp: Board | None = None) -> TrayLayout:
    require(board, display, *(b for b in (pico, amp) if b is not None))
    cab = display.cable
    if cab.min_rise is None or cab.thickness is None:
        raise DataConflict(f"{display.name}: the tray needs the cable's min_rise and thickness")
    if cab.exit_edge != Edge.W or board.fpc is None:
        raise DataConflict("this tray routes a cable leaving the display's W edge to the board's"
                           " FPC connector")
    profile.require("clearance_board", "insert_hole_d", "min_wall")
    c = profile.clearance_board
    o = display.outline
    boss_wall = profile.boss_wall if profile.boss_wall is not None else profile.min_wall
    boss_d = profile.insert_hole_d + 2 * boss_wall

    if s.display_gap < c:
        raise DataConflict(f"display_gap {s.display_gap} is under the clearance {c}")
    z_front = -(display.max_thickness + s.display_gap)  # plate: clear of the display's back
    z_back = z_front - s.plate_t
    standoff_h = s.standoff_h
    z_solder = z_back - standoff_h
    z_comp = z_solder - board.pcb.thickness           # board's component face
    if standoff_h < board.max_height_bottom + c:
        raise DataConflict(f"standoffs {standoff_h:.2f} high, the board's underside needs "
                           f"{board.max_height_bottom + c:.2f}")

    # connector's cable centre on the display cable's centre line
    bw, bh = board.pcb.w, board.pcb.h
    board_y = cab.exit_offset + board.fpc.y - bh
    # E edge towards the E wall; standoffs clear of the front's E wall by a clearance
    ix1 = F.inner[2]
    board_x = min(ix1 - c - bw, ix1 - c - boss_d / 2 - max(h.x for h in board.mount_holes))

    def at(u, v):
        return board_x + u, board_y + bh - v
    standoffs = tuple(at(h.x, h.y) for h in board.mount_holes)

    x0 = min(cl.x0 for cl in F.clamps)
    x1 = max(cl.x1 for cl in F.clamps)
    y0 = min(cl.y0 for cl in F.clamps)
    y1 = max(cl.y1 for cl in F.clamps)
    if board_y < y0 or board_y + board.pcb.h > y1:
        raise DataConflict("the board reaches past the tray's frame")
    z_back_plate = z_back
    band_x0 = board_x - s.band_margin
    # owner, 2026-12-05: the back screws into the tray (the front has no room at the top)
    closures = tuple((x, y) for y in (y0 + s.bar_w / 2, y1 - s.bar_w / 2)
                     for x in (x0 + s.close_in, x1 - s.close_in))
    # the W half's boards, packed from the W side: clear of the closure bosses
    x_next = max(x for x, _ in closures if x < band_x0) + boss_d / 2 + s.part_gap

    amp_p = None
    if amp is not None:
        if amp.mount != "cradle":
            raise DataConflict(f"{amp.name}: the tray holds the amplifier in a cradle")
        ax0 = x_next + c + profile.min_wall
        ay0 = y0 + c + profile.min_wall   # owner, 2026-12-07: down to the tray's lower edge
        z_near = z_back_plate - (amp.max_height_bottom + c)
        amp_p = Placed(ax0, ay0, ax0 + amp.pcb.w, ay0 + amp.pcb.h, z_near,
                       z_near - amp.pcb.thickness)
        x_next = amp_p.x1 + c + profile.min_wall + s.part_gap
        if amp_p.y1 > y1:
            raise DataConflict(f"{amp.name} reaches past the tray's frame")

    pico_p, pico_holes = None, ()
    if pico is not None:
        if len(pico.keep_out) != 1 or pico.keep_out[0].y != 0:
            raise DataConflict(f"{pico.name}: expected one antenna keep-out on its S edge")
        ko = pico.keep_out[0]
        px0 = x_next
        py0 = -(ko.h + c)                 # the keep-out wholly below the display's lower edge
        z_near = z_back_plate - (pico.max_height_top + c)
        pico_p = Placed(px0, py0, px0 + pico.pcb.w, py0 + pico.pcb.h, z_near,
                        z_near - pico.pcb.thickness)
        pico_holes = tuple((px0 + h.x, py0 + h.y, h.d) for h in pico.mount_holes)
        x_next = pico_p.x1 + s.part_gap
        if pico_p.y1 > y1:
            raise DataConflict(f"{pico.name} reaches past the tray's frame")
    if x_next > band_x0:
        raise DataConflict("the boards on the tray's W half do not fit")
    return TrayLayout(
        z_plate=(z_back, z_front), z_board=(z_comp, z_solder), board_x=board_x, board_y=board_y,
        board_w=bw, board_h=bh, outline=(x0, y0, x1, y1),
        standoffs=standoffs, boss_d=boss_d, spacer_z=(F.clamp_z[0], z_front),
        screws=tuple((cl.boss_x, cl.boss_y) for cl in F.clamps),
        fpc_xy=(at(board.fpc.x, board.fpc.y)[0], cab.exit_offset),
        pico=pico_p, pico_holes=pico_holes, amp=amp_p,
        closures=closures, z_close=z_back - s.close_boss_h,
        cable_notch=(F.inner[0] + s.cable_room, cab.exit_offset - cab.width / 2 - c,
                     cab.exit_offset + cab.width / 2 + c))


def tray_shape(T: TrayLayout, F: FrontLayout, insert: HeatSetInsert, profile: PrintProfile,
               s: TraySettings = TraySettings()) -> Part:
    x0, y0, x1, y1 = T.outline
    zb, zf = T.z_plate
    r = min(cl.x1 - cl.x0 for cl in F.clamps) / 2     # corners round the screws, like the clamps
    tray = rounded_slab(x0, y0, x1, y1, zb, zf, r)
    nx1, ny0, ny1 = T.cable_notch
    if nx1 > x0:     # the display cable passes the plate's W edge here
        tray -= box(x0 - 1, ny0, zb - 1, nx1 - x0 + 1, ny1 - ny0, zf - zb + 2)
    for x, y in T.screws:
        tray -= cyl(x, y, zb - 1, profile.screw_clear_d, zf - zb + 2)
    z_solder = T.z_board[1]
    depth = insert.hole_depth or insert.length + profile.insert_extra_depth
    for x, y in T.standoffs:
        tray += cyl(x, y, zb, T.boss_d, z_solder - zb)
        tray -= cyl(x, y, z_solder - 1, profile.insert_hole_d, depth + 1)
    for x, y in T.closures:
        tray += cyl(x, y, zb, T.boss_d, T.z_close - zb)
        tray -= cyl(x, y, T.z_close - 1, profile.insert_hole_d, depth + 1)
    if T.pico is not None:
        tray += _pico_mount(T, profile, s)
    if T.amp is not None:
        tray += _cradle(T.amp, zb, profile, s)
    return tray


def _pico_mount(T: TrayLayout, profile: PrintProfile, s: TraySettings) -> Part:
    """Standoffs with a peg through each hole; the antenna end's two reached by narrow tabs
    from the tray's edge, so the plate stays out of most of the keep-out."""
    p, zb = T.pico, T.z_plate[0]
    y_edge = T.outline[1]
    out = Part()
    for x, y, d in T.pico_holes:
        out += cyl(x, y, zb, s.pico_standoff_d, p.z_near - zb)
        out += cyl(x, y, p.z_near, d - 2 * profile.clearance_fit,
                   -(p.z_near - p.z_far) - s.pico_peg_past)
        if y < y_edge:
            w = s.pico_standoff_d
            out += box(x - w / 2, y, zb, w, y_edge + 1 - y, T.z_plate[1] - zb)
            out += cyl(x, y, zb, w, T.z_plate[1] - zb)
    return out


def _cradle(b: Placed, zb: float, profile: PrintProfile, s: TraySettings) -> Part:
    """Four L-shaped corner pieces round a board, each with a ledge under the board's corner."""
    c, t = profile.clearance_board, profile.min_wall
    z_top = b.z_far - s.cradle_lip
    out = Part()
    for cx, sx in ((b.x0, 1), (b.x1, -1)):
        for cy, sy in ((b.y0, 1), (b.y1, -1)):
            ox, oy = cx - sx * (c + t), cy - sy * (c + t)     # outer corner of the L
            leg = s.cradle_leg + c + t
            out += box(min(ox, ox + sx * leg), min(oy, oy + sy * t), z_top, leg, t, zb - z_top)
            out += box(min(ox, ox + sx * t), min(oy, oy + sy * leg), z_top, t, leg, zb - z_top)
            lx, ly = cx - sx * c, cy - sy * c
            lw = s.cradle_ledge + c
            out += box(min(lx, lx + sx * lw), min(ly, ly + sy * lw), b.z_near, lw, lw,
                       zb - b.z_near)
    return out


def spacer_shape(F: FrontLayout, T: TrayLayout, profile: PrintProfile) -> Part:
    """One spacer, in print orientation: a tube as wide as the clamp, standing on its end."""
    d = min(cl.x1 - cl.x0 for cl in F.clamps)
    h = T.spacer_z[0] - T.spacer_z[1]
    if h <= 0:
        raise DataConflict("the tray plate is not behind the clamps")
    return cyl(0, 0, 0, d, h) - cyl(0, 0, -1, profile.screw_clear_d, h + 2)


def build_tray(board: Board, display: Display, insert: HeatSetInsert, profile: PrintProfile,
               F: FrontLayout, s: TraySettings = TraySettings(),
               pico: Board | None = None, amp: Board | None = None
               ) -> tuple[list[PrintedPart], TrayLayout, dict[str, Part]]:
    T = tray_layout(board, display, insert, profile, F, s, pico, amp)
    tray = tray_shape(T, F, insert, profile, s)
    spacer = spacer_shape(F, T, profile)
    assembled = {"tray": tray,
                 **{f"spacer {i + 1}": spacer.translate((x, y, T.spacer_z[1]))
                    for i, (x, y) in enumerate(T.screws)}}
    parts = [PrintedPart("tray", {"tray": flip_face_down(tray)}),
             PrintedPart("tray_spacer", {"tray_spacer": spacer}, count=len(T.screws))]
    return parts, T, assembled
