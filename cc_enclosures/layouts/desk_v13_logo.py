# SPDX-License-Identifier: MIT
"""The final desk case for the V1.3 set (owner, 2026-12-08): the wedge back, the front with the
three-colour logo.

The front is the wall case's (``wall_v13_logo``): top wall 2 mm higher, inner corners concentric
with the outer ones, the logo by the grille. The back is the desk wedge with concentric inner
corners too, so every corner keeps its wall, and the SD extension's reader
through its W wall (owner, 2026-12-09). The tray is ``tray_v13``, unchanged.
"""
from __future__ import annotations

import dataclasses

from .. import checks
from ..printed import PrintedPart
from ..profile import PrintProfile
from . import desk_v13, front_v13
from .wall_v13_logo import FRONT

BACK = dataclasses.replace(desk_v13.SETTINGS, inner_corner_r=FRONT.inner_corner_r)


def build(profile: PrintProfile) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    front_parts, front_results = front_v13.build(profile, FRONT)
    back_parts, back_results = desk_v13.build(profile, BACK, FRONT, desk_v13.READER)
    return front_parts + back_parts, front_results + back_results
