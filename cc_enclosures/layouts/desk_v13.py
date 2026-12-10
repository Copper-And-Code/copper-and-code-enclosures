# SPDX-License-Identifier: MIT
"""The desk back (E2) for the V1.3 set: the wedge behind the V1.3 front and tray.

Builds the back; the front, the clamps, the tray and its boards are built too, for the checks.
The tilt is a setting (E-D4): ``build(profile, BackSettings(tilt=...))``.
"""
from __future__ import annotations

import math

from .. import checks
from ..features.basic import box, cyl
from ..features.card_reader import reader_body
from ..model import CardReader
from ..model import Edge
from ..parts.sd_extension import PART as READER
from ..parts.usbc_panel_socket import PART as SOCKET
from ..printed import PrintedPart
from ..profile import PrintProfile
from ..shells.back import BackSettings, back_layout, back_shell, on_bed, _up
from . import tray_v13
from ..shells.front import FrontSettings
from .front_v13 import SETTINGS as FRONT

SETTINGS = BackSettings()


def assemble(profile: PrintProfile, s: BackSettings = SETTINGS, front: FrontSettings = FRONT,
             reader: CardReader | None = None):
    """Everything in the front frame: printed parts, part volumes, layouts."""
    from ..shells.front import build_front
    from ..shells.tray import build_tray
    t = tray_v13
    _, F, front_asm = build_front(t.DISPLAY, t.SPEAKER, t.INSERT, profile, front)
    _, T, tray_asm = build_tray(t.BOARD, t.DISPLAY, t.INSERT, profile, F, t.SETTINGS, t.PICO, t.AMP)
    vols = tray_v13.part_volumes(F, T, t.SETTINGS)
    deepest = min(v.bounding_box().min.Z for k, v in vols.items() if k != "display")
    deepest = min(deepest, min(v.bounding_box().min.Z for v in tray_asm.values()))
    B = back_layout(F, T, deepest, profile, s, SOCKET, usb_centres(T), reader)
    back = back_shell(F, B, profile, s, front.corner_r, SOCKET, reader)
    return F, T, B, back, front_asm, tray_asm, vols


def usb_centres(T, board=None) -> tuple[tuple[float, float], ...]:
    """(y, z) of the core board's USB-C on its E edge, in the front frame. The board's component
    side faces -Z, so a port's height over that face goes towards -Z."""
    board = board or tray_v13.BOARD
    out = []
    for p in board.ports:
        if p.kind != "usb_c" or p.edge != Edge.E:
            continue
        _, y = T.at(board.pcb.w, p.offset)
        out.append((y, T.z_board[0] - p.z))
    return tuple(out)


def _wells_on_flat(F, B, profile, s) -> bool:
    """Each USB-C well lies wholly on the flat E wall: behind the joint, before the back face."""
    from ..shells.back import _z_on  # noqa: PLC0415
    up = _up(B.tilt)
    wy, wz = s.usb_well
    A, Bp, C, D = B.poly
    for yc, zc in B.usb:
        for y in (yc - wy / 2, yc + wy / 2):
            z_face = _z_on(Bp, (-up[0], -up[1]), y)      # outer back face at this height
            if zc + wz / 2 > B.z_joint - profile.wall or zc - wz / 2 < z_face + profile.wall:
                return False
            if y * up[0] + (zc - wz / 2) * up[1] < D[0] * up[0] + D[1] * up[1] + profile.wall:
                return False
    return True


def corner_walls(back, F, B, profile) -> checks.CheckResult:
    """The back's wall at its four corners, from the joint to just before the back face."""
    z_lo = max(z for _, z in B.poly[1:3]) + profile.wall      # stay before the back face
    return checks.corner_walls("back", back, F.outer, B.z_joint - 0.5, z_lo, profile.min_wall)


def _forward(p, tilt: float) -> float:
    """World forward (towards the viewer) of a front-frame point (y, z)."""
    t = math.radians(tilt)
    return p[1] * math.cos(t) - p[0] * math.sin(t)


def stands(B, shapes, tilt: float) -> checks.CheckResult:
    """The case stands: the centre of its volume falls over the desk face, not past its ends.

    Uniform density over the parts' volumes: an approximation (glass and metal weigh more).
    """
    vol = sum(v.volume for v in shapes.values())
    cy = sum(v.volume * v.center().Y for v in shapes.values()) / vol
    cz = sum(v.volume * v.center().Z for v in shapes.values()) / vol
    A, Bp, C, D = B.poly
    f_com, f_front, f_back = _forward((cy, cz), tilt), _forward(D, tilt), _forward(C, tilt)
    margin = min(f_front - f_com, f_com - f_back)
    return checks.CheckResult("stands on the desk", f"tilt {tilt:g}", margin > 10,
                              f"centre {f_front - f_com:.0f} mm behind the front edge, "
                              f"{f_com - f_back:.0f} before the back edge (approx.)")


def build(profile: PrintProfile, s: BackSettings = SETTINGS, front: FrontSettings = FRONT,
          reader: CardReader | None = None
          ) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    F, T, B, back, front_asm, tray_asm, vols = assemble(profile, s, front, reader)
    part = PrintedPart("desk_back", {"desk_back": on_bed(back, s.tilt)})
    results = [checks.fits_printer(part.name, part.combined(), profile)]
    results += checks.one_solid(part.name, part.bodies)
    results += checks.closed_mesh(part.name, part.bodies)
    heads = {f"tray screw head {i + 1}": cyl(x, y, B.z_heads, s.head_d, s.head_h)
             for i, (x, y) in enumerate(B.heads)}
    shapes = {"back": back, **{k: v for k, v in front_asm.items() if not k.startswith("logo")},
              **tray_asm, **vols, **heads}
    results += [r for r in checks.no_interference(shapes) if "back" in r.subject]
    # power socket: its body and wires behind the wall
    yc, zc = B.socket
    w = profile.wall
    behind = box(F.outer[0] + w, yc - SOCKET.body_h / 2, zc - SOCKET.body_w / 2,
                 SOCKET.depth_behind, SOCKET.body_h, SOCKET.body_w)
    results.append(checks.panel_depth(SOCKET.name, behind,
                                      {k: v for k, v in shapes.items() if k != "back"}))
    results.append(checks.CheckResult(
        "flange on the wall", SOCKET.name,
        _flange_on_flat(F, B, SOCKET, profile),
        f"{SOCKET.flange_w} x {SOCKET.flange_h} at y {yc:g}, z {zc:g}"))
    if B.usb:
        results.append(checks.CheckResult(
            "USB-C wells on the wall", "core board", _wells_on_flat(F, B, profile, s),
            ", ".join(f"y {y:.1f}, z {z:.1f}" for y, z in B.usb)
            + f": {s.usb_well[0]:g} x {s.usb_well[1]:g}"))
    for i, (x, y) in enumerate(B.wells):
        path = cyl(x, y, B.z_well_floor, 3.0, -30)
        results.append(checks.screw_path(f"back screw {i + 1}", path,
                                         {k: v for k, v in vols.items()}))
    results.append(stands(B, {k: v for k, v in shapes.items() if k not in heads}, s.tilt))
    # fails on the printed back (inner corners r 1, kept by the owner, 2026-12-07); passes on
    # the final one (desk_v13_logo: taller front, concentric corners)
    results.append(corner_walls(back, F, B, profile))
    if reader is not None and B.sd is not None:
        from ..shells.back import _prism  # noqa: PLC0415
        from ..features.basic import rounded_slab  # noqa: PLC0415
        x0, y0, x1, y1 = F.outer
        lo = min(z for _, z in B.poly) - 5
        case = (rounded_slab(x0, y0, x1, y1, lo, B.z_joint, front.corner_r)
                & _prism(B.poly, x0 - 1, x1 + 1))       # the back's outer solid
        others = {k: v for k, v in shapes.items() if k != "back"}
        others["power socket"] = behind
        results += sd_checks(reader, B.sd, back, others, case,
                             (y0 + front.corner_r, y1 - front.corner_r), B.z_joint - w, profile)
    return [part], results


def sd_checks(reader: CardReader, P, back, others: dict, case, flat_y: tuple[float, float],
              z_hi: float, profile: PrintProfile) -> list[checks.CheckResult]:
    """The SD reader (owner, 2026-12-09): its hole on the flat W wall, the reader inside the
    case and free of everything, resting in its channel against the stop."""
    from ..features.card_reader import reader_hole  # noqa: PLC0415
    body = reader_body(reader, P)
    inside = body & box(P.x_out + P.wall, -1000, -1000, 1000, 2000, 2000)
    hb = reader_hole(reader, P, profile).bounding_box()
    out = [checks.CheckResult(
        "SD hole on the wall", reader.name,
        hb.min.Y >= flat_y[0] - 1e-6 and hb.max.Y <= flat_y[1] + 1e-6 and hb.max.Z <= z_hi,
        f"{hb.size.Y:.1f} x {hb.size.Z:.1f} at y {P.yc:.1f}, z {P.zc:.1f}; flat wall y "
        f"{flat_y[0]:.1f} to {flat_y[1]:.1f}, joint side z {z_hi:.1f}")]
    out.append(checks.free_volume("SD reader", reader.name, body, {"back": back, **others}))
    spill = (inside - case).volume if (inside - case).solids() else 0.0
    out.append(checks.CheckResult("SD reader inside", reader.name, spill < checks.TOL_VOLUME,
                                  f"{spill:.3f} mm3 outside the case"))
    bb = body.bounding_box()
    c = profile.clearance_fit
    stop = box(bb.max.X + c, P.yc - reader.body_w / 2, P.zc - reader.body_h / 2, 1.0,
               reader.body_w, reader.body_h)
    held = (back & stop).volume
    # the cable where it leaves the reader, and the plug threaded the same way, through the
    # stop's window
    from ..features.card_reader import cable_exit  # noqa: PLC0415
    cy, cz = cable_exit(reader, P)
    x_rd = bb.max.X
    path = (box(x_rd, cy - reader.cable_w / 2, cz - reader.cable_t / 2, 10, reader.cable_w,
                reader.cable_t)
            + box(x_rd, cy - reader.plug_w / 2, cz - reader.plug_t / 2, 10, reader.plug_w,
                  reader.plug_t))
    out.append(checks.free_volume("SD cable through the stop", reader.name, path,
                                  {"back": back}))
    out.append(checks.CheckResult("SD reader stop", reader.name, held > 1.0,
                                  f"stop {held:.1f} mm3 in the first mm past the reader; stands "
                                  f"{reader.stand_out:g} out of the wall"))
    return out


def _flange_on_flat(F, B, socket, profile) -> bool:
    """The socket's flange lies wholly on the flat W wall: inside the joint and the profile."""
    yc, zc = B.socket
    y0, y1 = yc - socket.flange_h / 2, yc + socket.flange_h / 2
    z0, z1 = zc - socket.flange_w / 2, zc + socket.flange_w / 2
    from ..shells.back import _z_on  # noqa: PLC0415
    A, Bp, C, D = B.poly
    up = _up(B.tilt)
    if z1 > B.z_joint - profile.wall or y0 < F.outer[1] + 8 or y1 > F.outer[3] - 8:
        return False
    # every corner above the desk face and in front of the back face
    for y in (y0, y1):
        for z in (z0, z1):
            if _forward((y, z), B.tilt) < _forward(C, B.tilt) + 2:
                return False
            if y * up[0] + z * up[1] < D[0] * up[0] + D[1] * up[1] + profile.wall + 2:
                return False
    return True
