# SPDX-License-Identifier: MIT
"""The V1.3 front with the logo inlay as a second body (3MF, second filament with the AMS)."""
from __future__ import annotations

from .. import checks
from ..printed import PrintedPart
from ..profile import PrintProfile
from ..shells.front import FrontSettings
from . import front_v13


def build(profile: PrintProfile) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    return front_v13.build(profile, FrontSettings(logo=True))
