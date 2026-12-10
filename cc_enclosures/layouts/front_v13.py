# SPDX-License-Identifier: MIT
"""The front (E2) for the V1.3 set: 7" display, 40 mm speaker, M3 inserts. Prototype: no logo."""
from __future__ import annotations

from .. import checks
from ..features.basic import cyl
from ..features.volumes import display_volume, speaker_volume
from ..parts.display_7in import PART as DISPLAY
from ..parts.insert_m3 import PART as INSERT
from ..parts.speaker_40 import PART as SPEAKER
from ..printed import PrintedPart
from ..profile import PrintProfile
from ..shells.front import FrontSettings, build_front

# rim 14.5 behind the glass: the printed fronts' (display 14 by ruler + clearance 0.5; the
# owner measured the rim 16.9 from the face, 2026-12-09). Fixed here since the display's
# tallest part became 12 (owner, 2026-12-09), so the fronts do not change.
SETTINGS = FrontSettings(logo=False, rim_depth=14.5)


def build(profile: PrintProfile, s: FrontSettings = SETTINGS
          ) -> tuple[list[PrintedPart], list[checks.CheckResult]]:
    parts, L, assembled = build_front(DISPLAY, SPEAKER, INSERT, profile, s)
    results = [checks.fits_printer(p.name, p.combined(), profile, len(p.bodies) > 1)
               for p in parts]
    results += [r for p in parts for r in checks.one_solid(p.name, p.bodies, ("logo", "logo_copper", "logo_light", "logo_blue"))]
    results += [r for p in parts for r in checks.closed_mesh(p.name, p.bodies)]
    others = {"display": display_volume(DISPLAY),
              "speaker": speaker_volume(SPEAKER, *L.speaker)}
    results += checks.no_interference({**assembled, **others})
    for i, cl in enumerate(L.clamps):
        boss = f"clamp boss {i + 1}"
        results.append(checks.boss_wall(boss, L.boss_d, profile))
        path = cyl(cl.boss_x, cl.boss_y, L.clamp_z[0], 3.0, L.boss_z - L.clamp_z[0])
        results.append(checks.screw_path(boss, path, {"display": others["display"]}))
    return parts, results
