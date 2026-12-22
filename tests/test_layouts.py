"""Experimental monumental layout archetypes (docs/COMPOSITION.md, ukiyo/layouts.py)."""
import numpy as np
import pytest
from ukiyo import compose as C, layouts as L
from digest import scene_digest


def digest(**kw):
    return scene_digest(C.build(kw))


def _pre_layout():
    import json, os
    return json.load(open(os.path.join(os.path.dirname(__file__), "fixtures", "v2_pre_layout_digests.json")))


@pytest.mark.parametrize("key", sorted(_pre_layout()["cases"]))
def test_layout_classic_reproduces_v2_before_layouts(key):
    """layout=classic (with sea=v1 since 2026-12-11) is byte-identical to
    water=v2 before layout=auto became the default (fixture made at 43c17e8;
    storm=v1 since 2026-12-12). Keys: composition:seed[@aspect]."""
    cs, _, a = key.partition("@")
    c, s = cs.split(":")
    sc = C.build(dict(composition=c, seed=int(s), aspect=float(a or 1.6), layout="classic", sea="v1",
                       storm="v1", hole_edge=0, ornament="v1"))
    assert scene_digest(sc) == _pre_layout()["cases"][key]["all"]


def test_default_is_auto_in_v2_and_classic_in_v1():
    assert C.resolve({})["layout"] == "auto"
    assert C.resolve(dict(water="v1")).get("layout", "classic") == "classic"
    s = next(s for s in range(1, 60) if L.choose(dict(layout="auto"), s, 1.6) != "classic")
    assert digest(seed=s, aspect=1.6) == digest(seed=s, aspect=1.6, layout="auto")
    assert digest(seed=s, aspect=1.6) != digest(seed=s, aspect=1.6, layout="classic")


def test_auto_choice_is_keyed_and_draws_nothing_for_forced_layouts():
    picks = [L.choose(dict(layout="auto"), s, 1.6) for s in range(1, 31)]
    assert picks == [L.choose(dict(layout="auto"), s, 1.6) for s in range(1, 31)]
    assert set(picks) <= set(L.ARCHETYPES)
    for lay in L.ARCHETYPES:
        assert L.choose(dict(layout=lay), 7, 1.6) == lay
    assert L.choose({}, 7, 1.6) == "classic"


def test_auto_that_picks_classic_is_byte_identical_to_classic():
    s = next(s for s in range(1, 60) if L.choose(dict(layout="auto"), s, 1.6) == "classic")
    assert digest(seed=s, aspect=1.6, layout="auto") == digest(seed=s, aspect=1.6, layout="classic")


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


def test_framed_near_element_is_a_corner_swell_by_default():
    kinds = [C.build(dict(seed=s, aspect=1.6, layout="framed")).meta["layout_info"]["near"]["kind"]
             for s in range(1, 9)]
    assert kinds.count("corner") >= 6


@pytest.mark.parametrize("A", [1.6, 0.625])
def test_framed_corner_swell_frames_the_hero_without_hiding_the_lip(A):
    for s in (1, 6):
        info = C.build(dict(seed=s, aspect=A, layout="framed")).meta["layout_info"]
        n = info["near"]
        if n["kind"] != "corner":
            continue
        assert n["y_under_tip"] <= n["tip_y"] - 0.05 + 1e-9        # the lip tip stays clear
        assert n["y_back"] >= info["sea"] + 0.02 - 1e-9            # the face foot is covered
        assert n["peak"] <= info["yh"] + L.CORNER_PEAK + 1e-9      # no dark mountain against the sky


def _close_mass_top(sc):
    import shapely
    from shapely.geometry import Polygon
    ops = sc.ops
    hi = next(i for i, o in enumerate(ops) if o["tag"] == "body" and abs(o["depth"] - 0.2) < 1e-9)
    gs = []
    for o in ops[hi:]:
        if o["k"] in ("fill", "grad", "multi") and abs(o["depth"] - 0.2) < 1e-9 and o["tag"] in ("body", "foam"):
            for r in ([o["pts"]] if "pts" in o else o["polys"]):
                g = Polygon(r).buffer(0)
                if g.area >= 1e-4:
                    gs.append(g)
    return shapely.union_all(gs).bounds[3]


def test_close_crest_is_inside_with_a_margin_or_clearly_cut():
    seen = set()
    for s in (1, 2, 4, 6):
        sc = C.build(dict(seed=s, aspect=1.6, layout="close"))
        fit = sc.meta["layout_info"]["fit"]
        ytop = _close_mass_top(sc)
        seen.add(fit["crest"])
        if fit["crest"] == "margin":
            assert ytop <= 1 - 0.05
        else:
            assert ytop >= 1 + 0.04
    assert seen == {"margin", "cut"}


def test_close_pocket_is_opened_or_the_horizon_drops():
    for s in (2, 18, 27):
        info = C.build(dict(seed=s, aspect=1.6, layout="close")).meta["layout_info"]
        fit = info["fit"]
        assert fit["open"] >= L.CLOSE_OPEN or info["yh"] <= -0.039


def test_far_has_no_foot_cover(monkeypatch):
    def boom(*a, **k):
        raise AssertionError("foot_cover ran in far")
    monkeypatch.setattr(C, "_foot_cover", boom)
    C.build(dict(seed=3, aspect=1.6, layout="far"))


def test_auto_weights():
    assert L.WEIGHTS == dict(portrait=(0.55, 0.0, 0.45, 0.0), landscape=(0.3, 0.3, 0.3, 0.1),
                             ultrawide=(0.25, 0.2, 0.4, 0.15))
    assert "far" not in {L.choose(dict(layout="auto"), s, 0.625) for s in range(1, 121)}
    for A in (1.6, 2.4):
        assert "far" in {L.choose(dict(layout="auto"), s, A) for s in range(1, 121)}


def test_far_only_takes_seeds_from_classic():
    """Re-enabling far (2026-12-11) moved only seeds that picked classic;
    every close / framed pick is unchanged (PICK_ORDER)."""
    from ukiyo import rng as R
    old = dict(portrait=(0.55, 0.0, 0.45, 0.0), landscape=(0.4, 0.3, 0.3, 0.0), ultrawide=(0.4, 0.2, 0.4, 0.0))
    for A in (0.625, 1.6, 2.4):
        for s in range(1, 201):
            u = R.stream(s, "mon", "archetype").uniform()
            cw = np.cumsum(old[L.aspect_class(A)])
            before = L.ARCHETYPES[min(int(np.searchsorted(cw / cw[-1], u, side="right")), 3)]
            now = L.choose(dict(layout="auto"), s, A)
            assert now == before or (before, now) == ("classic", "far"), (A, s, before, now)


def test_far_tip_rule_uses_the_hero_height():
    sc = C.build(dict(seed=4, aspect=1.6, layout="far"))
    assert sc.meta["layout_info"]["tip_min"] == pytest.approx(0.65)   # f=0.8 of the height, capped
    sc0 = C.build(dict(seed=4, aspect=1.6, layout="far", tip_view=0))
    assert sc0.meta["layout_info"]["tip_min"] < 0.65


@pytest.mark.parametrize("lay,A", [("close", 1.6), ("close", 2.4), ("framed", 1.6), ("framed", 0.625), ("far", 1.6)])
def test_mark_controls_never_move_the_silhouette(lay, A):
    """Finishing/mark controls must not change geometry (stability_check):
    the close fit measures the hero's marks with FIT_MARKS at their defaults."""
    from ukiyo import render as Rd
    for s, k, vals in [(5, "fringe", (0.0, 1.0)), (5, "foam", (0.1, 1.0)), (2, "line_weight", (0.5, 2.0))]:
        ims = [Rd.render(C.build(dict(seed=s, aspect=A, layout=lay, **{k: v})), 320, 200, "silhouette", s)[..., 0] < 128
               for v in vals]
        assert (ims[0] == ims[1]).all(), (lay, A, s, k)


def test_layout_resolved_is_recorded_when_pinned_or_auto():
    """Saved params JSON records layout_resolved for every monumental scene,
    including layout=classic, which never enters the layouts module."""
    assert C.layout_resolved(C.build(dict(seed=1, aspect=1.6, layout="classic"))) == "classic"
    assert C.layout_resolved(C.build(dict(seed=27, aspect=1.6, layout="far"))) == "far"
    auto = C.build(dict(seed=1, aspect=1.6))
    assert C.layout_resolved(auto) == auto.meta["layout_info"]["layout"]
    assert C.layout_resolved(C.build(dict(seed=1, aspect=1.6, water="v1"))) == "classic"
    assert C.layout_resolved(C.build(dict(composition="turbulent", seed=3, aspect=1.6))) is None
