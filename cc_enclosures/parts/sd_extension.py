# SPDX-License-Identifier: CC-BY-4.0
"""The SD card extension: a reader on a flat cable, its plug in the core board's TF slot.

Owner's readings, 2026-12-09 (the reader arrived that day). The reader has no ears: it goes
through a rectangular hole in the case's left (W) side and rests on a support behind it. The
card slot is centred on the 35 x 12 face; the cable leaves from the opposite face, in the middle
of its 12 (owner, 2026-12-10: a window about 3 high in the middle). Where it sits across the 35
is not settled (a first reading was misunderstood), so the stop's window is wide. The slot face has a half-round notch for a thumb, so the reader stands 7 mm out of the
case (owner: "at least 7"; that covers the card's push as well).
"""
from ..model import CardReader, View

PART = CardReader(
    name="SD card extension",
    source="owner's readings, 2026-12-09",
    view=View.FRONT,
    body_w=35.0,
    body_h=12.0,
    body_l=51.0,
    stand_out=7.0,
    cable_w=20.0,
    cable_t=0.3,
    cable_len=130.0,
    cable_bend_r=10.0,
    plug_w=11.30,
    plug_t=1.0,
    plug_l=27.0,
)
