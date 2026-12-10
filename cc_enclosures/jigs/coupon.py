# SPDX-License-Identifier: MIT
"""Print coupon (E0.5): one small plate that sets the real values of the print profile.

Four columns, smallest value at the front, each feature with its value engraved beside it:

- I: insert bosses, the hole at the insert's nominal diameter and steps either side;
- L: clearance ladder, square holes for a separate square peg, clearance per side;
- B: the panel button's hole, nominal and larger;
- C: the USB-C socket's cutout, nominal and larger per side.

The owner presses an insert into each boss, tries the peg, a button and the socket, and reports
which value fits. Test steps are coupon settings, not dimensions of any part.
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import (Align, Box, BuildPart, BuildSketch, Cylinder, Locations, Mode, Plane,
                       Text, extrude)

from ..model import DataConflict, HeatSetInsert, PanelPart, require_fields
from ..printed import PrintedPart
from ..profile import PrintProfile


@dataclass(frozen=True)
class CouponSettings:
    insert_steps: tuple[float, ...] = (-0.2, -0.1, 0.0, +0.1, +0.2)   # on the hole diameter
    ladder: tuple[float, ...] = (0.10, 0.15, 0.20, 0.25, 0.30, 0.40)  # clearance per side
    button_steps: tuple[float, ...] = (0.0, 0.2, 0.4)                # on the hole diameter
    socket_steps: tuple[float, ...] = (0.0, 0.2, 0.4)                # per side of the cutout
    peg_w: float = 8.0        # square peg; ladder holes are peg_w + 2 * clearance
    peg_l: float = 12.0
    gap: float = 4.0          # between features
    label_h: float = 4.0      # engraved values (2.5 was unreadable on the first print)
    label_w: float = 12.0     # room kept for a value beside its feature
    label_depth: float = 0.6
    labels: bool = True       # engrave the values
    columns: str = "ILBC"     # which tests to print; a reprint can carry one column only
    name: str = "coupon"


def _thickness(parts: list[PanelPart], wall: float) -> float:
    """The profile's wall, brought inside the panel range that every one of ``parts`` allows."""
    lo = max((p.panel_min for p in parts if p.panel_min is not None), default=None)
    hi = min((p.panel_max for p in parts if p.panel_max is not None), default=None)
    if lo is not None and hi is not None and lo > hi:
        names = ", ".join(p.name for p in parts)
        raise DataConflict(f"no plate thickness suits {names}: at least {lo}, at most {hi}")
    if lo is not None:
        wall = max(wall, lo)
    if hi is not None:
        wall = min(wall, hi)
    return wall


def _fmt(v: float) -> str:
    """A value as it is engraved: two decimals, so the label always equals what is cut."""
    if abs(round(v, 2) - v) > 1e-9:
        raise DataConflict(f"coupon value {v!r} has more than two decimals: its label would lie")
    text = f"{v:.2f}"
    if v < 1:
        return text.lstrip("0")
    return text[:-1] if text.endswith("0") else text


def build_coupon(insert: HeatSetInsert, button: PanelPart, socket: PanelPart,
                 profile: PrintProfile, s: CouponSettings = CouponSettings()) -> list[PrintedPart]:
    if "I" in s.columns:
        require_fields(insert, "hole_d", "length")
    if "B" in s.columns:
        require_fields(button, "hole_d")
    if "C" in s.columns:
        require_fields(socket, "cut_w|hole_d")
        if socket.hole_d is None:
            require_fields(socket, "cut_h")
    profile.require("wall", "skin", "min_wall")

    t = _thickness([p for p, col in ((button, "B"), (socket, "C")) if col in s.columns],
                   profile.wall)

    # each column: (letter, kind, feature width along X, list of (size along Y, value label))
    cols = []
    if "I" in s.columns:
        boss_wall = profile.boss_wall if profile.boss_wall is not None else profile.min_wall
        hole_depth = insert.hole_depth or insert.length + profile.insert_extra_depth
        insert_ds = [insert.hole_d + d for d in s.insert_steps]
        boss_d = max(insert_ds) + 2 * boss_wall
        boss_top = hole_depth + profile.skin
        cols.append(("I", "insert", boss_d, [(boss_d, _fmt(d)) for d in insert_ds]))
    if "L" in s.columns:
        ladder_ws = [s.peg_w + 2 * c for c in s.ladder]
        cols.append(("L", "ladder", max(ladder_ws), [(w, _fmt(c)) for w, c in zip(ladder_ws, s.ladder)]))
    if "B" in s.columns:
        button_ds = [button.hole_d + d for d in s.button_steps]
        cols.append(("B", "button", max(button_ds), [(d, _fmt(d)) for d in button_ds]))
    if "C" in s.columns:
        if socket.hole_d is not None:
            socket_cuts = [(socket.hole_d + 2 * d, None) for d in s.socket_steps]
        else:
            socket_cuts = [(socket.cut_w + 2 * d, socket.cut_h + 2 * d) for d in s.socket_steps]
        cols.append(("C", "socket", max(c[0] for c in socket_cuts),
                     [(c[1] or c[0], "+" + _fmt(d)) for c, d in zip(socket_cuts, s.socket_steps)]))
    if not cols:
        raise DataConflict(f"coupon columns {s.columns!r}: none of I, L, B, C")
    col_h = [sum(h for h, _ in items) + s.gap * (len(items) - 1) for _, _, _, items in cols]
    width = s.gap + sum(w + s.label_w + s.gap for _, _, w, _ in cols)
    y0 = s.gap + s.label_h + s.gap         # column letters along the front edge
    depth = y0 + max(col_h) + s.gap

    labels: list[tuple[float, float, str]] = []
    with BuildPart() as plate:
        Box(width, depth, t, align=(Align.MIN, Align.MIN, Align.MIN))
        x = s.gap
        for letter, kind, w, items in cols:
            cx = x + w / 2
            labels.append((x, s.gap, letter))
            y = y0
            for i, (h, value) in enumerate(items):
                cy = y + h / 2
                if kind == "insert":
                    with Locations((cx, cy, t)):
                        Cylinder(boss_d / 2, boss_top - t, align=(Align.CENTER, Align.CENTER, Align.MIN))
                    with Locations((cx, cy, boss_top)):
                        Cylinder(insert_ds[i] / 2, hole_depth,
                                 align=(Align.CENTER, Align.CENTER, Align.MAX), mode=Mode.SUBTRACT)
                elif kind == "ladder":
                    with Locations((cx, cy, t / 2)):
                        Box(ladder_ws[i], ladder_ws[i], t + 2, mode=Mode.SUBTRACT)
                elif kind == "button":
                    with Locations((cx, cy, t / 2)):
                        Cylinder(button_ds[i] / 2, t + 2, mode=Mode.SUBTRACT)
                else:
                    cw, ch = socket_cuts[i]
                    with Locations((cx, cy, t / 2)):
                        if ch is None:
                            Cylinder(cw / 2, t + 2, mode=Mode.SUBTRACT)
                        else:
                            Box(cw, ch, t + 2, mode=Mode.SUBTRACT)
                labels.append((x + w + 1.0, cy - s.label_h / 2, value))
                y += h + s.gap
            x += w + s.label_w + s.gap
        if s.labels:
            with BuildSketch(Plane.XY.offset(t)):
                for lx, ly, text in labels:
                    with Locations((lx, ly)):
                        Text(text, font_size=s.label_h, align=(Align.MIN, Align.MIN))
            extrude(amount=-s.label_depth, mode=Mode.SUBTRACT)

    out = [PrintedPart(f"{s.name}_plate", {f"{s.name}_plate": plate.part})]
    if "L" in s.columns:
        peg = Box(s.peg_w, s.peg_w, s.peg_l, align=(Align.MIN, Align.MIN, Align.MIN))
        out.append(PrintedPart(f"{s.name}_peg", {f"{s.name}_peg": peg}))
    return out
