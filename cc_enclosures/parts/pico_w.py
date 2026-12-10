# SPDX-License-Identifier: CC-BY-4.0
"""Raspberry Pi Pico W (original), seen from the component side, micro USB on the N edge.

Source: Raspberry Pi Pico W datasheet, Figure 3 "The dimensions of the Pico W" and the text above
it (figure kept locally as ``pictures/RP2040_W_mechanical.png``, git-ignored). Stated there:

- single-sided PCB 51 x 21 x 1 mm;
- four mounting holes, 2.1 mm (+-0.05);
- holes 11.4 mm apart across the board, centred, and 2 mm from the short edges;
- the micro USB overhangs the top edge by 1.3 mm (typ.); it is not reached from outside (plan);
- the antenna is on the bottom edge, and "no material should intrude into this space".

Hole x = (21 - 11.4) / 2 = 4.8 from each long edge; y = 2 and 51 - 2 = 49.

Not in the figure; the owner's readings, approximate, instrument not stated (2026-12-04):

- tallest part on the component side: the micro USB, about 3 mm;
- header pins below the board, about 8 mm;
- antenna area: the end opposite the micro USB, about 15 mm deep, full width.
"""
from ..model import Board, Hole, Outline, Rect, View

_W, _H = 21.0, 51.0
_HOLE_D = 2.1
_ACROSS = 11.4   # centre distance across the board
_FROM_END = 2.0  # hole centre from the short edges

_X0 = (_W - _ACROSS) / 2
PART = Board(
    name="Raspberry Pi Pico W",
    source="Raspberry Pi Pico W datasheet, Figure 3 (owner, 2026-12-04); heights and antenna: owner, approx.",
    view=View.COMPONENT,
    pcb=Outline(w=_W, h=_H, thickness=1.0, corner_r=None),  # corner radius not stated
    mount_holes=[
        Hole(_X0, _FROM_END, _HOLE_D),
        Hole(_X0 + _ACROSS, _FROM_END, _HOLE_D),
        Hole(_X0, _H - _FROM_END, _HOLE_D),
        Hole(_X0 + _ACROSS, _H - _FROM_END, _HOLE_D),
    ],
    max_height_top=3.0,      # micro USB, about 3 (owner, 2026-12-04)
    max_height_bottom=8.0,   # header pins, about 8 (owner, 2026-12-04)
    ports=[],                # micro USB not reachable from outside (plan, section 1)
    keep_out=[Rect(0.0, 0.0, _W, 15.0)],  # antenna, S edge, about 15 deep (owner, 2026-12-04)
)
