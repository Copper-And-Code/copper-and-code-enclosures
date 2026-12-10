# SPDX-License-Identifier: MIT
import pytest

from cc_enclosures import checks
from cc_enclosures.layouts import front_v13
from cc_enclosures.parts.display_7in import PART as DISPLAY
from cc_enclosures.parts.insert_m3 import PART as INSERT
from cc_enclosures.parts.speaker_40 import PART as SPEAKER
from cc_enclosures.profile import X2D_PLA_START
from cc_enclosures.shells.front import FrontSettings, build_front, front_layout


def test_front_builds_and_every_check_passes():
    parts, results = front_v13.build(X2D_PLA_START)
    assert checks.all_ok(results), checks.report(results)
    assert [(p.name, p.count) for p in parts] == [("front", 1), ("display_clamp", 4)]


def test_clamps_peg_every_display_hole_once():
    L = front_layout(DISPLAY, SPEAKER, INSERT, X2D_PLA_START)
    pegged = sorted((h.x, h.y) for cl in L.clamps for h in cl.holes)
    assert pegged == sorted((h.x, h.y) for h in DISPLAY.mount_holes)
    # every boss lies outside the display's outline
    o = DISPLAY.outline
    for cl in L.clamps:
        assert cl.boss_y + L.boss_d / 2 < 0 or cl.boss_y - L.boss_d / 2 > o.h


def test_opening_shows_the_whole_active_area_and_stays_on_the_glass():
    L = front_layout(DISPLAY, SPEAKER, INSERT, X2D_PLA_START)
    a, g = DISPLAY.active, DISPLAY.glass
    x0, y0, x1, y1 = L.opening
    assert x0 < a.x and y0 < a.y and x1 > a.x + a.w and y1 > a.y + a.h
    assert x0 > g.x and y0 > g.y and x1 < g.x + g.w and y1 < g.y + g.h


@pytest.mark.slow
def test_logo_variant_is_a_two_body_front_in_register():
    parts, results = front_v13.build(X2D_PLA_START, FrontSettings(logo=True))
    assert checks.all_ok(results), checks.report(results)
    front = parts[0]
    assert sorted(front.bodies) == ["front", "logo"]
    assert checks.overlap_volume(front.bodies["front"], front.bodies["logo"]) < 1e-3
    lb = front.bodies["logo"].bounding_box()
    assert lb.min.Z == pytest.approx(0, abs=1e-6)            # on the bed: face down
    assert lb.size.X == pytest.approx(FrontSettings().logo_w)


@pytest.mark.slow
def test_three_colour_logo_splits_the_inlay_exactly():
    from cc_enclosures.shells.front import front_shell
    s = FrontSettings(logo=True, logo_colours=True)
    shell, logos, L = front_shell(DISPLAY, SPEAKER, INSERT, X2D_PLA_START, s)
    assert sorted(logos) == ["logo_blue", "logo_copper", "logo_light"]
    names = sorted(logos)
    for i, a in enumerate(names):                     # no two colours share material
        assert checks.overlap_volume(shell, logos[a]) < 1e-3
        for b in names[i + 1:]:
            assert checks.overlap_volume(logos[a], logos[b]) < 1e-3
    # together they are the whole outline: nothing lost between the colours
    plain, _, _ = front_shell(DISPLAY, SPEAKER, INSERT, X2D_PLA_START, FrontSettings())
    pocket = plain.volume - shell.volume
    assert sum(v.volume for v in logos.values()) == pytest.approx(pocket, rel=1e-4)
    # in register: 40 wide, centred where the mono logo goes
    bb = logos["logo_copper"].fuse(logos["logo_light"], logos["logo_blue"]).bounding_box()
    assert bb.size.X == pytest.approx(s.logo_w, abs=1e-3)
    assert bb.center().X == pytest.approx(L.logo[0], abs=1e-3)


def test_clamps_clear_the_walls_by_a_clearance():
    from cc_enclosures.parts.display_7in import PART as D
    from cc_enclosures.parts.insert_m3 import PART as I
    from cc_enclosures.parts.speaker_40 import PART as S
    from cc_enclosures.profile import X2D_PLA_START as P
    from cc_enclosures.shells.front import front_layout
    L = front_layout(D, S, I, P)
    x0, y0, x1, y1 = L.inner
    for cl in L.clamps:
        assert cl.x0 - x0 >= P.clearance_board and x1 - cl.x1 >= P.clearance_board
        assert cl.y0 - y0 >= P.clearance_board and y1 - cl.y1 >= P.clearance_board - 1e-9


@pytest.mark.slow
def test_colour_logo_by_the_grille():
    # owner, 2026-12-08: chip at the grille's height, as far from the right edge as the grille
    # from the left one
    from cc_enclosures.features.basic import hex_grille
    from cc_enclosures.shells.front import front_shell
    s = FrontSettings(logo=True, logo_colours=True, logo_by_grille=True)
    _, logos, L = front_shell(DISPLAY, SPEAKER, INSERT, X2D_PLA_START, s)
    g = hex_grille(*L.speaker, SPEAKER.outer_d - 2 * s.grille_rim, s.grille_hole,
                   s.grille_pitch, -1, 4).bounding_box()
    whole = logos["logo_copper"].fuse(logos["logo_light"], logos["logo_blue"])
    chip = max(whole.solids(), key=lambda v: v.volume).bounding_box()
    assert L.outer[2] - whole.bounding_box().max.X == pytest.approx(g.min.X - L.outer[0], abs=1e-3)
    assert chip.center().Y == pytest.approx(g.center().Y, abs=1e-3)


def test_wordmark_between_the_grille_and_the_logo():
    # owner, 2026-12-09: "COPPER & CODE" between the grille and the logo, centred between them
    # on the grille's height, each word in the logo's body of its colour
    from cc_enclosures.features.basic import hex_grille
    from cc_enclosures.shells.front import front_shell
    base = FrontSettings(logo=True, logo_colours=True, logo_by_grille=True)
    s = FrontSettings(logo=True, logo_colours=True, logo_by_grille=True, wordmark=True)
    _, plain, _ = front_shell(DISPLAY, SPEAKER, INSERT, X2D_PLA_START, base)
    _, logos, L = front_shell(DISPLAY, SPEAKER, INSERT, X2D_PLA_START, s)
    assert set(logos) == {"logo_copper", "logo_light", "logo_blue"}
    g = hex_grille(*L.speaker, SPEAKER.outer_d - 2 * s.grille_rim, s.grille_hole,
                   s.grille_pitch, -1, 4).bounding_box()
    logo_x0 = min(b.bounding_box().min.X for b in plain.values())
    words = {k: logos[k] - plain[k] for k in logos}
    assert all(w.volume > 1 for w in words.values())
    bb = words["logo_copper"].fuse(words["logo_light"], words["logo_blue"]).bounding_box()
    assert bb.size.X == pytest.approx(s.wordmark_w, abs=1e-3)
    assert bb.min.X - g.max.X == pytest.approx(logo_x0 - bb.max.X, abs=1e-3)
    assert bb.min.X - g.max.X >= X2D_PLA_START.min_wall
    assert bb.center().Y == pytest.approx(g.center().Y, abs=1e-3)
    # words in reading order: COPPER, &, CODE
    xs = [words[k].bounding_box().center().X for k in ("logo_copper", "logo_light", "logo_blue")]
    assert xs == sorted(xs)
