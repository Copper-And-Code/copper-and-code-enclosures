# SPDX-License-Identifier: MIT
import pytest

from cc_enclosures.checks import all_ok
from cc_enclosures.layouts import desk_v13
from cc_enclosures.model import DataConflict
from cc_enclosures.profile import X2D_PLA_START as P
from cc_enclosures.shells.back import BackSettings


def _ok_but_known(results):
    """All checks pass but the corner walls: open on the back the owner keeps (2026-12-07)."""
    failed = [r for r in results if not r.ok]
    return all(r.check == "corner walls" for r in failed)


@pytest.mark.slow
def test_desk_back_builds_and_passes_its_checks():
    parts, results = desk_v13.build(P)
    assert _ok_but_known(results), [str(r) for r in results if not r.ok]


def test_back_profile_stands_upright_on_the_desk():
    _, _, B, *_ = desk_v13.assemble(P, BackSettings(tilt=20))
    A, Bp, C, D = B.poly
    # the back face is upright in the world: B and C have the same world forward position
    assert desk_v13._forward(Bp, 20) == pytest.approx(desk_v13._forward(C, 20))
    # the desk face is level: C and D at the same world height
    up = (0.9396926207859084, 0.3420201433256687)
    assert C[0] * up[0] + C[1] * up[1] == pytest.approx(D[0] * up[0] + D[1] * up[1])


def test_tilt_out_of_range_is_refused():
    with pytest.raises(DataConflict):
        desk_v13.assemble(P, BackSettings(tilt=70))


@pytest.mark.slow
def test_usb_wells_cut_through_the_e_wall(monkeypatch):
    # test-only port positions: the real ones wait for the owner's readings
    import dataclasses
    from cc_enclosures.layouts import tray_v13
    from cc_enclosures.model import Edge, Port
    ports = [Port(f"USB-C {i}", "usb_c", Edge.E, off, 1.6, 9.0, 3.2, 0.0)
             for i, off in enumerate((8.0, 22.0))]
    monkeypatch.setattr(tray_v13, "BOARD", dataclasses.replace(tray_v13.BOARD, ports=ports))
    F, T, B, back, *_ = desk_v13.assemble(P)
    assert len(B.usb) == 2
    s = desk_v13.SETTINGS
    for y, z in B.usb:
        # the well is open: a line across the wall at its centre meets no material
        from cc_enclosures.features.basic import box
        probe = box(F.inner[2] - 0.5, y - 0.5, z - 0.5, F.outer[2] - F.inner[2] + 1, 1, 1)
        assert (back & probe).volume < 1e-6
        assert y - s.usb_well[0] / 2 > F.outer[1] and z < F.z_back
    parts, results = desk_v13.build(P)
    assert _ok_but_known(results), [str(r) for r in results if not r.ok]


@pytest.mark.slow
def test_final_desk_case_passes_every_check_corners_included():
    # owner, 2026-12-08: taller front with the colour logo, concentric inner corners
    from cc_enclosures.layouts import desk_v13_logo
    parts, results = desk_v13_logo.build(P)
    assert all_ok(results), [str(r) for r in results if not r.ok]
    assert any(r.check == "corner walls" and r.ok for r in results)
    assert {p.name for p in parts} >= {"front", "desk_back"}
