# SPDX-License-Identifier: MIT
import pytest

from cc_enclosures.checks import all_ok
from cc_enclosures.layouts import usb_jig_v13
from cc_enclosures.profile import X2D_PLA_START as P


@pytest.mark.slow
def test_usb_jig_builds_sits_on_the_back_and_frames_the_opening():
    parts, results = usb_jig_v13.build(P)
    assert all_ok(results), [str(r) for r in results if not r.ok]
    assert [p.name for p in parts] == ["usb_cut_jig"]
