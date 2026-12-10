# SPDX-License-Identifier: CC-BY-4.0
"""LM386 audio amplifier module, seen from the component side, the pin header on the N edge.

Measured by the owner with a digital caliper, 2026-12-05: board 15 x 42, 1.6 thick; 15 in all
from the tallest solder joint under the board to the top of the tallest part; solder joints
1.7 below the board. No mounting holes: held by four printed corner pieces and hot glue
(owner). What is on each edge (owner; a seller picture in ``pictures/``, no value from it):

- N short edge: 4-pin header, GND, GND, IN, VCC, the pins standing up from the component side;
- S short edge: two-way screw terminal for the speaker (OUT, GND);
- the volume trimmer is set once and stays inside the case (owner, 2026-12-05).
"""
from ..model import Board, Outline, View

_TOTAL = 15.0
_PCB_T = 1.6
_UNDER = 1.7

PART = Board(
    name="LM386 amplifier module",
    source="measured by owner, digital caliper 0.01, 2026-12-05",
    view=View.COMPONENT,
    pcb=Outline(w=15.0, h=42.0, thickness=_PCB_T, corner_r=None),
    mount_holes=[],
    mount="cradle",
    max_height_top=_TOTAL - _PCB_T - _UNDER,   # 11.7
    max_height_bottom=_UNDER,
    ports=[],   # wired inside the case: header from the boards, terminal to the speaker
)
