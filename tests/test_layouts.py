"""Experimental monumental layout archetypes (docs/COMPOSITION.md, ukiyo/layouts.py)."""
import numpy as np
import pytest
from ukiyo import compose as C, layouts as L
from digest import scene_digest


def digest(**kw):
    return scene_digest(C.build(kw))


@pytest.mark.parametrize("A", [1.6, 0.625])
def test_explicit_classic_is_the_default(A):
    for s in (1, 5):
        assert digest(seed=s, aspect=A, layout="classic") == digest(seed=s, aspect=A)


def test_auto_choice_is_keyed_and_draws_nothing_for_forced_layouts():
    picks = [L.choose(dict(layout="auto"), s, 1.6) for s in range(1, 31)]
    assert picks == [L.choose(dict(layout="auto"), s, 1.6) for s in range(1, 31)]
    assert set(picks) <= set(L.ARCHETYPES)
    for lay in L.ARCHETYPES:
        assert L.choose(dict(layout=lay), 7, 1.6) == lay
    assert L.choose({}, 7, 1.6) == "classic"


def test_auto_that_picks_classic_is_byte_identical_to_classic():
    s = next(s for s in range(1, 60) if L.choose(dict(layout="auto"), s, 1.6) == "classic")
    assert digest(seed=s, aspect=1.6, layout="auto") == digest(seed=s, aspect=1.6)


def test_auto_is_deterministic():
    s = next(s for s in range(1, 60) if L.choose(dict(layout="auto"), s, 1.6) != "classic")
    assert digest(seed=s, aspect=1.6, layout="auto") == digest(seed=s, aspect=1.6, layout="auto")


def test_unknown_layout_raises():
    with pytest.raises(ValueError):
        C.build(dict(seed=1, layout="diagonal"))


@pytest.mark.parametrize("comp", ["turbulent", "ornamental", "atmospheric"])
def test_other_compositions_ignore_layout(comp):
    assert digest(composition=comp, seed=3, layout="close") == digest(composition=comp, seed=3)


def _finite(sc):
    for o in sc.ops:
        arrs = [o["pts"]] if "pts" in o else o.get("polys", [o.get("xy")])
        for a in arrs:
            assert np.isfinite(np.asarray(a, float)).all()


@pytest.mark.parametrize("lay", ["close", "framed", "far"])
@pytest.mark.parametrize("A", [1.6, 0.625, 2.4])
def test_archetypes_build_finite_and_record_layout(lay, A):
    for s in (2, 9):
        sc = C.build(dict(seed=s, aspect=A, layout=lay))
        _finite(sc)
        info = sc.meta["layout_info"]
        assert info["layout"] == lay
        tx, ty = info["tip_xy"]
        assert 0 <= tx <= A and 0 <= ty <= 1, "hero lip tip off-frame"
        if lay == "close":
            assert info["curl_in_frame"]


def test_framed_near_element_is_a_swell_by_default():
    kinds = [C.build(dict(seed=s, aspect=1.6, layout="framed")).meta["layout_info"]["near"]["kind"]
             for s in range(1, 9)]
    assert kinds.count("swell") >= 6


def test_far_tip_rule_uses_the_hero_height():
    sc = C.build(dict(seed=4, aspect=1.6, layout="far"))
    assert sc.meta["layout_info"]["tip_min"] == pytest.approx(0.65)   # f=0.8 of the height, capped
    sc0 = C.build(dict(seed=4, aspect=1.6, layout="far", tip_view=0))
    assert sc0.meta["layout_info"]["tip_min"] < 0.65
