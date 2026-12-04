"""Checks for the v2-fixes round (2026-12-04): hole_min, tip_view, foot_cover.

Run from the repository root:  python -m pytest -q tests
"""
import numpy as np
import pytest
from shapely.geometry import Polygon

from ukiyo import compose, waveart as WA
from digest import scene_digest, op_digest

BASE = dict(water="v1", bands_model="chart", section="trough")


def build(seed, aspect=1.6, **kw):
    return compose.build(dict(dict(BASE, composition="monumental", seed=seed, aspect=aspect), **kw))


def emitted(seed, aspect, **kw):
    seen = []
    orig = WA.emit_wave

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        seen.append((wv, pl))
        return orig(sc, wv, pl, st, rng, tagz)
    WA.emit_wave = rec
    try:
        sc = build(seed, aspect, **kw)
    finally:
        WA.emit_wave = orig
    return sc, seen


def thin_holes(sc, k=8.0):
    rim = 0.0017 * sc.meta["params"]["line_weight"]
    return [r for o in sc.ops if o["k"] == "multi" and o["tag"] == "foam" and abs(o["depth"] - 0.2) < 1e-9
            for r in o["polys"][1:] if 2 * Polygon(r).area / Polygon(r).length < k * rim]


@pytest.mark.parametrize("seed,aspect,rule", [(7, 2 / 3, dict(hole_min=8)), (12, 0.625, dict(hole_min=8)),
                                              (5, 1.6, dict(hole_min=8)), (7, 2 / 3, dict(hole_rel=0.05))])
def test_hole_rules_fill_small_foam_holes_only(seed, aspect, rule):
    a, b = build(seed, aspect), build(seed, aspect, **rule)
    assert len(thin_holes(b)) < len(thin_holes(a))
    if "hole_min" in rule:
        assert not thin_holes(b)
    # geometry, bands and every non-foam op are untouched
    keep = lambda sc: [op_digest(o) for o in sc.ops if o["tag"] not in ("foam", "foamkey")]
    assert keep(a) == keep(b)


def _hero_thin_holes_v2(seed, aspect):
    sc = compose.build(dict(composition="monumental", seed=seed, aspect=aspect))
    return thin_holes(sc)


def test_hole_rel_keeps_small_breaker_finger_gaps():
    """Relative to the wave's lip thickness: curated 03's hero slits stay
    filled, and turbulent curated 07's finger gaps are kept (its render under
    v2 equals the one without any hole fill)."""
    assert not _hero_thin_holes_v2(7, 2 / 3)
    t = lambda **kw: scene_digest(compose.build(dict(composition="turbulent", seed=3, aspect=1.6, **kw)))
    assert t() == t(hole_rel=0) != t(hole_min=8, hole_rel=0)


@pytest.mark.parametrize("seed,aspect", [(7, 2 / 3), (13, 0.625), (27, 1.6)])
def test_tip_view_lifts_the_hero_tip_toward_the_horizon(seed, aspect):
    sc, seen = emitted(seed, aspect, tip_view=0.8)
    yh = next(o["pts"][0][1] for o in sc.ops if o["tag"] == "sea")
    sea = compose._row_y(yh, -0.05, 0.25)
    wv, pl = next((w, q) for w, q in seen if q.depth == 0.2)
    need = min(sea + 0.8 * (yh - sea), pl.y0 + 0.65 * pl.S)       # rule, with its cap
    assert wv.fail is None and pl(wv.lip)[-1][1] >= need - 1e-9
    assert Polygon(wv.body).is_valid


@pytest.mark.parametrize("seed", [7, 12])
def test_tip_view_changes_only_the_hero(seed):
    """Other waves, rows, sky and accents keep their geometry and draws (the
    echo wave is positioned at the hero's face, so it may only move)."""
    a, b = build(seed, 0.625), build(seed, 0.625, tip_view=0.8)
    other = lambda sc: [op_digest(o) for o in sc.ops if o["depth"] not in (0.2, 0.18, 0.05)]
    assert other(a) == other(b)
    assert scene_digest(a) != scene_digest(b)


def test_tip_view_off_and_v1_are_unchanged():
    assert scene_digest(build(5, tip_view=0)) == scene_digest(build(5))


@pytest.mark.parametrize("seed,aspect", [(7, 2 / 3), (16, 0.625), (4, 1.6)])
def test_foot_cover_adds_only_its_swell_and_covers_the_foot(seed, aspect):
    a, b = build(seed, aspect), build(seed, aspect, foot_cover=1)
    assert b.meta.get("foot_cover") is not None
    added = [o for o in b.ops if abs(o["depth"] - 0.12) < 1e-12]
    assert added
    assert [op_digest(o) for o in b.ops if abs(o["depth"] - 0.12) >= 1e-12] == [op_digest(o) for o in a.ops]
    win = b.meta["foot_window"]
    left = sum(q - p for p, q in compose._exposed_foot(b, aspect, window=win)[0])
    before = sum(q - p for p, q in compose._exposed_foot(a, aspect, window=win)[0])
    assert left < before and left <= 0.05


def test_foot_cover_skips_a_covered_foot():
    """Seeds whose foot is already hidden (or solo seeds, which have the solo
    swell) get nothing new."""
    n = 0
    for seed in range(1, 31):
        a = build(seed, 1.6)
        b = build(seed, 1.6, foot_cover=1)
        if b.meta.get("foot_cover") is None:
            assert scene_digest(a) == scene_digest(b)
            n += 1
    assert n >= 1
