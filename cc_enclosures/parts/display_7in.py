# SPDX-License-Identifier: CC-BY-4.0
"""7" RGB display, back board "Display_V2", marking DEV190806035, seen from the front.

Glass in front of a back board that is wider than the glass: an ear on the W and the E side,
each with two mounting holes (8 in all). The white flat cable (a standard FFC, plugged into the
back board's CN1) leaves on the W side, seen from the front. Seller pictures in ``pictures/``
(git-ignored) show the layout; no value comes from them.

Measured by the owner with a ruler, 2026-12-04, to the millimetre: back board 177 x 100;
aluminium body (backlight and panel) 165 x 100, full height of the board, so the ears are only on
the W and E sides; 7.8 from the glass face to the back of the board, 14 to the tallest part on
the back. The glass sits on the body, flush on the W side and about 1 mm smaller on the N, E and
S sides (owner, approximate).
"""
from ..model import Display, Edge, FlatCable, Hole, Outline, Rect, View

_W, _H = 177.0, 100.0
_BODY_X = 6.0     # ears: 6 on the W side and 6 on the E side, caliper (owner, 2026-12-04)
_HOLE_D = 3.0
_HOLE_IN = 1.5 + _HOLE_D / 2   # corner holes: 1.5 from the side and end edges to the hole
_PAIR = 13.22 - _HOLE_D  # each pair: 13.22 over the far sides, all four, caliper (owner, 2026-12-04);
                        # was 9, the first fit jig showed the inner pegs too close
_GLASS_IN = 1.0   # glass inset from the body on N, E, S, "about 1 mm" (owner)

PART = Display(
    name="7in display Display_V2",
    source="measured by owner, ruler, 2026-12-04, to the mm",
    view=View.FRONT,
    outline=Outline(w=_W, h=_H, thickness=7.8, corner_r=None),
    body=Rect(x=_BODY_X, y=0.0, w=165.0, h=100.0),
    glass=Rect(x=_BODY_X, y=_GLASS_IN, w=165.0 - _GLASS_IN, h=100.0 - 2 * _GLASS_IN),
    # tallest part on the back, under the tray: 12 from the glass (owner, caliper, 2026-12-09;
    # was 14 by ruler, 2026-12-04).
    max_thickness=12.0,
    # lit area 155 x 86, 4 from the body's W edge and 9 from its S edge (owner, 2026-12-04)
    active=Rect(x=_BODY_X + 4.0, y=9.0, w=155.0, h=86.0),
    mount="holes",
    # white FFC, 40 contacts, 21 wide; S edge to its far side 61, so centre 61 - 21 / 2;
    # 135 past the board's W edge to the end of the contacts. Replaceable with a longer one.
    cable=FlatCable(exit_edge=Edge.W, exit_offset=61.0 - 21.0 / 2, width=21.0, free_length=135.0,
                    min_bend_radius=3.0,   # no datasheet: owner's design choice, 2026-12-04
                    # owner, 2026-12-04, approximate: about 0.2 thick; it turns back at the W
                    # edge. Rise: the owner's estimate was ~20 behind the display's board
                    # (2026-12-04); assembled with the tray on the clamps, the core board's
                    # component face measured about 14.4 behind it, the cable not under
                    # tension (owner, 2026-12-09, approximate).
                    thickness=0.2, min_rise=14.0),
    # four per ear, in two pairs at the corners, all on the ear's centre line
    mount_holes=[Hole(x, y, _HOLE_D)
                 for x in (_HOLE_IN, _W - _HOLE_IN)
                 for y in (_HOLE_IN, _HOLE_IN + _PAIR, _H - _HOLE_IN - _PAIR, _H - _HOLE_IN)],
)
