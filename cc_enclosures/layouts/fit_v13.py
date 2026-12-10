# SPDX-License-Identifier: MIT
"""Fit-test jigs (E1.3) for the V1.3 set: the STM32H7_CORE V1.3 and the 7" display."""
from __future__ import annotations

from .. import checks
from ..jigs.fit import (build_board_jig, build_display_jig, standoffs_inside,
                        standoffs_on_frame)
from ..parts.display_7in import PART as DISPLAY
from ..parts.stm32h7_core_v13 import PART as BOARD
from ..printed import PrintedPart
from ..profile import PrintProfile


def build(profile: PrintProfile) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    parts = [build_board_jig(BOARD, profile, "V1.3"),
             build_display_jig(DISPLAY, profile, "7in")]
    results = [checks.fits_printer(p.name, p.combined(), profile) for p in parts]
    results += [r for p in parts for r in checks.one_solid(p.name, p.bodies)]
    results += [r for p in parts for r in checks.closed_mesh(p.name, p.bodies)]
    o = DISPLAY.outline
    results += [standoffs_inside(BOARD.name, BOARD.mount_holes, BOARD.pcb.w, BOARD.pcb.h),
                standoffs_inside(DISPLAY.name, DISPLAY.mount_holes, o.w, o.h),
                standoffs_on_frame(DISPLAY.name, DISPLAY.mount_holes, o.w, o.h, profile)]
    return parts, results
