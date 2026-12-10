# SPDX-License-Identifier: MIT
"""The automatic checks of R9, run at every build. Each returns ``CheckResult`` objects.

The checks work on build123d shapes placed in one common frame (the layout's). They know
nothing about a particular board: the layout builds the keep-out volumes and hands them over.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass

from build123d import Shape

from .model import FlatCable, require
from .profile import PrintProfile

TOL_VOLUME = 1e-3  # mm^3: below this an intersection is numerical noise


@dataclass(frozen=True)
class CheckResult:
    check: str
    subject: str
    ok: bool
    detail: str

    def __str__(self) -> str:
        return f"[{'PASS' if self.ok else 'FAIL'}] {self.check}: {self.subject}: {self.detail}"


def overlap_volume(a: Shape, b: Shape) -> float:
    """Volume shared by two solids (0 when they only touch or are apart)."""
    common = a.intersect(b)
    if common is None:
        return 0.0
    # build123d returns a Shape or a ShapeList depending on the operands
    return float(sum(s.volume for s in common.solids()))


# ------------------------------------------------------------------ R9: interference
def _boxes_meet(a, b) -> bool:
    """Whether two bounding boxes share any volume, one inside the other included.

    Not ``BoundBox.overlaps``: it is false when one box contains the other, which is just the
    case of a small part inside a shell.
    """
    return (a.min.X < b.max.X and b.min.X < a.max.X and a.min.Y < b.max.Y and b.min.Y < a.max.Y
            and a.min.Z < b.max.Z and b.min.Z < a.max.Z)


def no_interference(shapes: dict[str, Shape]) -> list[CheckResult]:
    """No two named shapes overlap. Bounding boxes are compared first, to stay fast."""
    out = []
    for (na, a), (nb, b) in itertools.combinations(shapes.items(), 2):
        if not _boxes_meet(a.bounding_box(), b.bounding_box()):
            v = 0.0
        else:
            v = overlap_volume(a, b)
        out.append(CheckResult("interference", f"{na} / {nb}", v < TOL_VOLUME, f"{v:.3f} mm3 shared"))
    return out


# ------------------------------------------------------------------ R9: openings and free room
def free_volume(check: str, subject: str, keep_out: Shape, solids: dict[str, Shape]) -> CheckResult:
    """``keep_out`` must not hold material of any of ``solids``.

    Used for: a port's opening (keep_out = the plug's corridor through the wall, clearance
    included), the room behind a panel-mount part, a screw path, the antenna keep-out (R7).
    """
    hits = {n: overlap_volume(keep_out, s) for n, s in solids.items()}
    hits = {n: v for n, v in hits.items() if v >= TOL_VOLUME}
    detail = "free" if not hits else ", ".join(f"{n} {v:.3f} mm3" for n, v in hits.items())
    return CheckResult(check, subject, not hits, detail)


def port_opening(port: str, corridor: Shape, shells: dict[str, Shape]) -> CheckResult:
    return free_volume("port opening", port, corridor, shells)


def panel_depth(part: str, behind: Shape, others: dict[str, Shape]) -> CheckResult:
    return free_volume("panel depth", part, behind, others)


def antenna_keep_out(board: str, keep_out: Shape, metallic: dict[str, Shape]) -> CheckResult:
    """R7: no metallic part (insert, screw, magnet, panel part) inside the antenna's keep-out."""
    return free_volume("antenna keep-out (R7)", board, keep_out, metallic)


# ------------------------------------------------------------------ R9: insert bosses
def boss_wall(boss: str, outer_d: float, profile: PrintProfile) -> CheckResult:
    """The boss leaves at least ``boss_wall`` (or ``min_wall``) around the insert hole."""
    if profile.insert_hole_d is None:
        return CheckResult("boss wall", boss, False, "profile.insert_hole_d not set (coupon E0.5)")
    need = profile.boss_wall if profile.boss_wall is not None else profile.min_wall
    if need is None:
        return CheckResult("boss wall", boss, False, "profile.boss_wall and min_wall not set")
    wall = (outer_d - profile.insert_hole_d) / 2
    return CheckResult("boss wall", boss, wall >= need - 1e-9, f"{wall:.2f} mm, need {need:.2f}")


def screw_path(boss: str, path: Shape, solids: dict[str, Shape]) -> CheckResult:
    return free_volume("screw path", boss, path, solids)


# ------------------------------------------------------------------ R9: printable bodies
def one_solid(part: str, bodies: dict[str, Shape],
              inlays: tuple[str, ...] = ()) -> list[CheckResult]:
    """Each body of a printable part is one valid solid: nothing floating, nothing split.

    An inlay body (a logo) may be several islands: each sits in its own pocket of the part.
    """
    out = []
    for name, shape in bodies.items():
        n = len(shape.solids())
        valid = bool(shape.is_valid)
        subject = part if name == part else f"{part} / {name}"
        ok = valid and (n >= 1 if name in inlays else n == 1)
        out.append(CheckResult("one solid", subject, ok,
                               f"{n} solid(s)" + (" (inlay)" if name in inlays else "")
                               + ("" if valid else ", not valid")))
    return out


def closed_mesh(part: str, bodies: dict[str, Shape]) -> list[CheckResult]:
    """Each body meshes into a closed, manifold mesh, as the slicer will need it.

    Catches what ``is_valid`` lets through: a face tangent to another leaves an edge shared by
    more than two triangles' faces, and the 3MF writer refuses it.
    """
    from build123d import Mesher
    out = []
    for name, shape in bodies.items():
        subject = part if name == part else f"{part} / {name}"
        try:
            Mesher().add_shape(shape)
            out.append(CheckResult("closed mesh", subject, True, "manifold"))
        except RuntimeError as e:
            out.append(CheckResult("closed mesh", subject, False, str(e)))
    return out


# ------------------------------------------------------------------ R9: printer
def fits_printer(part: str, shape: Shape, profile: PrintProfile,
                 two_nozzles: bool = False) -> CheckResult:
    """The part, in its print orientation, fits the bed with ``bed_margin`` on each side.

    X and Y may be swapped (the part can be turned on the bed); Z cannot. A part printed with
    both nozzles (a logo in a second colour) has the smaller dual-nozzle volume.
    """
    bed = profile.bed_dual if two_nozzles else profile.bed
    if bed is None or profile.bed_margin is None:
        return CheckResult("fits printer", part, False, "profile bed / bed_margin not set")
    s = shape.bounding_box().size
    bx, by, bz = bed
    m = 2 * profile.bed_margin
    ok_xy = (s.X <= bx - m and s.Y <= by - m) or (s.Y <= bx - m and s.X <= by - m)
    ok = ok_xy and s.Z <= bz
    return CheckResult("fits printer", part, ok,
                       f"{s.X:.1f} x {s.Y:.1f} x {s.Z:.1f} in {bx - m:.0f} x {by - m:.0f} x {bz:.0f}")


# ------------------------------------------------------------------ R5: flat cable
@dataclass(frozen=True)
class CablePath:
    bend_radius: float
    length_needed: float


def flat_cable_path(fold_gap: float, run: float) -> CablePath:
    """Path of a flat cable folded behind the display it leaves from.

    Model: the cable leaves the display's edge, turns 180 degrees in a U whose two legs are
    ``fold_gap`` apart (from the display's back to the plane the cable runs in, towards the
    board's connector), then runs ``run`` mm in that plane to the connector.
    Bend radius = fold_gap / 2; length = half a turn + run.
    """
    r = fold_gap / 2
    return CablePath(bend_radius=r, length_needed=math.pi * r + run)


def flat_cable(cable: FlatCable, fold_gap: float, run: float, subject: str = "display cable") -> CheckResult:
    require(cable)
    p = flat_cable_path(fold_gap, run)
    problems = []
    if p.bend_radius < cable.min_bend_radius:
        problems.append(f"bend r {p.bend_radius:.2f} < min {cable.min_bend_radius:.2f}")
    if p.length_needed > cable.free_length:
        problems.append(f"needs {p.length_needed:.1f} mm, has {cable.free_length:.1f}")
    detail = "; ".join(problems) or (f"bend r {p.bend_radius:.2f} mm, "
                                     f"{cable.free_length - p.length_needed:.1f} mm to spare")
    return CheckResult("flat cable (R5)", subject, not problems, detail)


# ------------------------------------------------------------------ R9: walls at the corners
def corner_walls(subject: str, shape: Shape, outer: tuple[float, float, float, float],
                 z_from: float, z_to: float, min_wall: float, n: int = 6) -> CheckResult:
    """The wall at the four corners of an open shell, along each corner's diagonal (inwards
    from the outline's square corner), at ``n`` depths from ``z_from`` to ``z_to``: the thinnest
    reading against ``min_wall``. Open (no material on a diagonal) fails at once."""
    from build123d import Vector
    x0, y0, x1, y1 = outer
    step, r2 = 0.05, math.sqrt(2)
    worst, where = 1e9, ""
    for k in range(n):
        z = z_from + k * (z_to - z_from) / (n - 1)
        for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
            sx, sy = (1 if cx == x0 else -1), (1 if cy == y0 else -1)
            hits = [i * step for i in range(400)
                    if shape.is_inside(Vector(cx + sx * i * step / r2, cy + sy * i * step / r2, z))]
            if not hits:
                return CheckResult("corner walls", subject, False,
                                   f"open at corner ({cx:g}, {cy:g}), z {z:.1f}")
            run = [hits[0]]
            for h in hits[1:]:
                if h - run[-1] > step * 1.2:
                    break
                run.append(h)
            t = run[-1] - run[0] + step
            if t < worst:
                worst, where = t, f"({cx:g}, {cy:g}), z {z:.1f}"
    return CheckResult("corner walls", subject, worst >= min_wall - 1e-9,
                       f"thinnest {worst:.2f} mm at {where}, min {min_wall:g}")


# ------------------------------------------------------------------ report
def report(results: list[CheckResult]) -> str:
    lines = [str(r) for r in results]
    failed = sum(not r.ok for r in results)
    lines.append(f"{len(results) - failed} passed, {failed} failed")
    return "\n".join(lines)


def all_ok(results: list[CheckResult]) -> bool:
    return all(r.ok for r in results)
