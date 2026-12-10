# SPDX-License-Identifier: MIT
import pytest

from cc_enclosures.checks import all_ok
from cc_enclosures.layouts import wall_v13
from cc_enclosures.profile import X2D_PLA_START as P


@pytest.mark.slow
def test_wall_case_builds_and_passes_its_checks():
    parts, results = wall_v13.build(P)
    assert all_ok(results), [str(r) for r in results if not r.ok]
    assert {p.name for p in parts} >= {"front", "wall_back"}


@pytest.mark.slow
def test_the_wall_case_takes_the_printed_tray():
    # the taller front changes nothing on the tray: the owner's printed one fits
    from cc_enclosures.layouts import desk_v13
    _, _, T_wall, *_ = wall_v13.assemble(P)
    _, T_desk, *_ = desk_v13.assemble(P)
    assert T_wall == T_desk
