"""Checks for lip_join (rounded joint between the lip underside and the
cavity arc; experimental, off by default).

Run from the repository root:  python -m pytest -q tests
"""
import numpy as np
import pytest
from shapely.geometry import Polygon

from ukiyo import compose, waveart as WA, wave as W, geom as G
from digest import scene_digest, op_digest

MAX_JOINT_DEG_LAYOUTS = 7.0   # layout=auto: max 6.3 (framed seed 9, landscape)
MAX_JOINT_DEG = 6.0     # measured after: max 4.3 (landscape), 3.9 (portrait); before up to 76


def build(comp, seed, aspect=1.6, **kw):
    return compose.build(dict(dict(composition=comp, seed=seed, aspect=aspect), **kw))


def waves(comp, seed, aspect=1.6, **kw):
    seen = []
    orig = WA.emit_wave

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        seen.append((wv, pl))
        return orig(sc, wv, pl, st, rng, tagz)
    WA.emit_wave = rec
    try:
        sc = build(comp, seed, aspect, **kw)
    finally:
        WA.emit_wave = orig
    return sc, seen


def joint_angle(wv):
    """Largest per-vertex exterior angle of the inner curve from 70 samples
    before the underside/face join to 30 past the end of the cavity arc."""
    t = np.diff(wv.inner, axis=0)
    h = np.arctan2(t[:, 1], t[:, 0])
    a = np.degrees(np.abs((np.diff(h) + np.pi) % (2 * np.pi) - np.pi))
    jn = len(wv.lip) - wv.join
    return float(a[max(0, jn - 71):jn + wv._arc_n + 30].max())


def test_v1_has_no_lip_join():
    assert "lip_join" not in compose.resolve(dict(water="v1"))
    assert scene_digest(build("monumental", 9, water="v1", lip_join=0)) == scene_digest(build("monumental", 9, water="v1"))


def _pre_fixture():
    import json, os
    return json.load(open(os.path.join(os.path.dirname(__file__), "fixtures", "v2_pre_lipjoin_digests.json")))


@pytest.mark.parametrize("key", sorted(_pre_fixture()["cases"]))
def test_v2_with_lip_join_off_reproduces_earlier_v2(key):
    """water=v2 with lip_join=0 (and layout=classic since 2026-12-04, sea=v1
    since 2026-12-11, storm=v1 since 2026-12-12) is byte-identical to v2 before lip_join (fixture made
    at 79afce2)."""
    c, s = key.split(":")
    fx = _pre_fixture()
    sc = compose.build(dict(composition=c, seed=int(s), aspect=fx["aspect"], lip_join=0, layout="classic", sea="v1",
                                      storm="v1", hole_edge=0, ornament="v1"))
    assert scene_digest(sc) == fx["cases"][key]["all"]


@pytest.mark.parametrize("seed,aspect", [(9, 1.0), (12, 0.625), (5, 1.6), (21, 2.4)])
def test_only_the_hero_inner_side_changes(seed, aspect):
    a, wa = waves("monumental", seed, aspect, lip_join=0)
    b, wb = waves("monumental", seed, aspect, lip_join=1)
    assert len(wa) == len(wb)
    for (va, pa), (vb, pb) in zip(wa, wb):
        if pa.depth == 0.2:
            # outer curve, tip and lip skeleton are identical; the inner
            # curve changes only around the joint (never at the tip)
            assert np.array_equal(va.top, vb.top) and np.array_equal(va.lip, vb.lip)
            assert np.array_equal(va.inner[0], vb.inner[0])
            jn = len(va.lip) - va.join
            far = np.r_[0:max(jn - int(0.5 * jn) - 50, 1), jn + va._arc_n + 200:len(va.inner)]
            assert np.array_equal(va.inner[far], vb.inner[far])
        else:
            assert np.array_equal(va.body, vb.body), pa.depth
    # every op not drawn by the hero (or its riders) is identical
    other = lambda sc: [op_digest(o) for o in sc.ops if o["depth"] not in (0.2, 0.18)]
    assert other(a) == other(b)
    assert scene_digest(a) != scene_digest(b)


@pytest.mark.parametrize("aspect", [1.6, 0.625])
def test_joint_is_smooth_on_every_seed(aspect):
    # the classic hero (the baseline this limit was measured on)
    for seed in range(1, 31):
        _, seen = waves("monumental", seed, aspect, lip_join=1, layout="classic")
        wv = next(w for w, q in seen if q.depth == 0.2)
        assert joint_angle(wv) < MAX_JOINT_DEG, (seed, joint_angle(wv))


@pytest.mark.parametrize("aspect", [1.6, 0.625, 2.4])
def test_joint_is_smooth_with_layout_auto(aspect):
    # layout=auto (the v2 default since 2026-12-04): framed seed 9 at 1.6
    # measures 6.3 degrees, every other seed/aspect stays under 6
    for seed in range(1, 31):
        _, seen = waves("monumental", seed, aspect, lip_join=1)
        wv = next(w for w, q in seen if q.depth == 0.2)
        assert joint_angle(wv) < MAX_JOINT_DEG_LAYOUTS, (seed, joint_angle(wv))


def test_the_corner_was_there_before():
    _, seen = waves("monumental", 9, 1.0, lip_join=0, layout="classic")
    assert joint_angle(next(w for w, q in seen if q.depth == 0.2)) > 30


@pytest.mark.parametrize("aspect", [1.6, 0.625, 2.4])
def test_valid_finite_and_fold_free(aspect):
    for seed in range(1, 11):
        _, seen = waves("monumental", seed, aspect, lip_join=1)
        for wv, pl in seen:
            assert np.isfinite(wv.body).all() and Polygon(wv.body).is_valid, (seed, pl.depth)
            if wv.breaking:
                rep = wv.chart(0.1, join=0.04).fold_report()
                assert rep["finite"] and rep["negative"] == 0, (seed, pl.depth, rep)
