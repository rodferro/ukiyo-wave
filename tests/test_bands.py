"""Checks for the experimental band round (2026-12-03): chart_join,
solo_bands, band_tone, chart_iso, band_ends. All default off.

Run from the repository root:  python -m pytest -q tests
"""
import numpy as np
import pytest
from shapely.geometry import LineString, Polygon

from ukiyo import compose, waveart as WA
from digest import scene_digest, op_digest

R3 = dict(bands_model="chart", section="trough", cap_windows=0, sun_clear=1)
BAND = dict(chart_join=0.04, solo_bands=1, band_tone=1, chart_iso=1, band_ends=1)


def build(comp, seed, **kw):
    # flag tests run on the v1 base (water=v1, the pre-2026-12-03 default)
    return compose.build(dict(dict(composition=comp, seed=seed, aspect=1.6, water="v1"), **kw))


def emitted(comp, seed, **kw):
    seen = []
    orig = WA.emit_wave

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        seen.append((wv, pl, st))
        return orig(sc, wv, pl, st, rng, tagz)
    WA.emit_wave = rec
    try:
        sc = build(comp, seed, **kw)
    finally:
        WA.emit_wave = orig
    return sc, seen


@pytest.mark.parametrize("case", [("monumental", 5), ("monumental", 1), ("turbulent", 8), ("monumental", 20)])
def test_band_flags_change_only_marks_inside_the_water(case):
    """Silhouettes, key lines, sky, sea and every wave's geometry are
    unchanged; only bands, engraving, face foam trails and the solo swell's
    marks differ."""
    a = build(*case, **R3)
    b = build(*case, **R3, **BAND)
    keep = lambda sc: [op_digest(o) for o in sc.ops if o["tag"] not in ("band", "contour", "foam")]
    assert keep(a) == keep(b)
    assert sum(o["tag"] == "body" for o in a.ops) == sum(o["tag"] == "body" for o in b.ops)


@pytest.mark.parametrize("flag", sorted(BAND))
def test_each_flag_is_inert_at_its_default(flag):
    off = {flag: 0}
    assert scene_digest(build("monumental", 5, **R3, **off)) == scene_digest(build("monumental", 5, **R3))


def test_join_chart_fold_free_and_boundaries_kept():
    n = 0
    for seed in range(1, 31):
        _, seen = emitted("monumental", seed, **R3)
        for wv, _, _ in seen:
            if not wv.breaking:
                continue
            ch = wv.chart(join=0.04)
            rep = ch.fold_report()
            assert rep["finite"] and rep["negative"] == 0, (seed, rep)
            i = np.arange(ch.i0, len(ch.u))
            assert np.allclose(ch.at(i, 0.0), wv.top[i])           # v=0 is still the top curve
            from shapely import distance, points
            assert distance(points(ch.at(i, 1.0)), LineString(wv.inner)).max() < 1e-6
            n += 1
    assert n >= 30


def _turn(P, win=0.04, step=0.004):
    from ukiyo import geom as G
    s = G.arclen(P)
    sg = np.linspace(0, s[-1], max(int(s[-1] / step), 8))
    Q = np.stack([np.interp(sg, s, P[:, 0]), np.interp(sg, s, P[:, 1])], 1)
    d = np.diff(Q, axis=0)
    a = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
    m = max(int(win / step), 1)
    return np.degrees(np.abs(a[m:] - a[:-m]).max())


@pytest.mark.parametrize("seed,aspect", [(12, 0.625), (5, 1.6)])
def test_join_reduces_the_corner_under_the_lip(seed, aspect):
    _, seen = emitted("monumental", seed, aspect=aspect, **R3)
    wv = next(w for w, pl, _ in seen if pl.depth == 0.2)
    i1 = None
    out = []
    for j in (0.0, 0.04):
        ch = wv.chart(join=j)
        i1 = ch.i0 + int(0.85 * (len(ch.u) - ch.i0))
        idx = np.arange(ch.i0, i1)
        out.append([_turn(ch.at(idx, np.full(len(idx), v))) for v in (0.5, 0.7)])
    assert all(b < 0.75 * a for a, b in zip(*out)), out


def test_band_ends_use_their_own_stream_and_keep_the_partition():
    """band_ends draws only from its own generator and never changes the v
    partition (so no other band shifts); several bands start or end
    partway (eaten by a neighbour's tone)."""
    _, seen = emitted("monumental", 9, **R3)
    wv = next(w for w, pl, _ in seen if pl.depth == 0.2)
    r1, r2 = np.random.default_rng(5), np.random.default_rng(5)
    a = WA.chart_bands(r1, wv)
    V0 = wv._bandV[1].copy()
    b = WA.chart_bands(r2, wv, ends_rng=np.random.default_rng(1))
    assert r1.uniform() == r2.uniform()                       # same draws from the band stream
    assert np.array_equal(V0, wv._bandV[1])                    # partition unchanged
    eat = wv._bandEat
    assert (eat[0] == 0).all() and ((eat >= 0) & (eat <= 1)).all()
    partial = [(e > 0.99).any() and (e < 0.01).any() for e in eat[1:]]
    assert sum(partial) >= 3
    assert len(b) > len(a)                                     # the taken-over pieces are extra polygons


def test_iso_engraving_stays_inside_its_band():
    """chart_iso strokes run on band iso-lines in the middle of a band, so a
    stroke never crosses a band edge."""
    _, seen = emitted("monumental", 1, **R3)
    wv = next(w for w, pl, _ in seen if pl.depth == 0.2)
    WA.chart_bands(np.random.default_rng(3), wv)
    idx, V = wv._bandV
    K = V.shape[0] - 1
    place = WA._chart_place(wv, iso=1)
    ch = wv.chart()
    rng = np.random.default_rng(0)
    for _ in range(40):
        a = int(rng.integers(len(idx) // 4, len(idx) // 2))
        ii = idx[a:a + int(rng.integers(40, 200))]
        ii = ii[ii < idx[-1]]
        f = np.clip(rng.uniform(0.05, 0.95) + 0.03 * rng.standard_normal(len(ii)), 0, 1)
        P, _ = place(ii, f)
        k = min(int(np.mean(f) * K), K - 1)
        lo = np.interp(ch.u[ii], ch.u[idx], V[k])
        hi = np.interp(ch.u[ii], ch.u[idx], V[k + 1])
        vb_lo, vb_hi = ch.at(ii, lo), ch.at(ii, hi)
        # P lies on each ruling between the band's two edges
        t = np.einsum("ij,ij->i", P - vb_lo, vb_hi - vb_lo) / np.maximum(np.einsum("ij,ij->i", vb_hi - vb_lo, vb_hi - vb_lo), 1e-18)
        wide = np.hypot(*(vb_hi - vb_lo).T) > 1e-4
        assert ((t[wide] > 0.25) & (t[wide] < 0.75)).all()


def test_tone_polygons_valid_and_only_band_ops():
    sc, seen = emitted("monumental", 5, **R3)
    wv = next(w for w, pl, _ in seen if pl.depth == 0.2)
    tone = WA.chart_tone(wv, sc.palette)
    assert tone
    for poly, _, a in tone:
        assert np.isfinite(poly).all() and 0 < a < 0.1
    a = build("monumental", 5, **R3)
    b = build("monumental", 5, **R3, band_tone=1)
    assert scene_digest(a, ("band",)) == scene_digest(b, ("band",))
    assert sum(o["tag"] == "band" for o in b.ops) > sum(o["tag"] == "band" for o in a.ops)


@pytest.mark.parametrize("seed", [6, 20, 27])
def test_solo_bands_touch_only_the_solo_swell(seed):
    a = build("monumental", seed, **R3)
    b = build("monumental", seed, **R3, solo_bands=1)
    other = lambda sc: [op_digest(o) for o in sc.ops if abs(o["depth"] - 0.045) >= 1e-12]
    assert other(a) == other(b)
    sw = [o for o in b.ops if abs(o["depth"] - 0.045) < 1e-12 and o["tag"] == "band"]
    assert len(sw) >= 3
    for o in sw:
        assert Polygon(o["pts"]).buffer(0).area > 0


# ------------------------------------------- adjustments and water=v2 (2026-12-03)
V2 = dict(bands_model="chart", section="trough", cap_windows=0, sun_clear=1, sun_hero=1, chart_join=0.04,
          solo_bands=2, band_tone=2, chart_iso=2, band_ends=1, hole_rel=0.05, tip_view=0.8, foot_cover=1, lip_join=1,
          layout="auto", sea="v2", slab_fix=1, curl_clip=1, fringe_root=1, patch_light=0)


def test_water_v2_is_exactly_its_flags_and_overrides_win():
    p = compose.resolve(dict(composition="monumental", seed=5, water="v2"))
    assert all(p[k] == v for k, v in V2.items()) and p["water"] == "v2"
    q = compose.resolve(dict(composition="monumental", seed=5, water="v2", band_tone=0, section="flat"))
    assert q["band_tone"] == 0 and q["section"] == "flat" and q["chart_iso"] == 2
    assert scene_digest(build("monumental", 5, water="v2")) == scene_digest(build("monumental", 5, **V2))
    with pytest.raises(ValueError):
        compose.resolve(dict(water="v9"))


def test_default_is_water_v2_and_v1_has_none_of_its_flags():
    d = compose.resolve({})
    assert d["water"] == "v2" and all(d[k] == v for k, v in V2.items())
    v1 = compose.resolve(dict(water="v1"))
    assert not any(k in v1 for k in V2 if k not in compose.DEFAULTS)
    assert scene_digest(compose.build(dict(composition="monumental", seed=5, aspect=1.6))) == \
        scene_digest(build("monumental", 5, water="v2"))


def test_tone_v2_only_inside_dark_bands():
    from shapely.ops import unary_union
    sc, seen = emitted("monumental", 7, **R3)
    wv = next(w for w, pl, _ in seen if pl.depth == 0.2)
    bands = WA.chart_bands(np.random.default_rng(2), wv)
    D = unary_union([Polygon(p).buffer(0) for p, k, _ in bands if k % 2 == 0]).buffer(1e-6)
    tone = WA._tone_on_dark(wv, sc.palette, bands)
    assert tone
    total = 1.0
    for poly, _, a in tone:
        assert D.contains(Polygon(poly).buffer(0))
    a = tone[0][2]
    assert abs((1 - (1 - a) ** 12) - 0.25) < 1e-9            # half of band_tone=1's 0.5


def test_tone_v2_changes_only_added_band_ops():
    a = build("monumental", 22, **R3)
    b = build("monumental", 22, **R3, band_tone=2)
    assert scene_digest(a, ("band",)) == scene_digest(b, ("band",))
    ka = [op_digest(o) for o in a.ops if o["tag"] == "band"]
    kb = [op_digest(o) for o in b.ops if o["tag"] == "band"]
    assert set(ka) <= set(kb) and len(kb) > len(ka)


@pytest.mark.parametrize("seed", [6, 20, 27])
def test_solo_bands_v2_fewer_softer_and_isolated(seed):
    a = build("monumental", seed, **R3)
    b = build("monumental", seed, **R3, solo_bands=2)
    other = lambda sc: [op_digest(o) for o in sc.ops if abs(o["depth"] - 0.045) >= 1e-12]
    assert other(a) == other(b)
    sw = [o for o in b.ops if abs(o["depth"] - 0.045) < 1e-12 and o["tag"] == "band"]
    assert 2 <= len({tuple(np.round(o["c"], 4)) for o in sw}) <= 2 and 2 <= len(sw) <= 8
    assert all(abs(o.get("a", 1.0) - 0.6) < 1e-9 for o in sw)


def test_two_pass_consumes_the_stream_like_one_pass():
    _, seen = emitted("monumental", 1, **R3)
    wv = next(w for w, pl, _ in seen if pl.depth == 0.2)
    WA.chart_bands(np.random.default_rng(3), wv)
    from ukiyo import geom as G
    top, s = wv.top, G.arclen(wv.top)
    tn = G.lnormals(top)
    call = lambda r, pl_: WA.stroke_family(r, top, tn, lambda sel: np.full(sel.sum(), 0.3), 30, (0.07, 0.95), s,
                                           lambda r_, f: s[len(s) // 3], lambda r_, f: s[-1] * 0.98, 0.003, 0.4, place=pl_)
    r1, r2 = np.random.default_rng(11), np.random.default_rng(11)
    call(r1, WA._chart_place(wv, iso=1))
    pl2 = WA._chart_place(wv, iso=2)
    out = WA._two_pass(r2, pl2, call)
    assert r1.uniform() == r2.uniform() and out
    # evenly spaced: the j-th of n strokes in band k sits at (j + 1/2)/n of its middle 76%
    assert sum(pl2.totals.values()) == sum(pl2.seen.values())
    assert all(pl2.seen[k] == pl2.totals[k] for k in pl2.totals)


# ------------------------------------------------ sun clearance (sun_hero, water=v2)
def _hero_union(sc):
    import shapely
    polys = []
    for o in sc.ops:
        if o["tag"] in compose.HERO_TAGS and any(abs(o["depth"] - d) < 1e-12 for d in sc.meta.get("hero_depths", [])):
            for q in (o["polys"] if o["k"] == "multi" else [o.get("pts")]):
                if q is not None and len(q) >= 3:
                    g = Polygon(q)
                    polys.append(g if g.is_valid else g.buffer(0))
    return shapely.union_all(polys)


@pytest.mark.parametrize("seed,aspect", [(22, 1.6), (28, 1.6), (7, 0.62)])
def test_sun_moves_off_the_hero_and_nothing_else_changes(seed, aspect):
    from shapely.geometry import Point
    # classic hero (layout=auto would place other heroes for some seeds)
    off = build("monumental", seed, aspect=aspect, water="v2", sun_hero=0, layout="classic")
    on = build("monumental", seed, aspect=aspect, water="v2", layout="classic")
    assert on.meta["sun_hero"] == ["moved"]
    (cx, cy), r = on.meta["disks"][0]
    assert _hero_union(on).distance(Point(cx, cy)) > 1.5 * r
    # only the disk and the spray around it differ
    rest = lambda sc: [op_digest(o) for o in sc.ops if o["tag"] not in ("sky", "spray")]
    assert rest(off) == rest(on)
    sky = lambda sc: [o for o in sc.ops if o["tag"] == "sky"]
    assert len(sky(off)) == len(sky(on))
    assert sum(op_digest(a) != op_digest(b) for a, b in zip(sky(off), sky(on))) == 1


def test_sun_kept_where_it_is_clear():
    a = build("monumental", 5, water="v2", sun_hero=0)
    b = build("monumental", 5, water="v2")
    assert b.meta["sun_hero"] == ["kept"] and scene_digest(a) == scene_digest(b)
