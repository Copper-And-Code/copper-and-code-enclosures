# SPDX-License-Identifier: MIT
import dataclasses

import pytest

from cc_enclosures.checks import all_ok
from cc_enclosures.layouts import tray_v13
from cc_enclosures.model import DataConflict
from cc_enclosures.profile import X2D_PLA_START as P
from cc_enclosures.shells.front import front_layout
from cc_enclosures.shells.tray import tray_layout


def _layouts(display=tray_v13.DISPLAY):
    F = front_layout(display, tray_v13.SPEAKER, tray_v13.INSERT, P, tray_v13.FRONT)
    return F, tray_layout(tray_v13.BOARD, display, tray_v13.INSERT, P, F)


def test_tray_builds_and_passes_its_checks():
    parts, results = tray_v13.build(P)
    assert all_ok(results), [str(r) for r in results if not r.ok]
    assert {p.name: p.count for p in parts} == {"tray": 1, "tray_spacer": 4}


def test_board_connector_on_the_cable_and_far_enough_back():
    F, T = _layouts()
    cab = tray_v13.DISPLAY.cable
    assert T.fpc_xy[1] == pytest.approx(cab.exit_offset)
    assert -tray_v13.DISPLAY.outline.thickness - T.z_board[0] >= cab.min_rise - 1e-9


def test_tray_refuses_a_cable_without_rise():
    cab = dataclasses.replace(tray_v13.DISPLAY.cable, min_rise=None)
    with pytest.raises(DataConflict):
        _layouts(dataclasses.replace(tray_v13.DISPLAY, cable=cab))


def test_pico_antenna_below_the_display_and_amp_in_its_cradle():
    F = front_layout(tray_v13.DISPLAY, tray_v13.SPEAKER, tray_v13.INSERT, P, tray_v13.FRONT)
    T = tray_layout(tray_v13.BOARD, tray_v13.DISPLAY, tray_v13.INSERT, P, F, tray_v13.SETTINGS,
                    tray_v13.PICO, tray_v13.AMP)
    ko = tray_v13.PICO.keep_out[0]
    assert T.pico.y0 + ko.y + ko.h <= -P.clearance_board + 1e-9   # below the display's edge
    assert T.amp.x1 <= T.board_x                                    # beside the core board
    assert T.pico.x0 >= T.amp.x1


def test_board_usb_edge_at_the_e_wall_and_small_boards_on_the_w_half():
    F = front_layout(tray_v13.DISPLAY, tray_v13.SPEAKER, tray_v13.INSERT, P, tray_v13.FRONT)
    T = tray_layout(tray_v13.BOARD, tray_v13.DISPLAY, tray_v13.INSERT, P, F, tray_v13.SETTINGS,
                    tray_v13.PICO, tray_v13.AMP)
    b = tray_v13.BOARD
    e_edge = T.at(b.pcb.w, 0)[0]
    assert F.inner[2] - e_edge < 2 * P.clearance_board + T.boss_d     # USB-C edge at the E wall
    assert T.fpc_xy[0] == pytest.approx(T.board_x + b.fpc.x)          # connector faces W
    assert T.amp.x1 < T.pico.x0 and T.pico.x1 < T.board_x            # W half: amp, Pico, board
    assert T.amp.y0 - P.clearance_board - P.min_wall == pytest.approx(T.outline[1])


def test_spacers_and_board_follow_the_printed_tray():
    # owner, 2026-12-09: the display's tallest back part is 12; the plate
    # 2 behind it, so the spacers come to 3.2; the board on the printed tray's 8.45 standoffs
    F, T = _layouts()
    assert T.z_plate[1] == pytest.approx(-(12.0 + 2.0))
    assert T.spacer_z[0] - T.spacer_z[1] == pytest.approx(3.2)
    assert T.z_plate[0] - T.z_board[1] == pytest.approx(8.45)
