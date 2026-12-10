# SPDX-License-Identifier: MIT
"""Marking jig for the USB-C opening, cut by hand into the printed V1.3 desk back (owner,
2026-12-07). The back is built too, only for the checks."""
from __future__ import annotations

import dataclasses

from .. import checks
from ..features.basic import box
from ..jigs.usb_cut import UsbJigSettings, on_bed, usb_jig
from ..printed import PrintedPart
from ..profile import PrintProfile
from . import desk_v13

SETTINGS = UsbJigSettings()


def build(profile: PrintProfile, s: UsbJigSettings = SETTINGS
          ) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    F, T, B, back, *_ = desk_v13.assemble(profile)
    sb = desk_v13.SETTINGS
    jig = usb_jig(F, B, sb, 2 * profile.clearance_fit, s)
    part = PrintedPart("usb_cut_jig", {"usb_cut_jig": on_bed(jig)})
    results = [checks.fits_printer(part.name, part.combined(), profile)]
    results += checks.one_solid(part.name, part.bodies)
    results += checks.closed_mesh(part.name, part.bodies)
    # on the printed back (no opening in it): touching only
    from ..shells.back import back_shell
    printed = back_shell(F, dataclasses.replace(B, usb=()), profile, sb,
                         desk_v13.FRONT.corner_r, desk_v13.SOCKET)
    results += checks.no_interference({"printed back": printed, "jig": jig})
    # the window is the opening, and the opening is where the back's build cuts it
    cut = printed - back
    cb = cut.bounding_box()
    probe = box(cb.min.X - 5, cb.min.Y + 0.05, cb.min.Z + 0.05, 20, cb.size.Y - 0.1,
                cb.size.Z - 0.1)
    free = (jig & probe).volume < 1e-6
    results.append(checks.CheckResult(
        "window on the opening", "usb_cut_jig", free,
        f"opening y {cb.min.Y:.2f}..{cb.max.Y:.2f}, z {cb.min.Z:.2f}..{cb.max.Z:.2f}"))
    return [part], results
