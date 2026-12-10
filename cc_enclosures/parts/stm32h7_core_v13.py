# SPDX-License-Identifier: CC-BY-4.0
"""STM32H7_CORE V1.3, seen from its top (component) side, the two USB-C on the E edge.

Origin at the lower-left corner seen that way. Measured by the owner with a digital caliper
(0.01 mm), 2026-12-04, middle of three readings. What is on each edge (owner):

- W edge, low: TF slot (bottom side) and the display's flat-cable connector (top side);
- E edge: the two USB-C (positions: owner, 2026-12-07); three push buttons high up on the top side, not used (extensions if
  ever needed);
- N and S edges: nothing.
"""
from ..model import Board, Edge, FpcConnector, Hole, Outline, Port, View

_USB_H = 3.2                          # over the top face (owner, 2026-12-07)
_USB_W = (26.0 - 7.3 - 3.8) / 2       # each, along the edge: 7.45 (owner's readings, 2026-12-07)

PART = Board(
    name="STM32H7_CORE V1.3",
    source="measured by owner, digital caliper 0.01, 2026-12-04",
    view=View.COMPONENT,
    pcb=Outline(w=84.6, h=54.9, thickness=1.35, corner_r=None),  # corners: to check
    # 3.0 holes; readings are edge to the near side of the hole, so centre = reading + 1.5.
    mount_holes=[
        Hole(1.55 + 1.5, 1.56 + 1.5, 3.0),                    # lower left
        Hole(1.55 + 1.5, 54.9 - (1.49 + 1.5), 3.0),           # upper left
        Hole(84.6 - (1.51 + 1.5), 1.50 + 1.5, 3.0),           # lower right (re-measured)
        Hole(84.6 - (1.51 + 1.5), 54.9 - (1.58 + 1.5), 3.0),  # upper right
    ],
    # Cross-check: right-hand holes 45.92 apart between their near sides, so 48.92 centre to
    # centre; the edge readings give 48.82. 0.10 apart, taken up by the boss clearance.
    max_height_top=4.80 - 1.35,     # USB-C, 4.80 over both faces
    max_height_bottom=7.00 - 1.35,  # JTAG header, 7.00 over both faces; stays fitted (owner)
    # Owner, 2026-12-07: the two USB-C are reached through the case's E wall, no extension.
    # Both on the E edge, lower half, on the top side, flush with the edge (no protrusion),
    # 3.2 high over the top face. Readings from the S edge: near side of the first 7.3, far
    # side of the second 26.0, 3.8 between them; so each is (26.0 - 7.3 - 3.8) / 2 = 7.45 wide.
    # TF slot: W edge, bottom side. Owner, 2026-12-09: from the S edge 13 to its near side
    # and 28 to its far side (15 wide, centre 20.5), 1.4 thick; about 1 inside the W edge
    # (owner's approximate reading). The SD extension's plug goes in there.
    ports=[Port(f"USB-C {i + 1}", "usb_c", Edge.E, offset=off, z=_USB_H / 2, w=_USB_W,
                h=_USB_H, protrusion=0.0)
           for i, off in enumerate((7.3 + _USB_W / 2, 26.0 - _USB_W / 2))]
    + [Port("TF", "microsd", Edge.W, offset=(13.0 + 28.0) / 2,
            z=-(1.35 + 1.4 / 2), w=28.0 - 13.0, h=1.4, protrusion=-1.0)],
    # Display connector, top side, long side along the W edge, the cable going in from the W edge.
    # Slide latch, pulled towards the W edge; it stays within the ~5 mm of free PCB in front.
    # Readings: body 25.50 long; W edge to its far (pin) side 10.30; S edge to its far side 32.00.
    # x is that far side, where the inserted cable ends; y is the centre: 32.00 - 25.50 / 2.
    fpc=FpcConnector(x=10.30, y=32.00 - 25.50 / 2, side=View.COMPONENT, width=25.50),
)
