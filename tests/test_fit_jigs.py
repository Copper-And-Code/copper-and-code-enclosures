# SPDX-License-Identifier: MIT
from dataclasses import replace

import pytest
from build123d import GeomType

from cc_enclosures import checks
from cc_enclosures.jigs.fit import build_board_jig, build_display_jig, standoffs_on_frame
from cc_enclosures.layouts import fit_v13
from cc_enclosures.model import DataConflict, Hole, MissingData
from cc_enclosures.parts.display_7in import PART as DISPLAY
from cc_enclosures.parts.stm32h7_core_v13 import PART as BOARD
from cc_enclosures.profile import X2D_PLA_START


def _peg_tops(shape):
    top = shape.bounding_box().max.Z
    return sorted((round(e.arc_center.X, 2), round(e.arc_center.Y, 2)) for e in shape.edges()
                  if e.geom_type == GeomType.CIRCLE and abs(e.arc_center.Z - top) < 1e-6)


def test_fit_jigs_build_and_pass():
    parts, results = fit_v13.build(X2D_PLA_START)
    assert checks.all_ok(results), checks.report(results)
    for p in parts:
        shape = p.combined()
        assert shape.is_valid and len(shape.solids()) == 1


def test_pegs_sit_under_the_part_holes():
    parts, _ = fit_v13.build(X2D_PLA_START)
    board_jig, display_jig = (p.combined() for p in parts)
    assert _peg_tops(board_jig) == sorted((round(h.x, 2), round(h.y, 2)) for h in BOARD.mount_holes)
    assert _peg_tops(display_jig) == sorted((h.x, h.y) for h in DISPLAY.mount_holes)


def _peg_diameters(shape):
    top = shape.bounding_box().max.Z
    return {(round(e.arc_center.X, 2), round(e.arc_center.Y, 2)): round(2 * e.radius, 2)
            for e in shape.edges()
            if e.geom_type == GeomType.CIRCLE and abs(e.arc_center.Z - top) < 1e-6}


def test_each_peg_is_sized_for_its_own_hole():
    holes = [Hole(4.0, 4.0, 3.2), Hole(80.0, 4.0, 2.1), Hole(4.0, 50.0, 3.2), Hole(80.0, 50.0, 2.1)]
    jig = build_board_jig(replace(BOARD, mount_holes=holes), X2D_PLA_START, "t").combined()
    fit = 2 * X2D_PLA_START.clearance_fit
    assert _peg_diameters(jig) == {(h.x, h.y): round(h.d - fit, 2) for h in holes}


def test_display_without_holes_is_refused_by_name():
    with pytest.raises(MissingData) as e:
        build_display_jig(replace(DISPLAY, mount_holes=None), X2D_PLA_START, "t")
    assert "mount_holes" in e.value.missing[0]
    with pytest.raises(DataConflict):
        build_display_jig(replace(DISPLAY, mount="tabs", mount_holes=None), X2D_PLA_START, "t")


def test_unset_profile_value_is_named():
    with pytest.raises(MissingData) as e:
        build_board_jig(BOARD, X2D_PLA_START.with_(clearance_fit=None), "t")
    assert e.value.missing == ["profile.clearance_fit"]


def test_standoff_over_the_frame_opening_fails_the_check():
    o = DISPLAY.outline
    assert standoffs_on_frame("d", DISPLAY.mount_holes, o.w, o.h, X2D_PLA_START).ok
    inner = DISPLAY.mount_holes + [Hole(15.0, 50.0, 3.0)]
    r = standoffs_on_frame("d", inner, o.w, o.h, X2D_PLA_START)
    assert not r.ok and "(15, 50)" in r.detail
    # and the build itself notices the floating standoff
    jig = build_display_jig(replace(DISPLAY, mount_holes=inner), X2D_PLA_START, "t")
    assert not checks.all_ok(checks.one_solid(jig.name, jig.bodies))
