# SPDX-License-Identifier: CC-BY-4.0
"""40 mm round speaker, glued: on the front, under the display.

Owner, 2026-12-04: round, 40 outer, 10 deep from the front rim to the back of the magnet; the
magnet is 16 across and stands 6 out of the back of the frame. No mounting holes: glued.
"""
from ..model import Speaker, View

PART = Speaker(
    name="speaker 40 mm",
    source="measured by owner, 2026-12-04",
    view=View.FRONT,
    outer_d=40.0,
    depth=10.0,       # magnet included; the frame itself is 10 - 6 = 4 deep
    magnet_d=16.0,
    mount="glue",
)
