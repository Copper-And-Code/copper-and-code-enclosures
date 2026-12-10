# SPDX-License-Identifier: MIT
import pytest
from build123d import Box, Mesher, Pos

from cc_enclosures.export import export_part
from cc_enclosures.printed import PrintedPart
from cc_enclosures.jigs.coupon import build_coupon
from cc_enclosures.model import DataConflict, MissingData

from .fixtures import BUTTON, INSERT, PROFILE, SOCKET


def test_coupon_is_one_valid_solid_per_part():
    parts = build_coupon(INSERT, BUTTON, SOCKET, PROFILE)
    assert [p.name for p in parts] == ["coupon_plate", "coupon_peg"]
    for p in parts:
        shape = p.combined()
        assert shape.is_valid and len(shape.solids()) == 1


def test_two_builds_are_identical(tmp_path):
    a = [export_part(p, tmp_path / "a") for p in build_coupon(INSERT, BUTTON, SOCKET, PROFILE)]
    b = [export_part(p, tmp_path / "b") for p in build_coupon(INSERT, BUTTON, SOCKET, PROFILE)]
    assert a == b   # same files, volumes, bounding boxes and STL bytes (stl_sha256)


def test_logo_as_second_body_in_3mf(tmp_path):
    face = Box(40, 40, 3)
    logo = Pos(0, 0, 1.2) * Box(20, 10, 0.6)
    part = PrintedPart("front", {"face": face - logo, "logo": logo}, {"logo": "orange"})
    s = export_part(part, tmp_path)
    assert s["files"] == ["front.step", "front.stl", "front.3mf"]
    bodies = Mesher().read(tmp_path / "front.3mf")
    assert sorted(b.label for b in bodies) == ["face", "logo"]


def test_3mf_bodies_stay_where_the_part_has_them(tmp_path):
    face = Pos(100, 0, 0) * Box(40, 40, 3)
    logo = Pos(100, 0, 1.2) * Box(20, 10, 0.6)
    part = PrintedPart("front", {"face": face - logo, "logo": logo}, {"logo": "orange"})
    export_part(part, tmp_path)
    read = {b.label: b.bounding_box() for b in Mesher().read(tmp_path / "front.3mf")}
    for name, solid in part.bodies.items():
        want, got = solid.bounding_box(), read[name]
        for a, b in ((want.min, got.min), (want.max, got.max)):
            assert (a - b).length < 1e-3, name


def test_coupon_can_carry_one_column():
    from cc_enclosures.jigs.coupon import CouponSettings
    parts = build_coupon(INSERT, BUTTON, SOCKET, PROFILE, CouponSettings(columns="B", name="cb"))
    assert [p.name for p in parts] == ["cb_plate"]
    shape = parts[0].combined()
    assert shape.is_valid and len(shape.solids()) == 1


def test_plate_thickness_stays_inside_every_panel_range():
    from dataclasses import replace

    from cc_enclosures.jigs.coupon import CouponSettings
    thin = replace(BUTTON, panel_min=None, panel_max=1.5)
    plate = build_coupon(INSERT, thin, SOCKET, PROFILE, CouponSettings(columns="B"))[0]
    assert plate.combined().bounding_box().size.Z == pytest.approx(1.5)
    # the socket of the fixtures allows 3 at most: a button that needs 3.5 cannot share a plate
    thick = replace(BUTTON, panel_min=3.5)
    with pytest.raises(DataConflict):
        build_coupon(INSERT, thick, SOCKET, PROFILE)


def test_engraved_value_equals_the_cut_value():
    from cc_enclosures.jigs.coupon import _fmt
    assert [_fmt(v) for v in (7.1, 7.15, 4.0, 4.05, 7.1 + 0.2, 0.1, 0.15)] == [
        "7.1", "7.15", "4.0", "4.05", "7.3", ".10", ".15"]
    with pytest.raises(DataConflict):
        _fmt(7.125)


def test_unset_profile_value_is_named():
    with pytest.raises(MissingData) as e:
        build_coupon(INSERT, BUTTON, SOCKET, PROFILE.with_(skin=None))
    assert e.value.missing == ["profile.skin"]
