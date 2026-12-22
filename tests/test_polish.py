"""Polish round (2026-12-12): three settings, in the water=v2 preset since
the polish promotion (2026-12-12); hole_round was rejected and removed.

curl_clip    turbulent: no whitecap or spent patch of a row behind shows
             through a breaker's curl opening (docs/TURBULENT.md §18)
fringe_root  sea=v2 crest fringe: the root tapers into the crest line
             (docs/SEA.md §14)
patch_light  sea=v2 light patches: promoted as 0; the setting and the
             light-patch drawing were removed in the 2026-12-13 cleanup
             (docs/SEA.md §14.3). Pre-polish monumental and turbulent output
             comes from the tag gallery-pre-polish.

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
OFF = dict(curl_clip=0, fringe_root=0, hole_edge=0)   # hole_edge: since 2026-12-13 (test_holerim.py)
# cases of fixtures/pre_polish_digests.json that still reproduce by settings:
# monumental and turbulent ones drew light patches (now only at the tag)
STILL = sorted(k for k in PRE["cases"] if k.split(":")[0] in ("ornamental", "atmospheric"))


def build(comp, seed, aspect, **kw):
    return compose.build(dict(composition=comp, seed=seed, aspect=aspect, **kw))


@pytest.mark.parametrize("key", STILL)
def test_unaffected_compositions_are_main_before_the_promotion(key):
    """Ornamental and atmospheric are byte-identical to main before the
    round (da03628), with ornament=v1 since the F7 promotion."""
    comp, seed, aspect = key.split(":")
    assert scene_digest(build(comp, int(seed), float(aspect), ornament="v1")) == PRE["cases"][key]
    assert scene_digest(build(comp, int(seed), float(aspect), ornament="v1", **OFF)) == PRE["cases"][key]


def test_default_is_the_promoted_settings():
    for comp in ("monumental", "turbulent"):
        p = compose.resolve(dict(composition=comp))
        assert (p["curl_clip"], p["fringe_root"]) == (1, 1) and "patch_light" not in p
    assert "curl_clip" not in compose.resolve(dict(water="v1"))
    for key in ("turbulent:10:0.625", "monumental:2:1.6"):
        comp, seed, aspect = key.split(":")
        on = dict(curl_clip=1, fringe_root=1)
        assert scene_digest(build(comp, int(seed), float(aspect))) == scene_digest(build(comp, int(seed), float(aspect), **on))


def _others(sc, drop):
    return [op_digest(o) for o in sc.ops if not drop(o)]


def test_curl_clip_drops_only_marks_in_the_opening():
    """Curated 08 (turbulent s10, portrait): the run behind the leader that
    shows through its curl is dropped; every other op is unchanged (no
    draws), and nothing it is meant to catch shows through any opening
    afterwards."""
    a = build("turbulent", 10, 2 / 3, **OFF)
    b = build("turbulent", 10, 2 / 3, **dict(OFF, curl_clip=1))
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
        build("turbulent", 10, 2 / 3, **OFF)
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
    a = build("monumental", 3, 1.6, **OFF)
    b = build("monumental", 3, 1.6, **dict(OFF, fringe_root=1))
    foam = lambda o: o["tag"] in ("foam", "foamkey")
    assert scene_digest(a) != scene_digest(b)
    assert _others(a, foam) == _others(b, foam)


def test_light_patches_are_not_drawn():
    """Light patches are planned (fixed draws, crest treatment) but not
    drawn: no band gradient in a light colour; dark patches remain."""
    from ukiyo import seafield as SF
    seen = []
    orig = SF._patches

    def rec(*a, **k):
        out = orig(*a, **k)
        seen.extend(out)
        return out
    SF._patches = rec
    try:
        sc = build("monumental", 8, 1.6)
    finally:
        SF._patches = orig
    assert any(q["light"] for q in seen)
    patch = [o for o in sc.ops if o["k"] == "grad" and o["tag"] == "band"
             and [t for t, _, _ in o["stops"]] == [0, 0.3, 0.7, 1]]      # the patches' ramp
    assert all(o["stops"][1][2] > 0 for o in patch)
