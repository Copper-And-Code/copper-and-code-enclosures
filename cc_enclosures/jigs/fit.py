# SPDX-License-Identifier: MIT
"""Fit-test jigs (E1.3): quick prints that check a part file against the real part.

- Board jig: a plate the size of the board (plus ``clearance_board`` per side), a standoff under
  each mounting hole with a peg on top. The board drops onto the pegs only if every hole is
  where its part file says. The standoffs lift it clear of its tallest part underneath.
  The display connector's far side is engraved on the plate, to sight through.
- Display jig: a frame under the display's outline, with a standoff and peg under each mounting
  hole, high enough for the parts on the display's back. A notch marks the flat cable's exit.

Everything is placed in the part's own coordinates, seen from its view side, with that side up:
no mirroring. Jig sizes (plate, standoffs, pegs) are jig settings, not part dimensions.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import Align, Box, Cylinder, Part, Pos, Text, extrude

from ..checks import CheckResult
from ..model import Board, DataConflict, Display, Edge, require
from ..printed import PrintedPart
from ..profile import PrintProfile


@dataclass(frozen=True)
class FitSettings:
    plate: float = 1.0        # plate thickness
    standoff_d: float = 5.0   # under each hole: inside the part's edge, wider than the hole
    peg_h: float = 3.0        # peg above the standoff
    frame_w: float = 10.0     # display jig: width of the frame's bars
    mark_w: float = 0.8       # engraved marks
    mark_depth: float = 0.4
    notch: float = 2.0        # display jig: depth of the cable-exit notch
    label_h: float = 4.0
    label_depth: float = 0.6


def _pegs(holes, base_z: float, standoff_h: float, profile: PrintProfile, s: FitSettings) -> Part:
    """Standoffs with a peg on top, one per hole, each peg sized for its own hole."""
    out = Part()
    for h in holes:
        out += Pos(h.x, h.y, base_z) * Cylinder(s.standoff_d / 2, standoff_h,
                                                align=(Align.CENTER, Align.CENTER, Align.MIN))
        out += Pos(h.x, h.y, base_z + standoff_h) * Cylinder(
            peg_d(h.d, profile) / 2, s.peg_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return out


def _label(text: str, x: float, y: float, z: float, s: FitSettings) -> Part:
    """The volume to cut for an engraved label whose top is at ``z``."""
    face = Pos(x, y, z) * Text(text, font_size=s.label_h, align=(Align.MIN, Align.MIN))
    return extrude(face, amount=-s.label_depth)


def _box(x: float, y: float, z: float, w: float, h: float, t: float) -> Part:
    return Pos(x, y, z) * Box(w, h, t, align=(Align.MIN, Align.MIN, Align.MIN))


def board_standoff_h(board: Board, profile: PrintProfile) -> float:
    return board.max_height_bottom + profile.clearance_board


def peg_d(hole_d: float, profile: PrintProfile) -> float:
    return hole_d - 2 * profile.clearance_fit


def build_board_jig(board: Board, profile: PrintProfile, label: str,
                    s: FitSettings = FitSettings()) -> PrintedPart:
    require(board)
    profile.require("clearance_board", "clearance_fit")
    c = profile.clearance_board
    w, h = board.pcb.w, board.pcb.h
    jig = _box(-c, -c, 0, w + 2 * c, h + 2 * c, s.plate)
    jig += _pegs(board.mount_holes, s.plate, board_standoff_h(board, profile), profile, s)
    if board.fpc is not None:
        # far side of the display connector, across its length
        f = board.fpc
        jig -= _box(f.x - s.mark_w / 2, f.y - f.width / 2, s.plate - s.mark_depth,
                    s.mark_w, f.width, s.mark_depth + 1)
    jig -= _label(label, w / 2 - 10, s.label_h, s.plate, s)
    name = f"fit_{_slug(board.name)}"
    return PrintedPart(name, {name: jig})


def build_display_jig(display: Display, profile: PrintProfile, label: str,
                      s: FitSettings = FitSettings()) -> PrintedPart:
    require(display)
    profile.require("clearance_board", "clearance_fit")
    if display.mount != "holes":
        raise DataConflict(f"{display.name}: the peg jig needs mounting holes, "
                           f"and its mount is {display.mount!r}")
    c = profile.clearance_board
    o = display.outline
    back = display.max_thickness - o.thickness   # parts on the back, below the board
    W, H, f = o.w + 2 * c, o.h + 2 * c, s.frame_w
    jig = _box(-c, -c, 0, W, H, s.plate) - _box(-c + f, -c + f, -1, W - 2 * f, H - 2 * f, s.plate + 2)
    jig += _pegs(display.mount_holes, s.plate, back + profile.clearance_board, profile, s)
    cab = display.cable
    # notch on the frame's outer edge where the cable leaves
    if cab.exit_edge in (Edge.W, Edge.E):
        x0 = -c - s.notch if cab.exit_edge == Edge.W else o.w + c - s.notch
        jig -= _box(x0, cab.exit_offset - cab.width / 2, -1, 2 * s.notch, cab.width, s.plate + 2)
    else:
        y0 = -c - s.notch if cab.exit_edge == Edge.S else o.h + c - s.notch
        jig -= _box(cab.exit_offset - cab.width / 2, y0, -1, cab.width, 2 * s.notch, s.plate + 2)
    jig -= _label(label, o.w / 2 - 10, -c + (f - s.label_h) / 2, s.plate, s)
    name = f"fit_{_slug(display.name)}"
    return PrintedPart(name, {name: jig})


def _slug(name: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in name.lower()).strip("_")


def standoffs_inside(subject: str, holes, w: float, h: float,
                     s: FitSettings = FitSettings()) -> CheckResult:
    """Each standoff stays inside the part's outline and is wider than its hole.

    Past the edge it would stick out of the jig; no wider than the hole, the part would have
    no shoulder to rest on.
    """
    worst = min(min(hl.x, hl.y, w - hl.x, h - hl.y) for hl in holes)
    widest = max(hl.d for hl in holes)
    ok = worst >= s.standoff_d / 2 and widest < s.standoff_d
    return CheckResult("jig standoffs", subject, ok,
                       f"nearest hole centre {worst:.2f} from the edge, widest hole {widest:.2f}, "
                       f"standoff d {s.standoff_d:.2f}")


def standoffs_on_frame(subject: str, holes, w: float, h: float, profile: PrintProfile,
                       s: FitSettings = FitSettings()) -> CheckResult:
    """Display jig: each standoff stands wholly on a bar of the frame, not over its opening."""
    reach = s.frame_w - profile.clearance_board   # inner edge of a bar, from the part's edge
    off = [hl for hl in holes
           if min(hl.x, hl.y, w - hl.x, h - hl.y) + s.standoff_d / 2 > reach + 1e-9]
    detail = (f"all on the {s.frame_w:.0f} mm frame" if not off else
              "over the opening: " + ", ".join(f"({hl.x:g}, {hl.y:g})" for hl in off))
    return CheckResult("jig standoffs on frame", subject, not off, detail)
