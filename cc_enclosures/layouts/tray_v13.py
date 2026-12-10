# SPDX-License-Identifier: MIT
"""The tray (E2) for the V1.3 set: STM32H7_CORE V1.3 behind the 7" display, on the V1.3 front,
with the Pico W and the LM386 amplifier on its W half (owner, 2026-12-07).

Builds the tray and its spacers; the front and its clamps are built too, only for the checks.
"""
from __future__ import annotations

from .. import checks
from ..features.basic import box, cyl
from ..features.volumes import (board_volume_back, display_volume, placed_board_volume,
                                speaker_volume)
from ..parts.amp_lm386 import PART as AMP
from ..parts.display_7in import PART as DISPLAY
from ..parts.insert_m3 import PART as INSERT
from ..parts.pico_w import PART as PICO
from ..parts.speaker_40 import PART as SPEAKER
from ..parts.stm32h7_core_v13 import PART as BOARD
from ..printed import PrintedPart
from ..profile import PrintProfile
from ..shells.front import build_front
from ..shells.tray import TraySettings, build_tray
from .front_v13 import SETTINGS as FRONT

SETTINGS = TraySettings()


def cable_path(T, F) -> dict:
    """Room the display cable takes behind the plate: from the W wall straight across to the
    board's edge, at any height the connector's mouth may have (up to the board's tallest part
    over its component face)."""
    cab = DISPLAY.cable
    z0 = T.z_board[0] - BOARD.max_height_top
    x0 = 0.0                                          # the display's W edge
    return {"display cable": box(x0, cab.exit_offset - cab.width / 2, z0, T.board_x - x0,
                                 cab.width, BOARD.max_height_top)}


def cable_checks(T, F, profile) -> list[checks.CheckResult]:
    """The display cable: through the gap at the W wall and the tray's notch, straight back to
    the connector's depth, then straight across into it (owner, 2026-12-07)."""
    cab = DISPLAY.cable
    gap = 0.0 - F.inner[0]            # display's W edge to the front's W wall
    out = [checks.CheckResult("cable gap", "display cable at the W wall", gap >= cab.thickness,
                              f"{gap:.2f} mm for a {cab.thickness:.2f} mm cable")]
    rise = -DISPLAY.outline.thickness - T.z_board[0]
    run = T.fpc_xy[0] - 0.0
    need = rise + run
    out.append(checks.CheckResult(
        "cable length", "display cable",
        need <= cab.free_length and rise >= cab.min_rise - 1e-9,
        f"rise {rise:.1f} (min {cab.min_rise:.1f}), run {run:.1f}: about {need:.0f} of "
        f"{cab.free_length:.0f}, {cab.free_length - need:.0f} spare"))
    return out


def part_volumes(F, T, s: TraySettings = SETTINGS) -> dict:
    """The room the bought parts take, in the front frame."""
    clear = [(h.x, h.y, T.boss_d) for h in BOARD.mount_holes]
    out = {"display": display_volume(DISPLAY),
           "speaker": speaker_volume(SPEAKER, *F.speaker),
           "board": board_volume_back(BOARD, T.board_x, T.board_y, T.z_board[0], T.at, clear),
           **cable_path(T, F)}
    p, a = T.pico, T.amp
    out["pico"] = placed_board_volume(
        p.x0, p.y0, p.x1, p.y1, p.z_near, p.z_far, PICO.max_height_top, PICO.max_height_bottom,
        holes=T.pico_holes, near_circles=[(x, y, s.pico_standoff_d) for x, y, _ in T.pico_holes])
    lw = s.cradle_ledge
    out["amplifier"] = placed_board_volume(
        a.x0, a.y0, a.x1, a.y1, a.z_near, a.z_far, AMP.max_height_bottom, AMP.max_height_top,
        near_squares=[(x, y, x + lw, y + lw) for x in (a.x0, a.x1 - lw) for y in (a.y0, a.y1 - lw)])
    return out


def build(profile: PrintProfile, s: TraySettings = SETTINGS
          ) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    _, F, front_asm = build_front(DISPLAY, SPEAKER, INSERT, profile, FRONT)
    parts, T, tray_asm = build_tray(BOARD, DISPLAY, INSERT, profile, F, s, PICO, AMP)
    results = [checks.fits_printer(p.name, p.combined(), profile, False) for p in parts]
    results += [r for p in parts for r in checks.one_solid(p.name, p.bodies)]
    results += [r for p in parts for r in checks.closed_mesh(p.name, p.bodies)]

    others = part_volumes(F, T, s)
    p = T.pico
    results += checks.no_interference({**front_asm, **tray_asm, **others})

    x0, y0, x1, y1 = T.outline
    ix0, iy0, ix1, iy1 = F.inner
    c = profile.clearance_board
    worst = min(x0 - ix0, y0 - iy0, ix1 - x1, iy1 - y1)
    results.append(checks.CheckResult("tray inside the walls", "tray", worst >= c - 1e-9,
                                      f"nearest wall {worst:.2f} mm, need {c:.2f}"))
    for i, (x, y) in enumerate(T.standoffs):
        results.append(checks.boss_wall(f"board standoff {i + 1}", T.boss_d, profile))
    for i, (x, y) in enumerate(T.screws):
        path = cyl(x, y, T.z_plate[0], 3.0, F.boss_z - T.z_plate[0])
        results.append(checks.screw_path(f"tray screw {i + 1}", path,
                                         {"display": others["display"], "board": others["board"]}))
    results += cable_checks(T, F, profile)

    # R7: the antenna's keep-out, through the whole depth, holds no metal
    ko = PICO.keep_out[0]
    keep = box(p.x0 + ko.x, p.y0 + ko.y, -60, ko.w, ko.h, 60 + F.z_face)
    metal = {"display": others["display"], "board": others["board"],
             "speaker": others["speaker"],      # frame and magnet
             "amplifier": others["amplifier"],
             **{f"clamp insert {i + 1}": cyl(cl.boss_x, cl.boss_y, F.boss_z, INSERT.outer_d,
                                             INSERT.length) for i, cl in enumerate(F.clamps)},
             **{f"board insert {i + 1}": cyl(x, y, T.z_board[1], INSERT.outer_d, INSERT.length)
                for i, (x, y) in enumerate(T.standoffs)}}
    results.append(checks.antenna_keep_out("Pico W", keep, metal))
    return parts, results
