"""Checks for the experimental cross-section (section=trough, Step 2).

Run from the repository root:  python -m pytest -q tests
"""
import numpy as np
import pytest
from shapely.geometry import Polygon

from ukiyo import compose, wave as W, waveart as WA
from digest import scene_digest

SECTION_KEYS = {"section", "trough_depth", "back_rise", "sea_level", "plane_clear", "lip_clear", "back_bend", "back_max"}


def build(comp, seed, **kw):
    # flag tests run on the v1 base (water=v1, the pre-2026-12-03 default)
    return compose.build(dict(dict(composition=comp, seed=seed, aspect=1.6, water="v1"), **kw))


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


def test_retry_after_invalid_body_does_not_crash():
    """Regression: _valid used to return on an invalid body before setting
    _gap_ok, and the trough retry loop then raised AttributeError
    (reachable with concave backs: monumental 21 in portrait has two
    invalid-body attempts before a valid one)."""
    for p, wv in record_waves("monumental", 21, section="trough", aspect=0.625):
        assert Polygon(wv.body).is_valid and wv.fail is None


# ------------------------------------------------- round 3 (flags, 2026-12-03)
def _wave_window_fills(sc):
    return [o for o in sc.ops if o["tag"] == "foam" and o["c"] == sc.palette["deep"] and o["depth"] > 0.0]


@pytest.mark.parametrize("seed", [5, 13])
def test_cap_windows_off_removes_only_window_ops(seed):
    off = build("monumental", seed, section="trough")
    on = build("monumental", seed, section="trough", cap_windows=0)
    assert _wave_window_fills(off) and not _wave_window_fills(on)
    assert scene_digest(on, ("foam", "foamkey")) == scene_digest(off, ("foam", "foamkey"))


@pytest.mark.parametrize("seed,aspect", [(5, 1.6), (12, 0.625), (7, 1.6)])
def test_sun_clear_keeps_spray_off_disks(seed, aspect):
    off = build("monumental", seed, section="trough", aspect=aspect)
    on = build("monumental", seed, section="trough", aspect=aspect, sun_clear=1)
    assert scene_digest(on, ("spray",)) == scene_digest(off, ("spray",))
    for o in on.ops:
        if o["k"] == "dots" and o["tag"] == "spray":
            for (cx, cy), r in on.meta.get("disks", []):
                assert (np.hypot(o["xy"][:, 0] - cx, o["xy"][:, 1] - cy) > r * 1.25 + o["r"] - 1e-12).all()


@pytest.mark.parametrize("seed", [20, 27])
def test_solo_swell_adds_only_its_own_ops(seed):
    a = build("monumental", seed, section="trough", solo_swell=0)
    b = build("monumental", seed, section="trough")
    solo = [o for o in b.ops if abs(o["depth"] - 0.045) < 1e-12]
    assert solo and not [o for o in a.ops if abs(o["depth"] - 0.045) < 1e-12]
    rest = [o for o in b.ops if abs(o["depth"] - 0.045) >= 1e-12]
    from digest import op_digest
    assert [op_digest(o) for o in rest] == [op_digest(o) for o in a.ops]


def test_turbulent_has_no_back_rise():
    for p, wv in record_waves("turbulent", 9, section="trough"):
        assert p.get("back_rise", 0.0) == 0.0


def _hero(seed, **kw):
    seen = []
    orig = WA.emit_wave

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        seen.append((wv, pl))
        return orig(sc, wv, pl, st, rng, tagz)
    WA.emit_wave = rec
    try:
        build("monumental", seed, section="trough", **kw)
    finally:
        WA.emit_wave = orig
    return next((w, q) for w, q in seen if q.depth == 0.2)


def _height_at_frame_edge(wv, pl, A=1.6):
    """Local height of the back where it crosses the frame edge (0 if inside)."""
    cx = np.array([pl(q)[0] for q in wv.back])
    out = (cx < 0) | (cx > A)
    return float(np.max(np.asarray(wv.back)[out, 1])) if out.any() else 0.0


def test_risen_back_stays_low_at_the_frame_edge():
    """Where a risen back leaves the frame it is no higher than the unrisen
    back there (or just above the sea), so the corner behind the hero stays
    open. At least a few heroes keep a real rise."""
    n = 0
    for seed in range(1, 31):
        wv, pl = _hero(seed)
        if getattr(wv, "back_rise_eff", 0) > 0.1:
            w0, p0 = _hero(seed, back_rise=0)
            lim = max(_height_at_frame_edge(w0, p0), wv.p.get("sea_level", 0.0) + 0.15)
            assert _height_at_frame_edge(wv, pl) <= lim + 0.03, seed
            n += 1
    assert n >= 5
