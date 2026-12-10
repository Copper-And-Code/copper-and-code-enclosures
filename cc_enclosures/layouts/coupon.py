# SPDX-License-Identifier: MIT
"""Build of the print coupon (E0.5) with the owner's insert, button and USB-C socket."""
from __future__ import annotations

from .. import checks
from ..printed import PrintedPart
from ..jigs.coupon import build_coupon
from ..parts.button_panel import PART as BUTTON
from ..parts.insert_m3 import PART as INSERT
from ..parts.usbc_panel_socket import PART as SOCKET
from ..profile import PrintProfile


def build(profile: PrintProfile) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    parts = build_coupon(INSERT, BUTTON, SOCKET, profile)
    results = [checks.fits_printer(p.name, p.combined(), profile, len(p.bodies) > 1) for p in parts]
    results += [r for p in parts for r in checks.one_solid(p.name, p.bodies)]
    results += [r for p in parts for r in checks.closed_mesh(p.name, p.bodies)]
    return parts, results
