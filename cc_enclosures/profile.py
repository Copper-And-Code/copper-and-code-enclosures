# SPDX-License-Identifier: MIT
"""Print rules, in one place (R4).

The first values are starting points taken from the owner's earlier print rules, written for
a FLSUN SR. The print coupon of phase E0 sets the real
ones for the Bambu Lab X2D; values the coupon has to decide stay ``None`` until then.
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

from .model import MissingData, optional


@dataclass(frozen=True)
class PrintProfile:
    name: str
    source: str
    wall: float | None              # outer walls
    skin: float | None              # floors and ceilings
    min_wall: float | None          # thinnest wall a check accepts
    clearance_fit: float | None     # per side, between printed parts that mate
    clearance_board: float | None   # per side, around a PCB
    clearance_port: float | None    # per side, around a connector's opening
    max_port_recess: float | None   # connector face behind the outer wall, at most
    max_overhang_deg: float | None
    max_bridge: float | None
    bed: tuple[float, float, float] | None  # usable build volume X, Y, Z, main nozzle
    bed_dual: tuple[float, float, float] | None  # both nozzles (a second-colour logo)
    bed_margin: float | None        # kept free on each side of the bed
    insert_hole_d: float | None = optional()  # set from the coupon (E0.5)
    boss_wall: float | None = optional()      # material around the insert hole
    insert_extra_depth: float = 1.0  # hole deeper than the insert, room for displaced plastic
    screw_clear_d: float | None = optional()  # clearance hole for the M3 screw into an insert
    logo_depth: float = field(default=0.6)    # R6

    def with_(self, **changes) -> "PrintProfile":
        return replace(self, **changes)

    def require(self, *names: str) -> None:
        """Stop, naming them, if any of these values of the profile is still ``None``."""
        missing = [f"profile.{n}" for n in names if getattr(self, n) is None]
        if missing:
            raise MissingData(missing)


# Starting point. Every value here is either the owner's earlier rule or a plan decision.
# Material: PETG. Owner, 2026-12-08: the coupon and every print so far were PETG, so the
# coupon's values (clearance_fit, insert_hole_d) are PETG values. The identifier keeps its
# old name ("PLA"), used across the layouts and the tests.
X2D_PLA_START = PrintProfile(
    name="X2D PETG, starting point",
    source="owner's earlier print rules (2026-12-01); bed from the plan, section 1",
    wall=2.0,
    skin=1.6,
    min_wall=1.6,
    clearance_fit=0.10,  # coupon 2026-12-03: the 8 mm peg fits well in the 0.10 hole (owner)
    clearance_board=0.5,
    clearance_port=0.5,
    max_port_recess=1.0,
    max_overhang_deg=45.0,
    max_bridge=20.0,
    bed=(256.0, 256.0, 260.0),
    # Bambu Lab X2D spec sheet and blog "Two extruders, one purpose" (read 2026-12-03):
    # auxiliary or dual-nozzle printing 235.5 x 256 x 256.
    bed_dual=(235.5, 256.0, 256.0),
    insert_hole_d=4.0,  # coupon 2026-12-03: the ruthex M3x5.7 insert fits well in 4.0 (owner)
    boss_wall=1.6,      # ruthex RX-M3x5.7 drawing: min. 1.6 around the hole
    screw_clear_d=3.4,  # M3 clearance hole, ISO 273 medium series
    bed_margin=10.0,  # owner, 2026-12-03: "leave at least 20 mm", 10 per side, confirmed
)
