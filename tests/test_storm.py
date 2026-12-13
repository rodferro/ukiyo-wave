"""storm=v2 (docs/TURBULENT.md, Phase 1, round 2, the sea phase and the
whitecap rounds): the turbulent plan (a crowd with a leader, a middle
ground), per-wave keyed streams and the agitated sea (storm_sea=v2). In the
water=v2 preset since 2026-12-12; storm=v1 reproduces d4f0d5a for
turbulent. The monumental cases of the frozen fixture draw sea=v2 light
patches, removed in the 2026-12-13 cleanup: that output comes from the tag
gallery-pre-storm."""
import json, os
import numpy as np
import pytest
from ukiyo import compose as C, storm as STORM, waveart as WA
from digest import scene_digest, op_digest

HERE = os.path.dirname(os.path.abspath(__file__))
PRE = json.load(open(os.path.join(HERE, "fixtures", "v2_pre_storm_digests.json")))
R2 = json.load(open(os.path.join(HERE, "fixtures", "storm_r2_digests.json")))
POLISH_OFF = dict(curl_clip=0, fringe_root=0, hole_edge=0)   # hole_edge=0: before 2026-12-13; before the polish promotion (light patches: only at the tags)
STILL = sorted(k for k in PRE["cases"] if not k.startswith("monumental:"))


def build(comp, s, A, **kw):
    return C.build(dict(composition=comp, seed=s, aspect=A, **kw))


def _case(key):
    comp, rest = key.split(":")
    s, A = rest.split("@")
    return comp, int(s), float(A)


@pytest.mark.parametrize("key", STILL)
def test_storm_v1_is_main_before_the_promotion(key):
    """storm=v1 is byte-identical to main before storm=v2 (d4f0d5a) for
    turbulent; every other composition is unchanged by the promotion
    (2026-12-12: storm=v2 in the water=v2 preset). Since the polish
    promotion (2026-12-12) that also needs curl_clip=0 fringe_root=0
    (tests/test_polish.py). Monumental cases: see the module docstring."""
    comp, s, A = _case(key)
    want = PRE["cases"][key]["all"]
    assert scene_digest(build(comp, s, A, storm="v1", **POLISH_OFF)) == want
    if comp != "turbulent":
        assert scene_digest(build(comp, s, A, **POLISH_OFF)) == want


@pytest.mark.parametrize("s,A", [(3, 1.6), (11, 0.625)])
def test_default_is_storm_v2_in_water_v2(s, A):
    """Since the promotion the water=v2 default draws storm=v2 with the
    agitated sea; water=v1 keeps storm=v1."""
    assert C.resolve({})["storm"] == "v2"
    assert C.resolve(dict(water="v1")).get("storm", "v1") == "v1"
    assert scene_digest(build("turbulent", s, A)) == scene_digest(build("turbulent", s, A, storm="v2", storm_sea="v2"))


@pytest.mark.parametrize("comp,s", [("monumental", 5), ("ornamental", 3), ("atmospheric", 1)])
def test_other_compositions_ignore_storm(comp, s):
    assert scene_digest(build(comp, s, 1.6, storm="v2")) == scene_digest(build(comp, s, 1.6, storm="v1"))
    if comp != "monumental":
        assert scene_digest(build(comp, s, 1.6, storm="v2", **POLISH_OFF)) == PRE["cases"][f"{comp}:{s}@1.6"]["all"]


def test_unknown_storm_model():
    with pytest.raises(ValueError):
        build("turbulent", 1, 1.6, storm="v9")
    with pytest.raises(ValueError):
        build("turbulent", 1, 1.6, storm="v2", storm_sea="v9")


@pytest.mark.parametrize("key", sorted(R2["cases"]))
def test_storm_sea_v1_is_round_2(key):
    """storm_sea=v1 (old rows) reproduces storm=v2 as of round 2 (f24d8f2)
    byte for byte: the sea phase's plan draw comes last, and the drawn
    companion gap and the portrait leader's back apply under storm_sea=v2."""
    comp, s, A = _case(key)
    assert scene_digest(build(comp, s, A, storm="v2", storm_sea="v1", hole_edge=0)) == R2["cases"][key]["all"]


def _visible(w):
    return w["top"] - max(w["sea"], 0.0)


@pytest.mark.parametrize("A", [1.6, 0.625, 2.4])
def test_focal_leads_and_is_capped(A):
    """The focal is the tallest visible wave, at most 0.5 frame heights
    above its waterline (landscape cap), never deeper than the middle
    ground; the crowd stays out of the far rows, the middle ground ends at
    MID_D[1]."""
    for s in range(1, 9):
        W = build("turbulent", s, A, storm="v2").meta["storm"]["waves"]
        f = next(w for w in W if w["id"] == "focal")
        assert _visible(f) <= 0.5 + 1e-9
        assert all(_visible(w) <= _visible(f) + 1e-9 for w in W)
        assert f["d"] <= STORM.FOCAL_MID_D[1]
        assert all(w["d"] <= (STORM.MID_D[1] if w["id"].startswith("m") else STORM.CROWD_D[1]) + 1e-9
                   for w in W)


@pytest.mark.parametrize("A", [1.6, 0.625, 2.4])
def test_focal_leads_by_a_margin(A):
    """Round 2: every other wave's visible height is at most the focal's /
    STORM_LEAD (the companion included)."""
    for s in range(1, 13):
        W = build("turbulent", s, A, storm="v2").meta["storm"]["waves"]
        f = next(w for w in W if w["id"] == "focal")
        for w in W:
            if w is not f:
                assert _visible(w) * C.STORM_LEAD <= _visible(f) + 1e-9, (s, w["id"])


@pytest.mark.parametrize("A", [1.6, 0.625])
def test_middle_ground(A):
    """Round 2: 2-4 small cresting waves between the crowd and the horizon,
    within MID_D, each smaller on canvas than the focal; no plunging breaker
    beyond the crowd."""
    for s in range(1, 13):
        W = build("turbulent", s, A, storm="v2").meta["storm"]["waves"]
        f = next(w for w in W if w["id"] == "focal")
        M = [w for w in W if w["id"].startswith("m")]
        assert 2 <= len(M) <= STORM.MIDMAX
        for w in M:
            assert STORM.MID_D[0] - 1e-9 <= w["d"] <= STORM.MID_D[1] + 1e-9
            assert w["stage"] == "cresting"
            assert w["S"] < f["S"]
        assert all(w["stage"] != "plunging" for w in W if w["d"] > STORM.CROWD_D[1] + 1e-9)


def test_companion_keeps_a_gap():
    """A companion behind the focal's back does not press against it: its
    footprint starts the plan's drawn gap (COMP_GAP, focal scales) past the
    focal's (round 2 used the minimum, STORM_GAP, for every seed)."""
    seen, gaps = 0, []
    for A in (1.6, 0.625):
        for s in range(1, 31):
            W = build("turbulent", s, A, storm="v2").meta["storm"]["waves"]
            f = next(w for w in W if w["id"] == "focal")
            c = next((w for w in W if w["id"] == "companion"), None)
            if c is None or (c["x"] - f["x"]) * f["dirn"] <= 0:
                continue
            seen += 1
            u = lambda iv: sorted((iv[0] * f["dirn"], iv[1] * f["dirn"]))
            g = (u(c["span"])[0] - u(f["span"])[1]) / f["S"]
            assert STORM.COMP_GAP[0] - 1e-9 <= g <= STORM.COMP_GAP[1] + 1e-9, (A, s, g)
            gaps.append(g)
    assert seen >= 3
    assert max(gaps) - min(gaps) > 0.1          # drawn, not pinned at the minimum


@pytest.mark.parametrize("A", [1.6, 0.625])
def test_focal_lip_hangs_free(A, monkeypatch):
    """Round 2: the focal takes monumental's hero rules (tip clearance,
    trough section), so its lip tip stays well above its waterline instead
    of closing into a bridge: tip height >= 0.35 of its visible height."""
    rec = []
    orig = WA.emit_wave

    def emit(sc, wv, pl, *a, **k):
        rec.append((wv, pl))
        return orig(sc, wv, pl, *a, **k)
    monkeypatch.setattr(WA, "emit_wave", emit)
    for s in (3, 5, 9, 10, 14, 24, 25):
        rec.clear()
        W = build("turbulent", s, A, storm="v2").meta["storm"]["waves"]
        f = next(w for w in W if w["id"] == "focal")
        wv, pl = next((wv, pl) for wv, pl in rec if abs(pl.depth - f["d"]) < 1e-12 and abs(pl.x0 - f["x"]) < 1e-12)
        assert wv.lip is not None
        tip = pl(np.asarray(wv.lip)[-1:])[0]
        wl = max(f["sea"], 0.0)
        assert (tip[1] - wl) / (f["top"] - wl) >= 0.35, s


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
    size, position and body, and every sea row its fill."""
    a = build("turbulent", 3, 1.6, storm="v2")
    b = build("turbulent", 3, 1.6, storm="v2", foam=0.2, engraving=0.2)
    assert a.meta["storm"] == b.meta["storm"]
    body = lambda sc: [op_digest(o) for o in sc.ops if o["tag"] in ("body", "swell")]
    assert body(a) == body(b)


# ------------------------------------------------------------- the sea phase
@pytest.mark.parametrize("A", [1.6, 0.625])
def test_agitated_sea_and_one_wind(A):
    """storm=v2 draws the agitated planned sea (seafield, agitation from
    energy); its whitecaps, streaks and spray travel with the waves, toward
    -dirn on the canvas, the way the rain falls; the old fringe accent is
    gone and whitecaps appear."""
    from collections import Counter
    kinds = Counter()
    for s in range(1, 7):
        sc = build("turbulent", s, A, storm="v2")
        m, W = sc.meta["sea_v2"], sc.meta["storm"]["waves"]
        f = next(w for w in W if w["id"] == "focal")
        assert m["agitation"] == pytest.approx(C._agitation(sc.meta["params"]))
        assert m["wind"] == -f["dirn"]
        kinds.update(a["kind"] for a in m["accents"])
    assert kinds["whitecap"] > 0 and kinds["fringe"] == 0


def test_agitation_zero_is_the_plain_sea():
    sc = build("turbulent", 3, 1.6, storm="v2", agitation=0.0)
    assert "agitation" not in sc.meta["sea_v2"]


@pytest.mark.parametrize("A", [1.6, 0.625])
def test_breakers_fade_with_their_rows(A):
    """Breakers fade at STORM_FADE of the rate of the rows at their depth
    (seafield.fade_of under agitation): 0.75, building swells 0.6."""
    from ukiyo import seafield as SF
    for s in range(1, 7):
        sc = build("turbulent", s, A, storm="v2")
        p = sc.meta["params"]
        for w in sc.meta["storm"]["waves"]:
            k = C.STORM_FADE[w["stage"] == "building"]
            assert w["fade"] == pytest.approx(SF.fade_of(w["d"], p["aerial"], C._agitation(p)) * k)


def test_haze_only_on_the_far_rows():
    """Tuning round: under agitation the near and middle rows keep most of
    their tone (fade x HAZE_NEAR); the far rows keep the full haze."""
    from ukiyo import seafield as SF
    for d in (0.0, 0.2, 0.4):
        assert SF.fade_of(d, 0.8, 0.8) == pytest.approx(SF.fade_of(d, 0.8) * SF.HAZE_NEAR)
    for d in (0.85, 0.9):
        assert SF.fade_of(d, 0.8, 0.8) == pytest.approx(SF.fade_of(d, 0.8))
    assert all(SF.fade_of(d, 0.8, 0.8) <= SF.fade_of(d, 0.8) for d in np.linspace(0, 1, 21))


def test_key_line_fades_with_the_body():
    """A faded breaker's key-block ops fade with it: no full-strength
    outline over a ghost body (s8)."""
    n = 0
    for s in (8, 3, 9):
        sc = build("turbulent", s, 1.6, storm="v2")
        for w in sc.meta["storm"]["waves"]:
            if w["fade"] < 0.05:
                continue
            key = [o for o in sc.ops if o["layer"] == "key" and o.get("depth") == w["d"]]
            assert all(o.get("a", 1.0) <= 1 - w["fade"] + 1e-9 for o in key)
            n += len(key)
    assert n > 0


def test_no_spray_against_the_wind():
    """Waves leaning against the wind keep their lean but throw no spray."""
    n = 0
    for s in range(1, 13):
        sc = build("turbulent", s, 1.6, storm="v2")
        f = next(w for w in sc.meta["storm"]["waves"] if w["id"] == "focal")
        for w in sc.meta["storm"]["waves"]:
            if w["dirn"] != f["dirn"]:
                n += 1
                assert not [o for o in sc.ops if o["tag"] == "spray" and o.get("depth") == w["d"]]
    assert n > 0


def test_spent_patches_and_whitecaps():
    """Spent-wave patches (foam behind breakers, in the troughs) and
    whitecaps are drawn across seeds; each sea mark is labelled."""
    from collections import Counter
    kinds = Counter()
    for s in range(1, 9):
        sc = build("turbulent", s, 1.6, storm="v2")
        kinds.update(o["mark"] for o in sc.ops if "mark" in o)
    assert kinds["patch"] > 0 and kinds["whitecap"] > 0 and kinds["streak"] > 0


def test_crowd_and_middle_sit_in_their_rows(monkeypatch):
    """slab_fix for storm: every crowd and middle-ground breaker is trimmed and
    faded into its row (seafield.trim_breaker); slab_fix=0 trims none. s25
    portrait is the documented slab case."""
    from ukiyo import seafield as SF
    calls = []
    orig = SF.trim_breaker

    def trim(sc, i0, i1, wv, pl):
        calls.append(pl.depth)
        return orig(sc, i0, i1, wv, pl)
    monkeypatch.setattr(SF, "trim_breaker", trim)
    sc = build("turbulent", 25, 0.625, storm="v2")
    # building swells (no lip) are faded, not trimmed (tuning round)
    far = [w for w in sc.meta["storm"]["waves"] if w["id"][0] in "cm" and w["id"] != "companion"
           and w["stage"] != "building"]
    assert sorted(calls) == sorted(w["d"] for w in far)
    assert sc.meta["sea_v2"]["dips"]
    calls.clear()
    build("turbulent", 25, 0.625, storm="v2", slab_fix=0)
    assert calls == []


def test_deterministic():
    assert scene_digest(build("turbulent", 11, 0.625, storm="v2")) == \
        scene_digest(build("turbulent", 11, 0.625, storm="v2"))


# ------------------------------------------------- whitecaps as crests (§16)
def _crest_scene(dirn, tear=True, drops=0):
    from ukiyo import seamarks as SM, geom as G
    from ukiyo.scene import Scene
    xs = np.linspace(0, 1, 501)
    line = np.stack([xs, 0.5 + 0.03 * np.cos(2 * np.pi * (xs - 0.5) * 2)], 1)
    nrm = G.lnormals(line)
    up = np.where(nrm[:, 1:2] < 0, -nrm, nrm)
    sc = Scene(1.0, {})
    st = dict(minw=0.0005, rim=0.002, chaos=0.4)
    pal = dict(foam=(1, 1, 1), ink=(0, 0, 0))
    i0, i1 = (250, 400) if dirn > 0 else (100, 251)
    a = SM.crest_break(sc, np.random.default_rng(3), line, i0, i1, up, 0.012, dirn, st, pal, 0.1, tear=tear, drops=drops)
    return sc, line, a


@pytest.mark.parametrize("dirn", [1, -1])
def test_crest_break_is_part_of_the_crest(dirn):
    """The white is one simple polygon whose top edge is the row line
    (crowned a little), ink only below its lower edge, no closed outline,
    no holes; torn dashes and droplets are separate small fills."""
    from shapely.geometry import Polygon
    sc, line, a = _crest_scene(dirn, drops=3)
    assert a > 0
    assert all(o["k"] == "fill" for o in sc.ops)                   # no even-odd (holed) paths
    body = sc.ops[0]
    P = Polygon(body["pts"])
    assert P.is_valid and len(P.interiors) == 0
    ink = [o for o in sc.ops if o["layer"] == "key"]
    assert len(ink) == 1                                            # one open stroke, not an outline
    yl = np.interp(ink[0]["pts"][:, 0], line[:, 0], line[:, 1])
    assert (ink[0]["pts"][:, 1] <= yl + 1e-9).all()                 # below the row line: the lower edge only
    top = body["pts"][:len(body["pts"]) // 2]
    yt = np.interp(top[:, 0], line[:, 0], line[:, 1])
    assert np.abs(top[:, 1] - yt).max() < 0.012 * 0.3               # the line runs into the white
    assert len([o for o in sc.ops if o["layer"] != "key"]) > 2     # torn dashes / drops


def test_crest_break_untorn():
    sc, _, _ = _crest_scene(1, tear=False)
    assert len(sc.ops) == 2


def test_whitecaps_have_no_holes():
    """Every whitecap op is a plain fill (no even-odd paths) and every white
    in it a valid polygon (no claws' enclosed dark spots). (The lit slope
    band and a few ink strokes may twist slightly; filled non-zero, a twist
    opens no hole.)"""
    from shapely.geometry import Polygon
    n = 0
    for s, A in ((11, 0.625), (10, 0.625), (15, 1.6)):
        sc = build("turbulent", s, A, storm="v2")
        for o in sc.ops:
            if o.get("mark") == "whitecap":
                assert o["k"] == "fill"
                if o["tag"] == "foam":
                    assert Polygon(o["pts"]).is_valid
                n += 1
    assert n > 0


def test_crest_break_profile_scales_depth():
    """A run's thickness profile (wmul) scales the band along the stretch
    (heaviest at the break, thinning to its ends)."""
    from ukiyo import seamarks as SM, geom as G
    from ukiyo.scene import Scene
    xs = np.linspace(0, 1, 501)
    line = np.stack([xs, 0.5 + 0.03 * np.cos(2 * np.pi * (xs - 0.5) * 2)], 1)
    nrm = G.lnormals(line)
    up = np.where(nrm[:, 1:2] < 0, -nrm, nrm)
    st = dict(minw=0.0005, rim=0.002, chaos=0.4)
    pal = dict(foam=(1, 1, 1), ink=(0, 0, 0))
    a = [SM.crest_break(Scene(1.0, {}), np.random.default_rng(3), line, 250, 400, up, 0.012, 1, st, pal, 0.1,
                        tear=False, wmul=w) for w in (None, np.full(150, 0.5))]
    assert a[1] < 0.8 * a[0]


def test_whitecaps_do_not_touch():
    """Whitecaps on one row stop short of each other: two touching read as
    one even ribbon (s11 portrait). Their white bodies (the first fill of
    each mark) do not overlap in x on the same row."""
    sc = build("turbulent", 11, 0.625, storm="v2")
    spans, cur = {}, None
    for o in sc.ops:
        if o.get("mark") == "whitecap" and o["tag"] == "foam" and o["k"] == "fill" and len(o["pts"]) > 40:
            x = o["pts"][:, 0]
            spans.setdefault(o["depth"], []).append((x.min(), x.max()))
    for d, sp in spans.items():
        sp.sort()
        for (a0, a1), (b0, b1) in zip(sp, sp[1:]):
            assert b0 >= a1 - 1e-9 or b1 <= a1, (d, (a0, a1), (b0, b1))
