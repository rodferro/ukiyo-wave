"""F7. Keep the v1 field, its sampled dot chains and the other intentions stable."""
import csv
import json
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import Polygon

from digest import op_digest, scene_digest
from ukiyo import compose, marbling, render
from tools.ornamentlab import field_only


def build(seed, aspect=.625, ornament="v2", **opts):
    return compose.build(dict(composition="ornamental", seed=seed, aspect=aspect, ornament=ornament, **opts))


@pytest.mark.parametrize("seed,aspect", [(26, .625), (5, 1.6)])
def test_v1_replays_f7(seed, aspect):
    with (Path(__file__).parents[1] / "docs/img/ornamental/f7.csv").open() as source:
        expected = next(row["scene_digest"] for row in csv.DictReader(source)
                        if int(row["seed"]) == seed and float(row["aspect"]) == aspect)
    assert scene_digest(build(seed, aspect, "v1")) == expected


def test_water_presets_and_overrides():
    params = dict(composition="ornamental", seed=20, aspect=.625)
    default = compose.build(params)
    assert default.meta["params"]["ornament"] == "v2"
    assert not default.meta["params"].get("ornament_dots")
    assert scene_digest(default) == scene_digest(build(20, ornament_dots=0))
    legacy = compose.build(dict(params, water="v1"))
    assert scene_digest(legacy) == scene_digest(build(20, water="v1", ornament="v1"))
    assert scene_digest(legacy) != scene_digest(default)
    assert scene_digest(build(20, water="v1", ornament="v2")) == scene_digest(default)


def test_local_switch():
    with pytest.raises(ValueError, match="ornament"):
        build(1, ornament="v3")
    for comp in ("monumental", "atmospheric", "turbulent"):
        p = dict(composition=comp)
        assert compose.resolve(p) == compose.resolve(dict(p, ornament="v2", ornament_dots=1))


@pytest.mark.parametrize("seed", [1, 3, 4])
def test_quiet_field_keeps_everything_except_claws(seed):
    field = field_only(build(seed, ornament="v1"))
    sc = build(seed)
    assert not sc.meta["ornament_fold"]
    assert any(o["tag"] == "foamkey" for o in field.ops)
    assert scene_digest(sc) == scene_digest(field, skip_tags=("foam", "foamkey"))


def test_sharp_nose_keeps_the_field_without_a_crest(monkeypatch):
    # The shoulder has space, but its return is tighter than a stripe.
    observed = []
    measure = marbling._nose_curvature

    def trace(top, index):
        observed.append(measure(top, index))
        return observed[-1]

    monkeypatch.setattr(marbling, "_nose_curvature", trace)
    field = field_only(build(25, ornament="v1"))
    guarded = build(25, ornament_dots=1)
    assert max(observed) > 1 / .003
    assert not guarded.meta["ornament_fold"]
    assert scene_digest(guarded) == scene_digest(field, skip_tags=("foam", "foamkey"))


@pytest.mark.parametrize("seed", [20, 21, 26])
def test_one_open_scroll_transports_field_and_dots(seed, monkeypatch):
    captured = {}
    select = marbling.open_scroll

    def observe(lines, vort, *args):
        fold = select(lines, vort, *args)
        captured.update(fold=fold, centres=np.array(vort)[:, :2])
        return fold

    monkeypatch.setattr(marbling, "open_scroll", observe)
    field = field_only(build(seed, ornament="v1"))
    sc = build(seed)
    fold = captured["fold"]
    assert sc.meta["ornament_fold"]
    assert np.array_equal(fold.bend(captured["centres"]), captured["centres"])
    assert not any(o["tag"] == "foamkey" or o["k"] == "grad" for o in sc.ops)
    assert sum(o["tag"] == "key" for o in sc.ops) == 1
    marks = [Polygon(o["pts"]) for o in sc.ops if o["tag"] == "foam"]
    assert len(marks) == 2 and all(m.is_valid for m in marks) and marks[0].disjoint(marks[1])

    def bodies(scene):
        return [o["pts"] for o in scene.ops if o["tag"] == "body"]

    before, after = bodies(field), bodies(sc)
    assert not np.array_equal(before[0], after[0])
    for a, b in zip(before, after, strict=True):
        assert np.array_equal(fold.bend(a), b)
        assert Polygon(a).is_valid == Polygon(b).is_valid  # W09 includes s21
    old, new = [next(o for o in scene.ops if o["tag"] == "spray") for scene in (field, sc)]
    assert np.array_equal(new["r"], old["r"])
    assert np.array_equal(new["xy"], fold.bend(old["xy"]))
    if seed == 26:
        # The exposed bottom right whorl is entirely outside the bend.
        crop = np.s_[600:768, 270:480]
        images = [render.render(s, 480, 768, "flat", seed)[crop] for s in (field, sc)]
        assert np.array_equal(*images)


def test_group_is_additive_and_deterministic():
    lines = build(21)
    dots = build(21, ornament_dots=1)
    assert [op_digest(o) for o in lines.ops] == [op_digest(o) for o in dots.ops[:-1]]
    group = dots.ops[-1]
    assert group["k"] == "dots" and group["tag"] == "foam"
    assert len(group["xy"]) == 5 and np.ptp(group["r"]) == 0
    assert np.allclose(np.linalg.norm(np.diff(group["xy"], axis=0), axis=1), .012, atol=.0001)
    assert scene_digest(build(21, ornament_dots=1, dots=0)) == scene_digest(lines)
    replay = compose.build(json.loads(json.dumps(dots.meta["params"])))
    assert scene_digest(replay) == scene_digest(dots)
    for w, h in [(160, 256), (320, 512)]:
        a, b = [render.render(sc, w, h, "finished", 21) for sc in (dots, replay)]
        assert a.shape[:2] == (h, w) and np.array_equal(a, b)


def test_crowded_group_is_omitted_and_foam_cannot_reshape_the_fold():
    lines = build(28)
    assert lines.meta["ornament_fold"]
    assert scene_digest(build(28, ornament_dots=1)) == scene_digest(lines)
    quiet = build(28, foam=0, ornament_dots=1)
    assert not any(o["tag"] == "foam" for o in quiet.ops)
    assert scene_digest(quiet, ("spray",)) == scene_digest(lines, ("spray", "foam"))


def test_moved_centres_keep_original_safe_area_report():
    area = {"inside": [.125, 0, .875, 1]}
    old, new = (build(3, 1., version, safe_area=area) for version in ("v1", "v2"))
    assert new.meta["safe_area"] == old.meta["safe_area"]
    assert new.meta["safe_area"]["placement"] == "moved"
    assert new.meta["safe_area"]["all_clear"]


def test_safe_area_clears_centres_before_considering_crest():
    ample = build(20, safe_area=dict(avoid=[[0, 0, 1, .05]], inside=[0, 0, 1, 1]))
    clock = build(20, safe_area=[[.30, .20, .60, .28]])
    assert ample.meta["ornament_fold"] and not clock.meta["ornament_fold"]
    for sc in (ample, clock):
        report = sc.meta["safe_area"]
        assert report["all_clear"] and report["placement"] == "kept"
    impossible = [[0, 0, 1, 1]]
    fallback = build(20, safe_area=impossible)
    assert fallback.meta["safe_area"] == build(20, ornament="v1", safe_area=impossible).meta["safe_area"]
    assert fallback.meta["safe_area"]["placement"] == "fallback"
    assert not fallback.meta["ornament_fold"]
