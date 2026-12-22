"""safe_area and tools/wallpaper.py.

- presets: device sizes, square iPad crop region;
- safe_area off: the scene is the one built without the key (the 2026-12-21
  baseline check against main covered 168 scenes; the fixtures in
  test_chart.py stay the regression guard at aspect 1.6);
- safe_area on: no new random draws (every keyed stream draws the same
  sequences; only the per-call section streams are re-created by the search's
  replays, re-reading the same values), something actually moves, and
  the report says which focal elements are clear;
- the debug overlay only touches contact sheets, never the final images.
"""
import copy
import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tools"))

from ukiyo import compose, rng as R, safearea as SA  # noqa: E402
from digest import scene_digest  # noqa: E402
import wallpaper as WP  # noqa: E402

IPAD = WP.safe_area_of(WP.PRESETS["ipad-pro-13"])
IPAD_11 = WP.safe_area_of(WP.PRESETS["ipad-pro-11"])
IPHONE = WP.safe_area_of(WP.PRESETS["iphone-pro-max"])
with open(os.path.join(HERE, "fixtures", "safe_area_digests.json")) as f:
    CLEAR = json.load(f)["cases"]


# ------------------------------------------------------------------ presets
@pytest.mark.parametrize("name,size", [
    ("ipad-pro-13", (2752, 2752)), ("ipad-pro-11", (2420, 2420)),
    ("iphone-pro-max", (1320, 2868)), ("iphone-pro", (1206, 2622)),
    ("galaxy-s25", (1080, 2340)), ("galaxy-s25-plus", (1440, 3120)),
    ("mac-5k", (5120, 2880)), ("4k", (3840, 2160)), ("ultrawide", (3440, 1440)),
])
def test_preset_sizes(name, size):
    assert WP.PRESETS[name]["size"] == size


def test_preset_zones_and_ipad_crop():
    for name, d in WP.PRESETS.items():
        sa = SA.normalize(WP.safe_area_of(d))
        for x0, y0, x1, y1 in sa["avoid"]:
            assert 0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1, name
        assert (d["shape"] == "square") == (sa["inside"] is not None), name
    # iPad Pro 13: 2064/2752 = 3:4, so the central square left by either crop
    assert WP.PRESETS["ipad-pro-13"]["inside"] == [0.125, 0.125, 0.875, 0.875]
    m = (1 - 1668 / 2420) / 2
    assert WP.PRESETS["ipad-pro-11"]["inside"] == [round(m, 4), round(m, 4), round(1 - m, 4), round(1 - m, 4)]


def test_size_override_and_params_like_cli():
    prm = WP.build_params("monumental", 5, 1000, 500, palette="edo", sets=["energy=0.8", "layout=classic"])
    assert prm == dict(composition="monumental", seed=5, palette="edo", energy=0.8, layout="classic", aspect=2.0)
    assert WP.parse_size("3000x2000") == (3000, 2000)
    assert WP.parse_seeds("1-3,7") == [1, 2, 3, 7]


# ------------------------------------------------------------------ off = unchanged
@pytest.mark.parametrize("comp,seed,aspect", [("monumental", 5, 1.0), ("turbulent", 3, 1320 / 2868),
                                              ("ornamental", 3, 1.0), ("atmospheric", 2, 1320 / 2868)])
def test_off_is_unchanged(comp, seed, aspect):
    a = compose.build(dict(composition=comp, seed=seed, aspect=aspect))
    b = compose.build(dict(composition=comp, seed=seed, aspect=aspect, safe_area=None))
    c = compose.build(dict(composition=comp, seed=seed, aspect=aspect, safe_area=[]))
    assert scene_digest(a) == scene_digest(b) == scene_digest(c)
    assert "safe_area" not in a.meta and "safe_area" not in c.meta


# ------------------------------------------------------------------ no new draws
class _Logged:
    """A Generator that logs every call (method, arguments) made on it."""

    def __init__(self, g, log):
        self._g, self._log = g, log

    def __getattr__(self, name):
        attr = getattr(self._g, name)
        if not callable(attr):
            return attr

        def call(*a, **k):
            # what is consumed (method, size), not the bounds: a bound may be
            # computed from a moved position (uniform(a, b) uses the same bits)
            self._log.append((name, repr(k.get("size"))))
            return attr(*a, **k)
        return call

    def __deepcopy__(self, memo):          # replays on copies are not the artwork's draws
        return copy.deepcopy(self._g, memo)


def _draw_log(monkeypatch, params):
    logs = {}
    real = R.stream

    def stream(seed, *key):
        lst = []
        g = real(seed, *key)
        logs.setdefault((seed,) + tuple(str(k) for k in key), []).append((lst, g))
        return _Logged(g, lst)
    monkeypatch.setattr(R, "stream", stream)
    sc = compose.build(params)
    monkeypatch.setattr(R, "stream", real)
    # per instance: the calls made and the generator's final state (equal
    # final states = the same random bits consumed)
    return {k: [(tuple(lst), repr(g.bit_generator.state)) for lst, g in v] for k, v in logs.items()}, sc


# cases where safe_area moves something (asserted below), across the archetypes
DRAW_CASES = [
    ("monumental", 2, 1.0, IPAD, {"layout": "classic"}),
    ("monumental", 3, 1.0, IPAD, {"layout": "framed"}),
    ("monumental", 1, 1.0, IPAD, {"layout": "close"}),
    ("monumental", 5, 1.6, [[0.0, 0.0, 0.5, 0.5]], {"layout": "far"}),
    ("monumental", 1, 1320 / 2868, [[0.0, 0.4, 0.45, 0.62]], {"layout": "classic"}),
    ("monumental", 2, 1320 / 2868, [[0.0, 0.4, 0.45, 0.62]], {"layout": "framed"}),
    ("turbulent", 2, 1.0, IPAD, {}),
    ("ornamental", 3, 1.0, IPAD, {}),
    ("atmospheric", 3, 1320 / 2868, IPHONE, {}),
]


# Streams whose consumption follows the drawn geometry: ornamental's claws are
# laid along the marbled surface wherever it curls (a loop over its length),
# so moved spirals read the same stream for more or fewer claws. The same
# happens for any placement change there (e.g. horizon); nothing new is drawn.
# Monumental foot_cover reads its own stream only when the hero's foot, as
# drawn, ends on a sea row: a moved hero can switch it on or off.
FOLLOWS_GEOMETRY = {("orn", "foam"), ("mon", "solo")}


@pytest.mark.parametrize("comp,seed,aspect,sa,extra", DRAW_CASES)
def test_safe_area_adds_no_draws(monkeypatch, comp, seed, aspect, sa, extra):
    base = dict(composition=comp, seed=seed, aspect=aspect, **extra)
    off, _ = _draw_log(monkeypatch, base)
    on, sc = _draw_log(monkeypatch, dict(base, safe_area=sa))
    rep = sc.meta["safe_area"]
    assert rep["placement"] in ("moved", "fallback") and rep["moves"], rep   # the case exercises a move
    # every keyed stream draws the same sequences: the search's replays may
    # re-create a keyed stream (section_over makes one per call) and re-read
    # the same values, but no key draws a value it would not draw anyway
    # compared on final generator states (the bits consumed), not call logs:
    # a replay-memo hit (wave.replay_wave, close-speed) restores a replay
    # stream's state without making the calls
    distinct = lambda logs: {k: {st for _, st in vs} for k, vs in logs.items() if k[1:] not in FOLLOWS_GEOMETRY}
    assert distinct(on) == distinct(off)
    # streams the build itself consumes are created as often as before, except
    # the per-call section streams that the replays re-create
    assert {k: len(v) for k, v in on.items() if k[2] != "section"} == \
        {k: len(v) for k, v in off.items() if k[2] != "section"}


# ------------------------------------------------------------------ report
def test_report_and_clearance():
    sc = compose.build(dict(composition="ornamental", seed=3, aspect=1.0, safe_area=IPAD))
    rep = sc.meta["safe_area"]
    assert rep["safe_area"] == SA.normalize(IPAD) and rep["all_clear"] and rep["placement"] == "moved"
    assert all(e["clear"] for e in rep["elements"].values()) and len(rep["elements"]) >= 2
    json.dumps(rep)
    # a zone covering the whole frame can never be cleared: logged fallback
    sc = compose.build(dict(composition="atmospheric", seed=3, aspect=1.6, sun=1, safe_area=[[0, 0, 1, 1]]))
    rep = sc.meta["safe_area"]
    assert rep["placement"] == "fallback" and not rep["all_clear"] and not rep["elements"]["sun"]["clear"]
    assert "layout_retry" not in rep


def test_storm_v1_reports_unsupported():
    sc = compose.build(dict(composition="turbulent", seed=3, aspect=1.0, storm="v1", safe_area=IPAD))
    assert sc.meta["safe_area"]["placement"] == "unsupported"


def test_disk_intrusion_matches_geometry():
    z = SA.Zones(IPAD, 1.0)
    for c, r in [((0.5, 0.5), 0.05), ((0.3, 0.8), 0.05), ((0.1, 0.5), 0.04), ((0.95, 0.95), 0.05)]:
        assert (z.disk_intrusion(c, r) <= SA.TOL) == (z.intrusion(SA.disk_shape(c, r / SA.DISK_PAD)) <= SA.TOL)


# ------------------------------------------------------------------ overlay
def test_overlay_never_in_final_output(tmp_path):
    W, H = 96, 96
    WP.main(["--device", "ipad-pro-13", "--size", f"{W}x{H}", "--pick", "atmospheric:3", "--png", "--overlay",
             "--out", str(tmp_path), "--jobs", "1"])
    from PIL import Image
    got = np.asarray(Image.open(tmp_path / "ukiyo_ipad-pro-13_atmospheric_s3.png"))
    want, _ = WP.render_one(WP.build_params("atmospheric", 3, W, H, safe_area=IPAD), W, H)
    assert np.array_equal(got, want)
    meta = json.load(open(tmp_path / "ukiyo_ipad-pro-13_atmospheric_s3.json"))
    assert meta["safe_area"] == IPAD and "safe_area_report" in meta and meta["width"] == W
    # the overlay itself does change a tile (so the check above is meaningful)
    im = Image.fromarray(want)
    assert not np.array_equal(np.asarray(WP.overlay(im, IPAD)), want)


# ------------------------------------------------------------------ archetype retry
@pytest.mark.parametrize("key", sorted(CLEAR))
def test_previously_clear_previews_match_main(key):
    device, seed = key.split(":")
    area = WP.safe_area_of(WP.PRESETS[device])
    params = WP.build_params("monumental", seed, *CLEAR[key]["size"], safe_area=area)
    sc = compose.build(params)
    assert sc.meta["safe_area"]["all_clear"]
    assert scene_digest(sc) == CLEAR[key]["all"]


@pytest.mark.parametrize("area,seed,original,attempts,kept", [
    (IPAD, 10, "close", [("classic", True)], "classic"),
    (IPAD, 17, "classic", [("framed", True)], "framed"),
    (IPAD, 5, "close", [("classic", False), ("framed", True)], "framed"),
    (IPAD_11, 13, "close", [("classic", False), ("framed", False)], "close"),
    (IPAD, 39, "classic", [("framed", False)], "classic"),
])
def test_layout_retry_is_the_forced_layout(area, seed, original, attempts, kept):
    """Keep the first clear layout, or the original including its warning."""
    base = dict(composition="monumental", seed=seed, aspect=1.0, safe_area=area)
    sc = compose.build(base)
    steps = [dict(layout=layout, cleared=ok) for layout, ok in attempts]
    retry = dict(auto=original, tried=attempts[-1][0], cleared=attempts[-1][1], steps=steps)
    assert compose.layout_resolved(sc) == kept and sc.meta["params"]["layout"] == "auto"
    forced = compose.build(dict(base, layout=kept))
    assert sc.meta["safe_area"] == dict(forced.meta["safe_area"], layout_retry=retry)
    assert sc.meta["safe_area"]["all_clear"] is retry["cleared"]
    assert scene_digest(sc) == scene_digest(forced)


def test_retry_draws_only_the_attempted_layouts(monkeypatch):
    base = dict(composition="monumental", seed=5, aspect=1.0, safe_area=IPAD)
    actual, _ = _draw_log(monkeypatch, base)
    # Replay exactly the original pick and the two forced builds, sharing
    # the same replay memo as a single compose.build call.
    monkeypatch.setattr(compose, "LAYOUT_RETRY", {})
    expected = {}
    with compose.W.memo():
        for layout in ("auto", "classic", "framed"):
            logs, _ = _draw_log(monkeypatch, dict(base, layout=layout))
            for key, streams in logs.items():
                expected.setdefault(key, []).extend(streams)
    assert actual == expected


@pytest.mark.parametrize("area,seed,layout,clear", [
    (IPAD, 5, "close", False),    # pinned
    (IPAD, 4, "auto", True),      # already clear
    (IPAD_11, 6, "auto", False),  # framed
    (IPAD, 40, "auto", False),    # far
])
def test_no_layout_retry(area, seed, layout, clear):
    sc = compose.build(dict(composition="monumental", seed=seed, aspect=1.0, safe_area=area, layout=layout))
    assert sc.meta["safe_area"]["all_clear"] is clear
    assert "layout_retry" not in sc.meta["safe_area"]


# ------------------------------------------------------------------ sheets and presets
def test_marks_labels_and_only_clear(tmp_path):
    bad = dict(placement="fallback", all_clear=False, layout_retry=dict(auto="close", tried="classic", cleared=False))
    good = dict(placement="moved", all_clear=True, layout_retry=dict(auto="classic", tried="framed", cleared=True))
    assert WP._mark(bad) == WP.NOT_CLEAR and WP._mark(good) == "moved" and WP._mark(None) == ""
    assert WP._label("monumental", 5, bad) == "monumental s5"
    assert WP._label("monumental", 17, good) == "monumental s17 classic>framed"
    chain = dict(auto="close", tried="framed", cleared=True,
                 steps=[dict(layout="classic", cleared=False), dict(layout="framed", cleared=True)])
    assert WP._label("monumental", 5, dict(layout_retry=chain)) == "monumental s5 close>classic>framed"
    from PIL import Image
    tile = Image.new("RGB", (60, 60), (255, 255, 255))
    sheet = WP.contact_sheet([("a", tile, WP.NOT_CLEAR), ("b", tile, "")], 60, 60, "t")
    px = np.asarray(sheet)
    assert (px[34:40, 8 + 55:8 + 60] == [200, 30, 30]).all(axis=-1).any()          # red corner on the first tile
    assert not (px[34:40, 8 + 68 + 55:8 + 68 + 60] == [200, 30, 30]).all(axis=-1).any()
    # --only-clear: atmospheric at aspect 1.6 under a full-frame zone never clears -> no sheet
    WP.PRESETS["_test"] = dict(size=(64, 40), shape="landscape", display="test", avoid=[[0, 0, 1, 1]], inside=None)
    try:
        WP.main(["--device", "_test", "--comp", "atmospheric", "--seeds", "3", "--set", "sun=1", "--only-clear",
                 "--out", str(tmp_path), "--jobs", "1"])
        assert not (tmp_path / "contact__test_atmospheric.jpg").exists()
        WP.main(["--device", "_test", "--comp", "atmospheric", "--seeds", "3", "--set", "sun=1",
                 "--out", str(tmp_path), "--jobs", "1"])
        assert (tmp_path / "contact__test_atmospheric.jpg").exists()
    finally:
        del WP.PRESETS["_test"]


def test_desktop_zones_are_menu_bar_and_dock():
    for name in ("mac-5k", "4k", "ultrawide"):
        z = WP.PRESETS[name]["avoid"]
        assert len(z) == 2 and z[0][1] == 0.0 and z[0][3] <= 0.04 and z[1][3] == 1.0 and z[1][1] >= 0.9, name
