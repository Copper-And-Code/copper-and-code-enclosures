# SPDX-License-Identifier: MIT
"""Reprint of the coupon's button column only, after the button hole changed (2026-12-03)."""
from __future__ import annotations

from .. import checks
from ..jigs.coupon import CouponSettings, build_coupon
from ..parts.button_panel import PART as BUTTON
from ..parts.insert_m3 import PART as INSERT
from ..parts.usbc_panel_socket import PART as SOCKET
from ..printed import PrintedPart
from ..profile import PrintProfile


def build(profile: PrintProfile) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    parts = build_coupon(INSERT, BUTTON, SOCKET, profile,
                         CouponSettings(columns="B", name="coupon_button"))
    results = [checks.fits_printer(p.name, p.combined(), profile) for p in parts]
    results += [r for p in parts for r in checks.one_solid(p.name, p.bodies)]
    results += [r for p in parts for r in checks.closed_mesh(p.name, p.bodies)]
    return parts, results
