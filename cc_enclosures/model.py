# SPDX-License-Identifier: MIT
"""Data model of the physical components. Data only: no geometry here.

Every dimension is in millimetres. A value nobody has measured yet stays ``None``; ``require``
then refuses to go on and names every missing field, so no number is ever made up to fill a gap.
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class Edge(StrEnum):
    """An edge of a rectangular outline, as seen from the part's stated view side."""
    N = "N"  # top
    S = "S"  # bottom
    E = "E"  # right
    W = "W"  # left


class View(StrEnum):
    """The side a part's coordinates are seen from. The layout does the mirroring, once."""
    FRONT = "front"          # displays: the side the user looks at
    COMPONENT = "component"  # boards: the side with the tallest components
    SOLDER = "solder"        # boards: the other side


def optional(default: Any = None) -> Any:
    """A field that may stay ``None`` without stopping the build (notes, optional features)."""
    return field(default=default, metadata={"optional": True})


# ------------------------------------------------------------------ shapes of data
@dataclass(frozen=True)
class Outline:
    """A rectangular body: width along X, height along Y, thickness along Z."""
    w: float | None
    h: float | None
    thickness: float | None
    corner_r: float | None = optional(0.0)


@dataclass(frozen=True)
class Rect:
    """A rectangle in the part's own coordinates; (x, y) is its lower-left corner."""
    x: float | None
    y: float | None
    w: float | None
    h: float | None


@dataclass(frozen=True)
class Hole:
    """A mounting hole; origin at the outline's lower-left corner."""
    x: float | None
    y: float | None
    d: float | None


@dataclass(frozen=True)
class Port:
    """A connector to be reached from outside.

    ``offset`` is the connector's centre along ``edge``, from the origin (X for N/S, Y for E/W).
    ``z`` is the centre height above the PCB face of the view side (negative: other side).
    ``protrusion`` is how far the connector body goes past the PCB edge (negative: inside).
    """
    name: str
    kind: str                 # e.g. "usb_c", "usb_a", "microsd"
    edge: Edge
    offset: float | None
    z: float | None
    w: float | None
    h: float | None
    protrusion: float | None


@dataclass(frozen=True)
class FpcConnector:
    """Where the display's flat cable plugs into a board."""
    x: float | None
    y: float | None
    side: View | None
    width: float | None


@dataclass(frozen=True)
class FlatCable:
    """The display's flat cable, as seen from the front of the display."""
    exit_edge: Edge
    exit_offset: float | None    # centre of the cable along exit_edge
    width: float | None
    free_length: float | None    # from the display's edge to the end of the contacts
    min_bend_radius: float | None
    thickness: float | None = optional()
    # how far behind the display's board the cable must reach before it runs to the board's
    # connector: it turns back at the display's edge and will not lie closer (owner)
    min_rise: float | None = optional()


# ------------------------------------------------------------------ parts
@dataclass(frozen=True)
class Part:
    """Common header of every part file: what it is, where its numbers come from."""
    name: str
    source: str   # "measured by owner, caliper, 2026-12-05" or "datasheet <ref>"
    view: View


@dataclass(frozen=True)
class Board(Part):
    pcb: Outline
    mount_holes: list[Hole]
    max_height_top: float | None      # tallest component on the view side
    max_height_bottom: float | None   # tallest component on the other side
    ports: list[Port] = field(default_factory=list)
    fpc: FpcConnector | None = optional()
    metallic: bool = True
    keep_out: list[Rect] = field(default_factory=list)  # e.g. an antenna: no metal here (R7)
    mount: str = "holes"   # "holes", or "cradle": no holes, held by corner pieces and glue


@dataclass(frozen=True)
class Display(Part):
    """A display module. ``outline`` is its widest part (a carrier board with ears, or the glass);
    its thickness runs from the glass face to the back of that part, components excluded."""
    outline: Outline
    body: Rect               # the panel's own body (metal frame, backlight), outline coordinates
    glass: Rect              # the front glass, outline coordinates
    max_thickness: float | None  # glass face to the tallest part on the back
    active: Rect             # active area, in the outline's coordinates
    mount: str | None        # "holes", "tabs" or "none": how the module can be held
    cable: FlatCable
    mount_holes: list[Hole] = optional(None)


@dataclass(frozen=True)
class PanelPart(Part):
    """A part fixed through a panel: button, USB-C socket, TF slot, extension end.

    The cutout is a round hole (``hole_d``) or a rectangle (``cut_w`` x ``cut_h``), never both.
    ``depth_behind`` is the room it needs behind the panel, cable or wires included.
    """
    kind: str
    panel_min: float | None
    panel_max: float | None
    depth_behind: float | None
    body_w: float | None            # envelope behind the panel
    body_h: float | None
    hole_d: float | None = optional()
    cut_w: float | None = optional()
    cut_h: float | None = optional()
    flange_w: float | None = optional()   # visible front flange or nut
    flange_h: float | None = optional()
    screw_pitch: float | None = optional()  # two-screw sockets: centre distance
    screw_d: float | None = optional()
    metallic: bool = True

    def __post_init__(self) -> None:
        round_hole = self.hole_d is not None
        rect_hole = self.cut_w is not None or self.cut_h is not None
        if round_hole and rect_hole:
            raise ValueError(f"{self.name}: give hole_d or cut_w/cut_h, not both")


@dataclass(frozen=True)
class CardReader(Part):
    """A card reader at the end of a flat extension cable, pushed through a rectangular hole and
    held by a support behind it (no ears). The card slot is on the ``body_w`` x ``body_h`` face;
    the cable leaves from the opposite face (``cable_edge``, ``cable_face``; centred if None).
    ``stand_out``: how far the body stays outside the case, so a thumb reaches the card."""
    body_w: float | None
    body_h: float | None
    body_l: float | None        # from the slot face to the cable face
    stand_out: float | None
    cable_w: float | None
    cable_t: float | None
    cable_len: float | None     # free length, reader to plug
    cable_bend_r: float | None
    plug_w: float | None        # the rigid end that goes into the board's card slot
    plug_t: float | None
    plug_l: float | None
    # where the cable leaves the cable face, the reader as mounted (``-Y`` edge down, towards
    # the case's outside; ``+Z`` face towards the display): the -Y edge to the cable's near
    # edge, and the +Z face to the cable
    cable_edge: float | None = optional()
    cable_face: float | None = optional()
    metallic: bool = True


@dataclass(frozen=True)
class Speaker(Part):
    outer_d: float | None
    depth: float | None
    magnet_d: float | None
    mount: str | None        # "flange_holes", "glue", "clamp"
    flange_holes: list[Hole] = optional(None)
    metallic: bool = True


@dataclass(frozen=True)
class HeatSetInsert(Part):
    thread: str
    hole_d: float | None     # nominal hole from the maker's datasheet
    outer_d: float | None
    length: float | None
    hole_depth: float | None = optional()  # datasheet; else length + profile.insert_extra_depth
    metallic: bool = True


# ------------------------------------------------------------------ validation
class MissingData(ValueError):
    """Raised when a part still has unmeasured values that the build needs."""

    def __init__(self, missing: list[str]):
        self.missing = missing
        lines = "\n  ".join(missing)
        super().__init__(f"{len(missing)} value(s) not measured yet:\n  {lines}")


class DataConflict(ValueError):
    """Raised when the data is all there but cannot be built as it is (it contradicts itself)."""


def missing_fields(obj: Any, path: str = "") -> list[str]:
    """Paths of every required field that is still ``None``, recursively."""
    out: list[str] = []
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        base = path or getattr(obj, "name", type(obj).__name__)
        for f in dataclasses.fields(obj):
            value = getattr(obj, f.name)
            here = f"{base}.{f.name}"
            if value is None:
                if not f.metadata.get("optional"):
                    out.append(here)
            else:
                out += missing_fields(value, here)
        if isinstance(obj, Part) and (not obj.source or "<" in obj.source):
            out.append(f"{base}.source")
        if isinstance(obj, Board) and obj.mount == "holes" and not obj.mount_holes:
            out.append(f"{base}.mount_holes (empty)")
        if isinstance(obj, PanelPart) and obj.hole_d is None and (obj.cut_w is None or obj.cut_h is None):
            out.append(f"{base}.hole_d or cut_w/cut_h")
        if isinstance(obj, Display) and obj.mount == "holes" and not obj.mount_holes:
            out.append(f"{base}.mount_holes (empty, and mount is \"holes\")")
    elif isinstance(obj, (list, tuple)):
        for i, item in enumerate(obj):
            out += missing_fields(item, f"{path}[{i}]")
    return out


def require_fields(obj: Any, *names: str) -> None:
    """Stop if any of the named fields of ``obj`` (or its source) is still ``None``.

    For a build that uses only part of a part file, such as the print coupon.
    A name ``"a|b"`` is satisfied by either field.
    """
    base = getattr(obj, "name", type(obj).__name__)
    missing = []
    if isinstance(obj, Part) and (not obj.source or "<" in obj.source):
        missing.append(f"{base}.source")
    for n in names:
        alts = n.split("|")
        if all(getattr(obj, a) is None for a in alts):
            missing.append(f"{base}.{' or '.join(alts)}")
    if missing:
        raise MissingData(missing)


def require(*objs: Any) -> None:
    """Stop the build if any of ``objs`` has a required value that is still ``None``."""
    missing = [m for o in objs for m in missing_fields(o)]
    if missing:
        raise MissingData(missing)
