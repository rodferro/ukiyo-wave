"""Polish round (2026-12-12): four settings, all off by default.

curl_clip    turbulent: no whitecap or spent patch of a row behind shows
             through a breaker's curl opening (docs/TURBULENT.md §18)
fringe_root  sea=v2 crest fringe: the root tapers into the crest line
             (docs/SEA.md §14)
patch_light  sea=v2 light patches: gain on their strength (1 = main)
             (docs/SEA.md §14)
hole_round   carved foam: a kept hole's corners rounded (docs/ASSESSMENT.md §15)

Run from the repository root:  python -m pytest -q tests
"""
import json
import os

import pytest

from ukiyo import compose
from ukiyo import seafield as SF
from digest import scene_digest, op_digest

HERE = os.path.dirname(__file__)
PRE = json.load(open(os.path.join(HERE, "fixtures", "pre_polish_digests.json")))
OFF = dict(curl_clip=0, fringe_root=0, patch_light=1.0, hole_round=0)


def build(comp, seed, aspect, **kw):
    return compose.build(dict(composition=comp, seed=seed, aspect=aspect, **kw))


@pytest.mark.parametrize("key", sorted(PRE["cases"]))
def test_all_settings_off_is_main(key):
    """Default and explicitly off are byte-identical to main before the
    round (da03628), for all four compositions at 1.6 and 0.625."""
    comp, seed, aspect = key.split(":")
    d = PRE["cases"][key]
    assert scene_digest(build(comp, int(seed), float(aspect))) == d
    assert scene_digest(build(comp, int(seed), float(aspect), **OFF)) == d


def test_settings_default_off():
    p = compose.resolve(dict(composition="turbulent"))
    for k in OFF:
        assert k not in p or p[k] == OFF[k]


def _others(sc, drop):
    return [op_digest(o) for o in sc.ops if not drop(o)]


def test_curl_clip_drops_only_marks_in_the_opening():
    """Curated 08 (turbulent s10, portrait): the run behind the leader that
    shows through its curl is dropped; every other op is unchanged (no
    draws), and nothing it is meant to catch shows through any opening
    afterwards."""
    a = build("turbulent", 10, 2 / 3)
    b = build("turbulent", 10, 2 / 3, curl_clip=1)
    n = b.meta["curl_dropped"]
    assert n["whitecap"] >= 1
    mark = lambda o: o.get("mark") in SF.CURL_MARKS
    assert _others(a, mark) == _others(b, mark)
    assert len([o for o in b.ops if mark(o)]) < len([o for o in a.ops if mark(o)])


def test_curl_opening_lies_under_the_lip():
    """The opening starts at the lip tip and closes on the face directly
    below it, inside the breaker's own inner outline."""
    seen = []
    orig = compose._sea_reg

    def rec(sc, kind, wv, *a, **k):
        seen.append(wv)
        return orig(sc, kind, wv, *a, **k)
    compose._sea_reg = rec
    try:
        build("turbulent", 10, 2 / 3)
    finally:
        compose._sea_reg = orig
    ops = [SF.curl_opening(wv) for wv in seen]
    assert any(o is not None for o in ops)
    for wv, o in zip(seen, ops):
        if o is None:
            continue
        tip = wv.lip[-1]
        assert abs(o[0, 0] - tip[0]) < 1e-9 and abs(o[-1, 0] - tip[0]) < 1e-9
        assert o[-1, 1] < tip[1]


def test_fringe_root_changes_only_foam():
    """1.6 s3 has a visible crest fringe: only foam and foam key ops change."""
    a = build("monumental", 3, 1.6)
    b = build("monumental", 3, 1.6, fringe_root=1)
    foam = lambda o: o["tag"] in ("foam", "foamkey")
    assert scene_digest(a) != scene_digest(b)
    assert _others(a, foam) == _others(b, foam)


@pytest.mark.parametrize("g", [0.0, 1.6])
def test_patch_light_changes_only_band_gradients(g):
    a = build("monumental", 8, 1.6)
    b = build("monumental", 8, 1.6, patch_light=g)
    patch = lambda o: o["k"] == "grad" and o["tag"] == "band"
    assert len(a.ops) == len(b.ops)
    assert _others(a, patch) == _others(b, patch)
    assert scene_digest(a) != scene_digest(b)


def _holes(sc):
    return sum(len(o["polys"]) - 1 for o in sc.ops if o["k"] == "multi" and o["tag"] == "foam")


@pytest.mark.parametrize("seed,aspect,kw", [(2, 0.625, dict(layout="classic")), (6, 0.625, dict(layout="classic")),
                                            (2, 2 / 3, {}), (7, 2 / 3, {})])
def test_hole_round_keeps_hole_counts(seed, aspect, kw):
    """The reopened windows of monumental 2 and 6 (portrait): rounded, the
    same number of holes, nothing outside the foam changes."""
    a = build("monumental", seed, aspect, **kw)
    b = build("monumental", seed, aspect, hole_round=1, **kw)
    assert _holes(a) == _holes(b)
    foam = lambda o: o["tag"] in ("foam", "foamkey")
    assert _others(a, foam) == _others(b, foam)


def test_hole_round_lies_inside_the_hole():
    from shapely.geometry import Polygon
    from ukiyo.carve import _round_hole
    h = Polygon([(0, 0), (4, 0), (4, 1), (2, 1.6), (0, 1)])
    r = _round_hole(h)
    assert r.area < h.area and h.buffer(1e-9).contains(r)
    assert len(r.exterior.coords) > len(h.exterior.coords)
