"""storm=v2 (docs/TURBULENT.md, Phase 1): the turbulent plan (a crowd with a
leader) and per-wave keyed streams. Experimental, off by default."""
import json, os
import numpy as np
import pytest
from ukiyo import compose as C, storm as STORM
from digest import scene_digest, op_digest

HERE = os.path.dirname(os.path.abspath(__file__))
PRE = json.load(open(os.path.join(HERE, "fixtures", "v2_pre_storm_digests.json")))


def build(comp, s, A, **kw):
    return C.build(dict(composition=comp, seed=s, aspect=A, **kw))


def _case(key):
    comp, rest = key.split(":")
    s, A = rest.split("@")
    return comp, int(s), float(A)


@pytest.mark.parametrize("key", sorted(PRE["cases"]))
def test_default_and_storm_v1_are_main(key):
    """Default and storm=v1 are byte-identical to main before the change
    (d4f0d5a) for turbulent, and every other composition is unchanged."""
    comp, s, A = _case(key)
    want = PRE["cases"][key]["all"]
    assert scene_digest(build(comp, s, A)) == want
    assert scene_digest(build(comp, s, A, storm="v1")) == want


@pytest.mark.parametrize("comp,s", [("monumental", 5), ("ornamental", 3), ("atmospheric", 1)])
def test_other_compositions_ignore_storm(comp, s):
    assert scene_digest(build(comp, s, 1.6, storm="v2")) == PRE["cases"][f"{comp}:{s}@1.6"]["all"]


def test_unknown_storm_model():
    with pytest.raises(ValueError):
        build("turbulent", 1, 1.6, storm="v9")


def _visible(w):
    return w["top"] - max(w["sea"], 0.0)


@pytest.mark.parametrize("A", [1.6, 0.625, 2.4])
def test_focal_leads_and_is_capped(A):
    """The focal is the tallest visible wave, at most 0.5 frame heights
    above its waterline (landscape cap), never deeper than the middle
    ground; the crowd stays out of the far rows."""
    for s in range(1, 9):
        W = build("turbulent", s, A, storm="v2").meta["storm"]["waves"]
        f = next(w for w in W if w["id"] == "focal")
        assert _visible(f) <= 0.5 + 1e-9
        assert all(_visible(w) <= _visible(f) + 1e-9 for w in W)
        assert f["d"] <= STORM.FOCAL_MID_D[1]
        assert all(w["d"] <= STORM.CROWD_D[1] + 1e-9 for w in W)


def test_plan_has_fixed_draws():
    """The plan takes the same number of draws whatever the aspect or
    density: the next value of the stream is the same."""
    import ukiyo.rng as R
    tails = set()
    for A, dens in ((0.625, 0.0), (1.6, 0.5), (2.4, 1.0)):
        r = R.stream(7, "tur", "plan")
        STORM.plan(r, A, dens, 1)
        tails.add(float(r.uniform()))
    assert len(tails) == 1


def _ops_by_depth(sc, depths):
    out = {}
    for o in sc.ops:
        d = round(float(o.get("depth", 0.0)), 9)
        if d in depths:
            out.setdefault(d, []).append(op_digest(o))
    return out


def test_removing_a_wave_moves_no_other_wave(monkeypatch):
    """Per-wave streams: dropping one crowd wave from the plan leaves every
    other wave's ops (body, bands, lines, foam) byte-identical."""
    s, A = 8, 1.6
    a = build("turbulent", s, A, storm="v2")
    W = a.meta["storm"]["waves"]
    crowd = [w for w in W if w["id"].startswith("c")]
    assert len(crowd) >= 2
    drop = crowd[0]["id"]
    orig = STORM.plan

    def plan(*x, **k):
        P = orig(*x, **k)
        P["crowd"] = [e for e in P["crowd"] if e["id"] != drop]
        return P
    monkeypatch.setattr(STORM, "plan", plan)
    b = build("turbulent", s, A, storm="v2")
    keep = {round(float(w["d"]), 9) for w in W if w["id"] != drop}
    assert len(keep) == len(W) - 1, "wave depths must be distinct for this test"
    ga, gb = _ops_by_depth(a, keep), _ops_by_depth(b, keep)
    assert ga == gb


def test_foam_controls_do_not_move_geometry():
    """Changing foam or engraving changes marks only: every wave keeps its
    size, position and body."""
    a = build("turbulent", 3, 1.6, storm="v2")
    b = build("turbulent", 3, 1.6, storm="v2", foam=0.2, engraving=0.2)
    assert a.meta["storm"] == b.meta["storm"]
    body = lambda sc: [op_digest(o) for o in sc.ops if o["tag"] == "body"]
    assert body(a) == body(b)


def test_deterministic():
    assert scene_digest(build("turbulent", 11, 0.625, storm="v2")) == \
        scene_digest(build("turbulent", 11, 0.625, storm="v2"))
