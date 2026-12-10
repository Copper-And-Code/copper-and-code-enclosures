# SPDX-License-Identifier: MIT
import pytest

from cc_enclosures.model import (Board, Hole, MissingData, Outline, PanelPart, View,
                                 missing_fields, require)
from cc_enclosures.parts import (button_panel, display_7in, insert_m3, pico_w, speaker_40,
                                  stm32h7_core_v13,
                                  usbc_extension_panel, usbc_panel_socket)

from .fixtures import BUTTON, INSERT, SOCKET


def test_none_stops_the_build_and_names_the_field():
    b = Board("toy", "test fixture", View.COMPONENT, pcb=Outline(50, None, 1.6),
              mount_holes=[Hole(3, 3, None)], max_height_top=5, max_height_bottom=None)
    with pytest.raises(MissingData) as e:
        require(b)
    assert e.value.missing == ["toy.pcb.h", "toy.mount_holes[0].d", "toy.max_height_bottom"]


def test_empty_mount_holes_and_placeholder_source_are_missing():
    b = Board("toy", "measured by owner, <date>", View.COMPONENT, pcb=Outline(1, 1, 1),
              mount_holes=[], max_height_top=1, max_height_bottom=1)
    assert set(missing_fields(b)) == {"toy.source", "toy.mount_holes (empty)"}


def test_complete_fixtures_pass():
    require(INSERT, BUTTON, SOCKET)


def test_panel_part_takes_one_kind_of_cutout():
    with pytest.raises(ValueError):
        PanelPart("x", "t", View.FRONT, "usb_c", 1, 2, 3, 4, 5, hole_d=3, cut_w=9, cut_h=3)
    p = PanelPart("x", "t", View.FRONT, "usb_c", 1, 2, 3, 4, 5)
    assert "x.hole_d or cut_w/cut_h" in missing_fields(p)


def test_repo_part_files_name_a_real_source():
    for mod in (insert_m3, button_panel, usbc_panel_socket, usbc_extension_panel, pico_w,
                stm32h7_core_v13, display_7in, speaker_40):
        assert mod.PART.source and "<" not in mod.PART.source, mod.__name__


def test_require_fields_checks_only_what_is_asked():
    from cc_enclosures.model import require_fields
    require_fields(BUTTON, "hole_d")
    p = PanelPart("x", "t", View.FRONT, "usb_c", None, None, None, None, None, cut_w=9, cut_h=3)
    require_fields(p, "cut_w|hole_d", "cut_h")
    with pytest.raises(MissingData) as e:
        require_fields(p, "depth_behind")
    assert e.value.missing == ["x.depth_behind"]


def test_pico_w_holes_match_the_datasheet_figure():
    holes = pico_w.PART.mount_holes
    assert sorted((h.x, h.y) for h in holes) == [(4.8, 2.0), (4.8, 49.0), (16.2, 2.0), (16.2, 49.0)]
    assert {h.d for h in holes} == {2.1}
    assert missing_fields(pico_w.PART) == []


def test_core_v13_is_complete():
    assert missing_fields(stm32h7_core_v13.PART) == []


def test_display_7in_is_complete():
    assert missing_fields(display_7in.PART) == []


def test_speaker_40_is_complete():
    assert missing_fields(speaker_40.PART) == []


def test_power_socket_is_complete():
    assert missing_fields(usbc_panel_socket.PART) == []
