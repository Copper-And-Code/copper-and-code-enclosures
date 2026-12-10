# SPDX-License-Identifier: MIT
"""Made-up values for tests only. Never used to build anything that gets printed."""
from cc_enclosures.model import FlatCable, Edge, HeatSetInsert, PanelPart, View
from cc_enclosures.profile import X2D_PLA_START

SRC = "test fixture, not a real part"
INSERT = HeatSetInsert("test insert", SRC, View.FRONT, "M3", hole_d=4.0, hole_depth=5.0,
                       outer_d=4.6, length=4.0)
BUTTON = PanelPart("test button", SRC, View.FRONT, "button", hole_d=12.0, panel_min=1.0,
                   panel_max=4.0, depth_behind=15.0, body_w=14.0, body_h=14.0)
SOCKET = PanelPart("test socket", SRC, View.FRONT, "usb_c", cut_w=9.5, cut_h=3.8, panel_min=1.0,
                   panel_max=3.0, depth_behind=20.0, body_w=12.0, body_h=8.0, screw_pitch=16.0,
                   screw_d=2.5)
CABLE = FlatCable(Edge.W, exit_offset=50.0, width=20.0, free_length=40.0, min_bend_radius=2.0)
PROFILE = X2D_PLA_START.with_(bed_margin=5.0, insert_hole_d=4.0)
