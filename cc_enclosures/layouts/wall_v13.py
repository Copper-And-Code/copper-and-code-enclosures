# SPDX-License-Identifier: MIT
"""The wall case for the V1.3 set (owner, 2026-12-07): a flat back, to hang on a wall.

Prints a new front and a flat back; the tray is the V1.3 one (``tray_v13``), unchanged. The
front's top wall moves up 2 mm and its inner corners become concentric with the outer ones,
so the back's walls keep their thickness at all four corners and the tray
screws' heads clear the top corners. The SD extension's reader goes through
the W wall, low, on the back face (owner, 2026-12-09).
"""
from __future__ import annotations

import dataclasses

from .. import checks
from ..features.basic import box, cyl
from ..features.card_reader import reader_body
from ..parts.sd_extension import PART as READER
from ..parts.usbc_panel_socket import PART as SOCKET
from ..printed import PrintedPart
from ..profile import PrintProfile
from ..shells.front import FrontSettings
from ..shells.wall import WallSettings, on_bed, wall_layout, wall_shell
from . import front_v13, tray_v13
from .desk_v13 import sd_checks, usb_centres

SETTINGS = WallSettings()
FRONT = dataclasses.replace(front_v13.SETTINGS, top_room=2.0,
                            inner_corner_r=FrontSettings().corner_r - 2.0)   # 8 - wall 2


def assemble(profile: PrintProfile, s: WallSettings = SETTINGS, front: FrontSettings = FRONT):
    """Everything in the front frame: printed parts, part volumes, layouts."""
    from ..shells.front import build_front
    from ..shells.tray import build_tray
    t = tray_v13
    parts, F, front_asm = build_front(t.DISPLAY, t.SPEAKER, t.INSERT, profile, front)
    _, T, tray_asm = build_tray(t.BOARD, t.DISPLAY, t.INSERT, profile, F, t.SETTINGS, t.PICO, t.AMP)
    vols = tray_v13.part_volumes(F, T, t.SETTINGS)
    deepest = min(v.bounding_box().min.Z for k, v in vols.items() if k != "display")
    deepest = min(deepest, min(v.bounding_box().min.Z for v in tray_asm.values()))
    K = wall_layout(F, T, deepest, profile, s, SOCKET, FRONT.corner_r, FRONT.inner_corner_r,
                    usb_centres(T), READER)
    back = wall_shell(F, K, profile, s, FRONT.corner_r, SOCKET, READER)
    return parts, F, T, K, back, front_asm, tray_asm, vols


def build(profile: PrintProfile, s: WallSettings = SETTINGS, front: FrontSettings = FRONT
          ) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    front_parts, front_results = front_v13.build(profile, front)
    _, F, T, K, back, front_asm, tray_asm, vols = assemble(profile, s, front)
    part = PrintedPart("wall_back", {"wall_back": on_bed(back)})
    results = list(front_results)
    results += [checks.fits_printer(part.name, part.combined(), profile)]
    results += checks.one_solid(part.name, part.bodies)
    results += checks.closed_mesh(part.name, part.bodies)
    w, c = profile.wall, profile.clearance_board

    heads = {f"tray screw head {i + 1}": cyl(x, y, K.z_heads, s.head_d, s.head_h)
             for i, (x, y) in enumerate(K.heads)}
    shapes = {"back": back, **{k: v for k, v in front_asm.items() if not k.startswith("logo")},
              **tray_asm, **vols, **heads}
    results += [r for r in checks.no_interference(shapes) if "back" in r.subject]

    # power socket in the bottom wall: body and wires going up behind the wall
    x0, y0, x1, y1 = F.outer
    sx, sz = K.socket
    behind = box(sx - SOCKET.body_w / 2, y0 + w, sz - SOCKET.body_h / 2,
                 SOCKET.body_w, SOCKET.depth_behind, SOCKET.body_h)
    results.append(checks.panel_depth(SOCKET.name, behind,
                                      {k: v for k, v in shapes.items()}))
    fl = (sx - SOCKET.flange_w / 2, sx + SOCKET.flange_w / 2,
          sz - SOCKET.flange_h / 2, sz + SOCKET.flange_h / 2)
    flat = (fl[0] >= x0 + FRONT.corner_r and fl[1] <= x1 - FRONT.corner_r
            and fl[2] >= K.z_face and fl[3] <= K.z_joint)
    results.append(checks.CheckResult(
        "flange on the wall", SOCKET.name, flat,
        f"{SOCKET.flange_w} x {SOCKET.flange_h} at x {sx:g}, z {sz:g} (bottom wall)"))

    # USB-C wells: wholly on the E wall, a wall short of the joint and of the back face
    wy, wz = s.usb_well
    on = all(zc + wz / 2 <= K.z_joint - w and zc - wz / 2 >= K.z_face + w
             and yc - wy / 2 >= y0 + FRONT.corner_r and yc + wy / 2 <= y1 - FRONT.corner_r
             for yc, zc in K.usb)
    results.append(checks.CheckResult(
        "USB-C wells on the wall", "core board", on and bool(K.usb),
        ", ".join(f"y {y:.1f}, z {z:.1f}" for y, z in K.usb) + f": {wy:g} x {wz:g}"))

    for i, (x, y) in enumerate(K.wells):
        path = cyl(x, y, K.z_well_floor, 3.0, K.z_face - K.z_well_floor)
        results.append(checks.screw_path(f"back screw {i + 1}", path, dict(vols)))

    # wall screws: the head goes in through the entry hole and down the pocket, the shank
    # down the slot; nothing of the back in the way (head and shank at both ends)
    for i, (x, y) in enumerate(K.keyholes):
        travel = None
        for yy in (y, y + s.slot_len):
            hd = cyl(x, yy, K.z_face + w + 0.05, s.hang_head_d, s.hang_head_k)
            sh = cyl(x, yy, K.z_face - 2, s.hang_shank_d, w + 2.1)
            travel = hd + sh if travel is None else travel + hd + sh
        results.append(checks.free_volume("keyhole", f"wall screw {i + 1}", travel,
                                          {"back": back}))
    results.append(hangs(K, s, {k: v for k, v in shapes.items() if k not in heads}))

    results.append(checks.corner_walls("back", back, F.outer, K.z_joint - 0.5,
                                       K.z_face + w + 0.5, profile.min_wall))
    front = front_asm["front"]
    results.append(checks.corner_walls("front", front, F.outer, -0.5, F.z_back + 0.5,
                                       profile.min_wall))

    # R7: the socket and the wall screws stay out of the Pico W's antenna keep-out
    p, ko = T.pico, tray_v13.PICO.keep_out[0]
    keep = box(p.x0 + ko.x, p.y0 + ko.y, -60, ko.w, ko.h, 60 + F.z_face)
    metal = {"power socket": behind,
             **{f"wall screw {i + 1}": cyl(x, y + s.slot_len, K.z_face - 5, s.hang_head_d, 10)
                for i, (x, y) in enumerate(K.keyholes)}}
    results.append(checks.antenna_keep_out("Pico W", keep, metal))

    # the SD reader: W wall, low, on the back face (owner, 2026-12-09)
    from ..features.basic import rounded_slab  # noqa: PLC0415
    case = rounded_slab(x0, y0, x1, y1, K.z_face, K.z_joint, FRONT.corner_r)
    others = {k: v for k, v in shapes.items() if k != "back"}
    others["power socket"] = behind
    results += sd_checks(READER, K.sd, back, others, case,
                         (y0 + FRONT.corner_r, y1 - FRONT.corner_r), K.z_joint - w, profile)
    results.append(checks.antenna_keep_out("Pico W", keep, {"SD reader": reader_body(READER, K.sd)}))
    return front_parts + [part], results


def hangs(K, s: WallSettings, shapes: dict) -> checks.CheckResult:
    """The case hangs level: the centre of its volume between the two screws, below them.
    Uniform density over the parts' volumes: an approximation (glass and metal weigh more)."""
    vol = sum(v.volume for v in shapes.values())
    cx = sum(v.volume * v.center().X for v in shapes.values()) / vol
    cy = sum(v.volume * v.center().Y for v in shapes.values()) / vol
    (xa, ya), (xb, _) = K.keyholes
    hang = ya + s.slot_len                      # the shanks at the slots' ends
    ok = xa < cx < xb and cy < hang
    return checks.CheckResult("hangs level", "wall screws", ok,
                              f"centre at x {cx:.0f} (screws {xa:g}, {xb:g}), "
                              f"{hang - cy:.0f} mm below them (approx.)")
