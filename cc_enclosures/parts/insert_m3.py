# SPDX-License-Identifier: CC-BY-4.0
"""M3 heat-set insert, brass, knurled: ruthex RX-M3x5.7, item GE-M3X57-001, pack of 100.

Every value is a figure stated on ruthex's drawing on the pack (shown by the owner, 2026-12-03):
outer 4.6, length 5.7, hole 4.0, hole depth min. 6.7, wall around the hole min. 1.6. The 4.0 hole
is also the one the insert fits well in on the print coupon (owner, 2026-12-03).
"""
from ..model import HeatSetInsert, View

PART = HeatSetInsert(
    name="M3 heat-set insert",
    source="ruthex RX-M3x5.7 (GE-M3X57-001) drawing on the pack (owner, 2026-12-03); hole_d also coupon",
    view=View.FRONT,
    thread="M3",
    hole_d=4.0,
    outer_d=4.6,
    length=5.7,
    hole_depth=6.7,    # ruthex: "6.7 mm min", blind or through hole
)
