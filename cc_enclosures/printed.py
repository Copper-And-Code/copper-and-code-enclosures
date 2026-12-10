# SPDX-License-Identifier: MIT
"""A printable part, as the geometry modules hand it to the export.

Kept apart from ``export`` so that the geometry (model, checks, shells, features, jigs) imports
nothing that touches files: the build123d-mcp sandbox can then import it as it is.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from build123d import Compound, Shape


@dataclass
class PrintedPart:
    """One printable part, in its print orientation. ``bodies`` maps body name -> solid.

    ``count`` is how many to print (four identical clamps are one part with count 4).
    """
    name: str
    bodies: dict[str, Shape]
    colors: dict[str, str] = field(default_factory=dict)  # body name -> colour name
    count: int = 1

    def combined(self) -> Shape:
        solids = list(self.bodies.values())
        if len(solids) == 1:
            return solids[0]
        return Compound(children=solids)
