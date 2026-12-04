"""Checks for the experimental cross-section (section=trough, Step 2).

Run from the repository root:  python -m pytest -q tests
"""
import numpy as np
import pytest
from shapely.geometry import Polygon

from ukiyo import compose, wave as W, waveart as WA
from digest import scene_digest

SECTION_KEYS = {"section", "trough_depth", "back_rise", "sea_level", "plane_clear", "lip_clear"}


def build(comp, seed, **kw):
    return compose.build(dict(composition=comp, seed=seed, aspect=1.6, **kw))


def record_waves(comp, seed, **kw):
    """(input params, Wave) for every Wave constructed while building."""
    out = []
    Orig = W.Wave

    class Rec(Orig):
        def __init__(self, rng, p):
            pin = dict(p)
            super().__init__(rng, p)
            out.append((pin, self))
    W.Wave = Rec
    try:
        build(comp, seed, **kw)
    finally:
        W.Wave = Orig
    return out


@pytest.mark.parametrize("case", [("monumental", 5), ("monumental", 16), ("turbulent", 8)])
def test_trough_draws_nothing_from_the_shared_streams(case):
    """Every wave samples exactly the same parameters as in flat mode; the
    section values come only from their own keyed streams."""
    flat = record_waves(*case)
    tr = record_waves(*case, section="trough")
    assert len(flat) == len(tr)
    for (pf, _), (pt, _) in zip(flat, tr):
        assert {k: v for k, v in pt.items() if k not in SECTION_KEYS} == pf


@pytest.mark.parametrize("comp", ["ornamental", "atmospheric"])
def test_trough_leaves_other_intentions_unchanged(comp):
    assert scene_digest(build(comp, 3, section="trough")) == scene_digest(build(comp, 3))


def test_trough_keeps_sky_and_accents():
    a, b = build("monumental", 7), build("monumental", 7, section="trough")
    keep = lambda sc: [o for o in sc.ops if o["tag"] in ("sky", "sun", "land", "mist")]
    from digest import op_digest
    assert [op_digest(o) for o in keep(a)] == [op_digest(o) for o in keep(b)]


@pytest.mark.parametrize("seed", range(1, 11))
def test_trough_geometry_valid_and_clear(seed):
    for comp in ("monumental", "turbulent"):
        for p, wv in record_waves(comp, seed, section="trough"):
            assert Polygon(wv.body).is_valid
            assert np.isfinite(wv.body).all()
            if wv.breaking and wv.trough_mode:
                assert wv.fail is None, (comp, seed, wv.fail)
                assert wv.lip[-1][1] >= p["sea_level"] + p["plane_clear"] - 1e-9
                assert wv.tip_gap() >= p["lip_clear"] - 1e-9
                assert wv.trough[1] < 0                       # trough below the base line


def test_trough_chart_has_no_fold_over_30_monumental_seeds():
    n = 0
    for seed in range(1, 31):
        for _, wv in record_waves("monumental", seed, section="trough"):
            if wv.breaking:
                rep = wv.chart().fold_report()
                assert rep["finite"] and rep["negative"] == 0, (seed, rep)
                n += 1
    assert n >= 30


@pytest.mark.parametrize("seed", [2, 9, 21])
def test_unpeek_replay_rebuilds_the_trough_hero(seed):
    heroes = [wv.body for p, wv in record_waves("monumental", seed, section="trough") if p.get("back_tail") == 3.0]
    assert len(heroes) in (1, 2)
    if len(heroes) == 2:
        assert np.array_equal(heroes[0], heroes[1])


def test_trough_is_deterministic_and_back_rise_switch_works():
    a = build("monumental", 12, section="trough", bands_model="chart")
    b = build("monumental", 12, section="trough", bands_model="chart")
    assert scene_digest(a) == scene_digest(b)
    c = build("monumental", 12, section="trough", back_rise=0)
    assert all(p.get("back_rise", 0) == 0 for p, _ in record_waves("monumental", 12, section="trough", back_rise=0))
    assert scene_digest(c) != scene_digest(build("monumental", 12, section="trough"))
