# SPDX-License-Identifier: CC-BY-4.0
"""Panel-mount push button: three, on the right side, upper half (owner, 2026-12-03)."""
from ..model import PanelPart, View

PART = PanelPart(
    name="panel button",
    source="owner, 2026-12-03: 7 mm thread (first coupon), hole 7.1 confirmed on the button coupon",
    view=View.FRONT,
    kind="button",
    hole_d=7.1,         # panel hole, fits well (button coupon, 2026-12-03); thread 7 mm
    depth_behind=15.0,  # how far it reaches inside the box
    panel_min=None,     # thinnest panel the nut still clamps
    panel_max=None,     # thickest panel the thread allows
    body_w=None,        # envelope behind the panel (nut or body, whichever is wider)
    body_h=None,
    flange_w=None,      # visible head on the front
    flange_h=None,
)
