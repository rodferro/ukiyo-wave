"""slab_fix (docs/SEA.md §13): distant breakers fade and taper into the sea
instead of standing on a slab of their own body below the waterline.
In the water=v2 preset since 2026-12-11. slab_fix=0 reproduced 940cfd8
until the 2026-12-13 cleanup removed the light-patch drawing (those images
draw light patches); that output now comes from the tag gallery-pre-slab.
The frozen digests (fixtures/v2_pre_slab_digests.json) are kept: the one
case without a light patch in frame still reproduces."""
import json, os
from collections import Counter
import numpy as np
import pytest
from ukiyo import compose as C, waveart as WA, seafield as SF
from digest import scene_digest, op_digest

HERE = os.path.dirname(os.path.abspath(__file__))
PRE = json.load(open(os.path.join(HERE, "fixtures", "v2_pre_slab_digests.json")))
FOAM = ("foam", "foamkey", "spray")


def build(lay, s, A, **kw):
    p = dict(composition="monumental", seed=s, aspect=A, **kw)
    if lay != "auto":
        p["layout"] = lay
    return C.build(p)


def far_breakers(lay, s, A, **kw):
    """(wv, placement, op range) of every breaker registered as kind far."""
    seen, kinds = [], {}
    orig, oreg = WA.emit_wave, C._sea_reg

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        i0 = len(sc.ops)
        r = orig(sc, wv, pl, st, rng, tagz)
        seen.append((wv, pl, i0, len(sc.ops)))
        return r

    def reg(sc, kind, wv, *a, **k):
        kinds[id(wv)] = kind
        return oreg(sc, kind, wv, *a, **k)
    WA.emit_wave, C._sea_reg = rec, reg
    try:
        sc = build(lay, s, A, **kw)
    finally:
        WA.emit_wave, C._sea_reg = orig, oreg
    return sc, [(wv, pl, i0, i1) for wv, pl, i0, i1 in seen if kinds.get(id(wv)) == "far"]


# the cases of fixtures/v2_pre_slab_digests.json that still reproduce
# after the light-patch cleanup (no light patch drawn in frame); the others
# need the tag gallery-pre-slab
STILL = ["far:28@1.6"]


@pytest.mark.parametrize("key", STILL)
def test_flag_off_is_main(key):
    """slab_fix=0 (with curl_clip=0 fringe_root=0) is byte-identical to main
    before the change (940cfd8) where no light patch is drawn; since the
    promotion the default is slab_fix=1."""
    lc, _, A = key.partition("@")
    lay, s = lc.split(":")
    sc = build(lay, int(s), float(A), slab_fix=0, curl_clip=0, fringe_root=0, hole_edge=0)
    assert scene_digest(sc) == PRE["cases"][key]["all"]
    assert C.resolve(dict(composition="monumental"))["slab_fix"] == 1
    assert scene_digest(build(lay, int(s), float(A))) == scene_digest(build(lay, int(s), float(A), slab_fix=1))


def test_no_op_under_sea_v1():
    for lay, s in (("far", 27), ("classic", 4)):
        assert scene_digest(build(lay, s, 1.6, sea="v1", slab_fix=1)) == scene_digest(build(lay, s, 1.6, sea="v1", slab_fix=0))


@pytest.mark.parametrize("lay,s,A", [("far", 27, 1.6), ("far", 18, 1.6), ("far", 22, 1.6), ("auto", 12, 1.6),
                                     ("auto", 9, 0.625), ("far", 18, 2.4)])
def test_changes_only_distant_breakers_and_their_row(lay, s, A):
    """With the flag on, every op that changed is a far breaker's (its
    depth), never its foam, foam key or spray, or belongs to a row that rose
    over a breaker standing in front of another wave (slab_rises). The hero,
    twins, the near swell, every other row and every shoulder are
    byte-identical; no op is added or removed."""
    a, b = build(lay, s, A, slab_fix=0), build(lay, s, A, slab_fix=1)
    far_d = {pl.depth for _, pl, *_ in far_breakers(lay, s, A)[1]}
    rows = b.meta["sea_v2"]["rows"]
    rise_d = {rows[r["row"]]["depth"] for r in b.meta["sea_v2"].get("slab_rises", [])}
    da, db = Counter(map(op_digest, a.ops)), Counter(map(op_digest, b.ops))
    gone, new = da - db, db - da
    assert far_d and gone, "the case should have distant breakers"
    assert len(a.ops) == len(b.ops)
    for ops, dig in ((a.ops, gone), (b.ops, new)):
        for o in ops:
            if op_digest(o) in dig:
                assert o["depth"] in far_d | rise_d, (o["tag"], o["depth"])
                if o["depth"] in far_d:
                    assert o["tag"] not in FOAM, o["tag"]
    ma, mb = dict(a.meta["sea_v2"]), dict(b.meta["sea_v2"])
    mb.pop("slab_rises", None)
    assert ma["shoulders"] == mb["shoulders"] and ma["dips"] == mb["dips"] and ma["rows"] == mb["rows"]
    assert a.meta.get("foot_cover") == b.meta.get("foot_cover")
    assert a.meta.get("layout_info") == b.meta.get("layout_info")


def test_rise_only_in_front_of_another_wave():
    """s27 far (curated 17): its breakers stand over open sea, no row rises;
    s18 far: a breaker stands in front of the twin, its row rises."""
    assert not build("far", 27, 1.6, slab_fix=1).meta["sea_v2"].get("slab_rises")
    r = build("far", 18, 1.6, slab_fix=1).meta["sea_v2"].get("slab_rises")
    assert r and all(0 < x["raise_max"] for x in r)


@pytest.mark.parametrize("lay,s,A", [("far", 27, 1.6), ("far", 28, 1.6), ("auto", 14, 0.625)])
def test_body_tails_are_gone_and_the_crest_is_kept(lay, s, A):
    """No far-breaker body reaches below the skirt (the old closure at y=-3,
    the vertical tail ends); every original vertex above the skirt cut is
    still drawn; the body is opaque and its colour above SLAB_TOP is
    unchanged; below SLAB_FADE it is the colour of the row behind it."""
    _, off = far_breakers(lay, s, A, slab_fix=0)
    sc, on = far_breakers(lay, s, A, slab_fix=1)
    assert len(on) == len(off) > 0
    sc0 = build(lay, s, A, slab_fix=0)
    for (wv, pl, i0, i1), (_, _, j0, j1) in zip(on, off):
        new = next(o for o in sc.ops[i0:i1] if o["tag"] == "body")
        old = next(o for o in sc0.ops[j0:j1] if o["tag"] == "body")
        P = np.asarray(new["pts"])
        assert np.isfinite(P).all() and new.get("a", 1.0) == 1.0 and all(a == 1 for _, _, a in new["stops"])
        assert ((P[:, 1] - pl.y0) / pl.S).min() > SF.SLAB_SKIRT - 1e-9
        Q = np.asarray(old["pts"])
        Cs = SF.slab_cut(wv, pl, SF.SLAB_SKIRT)
        above = Q[Q[:, 1] > np.interp(Q[:, 0], Cs[:, 0], Cs[:, 1]) + 1e-9]
        kept = {tuple(q) for q in P}
        assert len(above) > 3 and all(tuple(q) in kept for q in above)
        for y in np.linspace(pl.y0 + SF.SLAB_TOP * pl.S, old["p0"][1], 9):
            assert np.allclose(SF._grad_col(new, y), SF._grad_col(old, y), atol=1e-9)
        row = next(o for o in reversed(sc.ops[:i0]) if o["tag"] == "swell" and o["k"] == "grad" and o["depth"] > pl.depth)
        for y in np.linspace(pl.y0 + SF.SLAB_SKIRT * pl.S, pl.y0 + SF.SLAB_FADE * pl.S, 4):
            assert np.allclose(SF._grad_col(new, y), SF._grad_col(row, y), atol=1e-3)


def test_deterministic():
    assert scene_digest(build("far", 27, 1.6, slab_fix=1)) == scene_digest(build("far", 27, 1.6, slab_fix=1))


def test_key_line_tapers_to_a_point_before_the_cut():
    """A key-line ribbon crossing the mark cut narrows smoothly to zero
    width where its centreline meets the cut; farther than SLAB_KEY_TAPER
    (arc length) from it, the ribbon is unchanged."""
    from ukiyo import geom as G
    x = np.linspace(0, 4, 401)
    c = np.stack([x, 1.0 - 0.5 * x], 1)                   # descends through y = 0 at x = 2
    P = G.ribbon(c, np.full(len(c), 0.1))
    Cut = np.stack([np.linspace(-1, 5, 50), np.zeros(50)], 1)
    run = 0.3
    Q = SF._taper_ribbon(P, Cut, run)
    n = len(Q) // 2
    h = np.hypot(*(Q[:n] - Q[n:][::-1]).T)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    s0 = s[np.argmax(c[:, 1] < 0)]
    far = s < s0 - run - 1e-9
    assert np.allclose(Q[:n][far], P[:n][far]) and h[c[:, 1] < 0].max() < 1e-12
    near = (s > s0 - run) & (s < s0)
    assert np.all(np.diff(h[near]) <= 1e-12) and h[near].max() < 0.1    # narrowing, monotone
    assert np.array_equal(SF._taper_ribbon(P, Cut - [0, 9], run), P)  # cut below: unchanged
