"""Regression checks for determinism, stream isolation and the experimental
cross-section chart (bands_model=chart).

Run from the repository root:  python -m pytest -q tests
"""
import json
import os
import numpy as np
import pytest
from shapely.geometry import Polygon

from ukiyo import compose, waveart as WA
from ukiyo import render
from digest import scene_digest

HERE = os.path.dirname(__file__)
FIX = json.load(open(os.path.join(HERE, "fixtures", "main_digests.json")))
BAND_TAGS = ("band", "contour")     # the only tags the chart model may change


def build(comp, seed, **kw):
    # flag tests run on the v1 base (water=v1, the pre-2026-12-03 default)
    return compose.build(dict(dict(composition=comp, seed=seed, aspect=1.6, water="v1"), **kw))


def waves_of(comp, seed, **kw):
    """Build a scene and return it with every Wave emitted into it."""
    seen = []
    orig = WA.emit_wave

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        seen.append(wv)
        return orig(sc, wv, pl, st, rng, tagz)
    WA.emit_wave = rec
    try:
        sc = build(comp, seed, **kw)
    finally:
        WA.emit_wave = orig
    return sc, seen


# ---------------------------------------------------------------- determinism
@pytest.mark.parametrize("model", ["offset", "chart"])
@pytest.mark.parametrize("case", [("monumental", 5), ("turbulent", 8)])
def test_same_seed_same_geometry(case, model):
    a = build(*case, bands_model=model)
    b = build(*case, bands_model=model)
    assert scene_digest(a) == scene_digest(b)


@pytest.mark.parametrize("key", sorted(FIX["cases"]))
def test_water_v1_matches_main_fixture(key):
    """water=v1 (the old default: offset bands, flat section) is unchanged
    from the baseline revision, so old seeds reproduce with water=v1.
    Digests are backend-specific: regenerate the fixture on a new platform
    from the baseline revision, never from this branch."""
    comp, seed = key.split(":")
    assert scene_digest(build(comp, int(seed))) == FIX["cases"][key]["all"]


# ---------------------------------------------------------------- isolation
@pytest.mark.parametrize("case", [("monumental", 1), ("monumental", 12), ("turbulent", 3),
                                  ("ornamental", 2), ("atmospheric", 1)])
def test_chart_changes_only_band_and_engraving_ops(case):
    """Silhouettes, key lines, foam, sea, sky and every later wave are
    identical; only band/contour ops differ."""
    off = build(*case)
    ch = build(*case, bands_model="chart")
    assert scene_digest(ch, BAND_TAGS) == scene_digest(off, BAND_TAGS)


def test_chart_silhouette_pixels_identical():
    off = build("monumental", 5)
    ch = build("monumental", 5, bands_model="chart")
    a = render.render(off, 480, 300, "silhouette", seed=5)
    b = render.render(ch, 480, 300, "silhouette", seed=5)
    assert np.array_equal(a, b)


def test_chart_flag_alone_is_inert_without_bands_and_engraving():
    kw = dict(bands=0.0, engraving=0.0)
    assert scene_digest(build("monumental", 9, bands_model="chart", **kw)) == \
        scene_digest(build("monumental", 9, **kw))


def test_chart_bands_draw_fixed_count():
    """chart_bands consumes the same number of draws whatever the wave."""
    _, waves = waves_of("turbulent", 4)
    br = [w for w in waves if w.breaking][:4]
    nxt = []
    for wv in br:
        r = np.random.default_rng(123)
        WA.chart_bands(r, wv)
        nxt.append(r.uniform())
    ref = np.random.default_rng(123)
    ref.uniform(size=2 + WA.CHART_KMAX * 11)
    assert len(set(nxt)) == 1 and nxt[0] == ref.uniform()


# ---------------------------------------------------------------- validity
@pytest.mark.parametrize("case", [("monumental", s) for s in (1, 5, 13, 20)] + [("turbulent", 8)])
def test_polygons_valid_and_finite(case):
    sc, waves = waves_of(*case, bands_model="chart")
    for o in sc.ops:
        arrs = o["polys"] if o["k"] == "multi" else [o["pts"] if "pts" in o else o["xy"]]
        assert all(np.isfinite(a).all() for a in arrs)
    for k, wv in enumerate(waves):
        assert Polygon(wv.body).is_valid
        if wv.breaking:
            for poly, _, _ in WA.chart_bands(np.random.default_rng(k), wv):
                assert np.isfinite(poly).all() and Polygon(poly).is_valid


def test_chart_has_no_fold_over_30_monumental_seeds():
    n = 0
    for seed in range(1, 31):
        _, waves = waves_of("monumental", seed)
        for wv in waves:
            if wv.breaking:
                rep = wv.chart().fold_report()
                assert rep["finite"], (seed, rep)
                assert rep["negative"] == 0, (seed, rep)
                n += 1
    assert n >= 30


def test_chart_boundaries_are_the_wave_curves():
    """v=0 is the top curve, v=1 the inner curve's matched points, and the
    two meet at the lip tip."""
    _, waves = waves_of("monumental", 5)
    wv = next(w for w in waves if w.breaking)
    ch = wv.chart()
    i = np.arange(ch.i0, len(ch.u))
    assert np.allclose(ch.at(i, 0.0), wv.top[i])
    assert np.allclose(ch.at(i, 1.0), ch.I[i])
    assert np.allclose(ch.O[-1], ch.I[-1], atol=1e-6)
    import shapely
    from shapely.geometry import LineString
    dist = shapely.distance(shapely.points(ch.I[i]), LineString(wv.inner))
    assert dist.max() < 1e-6


FIX_V2 = json.load(open(os.path.join(HERE, "fixtures", "v2_digests.json")))


@pytest.mark.parametrize("key", sorted(FIX_V2["cases"]))
def test_default_matches_v2_fixture(key):
    """The default (water=v2) is unchanged from the promotion revision.
    Regenerate with tests/make_fixtures.py v2 only for an intentional,
    documented change of the default art."""
    comp, seed = key.split(":")
    sc = compose.build(dict(composition=comp, seed=int(seed), aspect=1.6))
    assert scene_digest(sc) == FIX_V2["cases"][key]["all"]
