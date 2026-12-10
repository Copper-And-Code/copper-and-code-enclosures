# SPDX-License-Identifier: CC-BY-4.0
"""Panel-mount USB-C socket for power: left side, lower half (owner, 2026-12-03).

The owner gave 14 x 5.5 mm (2026-12-03). The coupon cut it at +0, +0.2 and +0.4 mm per side;
the socket fits well in the +0.2 one (owner, 2026-12-03), so the cutout is 14.4 x 5.9.

Owner, 2026-12-04: held by snap fit, no screws; less than 2 mm stands out of the case; behind
the panel 10 mm of body, 14 mm with the bend of its two wires.
"""
from ..model import PanelPart, View

PART = PanelPart(
    name="USB-C panel socket (power)",
    source="owner, 2026-12-03: 14 x 5.5, cutout +0.2 per side from the print coupon",
    view=View.FRONT,
    kind="usb_c",
    cut_w=14.4,
    cut_h=5.9,
    panel_min=2.0,      # snap fit holds in the 2.0 coupon plate (owner, 2026-12-04)
    panel_max=2.0,
    depth_behind=14.0,  # 10 body + wire bend (owner, 2026-12-04)
    body_w=15.30,       # behind the panel, across the clips (caliper, owner, 2026-12-04)
    body_h=5.30,
    flange_w=15.30,     # front flange, outside the case (caliper, owner, 2026-12-04)
    flange_h=9.30,
)
