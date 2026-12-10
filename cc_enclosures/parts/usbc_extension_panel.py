# SPDX-License-Identifier: CC-BY-4.0
"""Panel-mount end of the 5 cm USB-C extensions: two, one above the other, ears vertical,
right side, lower half.

A female USB-C in a front body, with two screw ears. The only number so far is the screw
pitch, printed as a figure on the seller's drawing (``pictures/Type-c_panel.png``, kept local);
it is the seller's stated value, not a reading of the picture. To confirm with a caliper.
"""
from ..model import PanelPart, View

PART = PanelPart(
    name="USB-C extension, panel end",
    source="seller drawing, stated figure 29.5 mm screw pitch (owner, 2026-12-03); rest to measure",
    view=View.FRONT,
    kind="usb_c",
    cut_w=None,         # panel cutout for the front body
    cut_h=None,
    panel_min=None,
    panel_max=None,     # longest screw / ears: thickest panel
    depth_behind=None,  # body + 5 cm cable bend behind the panel
    body_w=None,
    body_h=None,
    flange_w=None,      # the ears, end to end
    flange_h=None,
    screw_pitch=29.5,   # seller's figure, centre to centre of the two ear holes
    # seller's drawing also states "2.8 mm - 3 mm", read by the owner as the ear hole
    # (2026-12-03); the screw size is not stated, so screw_d stays unknown.
    screw_d=None,
)
