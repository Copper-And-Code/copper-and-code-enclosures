# SPDX-License-Identifier: MIT
"""Each check of R9, R5 and R7 on a toy box."""
from build123d import Box, Cylinder, Pos

from cc_enclosures import checks

from .fixtures import CABLE, PROFILE

# a toy shell: a 60 x 40 x 20 box, 2 mm walls, open at the top
SHELL = Box(60, 40, 20) - Pos(0, 0, 2) * Box(56, 36, 20)
BOARD = Pos(0, 0, -4) * Box(40, 30, 1.6)          # inside the cavity
COLLIDER = Pos(29, 0, 0) * Box(6, 6, 6)            # pokes through the +X wall


def test_interference():
    r = checks.no_interference({"shell": SHELL, "board": BOARD})
    assert all(x.ok for x in r)
    r = checks.no_interference({"shell": SHELL, "thing": COLLIDER})
    assert not r[0].ok and "mm3" in r[0].detail


def test_port_opening():
    corridor = Pos(30, 0, 0) * Box(6, 8, 4)        # through the +X wall
    assert not checks.port_opening("usb", corridor, {"shell": SHELL}).ok
    shell_cut = SHELL - corridor
    assert checks.port_opening("usb", corridor, {"shell": shell_cut}).ok


def test_panel_depth_and_antenna():
    behind = Pos(-24, 0, 0) * Box(6, 10, 10)    # x -27..-21, board ends at -20
    assert checks.panel_depth("button", behind, {"board": BOARD}).ok
    assert not checks.panel_depth("button", behind, {"board": Pos(-24, 0, 0) * Box(2, 2, 2)}).ok
    keep_out = Pos(20, 0, 0) * Box(8, 20, 10)
    insert = Pos(20, 5, 0) * Cylinder(2.3, 4)
    assert not checks.antenna_keep_out("pico", keep_out, {"insert": insert}).ok
    assert checks.antenna_keep_out("pico", keep_out, {"insert": Pos(-20, 5, 0) * insert}).ok


def test_boss_wall_and_screw_path():
    assert checks.boss_wall("b1", 4.0 + 2 * 1.6, PROFILE).ok
    assert not checks.boss_wall("b1", 4.0 + 2 * 1.0, PROFILE).ok
    assert not checks.boss_wall("b1", 8.0, PROFILE.with_(insert_hole_d=None)).ok
    path = Pos(0, 0, 10) * Cylinder(1.6, 30)
    assert not checks.screw_path("b1", path, {"board": BOARD}).ok
    assert checks.screw_path("b1", Pos(25, 15, 0) * path, {"board": BOARD}).ok


def test_fits_printer():
    assert checks.fits_printer("shell", SHELL, PROFILE).ok
    assert checks.fits_printer("long", Box(240, 30, 10), PROFILE).ok
    assert not checks.fits_printer("too long", Box(250, 30, 10), PROFILE).ok
    assert not checks.fits_printer("too tall", Box(10, 10, 261), PROFILE).ok
    assert not checks.fits_printer("no margin", SHELL, PROFILE.with_(bed_margin=None)).ok
    # 240 mm fits the main nozzle's 256 - 10, not the dual-nozzle 235.5 - 10
    assert not checks.fits_printer("two colours", Box(240, 240, 10), PROFILE, two_nozzles=True).ok
    assert checks.fits_printer("two colours", Box(225, 240, 10), PROFILE, two_nozzles=True).ok


def test_flat_cable():
    assert checks.flat_cable(CABLE, fold_gap=6.0, run=20.0).ok      # r 3, needs 29.4 of 40
    tight = checks.flat_cable(CABLE, fold_gap=3.0, run=20.0)         # r 1.5 < 2
    assert not tight.ok and "bend" in tight.detail
    short = checks.flat_cable(CABLE, fold_gap=6.0, run=35.0)         # needs 44.4 > 40
    assert not short.ok and "needs" in short.detail


def test_one_solid_catches_a_floating_piece():
    from build123d import Compound
    whole = Box(10, 10, 2)
    split = Compound(children=[Box(10, 10, 2), Pos(30, 0, 0) * Box(5, 5, 2)])
    assert checks.all_ok(checks.one_solid("p", {"p": whole}))
    r = checks.one_solid("p", {"body": split})[0]
    assert not r.ok and r.subject == "p / body" and "2 solid" in r.detail


def test_boss_wall_without_any_wall_value_fails_cleanly():
    p = PROFILE.with_(boss_wall=None, min_wall=None)
    r = checks.boss_wall("b", 8.0, p)
    assert not r.ok and "not set" in r.detail


def test_interference_found_when_one_box_holds_the_other():
    # BoundBox.overlaps is false when one box contains the other: the check must not rely on it
    from build123d import Box, Pos
    from cc_enclosures.checks import no_interference
    shell = Box(100, 100, 20) - Box(96, 96, 20)          # a ring; its box holds the small part
    part = Pos(48.5, 0, 0) * Box(5, 5, 5)                 # half in the ring's wall
    (r,) = no_interference({"shell": shell, "part": part})
    assert not r.ok
