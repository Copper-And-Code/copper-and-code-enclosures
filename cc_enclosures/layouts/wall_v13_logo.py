# SPDX-License-Identifier: MIT
"""The wall case with the three-colour logo inlay on the front (owner, 2026-12-08): front, logo
in copper, light copper and blue (four bodies in one 3MF, a filament each with the AMS), flat
back. The face shows the front's own colour where the logo is dark (black, owner). The logo's
chip sits at the grille's height, as far from the right edge as the grille from the left one.
Between the grille and the logo, "COPPER & CODE" in the same three colours (owner, 2026-12-09):
each word joins the logo's body of its colour, so the 3MF keeps four bodies."""
from __future__ import annotations

import dataclasses

from .. import checks
from ..printed import PrintedPart
from ..profile import PrintProfile
from . import wall_v13

FRONT = dataclasses.replace(wall_v13.FRONT, logo=True, logo_colours=True, logo_by_grille=True,
                            wordmark=True)


def build(profile: PrintProfile) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    return wall_v13.build(profile, wall_v13.SETTINGS, FRONT)
