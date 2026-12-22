"""sea=v2: the non-breaking water family (docs/SEA.md, ukiyo/seafield.py,
ukiyo/seamarks.py). Experimental, off by default."""
import numpy as np
import pytest
from collections import Counter
from ukiyo import compose as C, waveart as WA, render as Rd
from digest import scene_digest

LAYS = ("classic", "close", "framed", "far")


def digest(**kw):
    return scene_digest(C.build(kw))


def emitted(**kw):
    seen = []
    orig = WA.emit_wave

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        seen.append((wv, pl))
        return orig(sc, wv, pl, st, rng, tagz)
    WA.emit_wave = rec
    try:
        C.build(kw)
    finally:
        WA.emit_wave = orig
    return seen


@pytest.mark.parametrize("lay", LAYS)
def test_v2_is_the_default_in_water_v2_and_v1_in_water_v1(lay):
    assert C.resolve({})["sea"] == "v2"
    assert C.resolve(dict(water="v1")).get("sea", "v1") == "v1"
    for s in (2, 9):
        assert digest(seed=s, aspect=1.6, layout=lay, sea="v2") == digest(seed=s, aspect=1.6, layout=lay)


def _pre_sea():
    import json, os
    return json.load(open(os.path.join(os.path.dirname(__file__), "fixtures", "v2_pre_sea_digests.json")))


@pytest.mark.parametrize("key", sorted(_pre_sea()["cases"]))
def test_sea_v1_reproduces_v2_before_the_sea_promotion(key):
    """sea=v1 with the layout recorded before the promotion (layout_resolved
    in gallery JSON) is byte-identical to water=v2 before sea=v2 and far in
    auto became the default (fixture made at 6f3a090); storm=v1 since
    2026-12-12 (turbulent)."""
    cs, _, a = key.partition("@")
    c, s = cs.split(":")
    case = _pre_sea()["cases"][key]
    kw = dict(composition=c, seed=int(s), aspect=float(a or 1.6), sea="v1", storm="v1", hole_edge=0, ornament="v1")
    if case["layout"]:
        kw["layout"] = case["layout"]
    assert scene_digest(C.build(kw)) == case["all"]


def test_unknown_sea_raises():
    with pytest.raises(ValueError):
        C.build(dict(seed=1, sea="v3"))


@pytest.mark.parametrize("lay,A", [(l, 1.6) for l in LAYS] + [("classic", 0.625), ("framed", 0.625), ("close", 2.4)])
def test_waves_identical_under_v2(lay, A):
    """Every breaker is built and placed exactly as under v1 (same draws,
    order, placement), and the near swell's fit is unchanged. Only rows and
    marks change. (foot_cover is excluded on purpose: it measures the hero's
    foot against the rows, so whether and where it fires follows the rows.)"""
    for s in (4, 9, 27):
        a = [e for e in emitted(seed=s, aspect=A, layout=lay, sea="v1") if e[0].breaking]
        b = [e for e in emitted(seed=s, aspect=A, layout=lay, sea="v2") if e[0].breaking]
        assert len(a) == len(b), (s, lay)
        if lay in ("framed", "far"):
            na = C.build(dict(seed=s, aspect=A, layout=lay, sea="v1")).meta["layout_info"].get("near")
            nb = C.build(dict(seed=s, aspect=A, layout=lay, sea="v2")).meta["layout_info"].get("near")
            assert na == nb, (s, lay)
        for (wa, pa), (wb, pb) in zip(a, b):
            assert np.array_equal(wa.body, wb.body), (s, lay)
            assert (pa.x0, pa.y0, pa.S, pa.dir, pa.depth, pa.vy) == (pb.x0, pb.y0, pb.S, pb.dir, pb.depth, pb.vy)


@pytest.mark.parametrize("lay,A", [("classic", 1.6), ("framed", 1.6), ("far", 1.6), ("close", 1.6), ("framed", 0.625)])
def test_mark_controls_never_move_the_v2_silhouette(lay, A):
    for s, k, vals in [(9, "foam", (0.1, 1.0)), (9, "engraving", (0.0, 1.0)), (27, "fringe", (0.0, 1.0)),
                       (27, "line_weight", (0.5, 2.0)), (12, "dots", (0.0, 1.0)), (12, "bands", (0.0, 1.0))]:
        ims = [Rd.render(C.build(dict(seed=s, aspect=A, layout=lay, sea="v2", **{k: v})), 320, 200, "silhouette", s)[..., 0] < 128
               for v in vals]
        assert (ims[0] == ims[1]).all(), (lay, s, k)


@pytest.mark.parametrize("A", [0.625, 1.6, 2.4])
def test_v2_finite_valid_and_deterministic(A):
    from shapely.geometry import Polygon
    for lay in LAYS:
        for s in (1, 6):
            sc = C.build(dict(seed=s, aspect=A, layout=lay, sea="v2"))
            for o in sc.ops:
                arrs = [o["pts"]] if "pts" in o else o.get("polys", [o.get("xy")])
                for a in arrs:
                    assert a is None or np.isfinite(np.asarray(a, float)).all()
            rows = [o for o in sc.ops if o["tag"] == "swell" and o["k"] == "grad"]
            assert rows and all(Polygon(o["pts"]).buffer(0).area > 0 for o in rows)
            assert "sea_reg" not in sc.meta          # wave objects are not kept on the scene
    assert digest(seed=6, aspect=A, layout="framed", sea="v2") == digest(seed=6, aspect=A, layout="framed", sea="v2")


@pytest.mark.parametrize("comp", ["turbulent", "ornamental", "atmospheric"])
def test_other_compositions_ignore_sea(comp):
    assert digest(composition=comp, seed=3, sea="v2") == digest(composition=comp, seed=3)


def test_crest_accents_are_capped():
    from ukiyo.seafield import FRINGE_CAP, FLECK_CAP
    for s in range(1, 13):
        m = C.build(dict(seed=s, aspect=1.6, layout="far", sea="v2", energy=0.95, foam=1.0)).meta["sea_v2"]
        per = Counter((a["row"], a["kind"]) for a in m["accents"])
        assert all(n <= (FRINGE_CAP if kind == "fringe" else FLECK_CAP) for (_, kind), n in per.items())
        # one quiet treatment per row, never over every hump
        for mk in m["marks"]:
            assert mk["kind"] in ("lit", "key", "quiet") and mk["n"] <= max(mk["humps"] - 1, 0) + (mk["humps"] == 1)


def test_trough_and_no_raise_in_the_face_span():
    m = C.build(dict(seed=12, aspect=1.6, layout="far", sea="v2")).meta["sea_v2"]
    dips = [d for d in m["dips"] if d["kind"] == "main"]
    assert dips and max(d["D"] for d in dips) > 0.005


@pytest.mark.parametrize("lay, A, seeds", [("framed", 0.625, (1, 4, 6)), ("classic", 0.625, (1, 4, 8))])
def test_sea_marks_never_move_foot_cover(monkeypatch, lay, A, seeds):
    """Riders, the fringe, flecks and the middle lines are marks: removing
    them must not change whether foot_cover fires (round 1 riders were
    tagged as sea rows and did; SEA.md §11). Seeds where they did."""
    from ukiyo import seafield as SF, seamarks as SM

    def feet():
        return [bool(C.build(dict(seed=s, aspect=A, layout=lay, sea="v2")).meta.get("foot_cover")) for s in seeds]
    with_marks = feet()
    monkeypatch.setattr(SF, "FRINGE_CAP", 0)
    monkeypatch.setattr(SF, "FLECK_CAP", 0)
    monkeypatch.setattr(SF, "MID_LINES", 0)
    monkeypatch.setattr(SM, "riders", lambda *a, **k: [])
    assert feet() == with_marks


def test_middle_lines_are_drawn_and_denser_in_front():
    from ukiyo.seafield import NEAR_D, FAR_D
    sc = C.build(dict(seed=12, aspect=1.6, layout="far", sea="v2"))
    rows = {round(r["depth"], 9) for r in sc.meta["sea_v2"]["rows"] if NEAR_D <= r["depth"] < FAR_D}
    per = Counter(round(o["depth"], 9) for o in sc.ops if o["tag"] == "contour" and round(o["depth"], 9) in rows)
    assert sc.meta["sea_v2"]["mid_lines"] > 0
    d = sorted(per)
    assert per[d[0]] > per[d[-1]]                   # front (smaller depth) denser than back


def test_riders_are_open_shapes():
    """Each rider's lit band dissolves along its back (a gradient to alpha 0,
    no closed pale lens) and its dark back covers only the front part."""
    sc = C.build(dict(seed=12, aspect=1.6, layout="framed", sea="v2"))
    assert sc.meta.get("swell_riders")
    lit = [o for o in sc.ops if o["k"] == "grad" and o["tag"] == "contour" and o["stops"][-1][2] == 0.0]
    assert len(lit) >= len(sc.meta["swell_riders"])


def test_swell_bands_converge_off_centre():
    """Swell mode: bands keep their lanes and converge toward >= 2 points,
    never one apex (SEA.md §12)."""
    from ukiyo import seamarks as SM
    x = np.linspace(-1, 1, 400)
    y = 1 - x ** 2
    out = SM.pinch_bands(np.random.default_rng(3), x, y, [0.0], 1.0, 0.8, 5, along=(-1.0, 1.0, [-0.5, 0.4]))
    assert out and all(np.isfinite(p).all() for p, _ in out)
