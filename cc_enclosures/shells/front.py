# SPDX-License-Identifier: MIT
"""The front (E2): bezel, display seat with clamps, speaker strip, optional logo inlay.

Frame: the display's outline coordinates, seen from the front (X right, Y up), with the glass
face at z = 0 and Z towards the viewer. The face plate lies in front of the glass, from z = 0
to z = ``profile.wall``; the rim runs back from there. Parts are returned in print
orientation: the front face down on the bed (R8), the clamps flat with their pegs up.

How the display is held (owner's choice A, 2026-12-04): its glass rests on the back of the face
plate; one printed clamp per pair of mounting holes presses the ear from behind, with a peg
through each hole, and is screwed into an M3 insert in a boss beyond the display's outline. The
boss stops ``clamp_preload`` short of the ear's back, so tightening the screw bends the clamp
onto the ear. A clamp per pair, not a bar per ear: a bar on the W ear would cross the flat
cable where it leaves the display.

Every size of a part comes from its part file, every print rule from the profile; the numbers
here are design choices of the shell (``FrontSettings``).
"""
from __future__ import annotations

from dataclasses import dataclass

from build123d import Axis, Part, Shape, extrude

from ..logo_svg import COLOUR_SVGS, SVG as LOGO_SVG, WORDMARK_SVGS
from ..model import DataConflict, Display, HeatSetInsert, Hole, Speaker, require
from ..printed import PrintedPart
from ..profile import PrintProfile
from ..features.basic import (box, cyl, flip_face_down, hex_grille, rounded_slab, svg_face_sets,
                              svg_faces)


@dataclass(frozen=True)
class FrontSettings:
    corner_r: float = 8.0          # outer corners, seen from the front (owner's earlier style)
    inner_corner_r: float = 1.0    # cavity corners: small, so the top clamps and screws clear them
    top_room: float = 0.0          # the top wall moved up by this, mm
    reveal: float = 0.5            # display opening: the active area plus this, per side
    rim_depth: float | None = None  # behind the glass face; None: display's thickness + clearance
    clamp_t: float = 3.0           # clamp thickness
    clamp_past_hole: float = 2.0   # clamp length past the last hole's edge
    clamp_preload: float = 0.2     # boss top this far short of the ear's back
    peg_len: float = 3.0           # clamp pegs, into the display's holes
    ring_h: float = 3.0            # speaker locating ring, behind the face plate
    grille_rim: float = 3.0        # grille stops this far inside the speaker's edge
    grille_hole: float = 2.0
    grille_pitch: float = 3.2
    strip_margin: float = 6.0      # speaker ring to the side wall
    logo: bool = False             # inlay the logo (second body, second colour)
    logo_w: float = 40.0           # at least 30 (logo/README.md); 40 for the colour logo
    logo_colours: bool = False     # three-colour inlay: copper, light copper, blue (2026-12-08)
    # owner, 2026-12-08: the logo's chip centred on the grille's height, and as far from the
    # right edge as the grille is from the left one (False: mirror of the speaker's centre)
    logo_by_grille: bool = False
    # owner, 2026-12-09: "COPPER & CODE" between the grille and the logo, as on the YouTube
    # banner, in the logo's three colours; centred between them, on the grille's height
    wordmark: bool = False
    wordmark_w: float = 70.0       # the approved preview: about 5.5 clear of grille and logo


@dataclass(frozen=True)
class Clamp:
    """One clamp: the holes it pegs into and the boss it is screwed to.

    The outline is a bar ``x1 - x0`` wide, ending in a half circle round the boss: no square
    corner towards the shell's wall (the first print's top clamps caught on the corner).
    """
    holes: tuple[Hole, ...]
    boss_x: float
    boss_y: float
    x0: float          # clamp outline, front frame
    x1: float
    y0: float
    y1: float


@dataclass(frozen=True)
class FrontLayout:
    """Where everything sits in the front frame; used by the geometry and by the checks."""
    inner: tuple[float, float, float, float]   # x0, y0, x1, y1 of the cavity
    outer: tuple[float, float, float, float]
    z_face: float
    z_back: float                               # back edge of the rim
    opening: tuple[float, float, float, float]
    speaker: tuple[float, float]                # centre
    ring: tuple[float, float]                   # inner, outer diameter
    logo: tuple[float, float]                   # centre
    boss_d: float
    boss_z: float                               # boss top (a negative z: behind the glass face)
    clamp_z: tuple[float, float]                # clamp back and front face
    clamps: tuple[Clamp, ...]


def _clamps(display: Display, c: float, boss_d: float, s: FrontSettings) -> tuple[Clamp, ...]:
    o, b = display.outline, display.body
    groups: dict[tuple[float, bool], list[Hole]] = {}
    for h in display.mount_holes:
        groups.setdefault((round(h.x, 3), h.y > o.h / 2), []).append(h)
    out = []
    for (hx, top), holes in sorted(groups.items()):
        if hx < b.x:
            ear = (0.0, b.x)
        elif hx > b.x + b.w:
            ear = (b.x + b.w, o.w)
        else:
            raise DataConflict(f"{display.name}: hole at x {hx} is not on an ear")
        half = min(hx - ear[0], ear[1] - hx) - c
        if half <= max(h.d for h in holes) / 2:
            raise DataConflict(f"{display.name}: the ear at x {hx} leaves no room for a clamp")
        boss_y = o.h + c + boss_d / 2 if top else -c - boss_d / 2
        far = max(holes, key=lambda h: abs(h.y - boss_y))
        reach = abs(far.y - boss_y) + far.d / 2 + s.clamp_past_hole
        y0, y1 = (boss_y - reach, boss_y + half) if top else (boss_y - half, boss_y + reach)
        out.append(Clamp(tuple(sorted(holes, key=lambda h: h.y)), hx, boss_y,
                         hx - half, hx + half, y0, y1))
    return tuple(out)


def front_layout(display: Display, speaker: Speaker, insert: HeatSetInsert,
                 profile: PrintProfile, s: FrontSettings = FrontSettings()) -> FrontLayout:
    require(display, speaker)
    profile.require("wall", "min_wall", "clearance_board", "clearance_fit", "insert_hole_d",
                    "screw_clear_d")
    if display.mount != "holes":
        raise DataConflict(f"{display.name}: this front holds the display by its holes")
    c, w = profile.clearance_board, profile.wall
    o, a = display.outline, display.active
    boss_wall = profile.boss_wall if profile.boss_wall is not None else profile.min_wall
    boss_d = profile.insert_hole_d + 2 * boss_wall
    clamps = _clamps(display, c, boss_d, s)

    ring_in = speaker.outer_d + 2 * c
    ring_out = ring_in + 2 * profile.min_wall
    lowest = min(cl.boss_y - boss_d / 2 for cl in clamps)
    sy = lowest - c - ring_out / 2
    inner_x0, inner_x1 = -c, o.w + c
    sx = inner_x0 + s.strip_margin + ring_out / 2
    # bosses and ring sink half a wall into the side walls: a tangent face would leave the mesh
    # with an edge shared by more than two faces
    sink = profile.wall / 2
    # the top wall: into the bosses by ``sink``, but at least a clearance past the clamps' ends
    top = max(max(cl.boss_y + boss_d / 2 for cl in clamps) - sink,
              max(cl.y1 for cl in clamps) + c) + s.top_room
    inner = (inner_x0, sy - ring_out / 2 + sink, inner_x1, top)
    outer = (inner[0] - w, inner[1] - w, inner[2] + w, inner[3] + w)
    rim = s.rim_depth if s.rim_depth is not None else display.max_thickness + c
    boss_z = -(o.thickness - s.clamp_preload)
    return FrontLayout(
        inner=inner, outer=outer, z_face=w, z_back=-rim,
        opening=(a.x - s.reveal, a.y - s.reveal, a.x + a.w + s.reveal, a.y + a.h + s.reveal),
        speaker=(sx, sy), ring=(ring_in, ring_out), logo=(o.w - sx, sy),
        boss_d=boss_d, boss_z=boss_z, clamp_z=(-o.thickness - s.clamp_t, -o.thickness),
        clamps=clamps)


def _logo_faces(L: FrontLayout, s: FrontSettings, z: float):
    return svg_faces(LOGO_SVG, s.logo_w, L.logo[0], L.logo[1], z)


def _slab(faces, z0: float, h: float) -> Part:
    out = Part()
    for f in faces:
        out += extrude(f, amount=h)
    return out


# body name: colour, for the slicer (3MF); mono logo and the three-colour one
LOGO_COLOURS = {"logo": "orange", "logo_copper": COLOUR_SVGS["all"][1],
                "logo_light": COLOUR_SVGS["light"][1], "logo_blue": COLOUR_SVGS["blue"][1]}


def logo_bodies(L: FrontLayout, s: FrontSettings, profile: PrintProfile,
                grille=None) -> dict[str, Part]:
    """The inlay's bodies in the front frame, from the face inwards ``logo_depth`` deep.

    Three colours: the whole outline split exactly, so the bodies neither overlap nor leave a
    gap: blue = all & blue, light = all & light - blue, copper = all - light - blue.
    ``grille``: the grille's bounding box, for ``logo_by_grille``."""
    if not s.logo:
        return {}
    z, h = L.z_face - profile.logo_depth, profile.logo_depth
    if not s.logo_colours:
        bodies = {"logo": _slab(_logo_faces(L, s, z), z, h)}
    else:
        sets = svg_face_sets({k: v for k, (v, _) in COLOUR_SVGS.items()}, "all", s.logo_w,
                             L.logo[0], L.logo[1], z)
        whole = _slab(sets["all"], z, h)
        blue = whole & _slab(sets["blue"], z, h)
        light = (whole & _slab(sets["light"], z, h)) - blue
        copper = whole - light - blue
        bodies = {"logo_copper": copper, "logo_light": light, "logo_blue": blue}
    if s.logo_by_grille:
        if grille is None:
            raise DataConflict("logo_by_grille needs the grille's bounding box")
        whole = Part()
        for b in bodies.values():
            whole += b
        chip = max(whole.solids(), key=lambda v: v.volume).bounding_box()   # body and pins
        gap = grille.min.X - L.outer[0]
        dx = (L.outer[2] - gap) - whole.bounding_box().max.X
        dy = grille.center().Y - chip.center().Y
        bodies = {k: b.translate((dx, dy, 0)) for k, b in bodies.items()}
    if s.wordmark:
        bodies = _with_wordmark(bodies, L, s, profile, grille, z, h)
    return bodies


def _with_wordmark(bodies: dict[str, Part], L: FrontLayout, s: FrontSettings,
                   profile: PrintProfile, grille, z: float, h: float) -> dict[str, Part]:
    """The wordmark added to the three-colour logo's bodies, colour by colour (same filaments,
    so the slicer's assignment does not change)."""
    if not (s.logo_colours and s.logo_by_grille) or grille is None:
        raise DataConflict("the wordmark goes between the grille and the three-colour logo: "
                           "it needs logo_colours, logo_by_grille and the grille")
    profile.require("min_wall")
    left = grille.max.X
    right = min(b.bounding_box().min.X for b in bodies.values())
    sets = svg_face_sets({k: v for k, (v, _) in WORDMARK_SVGS.items()}, None, s.wordmark_w,
                         (left + right) / 2, grille.center().Y, z)
    words = {k: _slab(f, z, h) for k, f in sets.items()}
    bb = Part(children=list(words.values())).bounding_box()
    gaps = (bb.min.X - left, right - bb.max.X)
    if min(gaps) < profile.min_wall:
        raise DataConflict(f"the wordmark is {min(gaps):.2f} from the grille or the logo, "
                           f"under min_wall {profile.min_wall}")
    out = dict(bodies)
    for k, w in words.items():
        out[f"logo_{k}"] = out[f"logo_{k}"] + w
    return out


def front_shell(display: Display, speaker: Speaker, insert: HeatSetInsert,
                profile: PrintProfile, s: FrontSettings = FrontSettings()
                ) -> tuple[Part, dict[str, Part], FrontLayout]:
    """The front and its logo bodies, in the front frame (not yet turned for printing)."""
    L = front_layout(display, speaker, insert, profile, s)
    x0, y0, x1, y1 = L.outer
    ix0, iy0, ix1, iy1 = L.inner
    shell = rounded_slab(x0, y0, x1, y1, L.z_back, L.z_face, s.corner_r)
    shell -= rounded_slab(ix0, iy0, ix1, iy1, L.z_back - 1, 0, s.inner_corner_r)

    ox0, oy0, ox1, oy1 = L.opening
    shell -= box(ox0, oy0, -1, ox1 - ox0, oy1 - oy0, L.z_face + 2)

    hole_depth = insert.hole_depth or insert.length + profile.insert_extra_depth
    for cl in L.clamps:
        shell += cyl(cl.boss_x, cl.boss_y, 0, L.boss_d, L.boss_z)
        shell -= cyl(cl.boss_x, cl.boss_y, L.boss_z - 1, profile.insert_hole_d, hole_depth + 1)

    sx, sy = L.speaker
    ring_in, ring_out = L.ring
    shell += cyl(sx, sy, 0, ring_out, -s.ring_h) - cyl(sx, sy, 1, ring_in, -s.ring_h - 2)
    grille = hex_grille(sx, sy, speaker.outer_d - 2 * s.grille_rim, s.grille_hole,
                        s.grille_pitch, -1, L.z_face + 2)
    shell -= grille

    logos = logo_bodies(L, s, profile, grille.bounding_box())
    for b in logos.values():
        shell -= b
    return shell, logos, L


def clamp_shape(cl: Clamp, L: FrontLayout, profile: PrintProfile, s: FrontSettings) -> Part:
    """One clamp in the front frame: plate behind the ear, pegs forward through the holes."""
    back, front = L.clamp_z
    w = cl.x1 - cl.x0
    # the bar runs from the boss to the clamp's far end; the half circle closes the boss end
    far = cl.y0 if cl.boss_y - cl.y0 > cl.y1 - cl.boss_y else cl.y1
    part = box(cl.x0, min(far, cl.boss_y), back, w, abs(far - cl.boss_y), front - back)
    part += cyl(cl.boss_x, cl.boss_y, back, w, front - back)
    part -= cyl(cl.boss_x, cl.boss_y, back - 1, profile.screw_clear_d, front - back + 2)
    for h in cl.holes:
        part += cyl(h.x, h.y, front, h.d - 2 * profile.clearance_fit, s.peg_len)
    return part


def _on_bed(shape: Shape) -> Shape:
    bb = shape.bounding_box()
    return shape.translate((-bb.min.X, -bb.min.Y, -bb.min.Z))


def build_front(display: Display, speaker: Speaker, insert: HeatSetInsert,
                profile: PrintProfile, s: FrontSettings = FrontSettings()
                ) -> tuple[list[PrintedPart], FrontLayout, dict[str, Shape]]:
    """Printable parts, the layout, and the parts as assembled (front frame) for the checks."""
    shell, logos, L = front_shell(display, speaker, insert, profile, s)
    clamps = [clamp_shape(cl, L, profile, s) for cl in L.clamps]

    if not logos:
        front = PrintedPart("front", {"front": flip_face_down(shell)})
    else:
        # turn all bodies by the same move, so the logo stays in its pocket
        dz = shell.rotate(Axis.Y, 180).bounding_box().min.Z
        turn = lambda p: p.rotate(Axis.Y, 180).translate((0, 0, -dz))  # noqa: E731
        front = PrintedPart("front", {"front": turn(shell), **{k: turn(v) for k, v in logos.items()}},
                            {k: LOGO_COLOURS[k] for k in logos})

    # the clamps are all the same shape, turned: print one of them as many times as needed
    vols = {round(c.volume, 3) for c in clamps}
    if len(vols) == 1:
        pieces = [PrintedPart("display_clamp", {"display_clamp": _on_bed(clamps[0])},
                              count=len(clamps))]
    else:
        pieces = [PrintedPart(f"display_clamp_{i + 1}", {f"display_clamp_{i + 1}": _on_bed(c)})
                  for i, c in enumerate(clamps)]

    assembled = {"front": shell, **{f"clamp {i + 1}": c for i, c in enumerate(clamps)}}
    assembled.update(logos)
    return [front] + pieces, L, assembled

