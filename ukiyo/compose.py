"""Composition programs. Each artistic intention is its own generative
program with its own spatial logic; parameters modulate within it.

  monumental  : one dominant breaker, low horizon, echoes (riders opt-in)
  turbulent   : many overlapping breakers interleaved with rough swell rows
  ornamental  : flat ground, vortex-marbled water bands (approach C) with
                stylised curls, cloud bands and gofun foam dots
  atmospheric : high/mid horizon, engraved ripples, moon/sun reflection,
                mist, distant land, a single gentle swell
"""
import numpy as np
from . import rng as R
from . import palettes
from . import geom as G
from . import sea as SEA
from . import wave as W
from . import waveart as WA
from . import foam as F
from . import marbling as M
from . import storm as STORM
from . import safearea as SA
from .scene import Scene
from .rng import Noise1D

COMPOSITIONS = ["monumental", "turbulent", "ornamental", "atmospheric"]

DEFAULTS = dict(
    seed=1, composition="monumental", aspect=1.6, palette="auto",
    energy=0.6,       # calm .. turbulent
    scale=0.7,        # delicate .. monumental (size of the dominant forms)
    style=0.3,        # naturalistic .. ornamental (curl tightness, regularity)
    intricacy=0.7,    # minimal .. intricate (recursion depth, line counts)
    chaos=0.4,        # orderly .. chaotic (noise amplitudes, spacing jitter)
    density=0.5,      # open .. dense (number of elements, negative space)
    curl=0.5,         # total turning of breaking lips
    crest=0.6,        # crest prominence / overhang length
    foam=0.7,         # foam complexity
    dots=0.6,         # print-style spray: an even scatter of white dots around the falling lip
    bands=0.8,        # 0 = smooth bokashi body, 1 = broad flat stripes of two blues
    fringe=0.7,       # 0 = long talon claws, 1 = print-style lobes of short hooked two-tone fingers
    engraving=0.7,    # internal contour density
    line_weight=1.0,  # key-block line weight multiplier
    horizon=-1.0,     # <0 = automatic, else 0..1
    direction=0,      # 0 auto, 1 waves travel left, -1 travel right
    sun=-1,           # -1 auto, 0 off, 1 on
    riders=0,         # 1 = small breakers riding the hero's back (monumental; off: they read as misplaced)
    aerial=0.7,       # aerial perspective (fading of distant water)
    finish=dict(paper=1.0, grain=1.0, uneven=1.0, woodgrain=1.0, misreg=1.0, drybrush=1.0),
)

DEFAULT_PALETTE = dict(monumental=["edo", "hiroshige", "edo", "sumi"],
                       turbulent=["storm", "edo", "hiroshige"],
                       ornamental=["korin", "sekka", "korin"],
                       atmospheric=["hasui", "night", "edo", "hiroshige"])


# Water model presets. v2 (the default since 2026-12-03) is the
# cross-section water of ASSESSMENT 7-11: chart bands, trough section, cap
# windows removed, sun/spray clearance, smooth chart junction, solo swell
# bands, tone on dark bands, iso engraving and bands that end partway.
# 2026-12-04 (v2-fixes): small enclosed foam holes filled (hole_rel: relative
# to the wave's lip thickness, so small breakers keep their finger gaps), the
# hero's lip tip kept up toward the horizon on screen (tip_view) and an
# exposed hero foot covered by a low swell (foot_cover); this changes v2
# seeds that show those cases.
# 2026-12-04 (lip-join): the hero's lip-underside/cavity joint rounded
# (lip_join); changes every monumental v2 seed's hero inner outline.
# 2026-12-04 (layouts): monumental picks a layout archetype per seed
# (layout=auto: classic, close or framed, weighted by aspect class; see
# ukiyo/layouts.py and docs/COMPOSITION.md). This changes every monumental v2
# seed whose pick is not classic; layout=classic reproduces the earlier v2.
# 2026-12-11 (sea): monumental draws its non-breaking water with the planned
# sea of docs/SEA.md (sea=v2: swell groups, depth-scaled marks, trough at the
# hero, swell bands along the swell), and layout=auto can pick far (landscape
# 0.1, ultrawide 0.15, taken from classic). This changes every monumental v2
# seed; sea=v1 with the recorded layout (gallery JSON layout_resolved)
# reproduces the earlier v2 (fixture v2_pre_sea_digests.json, at 6f3a090).
# 2026-12-11 (slab): distant breakers fade and taper into their row instead
# of standing on a slab of their own body (slab_fix, docs/SEA.md §13). This
# changes monumental v2 seeds with a distant breaker; slab_fix=0 reproduces
# the earlier v2 (fixture v2_pre_slab_digests.json, at 940cfd8).
# 2026-12-12 (storm): turbulent draws storm=v2 (docs/TURBULENT.md: a crowd
# with a leader, keyed per wave, over the agitated sea with crest-break
# whitecaps). This changes every turbulent v2 seed; storm=v1 reproduces the
# earlier turbulent v2 (fixture v2_pre_storm_digests.json, at d4f0d5a; the
# generator was unchanged from then to the promotion). Other compositions
# ignore storm.
# 2026-12-12 (polish): curl_clip=1 (turbulent: no whitecap or spent patch of
# a row behind shows through a breaker's curl opening), fringe_root=1
# (sea=v2 crest fringe root tapers into the crest line) and no light patches
# (sea=v2; promoted as patch_light=0, the setting and its drawing code were
# removed in the 2026-12-13 cleanup). This changes turbulent v2 seeds with a
# mark in a curl opening and monumental/turbulent v2 seeds with a light
# patch or a fringe. The earlier v2 cannot be reproduced by settings any
# more: render it from the tag gallery-pre-polish (da03628) in a worktree.
# 2026-12-13 (hole-rim): hole_edge=1, a reopened foam hole is inked along
# its lower edge only instead of a closed rim. This changes v2 seeds with a
# reopened foam hole (any composition with carved foam); --set hole_edge=0
# reproduces the earlier v2 (tag gallery-pre-holerim, 66586c0).
# 2026-12-22 (ornament): ornamental rolls its widest open scroll, with
# two pale crest lines. ornament=v1 restores the field claws and occasional
# separate breaker of gallery-pre-ornament (274d321).
# water=v1 reproduces the pre-water=v2 generator (main @ 436a4cf).
# Explicitly given parameters always override the preset.
DEFAULT_WATER = "v2"
WATER = {
    "v2": dict(bands_model="chart", section="trough", cap_windows=0, sun_clear=1, sun_hero=1, chart_join=0.04,
               solo_bands=2, band_tone=2, chart_iso=2, band_ends=1, hole_rel=0.05, tip_view=0.8, foot_cover=1, lip_join=1,
               layout="auto", sea="v2", slab_fix=1, storm="v2", curl_clip=1, fringe_root=1, hole_edge=1,
               ornament="v2"),
}


def resolve(params):
    p = dict(DEFAULTS)
    given = {k: v for k, v in (params or {}).items() if v is not None}
    w = given.get("water", DEFAULT_WATER)
    if w != "v1":
        if w not in WATER:
            raise ValueError(f"unknown water model {w!r}; known: v1, {', '.join(WATER)}")
        p.update(WATER[w])
    p.update(given)
    p["water"] = w
    if p["composition"] == "ornamental":
        if p.get("ornament", "v1") not in ("v1", "v2"):
            raise ValueError(f"unknown ornament model {p['ornament']!r}; known: v1, v2")
    else:
        # Keep the other intentions' saved recipes byte-identical.
        p.pop("ornament", None)
        p.pop("ornament_dots", None)
    p["finish"] = dict(DEFAULTS["finish"], **(params or {}).get("finish", {}) or {})
    return p


def style_dict(p):
    lw = p["line_weight"]
    return dict(lw=0.0017 * lw, stripe=0.0030, rim=0.0017 * lw, minw=0.00045,
                engraving=p["engraving"], foam=p["foam"], intricacy=p["intricacy"],
                chaos=p["chaos"], energy=p["energy"], spray=0.3 + 0.7 * p["energy"],
                style=p["style"], ink_lines=0.25, aerial=p["aerial"], crest_foam=p["energy"], fringe=p.get("fringe", 0.0), bands=p.get("bands", 0.0), dots=p.get("dots", 0.0),
                foam_model=p.get("foam_model", "carved"),
                # experimental (default offset): chart = bands and top engraving in the
                # cross-section chart of each breaker; chart_engraving=0 keeps offset engraving
                bands_model=p.get("bands_model", "offset"), chart_engraving=p.get("chart_engraving", 1),
                # experimental (default 1 = keep): 0 deletes the blue cap windows (F4)
                cap_windows=p.get("cap_windows", 1),
                # experimental band round (all default off): chart_join = sigma of the
                # chart's smoothing across the underside corner (0.04 tested);
                # band_tone, band_ends, chart_iso, solo_bands = 0/1 switches
                chart_join=p.get("chart_join", 0.0), band_tone=p.get("band_tone", 0),
                band_ends=p.get("band_ends", 0), chart_iso=p.get("chart_iso", 0),
                solo_bands=p.get("solo_bands", 0),
                # v2-fixes: an enclosed space in a carved foam mass stays open only
                # if thicker than hole_min rim widths (floor; 2.5 = before) and than
                # hole_rel x the wave's lip thickness (0 = off)
                hole_min=p.get("hole_min", 2.5), hole_rel=p.get("hole_rel", 0.0),
                # hole-rim: a kept hole is inked along its lower edge only (0 = closed rim)
                hole_edge=p.get("hole_edge", 0),
                # sea=v2 (docs/SEA.md; in the water=v2 preset since 2026-12-11,
                # monumental only): non-breaking water family; v1 = earlier rows
                sea=p.get("sea", "v1"))


def section_over(p, seed, comp, key, hero, sea_level, back_max=None, rise=1.0, view_min=None):
    """Experimental cross-section overrides (section=trough; default flat
    returns {} and changes nothing). Draws exactly 4 values from a stream
    keyed by the wave's semantic id, so the shared geometry stream and every
    other wave are untouched:
      trough_depth  trough below the base line (local units, crest = 1)
      back_rise     0 = steep wall as before .. 1 = back climbing diagonally
                    (scaled by the back_rise control, default 1; 0 disables)
      (2 reserved draws)
    sea_level is the local height of the sea surface at the wave's depth,
    used by the tip's sea-plane clearance rule."""
    if p.get("section", "flat") != "trough":
        return {}
    u = R.stream(seed, comp, "section", *key).uniform(size=4)
    td = (0.15 + 0.25 * u[0]) if hero else (0.08 + 0.2 * u[0])
    r = float(np.clip((u[1] - 0.35) / 0.65, 0, 1)) * float(p.get("back_rise", 1.0)) * rise
    out = dict(section="trough", trough_depth=float(td), back_rise=r, sea_level=float(sea_level),
               plane_clear=float(p.get("plane_clear", 0.15)), lip_clear=float(p.get("lip_clear", 0.35)),
               back_bend=float(p.get("back_bend", 0.3)))
    if back_max is not None:
        out["back_max"] = float(back_max)
    if view_min is not None:
        out["view_min"] = float(view_min)
    return out


def _view_min(p, kind, sea, base, s, yh, cap=0.65):
    """tip_view = f > 0 (water=v2): the hero's lip tip must end at least a
    fraction f of the way from its waterline up to the horizon, on screen.
    The sea-plane rule alone measures clearance in wave units above the
    sea at the hero's depth; in portrait the hero is smaller (S capped by
    the width) and the horizon higher, so a tip that passes it still hangs
    deep in the visible sea field and its claws read as landing on the rows
    behind. Returned as a local tip height (capped, so the lip stays a
    plunging hook), or None. Main hero only; no random draws."""
    f = float(p.get("tip_view", 0.0))
    if kind != "main" or f <= 0:
        return None
    return min((sea + f * (yh - sea) - base) / s, cap)


def _back_room(x, s, dirn, A, margin=0.12):
    """Local-unit distance from a wave's crest to the frame edge behind it,
    less a margin: the back-rise length cap (negative space behind the wave)."""
    room = (A - x) if dirn > 0 else x
    return max(room / s - margin / s, 0.0)


def breaker(sc, rng, p, st, x, y0, S, dirn, depth, fade, hero=False, **over):
    fn = W.sample_hero if hero else W.sample_breaker
    bp = fn(rng, energy=p["energy"], style=p["style"], curl=p["curl"], crest=p["crest"], chaos=p["chaos"])
    bp["tail_drop"] = 0.5
    bp.update(over)
    wv = W.Wave(rng, bp)
    sti = dict(st)
    if depth > 0.3:
        sti["intricacy"] = st["intricacy"] * (1 - 0.6 * depth)
    WA.emit_wave(sc, wv, WA.Placement(x, y0, S, dirn, depth, fade), sti, rng)
    return wv


# Only the initial auto choice draws an archetype. Each retry uses the
# ordinary forced layout and its own keyed streams. Framed and far stop here.
LAYOUT_RETRY = {"close": "classic", "classic": "framed"}


def build(params):
    with W.memo():
        return _build_retry(params)


def _build_retry(params):
    sc = _build(params)
    p = sc.meta["params"]
    rep = sc.meta.get("safe_area")
    if (p["composition"] != "monumental" or p.get("layout") != "auto"
            or rep is None or rep.get("all_clear") is not False):
        return sc

    first = layout_resolved(sc)
    steps = []
    nxt = LAYOUT_RETRY.get(first)
    while nxt:
        candidate = _build(dict(params, layout=nxt))
        clear = bool(candidate.meta["safe_area"]["all_clear"])
        steps.append(dict(layout=nxt, cleared=clear))
        if clear:
            candidate.meta["params"] = p  # replay the original auto request
            sc = candidate
            break
        nxt = LAYOUT_RETRY.get(nxt)

    if steps:
        # Preserve the single-retry summary and the kept scene's own warnings.
        sc.meta["safe_area"]["layout_retry"] = dict(auto=first, tried=steps[-1]["layout"],
                                                    cleared=steps[-1]["cleared"], steps=steps)
        SA.log.warning("safe_area: layout %s not clear, retried %s, kept %s", first,
                       " -> ".join(s["layout"] for s in steps), layout_resolved(sc))
    return sc


def _build(params):
    p = resolve(params)
    comp = p["composition"]
    seed = int(p["seed"])
    rng = R.stream(seed, comp, "palette")
    pal_name = p["palette"]
    if pal_name in (None, "auto"):
        opts = DEFAULT_PALETTE[comp]
        pal_name = opts[rng.integers(0, len(opts))]
    sc = Scene(p["aspect"], palettes.get(pal_name))
    sc.meta = dict(params=p, palette=pal_name)
    {"monumental": monumental, "turbulent": turbulent, "ornamental": ornamental,
     "atmospheric": atmospheric}[comp](sc, p, seed)
    if p.get("sun_clear", 0):
        _clear_disks(sc)
    if SA.given(p) and "safe_area" not in sc.meta:
        SA.log.warning("safe_area: not supported for %s with these settings (e.g. storm=v1); nothing moved", comp)
        sc.meta["safe_area"] = dict(safe_area=SA.normalize(p["safe_area"]), elements={}, all_clear=None,
                                    placement="unsupported", moves={})
    return sc


def _clear_disks(sc, margin=0.25):
    """Experimental (sun_clear=1, F3): drop spray dots that would print over
    a sun or moon disk, keeping a margin of `margin` x its radius. A filter
    on finished ops: it draws no random numbers and moves nothing else."""
    disks = sc.meta.get("disks", [])
    if not disks:
        return
    keep_ops = []
    for o in sc.ops:
        if o["k"] == "dots" and o["tag"] == "spray":
            m = np.ones(len(o["xy"]), bool)
            for (cx, cy), r in disks:
                m &= np.hypot(o["xy"][:, 0] - cx, o["xy"][:, 1] - cy) > r * (1 + margin) + o["r"]
            if not m.all():
                o = dict(o, xy=o["xy"][m], r=o["r"][m])
            if not len(o["xy"]):
                continue
        keep_ops.append(o)
    sc.ops = keep_ops


def _dir(p, r):
    if p["direction"] in (1, -1):
        return p["direction"]
    return 1 if r.uniform() < 0.5 else -1


def layout_resolved(sc):
    """The monumental layout a built scene used (auto resolved, or pinned;
    "classic" when it never entered the layouts module), None for other
    compositions. Recorded as layout_resolved in saved params JSON."""
    if sc.meta["params"].get("composition") != "monumental":
        return None
    return sc.meta.get("layout_info", {}).get("layout", "classic")


# ------------------------------------------------------------------ monumental
def monumental(sc, p, seed):
    if p.get("layout", "classic") not in (None, "classic"):
        # layout archetypes (docs/COMPOSITION.md; auto in water=v2); classic never goes there
        from . import layouts
        lay = layouts.choose(p, seed, p["aspect"])
        if lay != "classic":
            return layouts.monumental(sc, p, seed, lay)
        sc.meta["layout_info"] = dict(layout="classic")
    A = p["aspect"]
    pal = sc.palette
    r = R.stream(seed, "mon", "layout")
    st = style_dict(p)
    dirn = _dir(p, r)
    portrait = A < 0.95
    yh = p["horizon"] if p["horizon"] >= 0 else (r.uniform(0.3, 0.42) if portrait else r.uniform(0.22, 0.34))
    SEA.sky(sc, R.stream(seed, "mon", "sky"), A, yh, pal)
    # main wave geometry decided first: composition is organised around it
    y0 = r.uniform(-0.1, 0.02)
    S = (0.86 - y0) / 1.2 * (0.72 + 0.28 * p["scale"])
    if portrait:
        # tall frame: let the back run off-frame so the wave can stay tall
        S = min(S, A * 0.95)
        side = r.uniform(0.72, 0.82)
    else:
        S = min(S, A * 0.62)
        side = r.uniform(0.56, 0.7) if A < 2.2 else r.uniform(0.6, 0.72)
    xc = A * side if dirn > 0 else A * (1 - side)
    br = R.stream(seed, "mon", "waves")
    plan = []
    # distant breakers on the far rows
    for k in range(int(1 + 3 * p["density"] * A)):
        d = br.uniform(0.45, 0.8)
        plan.append(("far", d, br.uniform(0, A), br.uniform(0.03, 0.07) * (1.2 - d)))
    plan.append(("main", 0.25, xc, S))
    if br.uniform() < 0.35 * (0.5 + p["density"]):   # twin: a second big wave behind
        plan.append(("twin", 0.42, xc - dirn * S * br.uniform(1.25, 1.7), S * br.uniform(0.38, 0.55)))
    nf = 1 + int(br.uniform() < 0.5 + 0.4 * p["density"])
    if br.uniform() < 0.25 * (1.2 - p["density"]):
        nf = 0                      # solo: the wave alone with its negative space
    for k in range(nf):
        if k == 0:  # echo wave beneath the lip, same direction
            fx = xc - dirn * S * br.uniform(0.75, 1.2)
        else:
            fx = xc + dirn * S * br.uniform(0.3, 0.9)
        plan.append(("fore", 0.05 - 0.01 * k, fx, S * br.uniform(0.22, 0.4)))
    plan.sort(key=lambda t: -t[1])
    if nf == 0 and p.get("section", "flat") == "trough" and p.get("solo_swell", 1):
        # solo seed: a low foreground swell over the hero's foot (appended
        # after sorting, so no other plan index - or section key - moves)
        plan.append(("solo", 0.045, xc, S))
    elif nf > 0 and p.get("section", "flat") == "trough" and p.get("foot_cover", 0):
        # foot_cover (water=v2): checked after every foreground wave is drawn;
        # adds a low swell only if the hero's foot still stands on a sea row
        plan.append(("foot", 0.035, xc, S))
    done = set()
    wrng = R.stream(seed, "mon", "geometry")
    sa_info = None
    if SA.given(p):
        # safe_area: the hero placement moved within classic's ranges (no draws)
        plan, xc, S, y0, sa_info = _safe_classic(plan, wrng, p, seed, xc, S, y0, dirn, yh, A, portrait)
    plan = _unpeek(plan, wrng, p, xc, y0, dirn, yh, A, seed)
    # (the accent is placed after the plan: the plan emits no ops, so the op
    # order is as before; under safe_area it follows the moved hero)
    open_x = (xc - 0.75 * S) / 2 if dirn > 0 else (xc + 0.75 * S + A) / 2   # centre of the negative space
    # accent in the negative space: a sun/moon disk or a distant island
    sr = R.stream(seed, "mon", "accent")
    want_sun = p["sun"] == 1 or (p["sun"] < 0 and sr.uniform() < 0.55)
    if want_sun:
        rad = sr.uniform(0.035, 0.06)
        sx = float(np.clip(open_x + sr.uniform(-0.1, 0.1) * A, 3 * rad, A - 3 * rad))
        SEA.disk(sc, (sx, yh + sr.uniform(0.15, 0.4)), rad, pal["accent"])
    if sr.uniform() < 0.7:
        lx = float(np.clip(open_x + sr.uniform(-0.25, 0.1) * min(A, 1.5), 0.05, A - 0.2))
        SEA.land(sc, sr, lx - 0.12, lx + sr.uniform(0.1, 0.3), yh, sr.uniform(0.01, 0.03), pal, fade=0.6)
    if sr.uniform() < 0.6:
        SEA.mist_band(sc, sr, -0.1, A * sr.uniform(0.4, 0.7), yh + sr.uniform(0.25, 0.5), 0.03, pal, alpha=0.6)
    main_holder = {}

    def cb(depth):
        for i, (kind, d, x, s) in enumerate(plan):
            if i in done or (depth >= 0 and d < depth):
                continue
            done.add(i)
            base, sea = _mon_base(kind, d, s, y0, yh)
            wd = dirn
            if kind == "far":
                wd = dirn if wrng.uniform() < 0.8 else -dirn     # same draw, same order as before
            sec = section_over(p, seed, "mon", (kind, i), kind in ("main", "twin"), (sea - base) / s,
                               back_max=_back_room(x, s, wd, A), view_min=_view_min(p, kind, sea, base, s, yh))
            if kind in ("main", "twin"):
                sc.meta.setdefault("hero_depths", []).append(0.2 if kind == "main" else d)
            if kind == "main":
                # lip_join (experimental): round the hero's underside/cavity joint.
                # Not passed to the _unpeek replay, so far-breaker moves are unchanged.
                lj = dict(lip_join=1) if p.get("lip_join", 0) else {}
                wv = breaker(sc, wrng, p, st, x, base, s, dirn, 0.2, 0.0, hero=True, back_tail=3.0, **sec, **lj)
                main_holder["wv"] = (wv, x, s)
                _sea_reg(sc, "main", wv, x, base, s, dirn, 0.2)
                _riders(sc, wrng, p, st, wv, WA.Placement(x, y0, s, dirn, 0.18, 0.0))
            elif kind == "twin":
                tw = breaker(sc, wrng, p, st, x, base, s, dirn, d, d * p["aerial"] * 0.4, hero=True, back_tail=2.0, **sec)
                _sea_reg(sc, "twin", tw, x, base, s, dirn, d)
            elif kind == "foot":
                if "wv" in main_holder:
                    _foot_cover(sc, R.stream(seed, "mon", "solo"), p, st, main_holder["wv"], dirn, y0,
                                _row_y(yh, -0.05, 0.25), A)
            elif kind == "solo":
                if "wv" in main_holder:
                    _solo_swell(sc, R.stream(seed, "mon", "solo"), p, st, main_holder["wv"], dirn, y0,
                                _row_y(yh, -0.05, 0.25), d)
            elif kind == "fore":
                if sec and d == 0.05 and "wv" in main_holder:
                    x = _echo_x(main_holder["wv"], dirn, y0, _row_y(yh, -0.05, 0.25), s)
                fw = breaker(sc, wrng, p, st, x, base, s, dirn, d, 0.0, **sec)
                _sea_reg(sc, "fore", fw, x, base, s, dirn, d)
            else:
                i0 = len(sc.ops)
                bw = breaker(sc, wrng, p, st, x, base, s, wd, d,
                             d * p["aerial"] * 0.8, crest_foam=0.3, **sec)
                _sea_reg(sc, "far", bw, x, base, s, wd, d, i0)

    st_rows = dict(st, dir_bias=1.0 if dirn > 0 else 0.0)
    _mon_rows(sc, seed, p, A, yh, st_rows, pal, cb)
    if p.get("sun_hero", 0):
        _sun_off_hero(sc, A, yh)
    if sa_info is not None:
        _safe_mon_report(sc, p, sa_info, main_holder, y0, dirn, yh, A)


def _mon_rows(sc, seed, p, A, yh, st_rows, pal, cb):
    """The monumental sea rows: v1 (sea.py, unchanged call) or sea=v2
    (seafield.py, docs/SEA.md). Shared by compose and layouts."""
    sea = p.get("sea", "v1")
    if sea == "v1":
        SEA.sea_rows(sc, R.stream(seed, "mon", "rows"), A, yh, -0.06, int(8 + 8 * p["density"]),
                     0.012 + 0.03 * p["energy"], st_rows, pal, foam=0.3 * p["energy"] * p["foam"],
                     ripple=0.5 + 0.5 * p["engraving"], callback=cb)
        return
    if sea != "v2":
        raise ValueError(f"unknown sea model {sea!r}; known: v1, v2")
    from . import seafield
    sc.meta["sea_reg"] = []
    seafield.sea_field(sc, lambda *k: R.stream(seed, "mon", "sea", *k), A, yh, -0.06, int(8 + 8 * p["density"]),
                       0.012 + 0.03 * p["energy"], st_rows, pal, foam=0.3 * p["energy"] * p["foam"],
                       ripple=0.5 + 0.5 * p["engraving"], callback=cb, sea_y=lambda d: _row_y(yh, -0.05, d),
                       energy=p["energy"])
    sc.meta.pop("sea_reg", None)


def _sea_reg(sc, kind, wv, x, base, s, dirn, d, i0=None, vy=1.0):
    """sea=v2: register a breaker for the rows in front of it (trough,
    shoulder). No-op (and no draws) when the rows are v1. slab_fix=1: a
    distant breaker's ops (from i0) fade and taper out below its hump
    (seafield.trim_breaker); if its skirt stands over another wave, the row in
    front rises in a broad swell to cover it (seafield.slab_rise). vy: the
    wave's vertical squash (storm=v2 swells; 1 elsewhere)."""
    reg = sc.meta.get("sea_reg")
    if reg is not None and wv is not None:
        e = dict(kind=kind, wv=wv, pl=WA.Placement(x, base, s, dirn, vy=vy), depth=d)
        if kind == "far" and i0 is not None and sc.meta["params"].get("slab_fix", 0):
            from . import seafield
            e["slab"] = seafield.trim_breaker(sc, i0, len(sc.ops), wv, WA.Placement(x, base, s, dirn, d, vy=vy))
        reg.append(e)


HERO_TAGS = ("body", "band", "key", "foam", "foamkey")


def _sun_off_hero(sc, A, yh, margin=0.5):
    """sun_hero=1 (water=v2): keep the sun/moon disk off the hero. The disk
    may not overlap or touch the union of the hero's (and twin's) body and
    foam, with a gap of margin x its radius. If it would, it is moved by the
    smallest shift (rings of candidate centres, nearest first) to a place
    in the open sky that fits: inside the frame, above the horizon; if none
    fits it is removed. Translation of finished ops only: no random draws,
    nothing else moves."""
    from shapely.geometry import Point
    disks, dops = sc.meta.get("disks", []), sc.meta.get("disk_ops", [])
    if not disks or not sc.meta.get("hero_depths", []):
        return
    H = _hero_union(sc)
    if H is None:
        return
    log = sc.meta.setdefault("sun_hero", [])
    drop = []
    for j, ((cx, cy), r) in enumerate(disks):
        gap = r * (1 + margin)
        lo_x, hi_x, lo_y, hi_y = 1.5 * r, A - 1.5 * r, yh + 1.2 * r, 1 - 1.5 * r

        def fits(x, y):
            return lo_x <= x <= hi_x and lo_y <= y <= hi_y and H.distance(Point(x, y)) > gap

        if fits(cx, cy):
            log.append("kept")
            continue
        best = None
        for rho in np.arange(0.005, 1.5 * max(A, 1.0), 0.005):
            for ang in np.linspace(0, 2 * np.pi, 72, endpoint=False):
                x, y = cx + rho * np.cos(ang), cy + rho * np.sin(ang)
                if fits(x, y):
                    best = (x, y)
                    break
            if best:
                break
        if best is None:
            drop.append(j)
            log.append("dropped")
            continue
        dx, dy = best[0] - cx, best[1] - cy
        for i in dops[j]:
            o = sc.ops[i]
            o["pts"] = o["pts"] + np.array([dx, dy])
        disks[j] = ((float(best[0]), float(best[1])), r)
        log.append("moved")
    if drop:
        gone = {i for j in drop for i in dops[j]}
        sc.ops = [o for i, o in enumerate(sc.ops) if i not in gone]
        sc.meta["disks"] = [d for j, d in enumerate(disks) if j not in drop]
        sc.meta["disk_ops"] = []        # indices are stale after removal


def _hero_union(sc):
    """Union of the hero's (and twin's, near swell's) body and foam ops, or None."""
    import shapely
    from shapely.geometry import Polygon
    depths = sc.meta.get("hero_depths", [])
    polys = []
    for o in sc.ops:
        if o["tag"] in HERO_TAGS and any(abs(o["depth"] - d) < 1e-12 for d in depths):
            for q in (o["polys"] if o["k"] == "multi" else [o.get("pts")]):
                if q is not None and len(q) >= 3:
                    g = Polygon(q)
                    polys.append(g if g.is_valid else g.buffer(0))
    if not polys:
        return None
    H = shapely.union_all(polys)
    shapely.prepare(H)
    return H


# ------------------------------------------------------------------ safe_area (monumental)
def _remap_plan(plan, xc, S, xc2, S2, kinds=("main", "twin", "fore", "solo", "foot")):
    """Move the hero and the waves placed relative to it (twin, foreground,
    solo/foot placeholders) by the similarity that takes (xc, S) to (xc2, S2).
    Positions only: no draws."""
    k = S2 / S
    out = []
    for kind, d, x, s in plan:
        if kind in kinds:
            x, s = (xc2, S2) if kind == "main" else (xc2 + (x - xc) * k, s * k)
        out.append((kind, d, x, s))
    return out


def _replay_hero(plan, wrng, p, seed, y0, dirn, yh, A):
    """The hero wave as the build will make it: the waves before it replayed
    on a copy of the geometry stream (as _unpeek, plus lip_join). Returns
    (wave, x, base, S) or None."""
    import copy
    r = copy.deepcopy(wrng)
    kw = dict(energy=p["energy"], style=p["style"], curl=p["curl"], crest=p["crest"], chaos=p["chaos"])
    for i, (kind, d, x, s) in enumerate(plan):
        if kind not in ("far", "twin", "main"):
            break
        dd = dirn
        if kind == "far":
            dd = dirn if r.uniform() < 0.8 else -dirn
        bp = (W.sample_breaker if kind == "far" else W.sample_hero)(r, **kw)
        bp["tail_drop"] = 0.5
        bp.update(dict(far=dict(crest_foam=0.3), twin=dict(back_tail=2.0), main=dict(back_tail=3.0))[kind])
        base, sea = _mon_base(kind, d, s, y0, yh)
        bp.update(section_over(p, seed, "mon", (kind, i), kind in ("main", "twin"), (sea - base) / s,
                               back_max=_back_room(x, s, dd, A), view_min=_view_min(p, kind, sea, base, s, yh)))
        if kind == "main" and p.get("lip_join", 0):
            bp["lip_join"] = 1
        wv = W.replay_wave(r, bp)
        r.integers(2 ** 62, size=3)
        if kind == "main":
            return wv, x, base, s
    return None


def _hero_cands(cur, ranges):
    """Candidate hero placements (side, base, scale) over the archetype's
    ranges; cost = normalised distance from the current placement."""
    (s0, b0, k0), ((slo, shi), (blo, bhi), (klo, khi)) = cur, ranges
    out = [(0.0, cur)]
    for sd in SA.grid(slo, shi, s0, 7):
        for b in SA.grid(blo, bhi, b0, 7):
            for k in SA.grid(klo, khi, k0, 4):
                c = (sd, b, k)
                if c == cur:
                    continue
                cost = abs(sd - s0) / max(shi - slo, 1e-6) + abs(b - b0) / max(bhi - blo, 1e-6) \
                    + abs(k - k0) / max(khi - klo, 1e-6)
                out.append((cost, c))
    out[1:] = sorted(out[1:], key=lambda t: t[0])
    return out


def _safe_hero(zones, cands, place, replay, dirn):
    """Shared monumental search: place(c) -> (plan, x, S, arg, base) for a
    candidate; replay(plan, arg) -> (wave, x, base, S). The approximation
    moves the current hero's focal shapes; each pick is verified on a replay."""
    c0 = cands[0][1]
    h0 = replay(place(c0)[0], place(c0)[3])
    if h0 is None:
        return c0, "unsupported"
    loc = SA.hero_local(h0[0])

    def approx(c):
        _, x, S, _, base = place(c)
        return SA.check(zones, SA.place(loc, WA.Placement(x, base, S, dirn)))[1]

    def exact(c):
        q = place(c)
        h = replay(q[0], q[3])
        return SA.check(zones, SA.place(SA.hero_local(h[0]), WA.Placement(h[1], h[2], h[3], dirn)))[1]
    c, v, status = SA.search(cands, approx, exact)
    return c, status


def _safe_classic(plan, wrng, p, seed, xc, S, y0, dirn, yh, A, portrait):
    """safe_area, classic monumental: move the hero (side, base y0, scale)
    within classic's own ranges so its lip, tip and crest clear the zones."""
    zones = SA.Zones(p["safe_area"], A)
    side_r = (0.72, 0.82) if portrait else ((0.56, 0.7) if A < 2.2 else (0.6, 0.72))
    side0 = xc / A if dirn > 0 else 1 - xc / A

    def S_of(y0_, sc_):
        s_ = (0.86 - y0_) / 1.2 * (0.72 + 0.28 * sc_)
        return min(s_, A * 0.95) if portrait else min(s_, A * 0.62)

    def place(c):
        sd, b, k = c
        x2 = A * sd if dirn > 0 else A * (1 - sd)
        S2 = S if c == cur else S_of(b, k)
        return _remap_plan(plan, xc, S, x2, S2), x2, S2, b, b
    cur = (side0, y0, float(p["scale"]))
    cands = _hero_cands(cur, (side_r, (-0.1, 0.02), (0.0, float(p["scale"]))))
    c, status = _safe_hero(zones, cands, place,
                           lambda pl_, b: _replay_hero(pl_, wrng, p, seed, b, dirn, yh, A), dirn)
    plan2, x2, S2, y02, _ = place(c)
    moves = {} if c == cur else dict(hero=dict(side=[round(cur[0], 4), round(c[0], 4)],
                                               base=[round(cur[1], 4), round(c[1], 4)],
                                               scale=[round(cur[2], 4), round(c[2], 4)]))
    return plan2, x2, S2, y02, dict(zones=zones, status=status, moves=moves)


def _safe_mon_report(sc, p, sa_info, main_holder, base, dirn, yh, A):
    """safe_area report for monumental (classic and archetypes): the hero
    actually built, then the sun/moon pass (after sun_hero)."""
    zones = sa_info["zones"]
    shapes = {}
    if "wv" in main_holder:
        wv, x, s = main_holder["wv"]
        shapes = {f"hero_{k}": g for k, g in SA.place(SA.hero_local(wv), WA.Placement(x, base, s, dirn)).items()}
    dsh, dmoves, dstat = SA.disk_pass(sc, A, yh, zones, hero=_hero_union(sc))
    shapes.update(dsh)
    st = sa_info["status"]
    if dstat == "fallback" or (st == "kept" and dstat == "moved"):
        st = dstat
    sc.meta["safe_area"] = SA.report(zones, shapes, st, dict(sa_info["moves"], **dmoves))


def _echo_x(main, dirn, y0, sea, s_echo):
    """section=trough: put the echo wave (the first foreground wave) where
    the hero's face meets the visible sea, so the face disappears behind a
    nearer wave instead of planting a second foot. Position only: the
    echo's random draws are consumed exactly as before."""
    wv, x0, S = main
    P = WA.Placement(x0, y0, S, dirn)(wv.face)
    above = P[P[:, 1] >= sea]
    xl = above[np.argmin(above[:, 1]), 0] if len(above) else P[-1, 0]
    return float(xl - dirn * 0.2 * s_echo)


def _foot_window(main, dirn, y0, sea, reach=0.9):
    """Canvas x range of the hero's foot: from where its face comes down to
    the sea at its depth, `reach` wave units back under the body. A long
    back sloping into the rows further back is not a foot."""
    wv, x0, S = main
    f = np.asarray(wv.face)
    xf = float(f[np.argmin(np.abs(f[:, 1] - (sea - y0) / S)), 0])
    a, b = x0 + dirn * xf * S, x0 + dirn * (xf + reach) * S
    return min(a, b), max(a, b)


def _sea_mark_depths(sc):
    """sea=v2: the depths of the planned sea rows. Foam drawn at those depths
    is a sea mark (fringe, flecks), not a wave, so it does not count as
    cover in the foot test (a mark must not move foot_cover). Empty under v1,
    which keeps its own behaviour."""
    return frozenset(round(r["depth"], 9) for r in sc.meta.get("sea_v2", {}).get("rows", []))


def _cover_sets(ops, hi, skip=frozenset()):
    """Row polygons and other-wave polygons drawn after the hero (op index hi);
    foam at a depth in `skip` (sea=v2 row marks) is left out."""
    import shapely
    from shapely.geometry import Polygon

    def poly(o):
        rr = [o["pts"]] if "pts" in o else o["polys"][:1]
        return shapely.unary_union([Polygon(r).buffer(0) for r in rr])
    rows, waves = [], []
    for o in ops:
        if o["k"] not in ("fill", "grad", "multi"):
            continue
        if o["tag"] == "swell":
            rows.append(poly(o))
        elif o["tag"] in ("body", "foam") and abs(o["depth"] - 0.2) > 1e-9 \
                and not (o["tag"] == "foam" and round(o["depth"], 9) in skip):
            waves.append(poly(o))
    return rows, waves


def _exposed_foot(sc, A, lift=0.02, window=None, pre=None, extra=()):
    """Where the main hero's visible body ends on a sea row (not on a wave,
    and clearly above the frame bottom): the flat cut that reads as a
    squared-off stump. Returns the exposed x runs [(x0, x1), ...] (canvas),
    measured on the ops drawn so far, within window (canvas x0, x1) if given."""
    import shapely
    from shapely.geometry import Polygon, LineString, Point, box
    if pre is not None:
        # sea=v2 foot_cover trials: cover already on the page unioned once
        # (pre), plus the trial swell's own ops (extra)
        hi, R0, W0, hero = pre
        rr, ww = _cover_sets(extra, hi, _sea_mark_depths(sc))
        return _foot_runs(shapely.unary_union([R0] + rr), shapely.unary_union([W0] + ww), hero, A, lift, window), hi
    ops = sc.ops
    hi = next((i for i, o in enumerate(ops) if o["tag"] == "body" and abs(o["depth"] - 0.2) < 1e-9), None)
    if hi is None:
        return [], hi

    def poly(o):
        rr = [o["pts"]] if "pts" in o else o["polys"][:1]
        return shapely.unary_union([Polygon(r).buffer(0) for r in rr])
    rows, waves = [], []
    skip = _sea_mark_depths(sc)
    # everything drawn after the hero covers it (the row at the hero's plan
    # depth 0.25 included), except the hero's own ops (depth 0.2) and, under
    # sea=v2, the row marks' foam
    for o in ops[hi + 1:]:
        if o["k"] not in ("fill", "grad", "multi"):
            continue
        if o["tag"] == "swell":
            rows.append(poly(o))
        elif o["tag"] in ("body", "foam") and abs(o["depth"] - 0.2) > 1e-9 \
                and not (o["tag"] == "foam" and round(o["depth"], 9) in skip):
            waves.append(poly(o))
    R_ = shapely.unary_union(rows) if rows else Polygon()
    Wv = shapely.unary_union(waves) if waves else Polygon()
    Wb = Wv.buffer(0.004)
    V = poly(ops[hi]).intersection(box(0, 0, A, 1)).difference(R_).difference(Wv)
    lo, hi_x = (0.002, A - 0.002) if window is None else (max(window[0], 0.002), min(window[1], A - 0.002))
    if hi_x <= lo:
        return [], hi
    xs = np.linspace(lo, hi_x, max(int(241 * (hi_x - lo) / A), 2))
    hit = np.zeros(len(xs), bool)
    for k, x in enumerate(xs):
        g = V.intersection(LineString([(x, -1), (x, 2)]))
        if g.is_empty:
            continue
        y = g.bounds[1]
        hit[k] = y >= lift and R_.contains(Point(x, y - 0.003)) and not Wb.contains(Point(x, y))
    runs, k = [], 0
    while k < len(xs):
        if hit[k]:
            j = k
            while j + 1 < len(xs) and hit[j + 1]:
                j += 1
            runs.append((float(xs[k]), float(xs[j])))
            k = j + 1
        else:
            k += 1
    return runs, hi


def _foot_runs(R_, Wv, hero, A, lift, window):
    """The exposed-foot scan of _exposed_foot on given cover sets (same rule)."""
    from shapely.geometry import LineString, Point, box
    Wb = Wv.buffer(0.004)
    V = hero.intersection(box(0, 0, A, 1)).difference(R_).difference(Wv)
    lo, hi_x = (0.002, A - 0.002) if window is None else (max(window[0], 0.002), min(window[1], A - 0.002))
    if hi_x <= lo:
        return []
    xs = np.linspace(lo, hi_x, max(int(241 * (hi_x - lo) / A), 2))
    hit = np.zeros(len(xs), bool)
    for k, x in enumerate(xs):
        g = V.intersection(LineString([(x, -1), (x, 2)]))
        if g.is_empty:
            continue
        y = g.bounds[1]
        hit[k] = y >= lift and R_.contains(Point(x, y - 0.003)) and not Wb.contains(Point(x, y))
    runs, k = [], 0
    while k < len(xs):
        if hit[k]:
            j = k
            while j + 1 < len(xs) and hit[j + 1]:
                j += 1
            runs.append((float(xs[k]), float(xs[j])))
            k = j + 1
        else:
            k += 1
    return runs


def _foot_cover(sc, rng, p, st, main, dirn, y0, sea, A, min_w=0.05):
    """foot_cover=1 (water=v2): if the hero's foot still ends on a sea row
    after the foreground waves (exposed width > min_w), add the solo swell
    over the exposed part, layered in front of the hero and behind the
    foreground waves. Its own keyed stream (the one solo seeds use), so
    nothing else moves; nothing is drawn (or drawn from it) otherwise."""
    win = _foot_window(main, dirn, y0, sea)
    runs, hi = _exposed_foot(sc, A, window=win)
    if not runs or sum(b - a for a, b in runs) <= min_w:
        return
    import copy
    a, b = runs[0][0], runs[-1][1]
    n0 = len(sc.ops)
    # behind everything nearer than the swell that was drawn after the hero
    j = next((i for i in range(hi + 1, n0) if sc.ops[i]["depth"] < 0.12), n0)
    base_ops = list(sc.ops)
    pre = None
    if st.get("sea") == "v2":
        import shapely
        from shapely.geometry import Polygon
        rr, ww = _cover_sets(base_ops[hi + 1:], hi, _sea_mark_depths(sc))
        o = base_ops[hi]
        hero = shapely.unary_union([Polygon(r).buffer(0) for r in ([o["pts"]] if "pts" in o else o["polys"][:1])])
        pre = (hi, shapely.unary_union(rr) if rr else Polygon(), shapely.unary_union(ww) if ww else Polygon(), hero)

    def trial(x, r, g=1.0):
        sc.ops[:] = base_ops
        # sea=v2: trial swells without marks (coverage reads only the swell's
        # body/foam and the rows; the quiet mode draws no foam marks), so the
        # search result is the same and the marks are drawn once, below
        _solo_swell(sc, r, p, st, main, dirn, y0, sea, 0.12, x_at=x, grow=g, marks=not final_only[0])
        new = sc.ops[n0:]
        sc.ops[:] = base_ops[:j] + new + base_ops[j:]
        if pre is not None and final_only[0]:
            left = sum(q - o for o, q in _exposed_foot(sc, A, window=win, pre=pre, extra=new)[0])
        else:
            left = sum(q - o for o, q in _exposed_foot(sc, A, window=win)[0])
        return new, left
    # candidate positions, centre of the exposed span first, then shifted
    # toward either side; each try replays a copy of the stream, so the
    # draws (and the swell's shape) are the same whichever position wins
    # (and, if no position covers the span, a larger swell: same draws, scaled)
    best = None
    final_only = [st.get("sea") == "v2"]
    # sea=v2: the same +-0.30 range on a coarser grid (0.04 steps, scales 1.0
    # and 1.3): at most 30 trials instead of 93 (SEA.md §10, build-time budget)
    grid = (((1.0, 1.3), 8, 0.04) if final_only[0] else ((1.0, 1.2, 1.4), 16, 0.02))
    for g in grid[0]:
        for k in range(grid[1]):
            for sgn in ((1,) if k == 0 else (1, -1)):
                x = 0.5 * (a + b) + sgn * k * grid[2]
                new, left = trial(x, copy.deepcopy(rng), g)
                if best is None or left < best[1] - 1e-9:
                    best = (x, left, g)
                if left <= 0.005:
                    break
            if best[1] <= 0.005:
                break
        if best[1] <= 0.005:
            break
    final_only[0] = False
    trial(best[0], rng, best[2])            # consume the real stream once
    sc.meta["foot_cover"] = [a, b, best[0], best[1], best[2]]
    sc.meta["foot_window"] = list(win)


def _solo_swell(sc, rng, p, st, main, dirn, y0, sea, depth, x_at=None, grow=1.0, marks=True):
    """section=trough, no foreground wave: a low band of water (a squashed
    non-breaking swell, not a breaker) whose back covers the hero's foot.
    Everything is drawn from its own keyed stream `rng`; a fixed number of
    values, so nothing else moves."""
    wv, x0, S = main
    sw = W.sample_swell(rng, p["energy"])
    s_sw = S * rng.uniform(0.55, 0.8) * grow
    vy = rng.uniform(0.32, 0.42)
    lift = rng.uniform(0.0, 0.25)
    sw.update(back_tail=2.5, front_tail=2.5, tail_drop=0.0, lift=lift)
    swv = W.Wave(rng, sw)
    P = WA.Placement(x0, y0, S, dirn)(wv.face)
    above = P[P[:, 1] >= sea]
    x_leg = above[np.argmin(above[:, 1]), 0] if len(above) else P[-1, 0]
    x = float(x_leg - dirn * 0.15 * s_sw) if x_at is None else float(x_at)
    fo = {} if marks or st.get("sea") != "v2" else dict(crest_foam=0.0, foam=0.0)   # v2 trial: no foam either
    WA.emit_wave(sc, swv, WA.Placement(x, -0.04, s_sw, dirn, depth, 0.0, vy=vy),
                 # no bands: offset bands fold at a squashed swell's crest; a plain band of water
                 dict(st, bands=0.0, crest_foam=0.4, foam=0.3 + 0.3 * p["energy"], engraving=st["engraving"] * 0.8,
                      # experimental (solo_bands=1): vertical-offset bands and a pale crest line;
                      # sea=v2: converging, pinching bands with a lit crest (quiet mode 4)
                      swell_bands=(4 if marks else 0) if st.get("sea") == "v2" else st.get("solo_bands", 0)) | fo, rng)


def _unpeek(plan, wrng, p, xc, y0, dirn, yh, A, seed=None):
    """Distant breakers are drawn before the hero, at random x. One that ends
    up mostly behind the hero shows only a sliver of curl at its silhouette,
    which reads as a growth on the big wave. Replay the geometry stream on a
    copy (x positions consume no random numbers, so this rebuilds the hero
    exactly), then move each such breaker by the smallest shift that leaves
    it either clearly visible or fully hidden. Nothing else changes."""
    import copy
    import shapely
    from shapely.geometry import Polygon, box
    r = copy.deepcopy(wrng)
    kw = lambda: dict(energy=p["energy"], style=p["style"], curl=p["curl"], crest=p["crest"], chaos=p["chaos"])
    far, hero = {}, None
    for i, (kind, d, x, s) in enumerate(plan):
        if kind == "far":
            dd = dirn if r.uniform() < 0.8 else -dirn
        if kind in ("far", "twin", "main"):
            bp = (W.sample_breaker if kind == "far" else W.sample_hero)(r, **kw())
            bp["tail_drop"] = 0.5
            bp.update(dict(far=dict(crest_foam=0.3), twin=dict(back_tail=2.0), main=dict(back_tail=3.0))[kind])
            base, sea = _mon_base(kind, d, s, y0, yh)
            bp.update(section_over(p, seed, "mon", (kind, i), kind in ("main", "twin"), (sea - base) / s,
                                   back_max=_back_room(x, s, dd if kind == "far" else dirn, A),
                                   view_min=_view_min(p, kind, sea, base, s, yh)))
            wv = W.replay_wave(r, bp)
            r.integers(2 ** 62, size=3)                 # emit_wave's draw
            if kind == "far":
                far[i] = (wv, dd)
            elif kind == "main":
                hero = Polygon(WA.Placement(x, y0, s, dirn)(wv.body)).buffer(0)
                break
        else:
            break                                       # fore waves come after the hero
    if hero is None or not far:
        return plan
    out = list(plan)
    for i, (wv, dd) in far.items():
        kind, d, x, s = plan[i]
        yb = _row_y(yh, -0.05, d) - s * 0.15
        loc = Polygon(wv.body).buffer(0)

        def occ(xx):
            g = shapely.affinity.affine_transform(loc, [dd * s, 0, 0, s, xx, yb]).intersection(
                box(-1, yb + 0.02 * s, A + 1, 2))
            return g.intersection(hero).area / g.area if g.area > 0 else 0.0
        if 0.08 < occ(x) < 0.99:
            for dx in np.arange(1, 81) * s * 0.1:
                cand = [xx for xx in (x - dx, x + dx) if 0 <= xx <= A]
                ok = [xx for xx in cand if not 0.08 < occ(xx) < 0.99]
                if ok:
                    out[i] = (kind, d, ok[0], s)
                    break
    return out


def _mon_base(kind, d, s, y0, yh):
    """Canvas y of a monumental wave's base line (and the sea surface at its
    depth); shared by the build callback and the _unpeek replay."""
    sea = _row_y(yh, -0.05, d)
    yb = sea - s * 0.15
    base = dict(main=y0, twin=y0 + s * 0.15, fore=min(yb, -0.06)).get(kind, yb)
    return base, sea


def _row_y(yh, yend, depth):
    t = 1 - depth
    return yh - (yh - yend) * t ** 1.35


def _riders(sc, rng, p, st, wv, pl):
    """Small breakers riding on the back of a big wave."""
    back = wv.back
    # host surface behind the crest (back tail + back slope), x increasing
    prof = wv.top[:len(wv.top) - len(wv.lip) + 1] if wv.lip is not None else wv.top
    prof = prof[prof[:, 0] >= 0][::-1]
    n = rng.integers(0, 2 + int(2 * p["density"]))
    for k in range(n):
        t = rng.uniform(0.25, 0.7)
        P = back[int((1 - t) * (len(back) - 1))]
        s = rng.uniform(0.09, 0.17)
        x = pl.x0 + pl.dir * P[0] * pl.S
        y = pl.y0 + (P[1] - s * 0.55) * pl.S
        bp = W.sample_breaker(rng, energy=p["energy"], style=p["style"] + 0.2, curl=p["curl"] + 0.2,
                              crest=0.4, chaos=p["chaos"])
        bp.update(back_len=1.2, back_tail=0.02, front_tail=0.02, below=0.8, tail_drop=0.6)
        w2 = W.Wave(rng, bp)
        # the host's slope over the rider's own back (secant, host units):
        # the rider's back is sheared onto it so it lies on the host surface
        L = 1.2 * s
        m = (np.interp(P[0] + L, prof[:, 0], prof[:, 1]) - P[1]) / L
        if not p.get("riders", 0):
            rng.integers(2 ** 62, size=3)   # emit_wave's draw: later waves stay identical
            continue
        sti = dict(st, riding=True, intricacy=st["intricacy"] * 0.7, engraving=st["engraving"] * 0.6)
        WA.emit_wave(sc, w2, WA.Placement(x, y, s * pl.S, pl.dir, pl.depth - 0.01, 0.0,
                                          shear=float(np.clip(m, -3.0, 0.0))), sti, rng)


# ------------------------------------------------------------------ turbulent
def turbulent(sc, p, seed):
    A = p["aspect"]
    pal = sc.palette
    r = R.stream(seed, "tur", "layout")
    st = style_dict(p)
    dirn = _dir(p, r)
    portrait = A < 0.95
    storm = p.get("storm", "v1")           # water=v2 preset: v2 (2026-12-12); water=v1: v1
    if storm not in ("v1", "v2"):
        raise ValueError(f"unknown storm model {storm!r}; known: v1, v2")
    if storm == "v2":       # docs/TURBULENT.md: a crowd with a leader, keyed per wave
        plan = STORM.plan(R.stream(seed, "tur", "plan"), A, p["density"], dirn)
        yh = p["horizon"] if p["horizon"] >= 0 else plan["horizon"]
    else:
        yh = p["horizon"] if p["horizon"] >= 0 else (r.uniform(0.7, 0.82) if portrait else r.uniform(0.6, 0.76))
    SEA.sky(sc, R.stream(seed, "tur", "sky"), A, yh, pal)
    sr = R.stream(seed, "tur", "sky2")
    for k in range(sr.integers(1, 3)):
        x0 = sr.uniform(-0.3, A * 0.6)
        SEA.mist_band(sc, sr, x0, x0 + sr.uniform(0.4, 1.0) * A, yh + sr.uniform(0.04, 0.9) * (1 - yh), 0.025,
                      pal, alpha=0.5)
    if storm == "v2":
        cb = _storm_cb(sc, p, seed, st, plan, yh)
    else:
        cb = _tur_v1_cb(sc, p, seed, st, A, yh, dirn)
    st_rows = dict(st, dir_bias=1.0 if dirn > 0 else 0.0)
    if storm == "v2" and _storm_sea(p) == "v2":
        # docs/TURBULENT.md §4-5: the planned sea, agitated; waves travel
        # (and the wind blows) toward -dirn on the canvas
        from . import seafield
        sc.meta["sea_reg"] = []
        seafield.sea_field(sc, lambda *k: R.stream(seed, "tur", "sea", *k), A, yh, -0.12, int(9 + 8 * p["density"]),
                           STORM_AMP[0] + STORM_AMP[1] * p["energy"], st_rows, pal,
                           foam=0.4 + 0.6 * p["energy"] * p["foam"], sharp=(0.0, 0.15), ripple=0.7,
                           callback=cb, sea_y=lambda d: _row_y(yh, -0.12, d), energy=p["energy"],
                           agitation=_agitation(p), wind=-dirn)
        sc.meta.pop("sea_reg", None)
        if p.get("curl_clip", 0):
            seafield.curl_clip(sc, sc.meta.pop("curl_brk", []), int(p["curl_clip"]))
    else:
        SEA.sea_rows(sc, R.stream(seed, "tur", "rows"), A, yh, -0.12, int(9 + 8 * p["density"]),
                     0.03 + 0.06 * p["energy"], st_rows, pal, foam=0.4 + 0.6 * p["energy"] * p["foam"],
                     sharp=(0.6, 0.9), ripple=0.7, lam_scale=0.8, callback=cb)
    rr = R.stream(seed, "tur", "rain")
    if p["energy"] > 0.5 and rr.uniform() < 0.45:
        SEA.rain(sc, rr, A, pal, density=0.4 + 0.6 * p["density"], angle=np.pi / 2 + dirn * rr.uniform(0.15, 0.35),
                 color="ink", alpha=0.28)


def _tur_v1_cb(sc, p, seed, st, A, yh, dirn):
    """storm=v1: the original turbulent field (unchanged; one shared
    geometry stream for every wave, in plan order)."""
    br = R.stream(seed, "tur", "waves")
    n = int(3 + 2.2 * A + 5 * p["density"])
    plan = []
    slots = np.sort(br.uniform(0, 1, n))
    order = br.permutation(n)
    for k in range(n):
        d = (order[k] + br.uniform(0.1, 0.9)) / n * 0.85      # stratified depths
        x = (k + br.uniform(0.1, 0.9)) / n * (A + 0.4) - 0.2
        s = (0.05 + 0.34 * (1 - d) ** 1.8) * (0.65 + 0.6 * p["scale"]) * br.uniform(0.7, 1.25)
        dd = dirn if br.uniform() < 0.8 else -dirn
        kind = br.choice(["plunge", "plunge", "spill", "swell"], p=[0.35, 0.25, 0.25, 0.15])
        plan.append((d, x, s, dd, kind))
    plan.sort(key=lambda t: -t[0])
    done = set()
    wrng = R.stream(seed, "tur", "geometry")

    def cb(depth):
        for i, (d, x, s, dd, kind) in enumerate(plan):
            if i in done or (depth >= 0 and d < depth):
                continue
            done.add(i)
            sea_c = _row_y(yh, -0.12, d)
            yb = sea_c - s * 0.3
            fade = d * p["aerial"] * 0.7
            if kind == "swell":
                sw = W.sample_swell(wrng, p["energy"])
                sw.update(back_tail=0.8, front_tail=0.8, tail_drop=0.5)
                wv = W.Wave(wrng, sw)
                WA.emit_wave(sc, wv, WA.Placement(x, yb, s * 0.8, dd, d, fade), dict(st, crest_foam=1.0), wrng)
            elif kind == "spill":
                breaker(sc, wrng, dict(p, crest=0.15, curl=0.1), st, x, yb, s * 0.85, dd, d, fade,
                        back_tail=0.8, front_tail=0.8, lip_len=wrng.uniform(0.35, 0.55), turn=wrng.uniform(2.2, 3.0),
                        **section_over(p, seed, "tur", ("spill", i), False, (sea_c - yb) / (s * 0.85), rise=0.0))
            else:
                breaker(sc, wrng, p, st, x, yb, s, dd, d, fade, back_tail=0.8, front_tail=0.8,
                        **section_over(p, seed, "tur", ("plunge", i), False, (sea_c - yb) / s, rise=0.0))
    return cb


STORM_SEA = 0.3          # a storm wave's base sits this many wave scales below its row line
STORM_BACK = 1.3         # cap on the focal and companion back length (local units)
STORM_FOOT = 0.85        # the focal's footprint above its waterline is at most this share of the frame width
STORM_TIP = 0.62         # focal: lip tip at least this high (local; monumental's tip_view caps at 0.65)
STORM_LEAD = 1.45        # every other wave's visible height is at most the focal's / STORM_LEAD
STORM_GAP = 0.12         # companion behind the focal's back: min gap to it, in focal scales
STORM_EDGE = 0.06        # the focal's lip-side footprint edge stays this far inside the frame
STORM_AMP = (0.025, 0.045)   # agitated sea: row amplitude scale = a + b * energy
STORM_FADE = (0.75, 0.6)     # agitated sea: breaker fade / row fade (breakers, building swells)


def _storm_sea(p):
    """storm=v2 rows: v2 (default) the agitated planned sea with whitecaps,
    breakers registered with their rows (trough, shoulder, slab_fix) and
    faded as the rows; v1 the old rows (sea.py) and fade of round 2."""
    m = p.get("storm_sea", "v2")
    if m not in ("v1", "v2"):
        raise ValueError(f"unknown storm_sea model {m!r}; known: v1, v2")
    return m


def _agitation(p):
    """Agitation of the storm sea: explicit (0..1) or from energy."""
    a = p.get("agitation", -1)
    return float(np.clip(a, 0, 1)) if a is not None and a >= 0 else 0.55 + 0.35 * p["energy"]


def _storm_wave(p, seed, e):
    """One storm=v2 wave in local units, from its own keyed stream (seed,
    "tur", "wave", id): stage -> sampler. Nothing else draws from it."""
    g = R.stream(seed, "tur", "wave", e["id"])
    tails = dict(back_tail=0.8, front_tail=0.8, tail_drop=0.5)
    if e["stage"] == "building":
        bp = W.sample_swell(g, p["energy"])
        # asymmetric: a long back, a short steep front leaning forward (a
        # symmetric swell reads as a tent or a hill)
        bp.update(tails, lift=g.uniform(0.05, 0.3))
        bp["front_len"] = bp["back_len"] * g.uniform(0.4, 0.6)
        bp["_vy"] = g.uniform(0.5, 0.7)        # squashed, as monumental's solo swell: a swell, not a hill
    else:
        cr = e["stage"] == "cresting"
        bp = W.sample_breaker(g, energy=p["energy"], style=p["style"], curl=0.1 if cr else p["curl"],
                              crest=0.15 if cr else p["crest"], chaos=p["chaos"])
        bp.update(tails)
        if e["id"] in ("focal", "companion"):          # no long ramped back across the frame
            bp["back_len"] = min(bp["back_len"], STORM_BACK)
        if e["id"] == "focal" and p["aspect"] < 0.95 and _storm_sea(p) == "v2":
            # portrait leader: a straight back mirroring the face reads as a
            # tent (s19, s20); monumental's hero back (flat, then a concave
            # rise into a high shoulder) and a forward lean. Own stream, so
            # the wave's geometry stream is consumed as before.
            h = R.stream(seed, "tur", "wave", "focal", "lean")
            bp.update(back_flat=h.uniform(0.55, 0.75), shoulder=h.uniform(0.55, 0.8), ramp_pow=h.uniform(3.0, 5.0),
                      face_lean=h.uniform(-0.35, 0.05), lift=max(bp["lift"], h.uniform(0.3, 0.55)))
        if cr:
            bp.update(lip_len=g.uniform(0.35, 0.55), turn=g.uniform(2.2, 3.0))
        lead = e["id"] == "focal"
        # the focal takes monumental's hero rules: the deeper hero trough
        # and a tip held high (no arch closing onto the water)
        bp.update(section_over(p, seed, "tur", ("storm", e["id"]), lead, STORM_SEA, rise=0.0,
                               view_min=STORM_TIP if lead else None))
    vy = bp.pop("_vy", 1.0)
    wv = W.Wave(g, bp)
    wv.storm_vy = vy
    return wv


def _safe_storm(sc, p, plan, f, fw, ents, arrange, S00, A, vy):
    """safe_area for turbulent storm=v2: candidates (x, height scale, row
    depth) for the leader, each laid out by arrange() exactly as drawn."""
    zones = SA.Zones(p["safe_area"], A)
    loc = SA.hero_local(fw)
    asp = "portrait" if A < 0.95 else "landscape"
    lo_d, hi_d = STORM.FOCAL_NEAR_D if plan["near"] else STORM.FOCAL_MID_D
    others = [e["d"] for e in ents if e is not f]
    hi_d = min(hi_d, min(others) - 0.02) if others else hi_d
    lo_d, hi_d = min(lo_d, f["d"]), max(hi_d, f["d"])
    k_lo = min(1.0, STORM.FOCAL_H[asp][0] / f["H"])
    side = 1 if f["x"] > A / 2 else -1
    xs_own = [A * (0.5 + side * o) for o in np.linspace(0.14, 0.2, 5)]
    xs_other = [A * (0.5 - side * o) for o in np.linspace(0.14, 0.2, 5)]

    def shapes(todo):
        t = todo[0]
        yb = t["sea"] - STORM_SEA * t["S"] * vy(t)
        return {f"leader_{k}": g for k, g in
                SA.place(loc, WA.Placement(t["x"], yb, t["S"], t["dirn"], vy=vy(t))).items()}
    cur = (f["x"], 1.0, f["d"])
    cands = [(0.0, cur)]
    for x in xs_own + xs_other:
        for k in SA.grid(k_lo, 1.0, 1.0, 4):
            for d in SA.grid(lo_d, hi_d, f["d"], 5):
                c = (x, k, d)
                if c != cur:
                    cost = abs(x - f["x"]) / (0.06 * A) + (2.0 if x in xs_other else 0.0) \
                        + (1 - k) / max(1 - k_lo, 1e-6) + abs(d - f["d"]) / max(hi_d - lo_d, 1e-6)
                    cands.append((cost, c))
    cands[1:] = sorted(cands[1:], key=lambda t: t[0])
    memo = {}

    def lay(c):
        if c not in memo:
            memo[c] = arrange(S00 * c[1], c[0] - f["x"], None if c[2] == f["d"] else c[2]) if c != cur \
                else arrange(S00)
        return memo[c]

    def intr(c):
        return SA.check(zones, shapes(lay(c)))[1]
    c, v, status = SA.search(cands, intr, intr, max_verify=len(cands))
    todo = lay(c)
    moves = {} if c == cur else dict(leader=dict(x=[round(cur[0], 4), round(c[0], 4)], height=[1.0, round(c[1], 4)],
                                                 depth=[round(cur[2], 4), round(c[2], 4)]))
    sc.meta["safe_area"] = SA.report(zones, shapes(todo), status, moves)
    return todo, S00 * c[1]


def _storm_cb(sc, p, seed, st, plan, yh):
    """storm=v2 (docs/TURBULENT.md, Phase 1 and round 2): build every planned wave in
    local units, size the focal from its visible height (plan H, frame
    heights above its row), scale the others from it, and draw them back to
    front between the rows. Each wave's marks and foam come from its own
    stream (seed, "tur", "wave", id, "marks")."""
    A = p["aspect"]
    f = plan["focal"]
    ents = [f] + ([plan["companion"]] if plan["companion"] else []) + plan["crowd"] + plan.get("middle", [])
    waves = {e["id"]: _storm_wave(p, seed, e) for e in ents}
    vy = lambda e: waves[e["id"]].storm_vy
    top = lambda e: float(np.asarray(waves[e["id"]].body)[:, 1].max()) * vy(e)

    def foot(e):            # local x extent of the body above its waterline
        B = np.asarray(waves[e["id"]].body)
        a = B[B[:, 1] > STORM_SEA, 0]
        return (float(a.min()), float(a.max())) if len(a) else (0.0, 0.0)

    def span(t):            # canvas x interval of that footprint
        lo, hi = foot(t)
        xs_ = (t["x"] + t["dirn"] * lo * t["S"], t["x"] + t["dirn"] * hi * t["S"])
        return min(xs_), max(xs_)

    fl, fh = foot(f)
    S00 = min(f["H"] / max(top(f) - STORM_SEA, 0.3), STORM_FOOT * A / max(fh - fl, 1e-6))

    def arrange(S0, dx=0.0, df=None):
        """Scale and place every wave from the focal's scale S0. safe_area
        only: dx moves the focal and companion before the lip-side rule
        (which still holds), df replaces the focal's row depth (positions
        only, no draws)."""
        todo = []
        fx = f["x"] if not dx else f["x"] + dx
        for e in ents:
            if e is f:
                S, x = S0, fx
            elif e["id"] == "companion":
                S, x = e["rel"] * S0, fx + e["dx"] * S0
            else:
                S, x = min(e["rel"] * S0, S0 / STORM_LEAD), e["x"]
            d_ = e["d"] if (df is None or e is not f) else df
            sea_c = _row_y(yh, -0.12, d_)
            todo.append(dict(e, S=S, x=float(x), sea=sea_c, d=d_))
        # the focal leads on visible height (crest above its waterline, or above
        # the frame bottom when that is lower): every other wave at most 1/STORM_LEAD
        hvis = lambda t: t["sea"] - STORM_SEA * t["S"] * vy(t) + top(t) * t["S"] - max(t["sea"], 0.0)
        tf = todo[0]
        cap = hvis(tf) / STORM_LEAD
        for t in todo[1:]:
            if hvis(t) > cap:
                t["S"] = (cap - (t["sea"] - max(t["sea"], 0.0))) / max(top(t) - STORM_SEA * vy(t), 1e-6)
        # the focal's lip side stays inside the frame (its back may be cut)
        lip_x = tf["x"] + tf["dirn"] * fl * tf["S"]
        lo_, hi_ = STORM_EDGE * A, (1 - STORM_EDGE) * A
        shift = (lo_ - lip_x) if lip_x < lo_ else (hi_ - lip_x) if lip_x > hi_ else 0.0
        for t in todo:
            if t["id"] in ("focal", "companion"):          # the companion keeps its place beside it
                t["x"] += shift
        # a companion behind the focal's back keeps a gap to it (no pressing):
        # the plan's drawn gap (storm_sea=v2), or at least STORM_GAP (v1)
        for t in todo[1:]:
            if t["id"] != "companion" or (t["x"] - tf["x"]) * tf["dirn"] <= 0:
                continue
            u = lambda iv: sorted((iv[0] * tf["dirn"], iv[1] * tf["dirn"]))
            drawn = _storm_sea(p) == "v2" and "gap" in t
            need = u(span(tf))[1] + (t["gap"] if drawn else STORM_GAP) * S0 - u(span(t))[0]
            if need > 0 or drawn:
                t["x"] += tf["dirn"] * need
        return todo
    todo = arrange(S00)
    S0 = S00
    if SA.given(p):
        # safe_area: the leader's x (its own side range, then the other
        # side), visible height (shrink within its range) and row depth
        # (within its range, in front of every other wave); no draws
        todo, S0 = _safe_storm(sc, p, plan, f, waves[f["id"]], ents, arrange, S00, A, vy)
    from . import seafield
    sea2 = _storm_sea(p) == "v2"
    for t in todo:
        t["yb"] = t["sea"] - STORM_SEA * t["S"] * vy(t)
        t["top"] = t["yb"] + top(t) * t["S"]
        # agitated sea: breakers fade at STORM_FADE of their rows' rate
        # (seafield.fade_of, agitated); a building swell's lit plain body
        # reads paler than the rows around it (a pale hill, s9), so it fades less
        d = t["d"]
        t["fade"] = seafield.fade_of(d, p["aerial"], _agitation(p)) * STORM_FADE[t["stage"] == "building"] if sea2 \
            else d * p["aerial"] * 0.7
    todo.sort(key=lambda t: -t["d"])
    sc.meta["storm"] = dict(plan=dict(near=plan["near"], clusters=plan["clusters"], horizon=yh),
                            waves=[dict(id=t["id"], stage=t["stage"], x=t["x"], d=t["d"], S=t["S"], sea=t["sea"],
                                        top=t["top"], dirn=t["dirn"], span=span(t), fade=t["fade"]) for t in todo])
    done = set()

    def cb(depth):
        for t in todo:
            if t["id"] in done or (depth >= 0 and t["d"] < depth):
                continue
            done.add(t["id"])
            d = t["d"]
            sti = dict(st)
            if d > 0.3:
                sti["intricacy"] = st["intricacy"] * (1 - 0.6 * d)
            if t["stage"] == "building":
                sti.update(bands=0.0, crest_foam=0.5)      # plain body: pinch marks make chevrons
                if sea2:
                    sti["flat_body"] = 1    # the rows' deep tone: a lit body reads as a pale hill on the darker sea (s9)
            if sea2 and t["dirn"] != f["dirn"]:
                sti.update(spray=0.0, dots=0.0)            # leaning against the wind: no spray thrown against it
            wv = waves[t["id"]]
            i0 = len(sc.ops)
            WA.emit_wave(sc, wv, WA.Placement(t["x"], t["yb"], t["S"], t["dirn"], d, t["fade"], vy=wv.storm_vy),
                         sti, R.stream(seed, "tur", "wave", t["id"], "marks"))
            if sea2 and t["dirn"] != f["dirn"]:
                # the splash still launches droplets along the lean (against
                # the wind): drop them (a filter on finished ops, no draws)
                sc.ops[i0:] = [o for o in sc.ops[i0:] if not (o["k"] == "dots" and o["tag"] == "spray")]
            if sea2 and t["fade"] > 0:
                # the key block prints in one ink: fade the wave's key lines
                # with its body (op alpha), so no outline floats on a ghost
                for o in sc.ops[i0:]:
                    if o["layer"] == "key" and o.get("depth") == d:
                        o["a"] = o.get("a", 1.0) * (1 - t["fade"])
            # sea=v2 rows: trough in front of a face, shoulder and slab_fix
            # for the crowd and the middle ground (no-op on the old rows)
            kind = dict(focal="main", companion="twin").get(t["id"], "far")
            # a squashed swell lies mostly in the slab fade band: trimmed, it
            # takes the paler colour of the row behind (a pale hill, s9)
            trim = i0 if not (sea2 and t["stage"] == "building") else None
            _sea_reg(sc, kind, wv, t["x"], t["yb"], t["S"], t["dirn"], d, trim, vy=wv.storm_vy)
            if sea2 and p.get("curl_clip", 0):
                # curl_clip (docs/TURBULENT.md §18): remember the breaker
                # and tag its ops (metadata only) for the pass after the sea
                for o in sc.ops[i0:]:
                    o["brk"] = t["id"]
                sc.meta.setdefault("curl_brk", []).append(
                    (t["id"], wv, WA.Placement(t["x"], t["yb"], t["S"], t["dirn"], vy=wv.storm_vy), d))
    return cb


# ------------------------------------------------------------------ safe_area (ornamental, atmospheric)
def _safe_orn(sc, p, vort, nv, y_s, A):
    """Ornamental spiral centres: each surface vortex within its own jitter
    range (x) and offset below the surface; deep whorls anywhere in their
    band; the surface level y_s within its range (automatic horizon only).
    Per y_s candidate every vortex takes its best spot; the least intrusion,
    then the smallest move, wins."""
    from shapely.geometry import Point
    zones = SA.Zones(p["safe_area"], A)
    c = 0.3 + p["chaos"]
    off = [y_s - v[1] for v in vort[:nv]]
    portrait = A < 0.95
    ys_r = (0.42 + (0.08 if portrait else 0), 0.6 + (0.08 if portrait else 0)) if p["horizon"] < 0 else (y_s, y_s)

    def shape(x, y, rc):
        return Point(x, y).buffer(SA.SPIRAL_PAD * rc)

    def fit(ys):
        out, tot, cost = [], 0.0, abs(ys - y_s) / 0.18
        for i, (x0, y0, g, rc) in enumerate(vort):
            if i < nv:
                xr = ((i + 0.5 - 0.3 * c) / nv * A, (i + 0.5 + 0.3 * c) / nv * A)
                yr = (ys - 0.05, ys)
                y_cur = ys - off[i]
            else:
                xr, yr = (0.0, A), (0.08, max(ys - 0.15, 0.08))
                y_cur = float(np.clip(y0, *yr))
            best = (zones.intrusion(shape(x0, y_cur, rc)), 0.0, x0, y_cur)
            if best[0] > SA.TOL:
                for x in SA.grid(xr[0], xr[1], x0, 9):
                    for y in SA.grid(yr[0], yr[1], y_cur, 5):
                        v = zones.intrusion(shape(x, y, rc))
                        k = (abs(x - x0) + abs(y - y_cur)) / max(A, 1.0)
                        if (v > SA.TOL, v, k) < (best[0] > SA.TOL, best[0], best[1]):
                            best = (v, k, x, y)
            out.append((best[2], best[3], g, rc))
            tot += best[0]
            cost += best[1]
        return out, tot, cost
    res = fit(y_s)
    if res[1] > SA.TOL:
        for ys in SA.grid(*ys_r, y_s, 9):
            r2 = fit(ys) + (ys,)
            if (r2[1] > SA.TOL, r2[1], r2[2]) < (res[1] > SA.TOL, res[1], res[2]):
                res = r2
    new, tot = res[0], res[1]
    ys2 = res[3] if len(res) > 3 else y_s
    moved = new != list(vort) or ys2 != y_s
    status = "fallback" if tot > SA.TOL else ("moved" if moved else "kept")
    moves = {}
    if ys2 != y_s:
        moves["surface"] = [round(y_s, 4), round(ys2, 4)]
    for i, (a, b) in enumerate(zip(vort, new)):
        if a[:2] != b[:2]:
            moves[f"spiral_{i}"] = [round(b[0] - a[0], 4), round(b[1] - a[1], 4)]
    sc.meta["safe_area"] = SA.report(zones, {f"spiral_{i}": shape(x, y, rc) for i, (x, y, g, rc) in enumerate(new)},
                                     status, moves)
    return new, ys2


def _safe_atm(sc, p, want, mx, u, rad, yh, yh_r, A):
    """Atmospheric sun/moon: x over its side range (then the other side),
    height over its range above the horizon, and the horizon over its
    variant's range (automatic horizon only). Returns (yh, mx, u)."""
    zones = SA.Zones(p["safe_area"], A)
    if not want:
        sc.meta["safe_area"] = SA.report(zones, {}, "kept")
        return yh, mx, u
    rp = rad * SA.DISK_PAD
    y_of = lambda yh_, u_: min(yh_ + u_ * (1 - yh_) / 0.5, 0.93)
    own = (0.18, 0.36) if mx < A / 2 else (0.64, 0.82)
    other = (0.64, 0.82) if mx < A / 2 else (0.18, 0.36)
    cur = (yh, mx, u)
    cands = [(0.0, cur)]
    for rng_, pen in ((own, 0.0), (other, 2.0)):
        for x in SA.grid(A * rng_[0], A * rng_[1], mx, 9):
            for u_ in SA.grid(0.12, 0.32, u, 9):
                for yh_ in SA.grid(yh_r[0], yh_r[1], yh, 5):
                    c = (yh_, x, u_)
                    if c != cur:
                        cands.append((pen + abs(x - mx) / (0.18 * A) + abs(u_ - u) / 0.2
                                      + 1.5 * abs(yh_ - yh) / max(yh_r[1] - yh_r[0], 1e-6), c))
    cands[1:] = sorted(cands[1:], key=lambda t: t[0])
    intr = lambda c: zones.disk_intrusion((c[1], y_of(c[0], c[2])), rp)
    c, v, status = SA.search(cands, intr, intr, max_verify=len(cands))
    moves = {}
    if c != cur:
        moves["sun"] = [round(c[1] - mx, 4), round(y_of(c[0], c[2]) - y_of(yh, u), 4)]
        if c[0] != yh:
            moves["horizon"] = [round(yh, 4), round(c[0], 4)]
    sc.meta["safe_area"] = SA.report(zones, {"sun": SA.disk_shape((c[1], y_of(c[0], c[2])), rad)}, status, moves)
    return c[0], c[1], c[2]


# ------------------------------------------------------------------ ornamental
def _scroll_crest(sc, p, fold, lines, stripe, drops):
    """Two pale passages along the shoulder. No independent lip or rim."""
    if p["foam"] <= 0:
        return
    from shapely.geometry import Polygon, MultiPoint
    arcs = fold.crest_paths(lines)
    if len(arcs) < 2:
        return
    zones = SA.Zones(p["safe_area"], p["aspect"]) if SA.given(p) else None
    span = abs(fold.run) * (0.4 + 0.4 * p["foam"])
    short = .65 * span
    marks = []
    for (s, path), length, weight in zip(arcs, (span, short), (1.6, 1.25)):
        use = (s > -.55 * length) & (s < .45 * length)
        u = s[use] / length + .55
        width = weight * stripe * G.taper(u, .18, .30)
        mark = G.ribbon(path[use], width)
        shape = Polygon(mark)
        if not shape.is_valid or (zones and zones.intrusion(shape) > SA.TOL):
            return
        marks.append(mark)
    for mark in marks:
        sc.fill(mark, "foam", "foam", depth=.1)

    if not p.get("ornament_dots") or p["dots"] <= 0:
        return
    # Continue one end of the shorter stroke. Never clear a space by
    # moving the field dots. If both ends are crowded omit the group.
    s, path = arcs[-1]
    r = .0028
    old = np.array([pt for pt, _ in drops])
    steps = .012 * np.arange(1, 6)
    for t in (.45 * short + steps, -.55 * short - steps):
        xy = np.stack([np.interp(t, s, v) for v in path.T], axis=1)
        if np.min(G.seglen(xy)) < 3 * r:
            continue
        if drops and np.min(np.linalg.norm(xy[:, None] - old, axis=2)) < 3 * r:
            continue
        if zones and zones.intrusion(MultiPoint(xy).buffer(r)) > SA.TOL:
            continue
        sc.dots(xy, np.full(5, r), "foam", "foam", depth=.1)
        break


def ornamental(sc, p, seed):
    A = p["aspect"]
    pal = sc.palette
    r = R.stream(seed, "orn", "layout")
    st = style_dict(p)
    dirn = _dir(p, r)
    sc.fill(np.array([[-0.01, -0.01], [A + 0.01, -0.01], [A + 0.01, 1.01], [-0.01, 1.01]]), "paper", "sky")
    # gold cloud bands (Rinpa suyari-gasumi), outlined
    cr = R.stream(seed, "orn", "clouds")
    for k in range(cr.integers(2, 4)):
        x0 = cr.uniform(-0.4, A * 0.5)
        x1 = x0 + cr.uniform(0.5, 1.2) * max(A, 1)
        y = cr.uniform(0.62, 0.95)
        h = cr.uniform(0.04, 0.09)
        SEA.mist_band(sc, cr, x0, x1, y, h, pal, color="mist", alpha=1.0)
    y_s = p["horizon"] if p["horizon"] >= 0 else r.uniform(0.42, 0.6) + (0.08 if A < 0.95 else 0)
    # vortex arrangement: a rhythmic but uneven train along the surface,
    # plus a few deep whorls
    nv = max(2, int(round(A * (1.6 + 1.5 * p["density"]))))
    vort = []
    xs = (np.arange(nv) + 0.5 + r.uniform(-0.3, 0.3, nv) * (0.3 + p["chaos"])) / nv * A
    big = r.integers(0, nv)
    for i, x in enumerate(xs):
        g = r.uniform(0.14, 0.26) * (0.6 + 0.7 * p["energy"]) * (1.45 if i == big else 1.0)
        vort.append((x, y_s - r.uniform(0.0, 0.05), dirn * g, r.uniform(0.03, 0.06) * (1.4 if i == big else 1.0)))
    for k in range(r.integers(1, 2 + int(2 * p["density"]))):
        vort.append((r.uniform(0, A), r.uniform(0.08, y_s - 0.15), r.choice([-1, 1]) * r.uniform(0.08, 0.18),
                     r.uniform(0.04, 0.08)))
    if SA.given(p):
        # safe_area: spiral centres moved within their own ranges (no draws)
        vort, y_s = _safe_orn(sc, p, vort, nv, y_s, A)
    nl = int(16 + 22 * p["intricacy"])
    material = M.marble(r, A, y_s, y_s + 0.15, nl, vort, shear=dirn * -0.05 * (0.5 + p["energy"]),
                        T=0.8 + 0.5 * p["curl"], steps=110)
    scrolls = p.get("ornament", "v1") == "v2"
    fold = M.open_scroll(material, vort, nv, big, dirn, A) if scrolls else None
    if fold and SA.given(p):
        # Keep the fitted centres. If the new shoulder would foul a
        # reserved region, leave the field alone.
        from shapely.geometry import box
        support = box(*fold.bounds)
        if SA.Zones(p["safe_area"], A).intrusion(support) > SA.TOL:
            fold = None
    lines = [fold.bend(line) for line in material] if fold else material
    if fold and not fold.fits(lines):
        lines, fold = material, None
    if scrolls:
        sc.meta["ornament_fold"] = bool(fold)
    bottom = -0.3
    base = np.concatenate([lines[0], [[A + 0.5, bottom], [-0.5, bottom]]])
    sc.fill(base, "deep", "body", depth=0.2)
    for k in range(len(lines) - 1):
        if k % 2 == 1:
            band = np.concatenate([lines[k], lines[k + 1][::-1]])
            col = "mid" if (k // 2) % 2 == 0 else WA.mix(pal["deep"], pal["mid"], 0.45)
            sc.fill(band, col, "body", depth=0.3)
    lr = R.stream(seed, "orn", "lines")
    stripe = st["stripe"] * (0.35 + 0.25 * p["line_weight"])
    for k, L in enumerate(lines[1:], 1):
        c = G.smooth(L, 2)
        # Anchor width noise in material coordinates, even beyond a fold.
        s = G.arclen(G.smooth(material[k], 2) if fold else c)
        nz = Noise1D(lr, 5, 6.0, 1.0, 0.5)
        w = stripe * np.clip(0.8 + nz(s), 0.15, 1.6)
        sc.fill(G.ribbon(c, w), "light", "contour", alpha=0.95, depth=0.3)
    # The free surface has one continuous key in both models.
    top = G.smooth(material[0], 2)
    s = G.arclen(top)
    nk = Noise1D(lr, 5, 3.0, 1.0, 0.35)
    edge = G.smooth(lines[0], 2) if fold else top
    sc.fill(G.ribbon(edge, st["lw"] * 1.6 * (0.8 + nk(s))), "ink", "key", layer="key")
    # v1's recursive claws and dots share a stream. Replay the original
    # walk on the unbent surface, dropping its marks in v2 before the
    # first dot draw. Skipping it would reseed every chain.
    fs = F.FoamSet()
    tn = G.lnormals(top)
    tt = G.tangents(top)
    th = np.arctan2(tt[:, 1], tt[:, 0])
    kap = G.smooth(G.curvature(top)[:, None].repeat(2, 1), 8)[:, 0]
    fr = R.stream(seed, "orn", "foam")
    pos = 0.0
    while pos < s[-1]:
        i = min(np.searchsorted(s, pos), len(top) - 1)
        x, y = top[i]
        hot = 5 < abs(kap[i]) < 30 and y > y_s + 0.015 and tn[i][1] * np.sign(kap[i]) < 0.3 and -0.05 < x < A + 0.05
        step = fr.uniform(0.004, 0.012)
        if hot and fr.uniform() < 0.25 + 0.6 * p["foam"]:
            w = fr.uniform(0.004, 0.009) * (0.7 + p["scale"] * 0.6)
            sense = -np.sign(kap[i])
            hd = th[i] - sense * fr.uniform(0.3, 0.9)
            F.claw(fr, fs, top[i] - tn[i] * np.sign(kap[i]) * w * 0.2, hd, w * fr.uniform(2.5, 5.5), w,
                   fr.uniform(1.4, 2.8) * (0.8 + 0.4 * p["style"]), 0, 1 + int(p["intricacy"] * 1.5),
                   st["rim"], st["minw"], sense, p["chaos"] * 0.5)
            step = w * fr.uniform(0.9, 1.8)
        pos += step
    if scrolls:
        fs = F.FoamSet()
    # Gofun chains keep their original samples, jitter and radii.
    for L in material[1:6]:
        if fr.uniform() < 0.5 * p["foam"] + 0.2:
            sL = G.arclen(L)
            pos = fr.uniform(0, 0.2)
            while pos < sL[-1]:
                seg = fr.uniform(0.05, 0.25)
                q = pos
                while q < pos + seg and q < sL[-1]:
                    i = min(np.searchsorted(sL, q), len(L) - 1)
                    rr = fr.uniform(0.0012, 0.003)
                    fs.drops.append((L[i] + fr.normal(0, 0.002, 2), rr))
                    q += rr * fr.uniform(2.5, 4.5)
                pos += seg + fr.uniform(0.1, 0.5)
    if fold and fs.drops:
        xy, radii = zip(*fs.drops)
        fs.drops = list(zip(fold.bend(np.array(xy)), radii))
    WA._emit_foam(sc, fs, SEA.IDENT, pal, 0.1)
    if fold:
        _scroll_crest(sc, p, fold, lines, stripe, fs.drops)
    if scrolls:
        return
    # v1 only, a separate foreground breaker
    if p["scale"] > 0.35 and r.uniform() < 0.5:
        wr = R.stream(seed, "orn", "breaker")
        stb = dict(st, flat_body=True, ink_lines=0.5, engraving=st["engraving"] * 0.8)
        pb = dict(p, style=min(1, p["style"] + 0.4), curl=min(1, p["curl"] + 0.3))
        x = A * (0.25 if dirn < 0 else 0.75) + wr.uniform(-0.1, 0.1) * A
        breaker(sc, wr, pb, stb, x, -0.08, 0.28 + 0.2 * p["scale"], dirn, 0.0, 0.0,
                back_tail=0.6, front_tail=0.6)


# ------------------------------------------------------------------ atmospheric
ATM_VARIANTS = ["moonpath", "mist", "swells", "highsea"]


def atmospheric(sc, p, seed):
    A = p["aspect"]
    pal = sc.palette
    r = R.stream(seed, "atm", "layout")
    st = style_dict(p)
    st["energy"] = min(st["energy"], 0.5)
    dirn = _dir(p, r)
    portrait = A < 0.95
    variant = p.get("variant") or ATM_VARIANTS[r.integers(0, 4)]
    sc.meta["variant"] = variant
    yh_range = (0.72, 0.82) if variant == "highsea" else (0.45, 0.6) if variant == "mist" \
        else (0.5, 0.62) if portrait else (0.4, 0.56)
    yh_auto = r.uniform(*yh_range)
    yh = p["horizon"] if p["horizon"] >= 0 else yh_auto
    # the accent's values are drawn before the sky is drawn (own stream, same
    # order; no ops emitted), so safe_area can move the horizon with the disk
    sr = R.stream(seed, "atm", "accent")
    want = p["sun"] == 1 or (p["sun"] < 0 and variant != "mist" and sr.uniform() < 0.85)
    mx = A * (sr.uniform(0.18, 0.36) if sr.uniform() < 0.5 else sr.uniform(0.64, 0.82))
    if want:
        u_my = sr.uniform(0.12, 0.32)
        rad = sr.uniform(0.025, 0.05) * (0.7 if variant == "highsea" else 1)
    if SA.given(p):
        # safe_area: the disk (its reflection follows mx) and, with an
        # automatic horizon, the horizon moved within their own ranges (no draws)
        yh, mx, u_my = _safe_atm(sc, p, want, mx, u_my if want else None, rad if want else None, yh,
                                 yh_range if p["horizon"] < 0 else (yh, yh), A)
    SEA.sky(sc, R.stream(seed, "atm", "sky"), A, yh, pal, top_band=r.uniform() < 0.7)
    if want:
        my = yh + u_my * (1 - yh) / 0.5
        my = min(my, 0.93)
        SEA.disk(sc, (mx, my), rad, pal["accent"], halo=pal["accent"] if sr.uniform() < 0.6 else None)
    nm = sr.integers(1, 4) if variant != "mist" else sr.integers(3, 6)
    for k in range(nm):
        x0 = sr.uniform(-0.3, A * 0.7)
        SEA.mist_band(sc, sr, x0, x0 + sr.uniform(0.3, 0.9) * A, yh + sr.uniform(0.02, 0.35) * (1 - yh) * 1.5,
                      sr.uniform(0.012, 0.03), pal, alpha=0.55)
    nland = sr.integers(0, 3) if variant != "mist" else sr.integers(2, 5)
    for k in range(nland):
        lx = sr.uniform(-0.1, A)
        if want and abs(lx - mx) < 0.15:
            lx = (lx + A / 2) % A
        fade = sr.uniform(0.35, 0.75) if variant != "mist" else 0.85 - 0.15 * k
        SEA.land(sc, sr, lx, lx + sr.uniform(0.08, 0.45), yh, sr.uniform(0.008, 0.045), pal,
                 fade=float(np.clip(fade, 0.2, 0.9)), peaks=sr.integers(1, 4))
    stc = dict(st, engraving=p["engraving"], lw=st["lw"] * 0.55)
    nrows = int((14 + 14 * p["density"]) * (1.3 if variant == "highsea" else 1))
    SEA.sea_rows(sc, R.stream(seed, "atm", "rows"), A, yh, -0.02, nrows,
                 0.004 + 0.012 * p["energy"], stc, pal, foam=0.0, sharp=(0.2, 0.5), ripple=1.0 + p["engraving"],
                 lam_scale=1.4)
    if want:
        SEA.reflection(sc, sr, mx, yh, max(0.02, yh - 0.45), 0.05 + 0.05 * p["scale"], pal, color="accent",
                       alpha=0.75)
    fr = R.stream(seed, "atm", "fore")
    if variant == "mist":
        # sea mist drifting over the water surface
        for k in range(fr.integers(2, 4)):
            x0 = fr.uniform(-0.4, A * 0.5)
            SEA.mist_band(sc, fr, x0, x0 + fr.uniform(0.5, 1.2) * A, fr.uniform(0.08, yh - 0.03),
                          fr.uniform(0.02, 0.05), pal, alpha=0.6, tag="deco")
        return
    nsw = {"moonpath": 1, "highsea": fr.integers(0, 2), "swells": fr.integers(2, 4)}[variant]
    for k in range(nsw):
        S = (0.3 + 0.2 * p["scale"]) * (1.0 - 0.25 * k) * fr.uniform(0.85, 1.15)
        side = 0.72 if (not want or mx < A / 2) else 0.28
        x = A * (side + fr.uniform(-0.25, 0.25) * (1 if k else 0.3))
        sw = W.sample_swell(fr, p["energy"])
        sw.update(back_tail=3.0, front_tail=3.0, tail_drop=0.0, lift=fr.uniform(0.1, 0.3))
        wv = W.Wave(fr, sw)
        vy = (0.18 + 0.2 * p["energy"]) * fr.uniform(0.8, 1.2)
        y0 = -0.03 + 0.05 * (nsw - 1 - k)
        WA.emit_wave(sc, wv, WA.Placement(x, y0, S, dirn, 0.05 + 0.1 * (nsw - 1 - k), 0.0, vy=vy),
                     dict(st, crest_foam=0.6, foam=0.35 + 0.4 * p["energy"], engraving=st["engraving"] * 0.8), fr)
