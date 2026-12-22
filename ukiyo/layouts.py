"""Monumental layout archetypes (docs/COMPOSITION.md). water=v2 defaults to
layout=auto (since 2026-12-04); auto picks far since 2026-12-11 (sea=v2).

layout=classic (or absent, e.g. water=v1) never reaches this module: compose.monumental runs
unchanged, byte for byte. layout=close|framed|far forces an archetype;
layout=auto draws one from the keyed stream ("mon", "archetype") with
aspect-dependent weights.

The archetype path draws the same values, in the same order, from the
existing streams (mon/layout, accent, waves, geometry, rows, sky, solo) and
remaps them into its own ranges; values an archetype does not use are still
drawn and discarded. Archetype-only choices come from
("mon", "archetype", <name>). New plan elements use semantic section keys.

  close   the frame cuts a larger hero: lip tip and curl kept in frame
          (crop rule), back and foot run off the frame; low horizon. The
          crest is clearly inside (margin) or clearly cut by the top edge;
          the sky pocket under the curl is kept open (tip raised, or the
          horizon dropped so the frame cuts the face low)
  framed  a hero near classic scale, low, behind a dark banded corner swell
          that rises toward the lip-side corner and overlaps its face;
          distant land for scale. Rarely (near_breaker) a foamed near
          breaker instead of the swell
  far     a high horizon; a small hero on its own sea row, with rows in front;
          tip_view measured against the hero's own height
"""
import copy
import numpy as np
from . import rng as R, sea as SEA, wave as W, waveart as WA
from . import compose as C
from .scene import Scene

ARCHETYPES = ("classic", "close", "framed", "far")
# auto weights by aspect class, (classic, close, framed, far). Set at the
# layout promotion (COMPOSITION.md §10; close is 0 in portrait, width-limited);
# far re-enabled at the sea promotion (SEA.md §12), its weight taken from
# classic (landscape 0.1, ultrawide 0.15, portrait 0)
WEIGHTS = dict(portrait=(0.55, 0.0, 0.45, 0.0), landscape=(0.3, 0.3, 0.3, 0.1),
               ultrawide=(0.25, 0.2, 0.4, 0.15))
# auto lays the weights out on [0, 1) in this order: far's interval sits at
# the top of classic's old one, so only seeds that picked classic can move
# to far; every close / framed pick is unchanged by the re-enabling
PICK_ORDER = ("classic", "far", "close", "framed")
# horizon ranges (landscape, portrait)
HORIZON = dict(close=((0.10, 0.20), (0.16, 0.26)), framed=((0.34, 0.46), (0.44, 0.56)),
               far=((0.55, 0.68), (0.60, 0.72)))
NEAR_BREAKER_P = 0.15          # framed: share of seeds with a foamed near breaker instead of the swell
CORNER_PEAK = 0.04             # framed: the corner swell's crest at most this far above the horizon
CLOSE_CUT_P = 0.5              # close: share of seeds that try a crest cut by the frame top
CLOSE_OPEN = 0.35              # close: lowest claw >= this share of the pocket height above the horizon
CLOSE_TIPS = (None, 0.5, 0.55, 0.6, 0.65)   # close: tip minimum steps (local) until the pocket opens
# close: the fit measures the hero's marks with these mark controls at their
# defaults, so finishing/mark controls never move the frame (stability_check)
FIT_MARKS = ("foam", "fringe", "dots", "bands", "engraving", "line_weight")


def aspect_class(A):
    return "portrait" if A < 0.95 else ("ultrawide" if A >= 2.2 else "landscape")


def choose(p, seed, A):
    """Resolved archetype name for these params (no draws unless layout=auto)."""
    lay = p.get("layout", "classic") or "classic"
    if lay == "auto":
        u = R.stream(seed, "mon", "archetype").uniform()
        w = WEIGHTS[aspect_class(A)]
        cw = np.cumsum([w[ARCHETYPES.index(a)] for a in PICK_ORDER])
        lay = PICK_ORDER[min(int(np.searchsorted(cw / cw[-1], u, side="right")), len(PICK_ORDER) - 1)]
    if lay not in ARCHETYPES:
        raise ValueError(f"unknown layout {lay!r}; known: auto, {', '.join(ARCHETYPES)}")
    return lay


# --------------------------------------------------------------- replay
def _replay(plan, p, seed, dirn, base_fn, sec_fn, upto="main", emit=None, r=None):
    """Rebuild, on a copy of the geometry stream, the waves drawn before the
    hero (far breakers, twin) and the hero itself, exactly as the build
    callback will (same draws, same section keys). Returns ({i: (wave, dir)}
    for far breakers, hero wave or None). r: replay on a copy of this
    generator instead of a fresh geometry stream (safe_area)."""
    r = copy.deepcopy(r) if r is not None else R.stream(seed, "mon", "geometry")
    kw = dict(energy=p["energy"], style=p["style"], curl=p["curl"], crest=p["crest"], chaos=p["chaos"])
    far, hero = {}, None
    for i, (kind, d, x, s) in enumerate(plan):
        if kind not in ("far", "twin", "main"):
            break
        dd = dirn
        if kind == "far":
            dd = dirn if r.uniform() < 0.8 else -dirn
        bp = (W.sample_breaker if kind == "far" else W.sample_hero)(r, **kw)
        bp["tail_drop"] = 0.5
        bp.update(dict(far=dict(crest_foam=0.3), twin=dict(back_tail=2.0), main=dict(back_tail=3.0))[kind])
        base, sea = base_fn(kind, d, s)
        bp.update(sec_fn(kind, i, x, s, dd, base, sea))
        if kind == "main" and p.get("lip_join", 0):
            bp["lip_join"] = 1
        wv = W.replay_wave(r, bp)
        if kind == "main" and emit is not None:         # the hero's marks, on a scratch scene
            sc_, st_ = emit[:2]
            mm = emit[2] if len(emit) > 2 else None
            if mm is not None:
                # mass memo (speed only): the same wave, placement and stream
                # state give the same marks; the fit reads only their mass
                import pickle
                k = (wv._memo_key, x, base, s, dirn, pickle.dumps(r.bit_generator.state))
                sc_.meta["mass_key"] = k
                if k in mm:
                    sc_.meta["mass"] = mm[k]
                    return far, wv
            WA.emit_wave(sc_, wv, WA.Placement(x, base, s, dirn, 0.2, 0.0), st_, r)
        else:
            r.integers(2 ** 62, size=3)                 # emit_wave's draw
        if kind == "far":
            far[i] = (wv, dd)
        elif kind == "main":
            hero = wv
            break
    return far, hero


def _unpeek(plan, p, seed, dirn, yh, A, base_fn, sec_fn):
    """compose._unpeek for archetype plans (hero base from base_fn)."""
    import shapely
    from shapely.geometry import Polygon, box
    far, hero_wv = _replay(plan, p, seed, dirn, base_fn, sec_fn)
    if hero_wv is None or not far:
        return plan
    mi = next(i for i, t in enumerate(plan) if t[0] == "main")
    _, dm, xm, sm = plan[mi]
    hero = Polygon(WA.Placement(xm, base_fn("main", dm, sm)[0], sm, dirn)(hero_wv.body)).buffer(0)
    out = list(plan)
    for i, (wv, dd) in far.items():
        kind, d, x, s = plan[i]
        yb = C._row_y(yh, -0.05, d) - s * 0.15
        loc = Polygon(wv.body).buffer(0)

        def occ(xx):
            g = shapely.affinity.affine_transform(loc, [dd * s, 0, 0, s, xx, yb]).intersection(
                box(-1, yb + 0.02 * s, A + 1, 2))
            return g.intersection(hero).area / g.area if g.area > 0 else 0.0
        if 0.08 < occ(x) < 0.99:
            for dx in np.arange(1, 81) * s * 0.1:
                ok = [xx for xx in (x - dx, x + dx) if 0 <= xx <= A and not 0.08 < occ(xx) < 0.99]
                if ok:
                    out[i] = (kind, d, ok[0], s)
                    break
    return out


def _curl_box(wv):
    """Local box that the close-up crop must keep in frame: from just ahead
    of the lip's forward-most point (claws hang ~0.3 ahead; they may be cut
    beyond that) to just behind the crest, up to the foam crown."""
    B = np.asarray(wv.body)
    tip = np.asarray(wv.lip)[-1] if wv.lip is not None else np.array([-0.5, 0.5])
    up = B[B[:, 1] > tip[1] - 0.1]
    fwd = float(up[:, 0].min()) - 0.3
    return fwd, 0.15, float(B[:, 1].max()) + 0.08, float(tip[1])


def _fit_mass(scr, mm):
    """_mass of a fit replay's scratch scene, through the fit's mass memo."""
    if "mass" in scr.meta:
        return scr.meta["mass"]
    M = _mass(scr)
    mm[scr.meta["mass_key"]] = M
    return M


def _mass(scr):
    """Hero mass (body + foam pieces, no spray drops) of a scratch scene."""
    import shapely
    from shapely.geometry import Polygon
    gs = []
    for o in scr.ops:
        if o["k"] in ("fill", "grad", "multi") and o["tag"] in ("body", "foam"):
            for r in ([o["pts"]] if "pts" in o else o["polys"]):
                if len(r) >= 3:
                    g = Polygon(r).buffer(0)
                    if g.area >= 1e-4:
                        gs.append(g)
    return shapely.union_all(gs)


def _openness(M, tip, S, yh):
    """How open the sky pocket under the curl is, from the hero's marks M
    (body + foam): the lowest mark within 0.25 S of the lip tip, above the
    sea line, over the pocket height (sea line .. top of the visible sky
    pocket under the curl). The sea line is the horizon, or the frame bottom
    when the horizon is below the frame. < ~0.35 reads as a closed
    horseshoe of sky between body, lip and sea line."""
    import shapely
    from shapely.geometry import Point, LineString, box
    bot = max(yh, 0.0)
    near = M.intersection(Point(*tip).buffer(0.25 * S))
    low = near.bounds[1] if not near.is_empty else tip[1]
    Mup = M.intersection(box(-9, bot, 9, 9))
    if Mup.is_empty:
        return 9.0, low, None
    x0, _, x1, _ = Mup.bounds
    hull = shapely.union_all([Mup, LineString([(x0, bot), (x1, bot)]).buffer(1e-4)]).convex_hull
    pocket = hull.difference(shapely.union_all([M, box(-9, -9, 9, bot)]))
    parts = [g for g in getattr(pocket, "geoms", [pocket]) if g.area > 0]
    if not parts:
        return 9.0, low, None
    ptop = max(parts, key=lambda g: g.area).bounds[3]
    return ((low - bot) / (ptop - bot) if ptop > bot else 9.0), low, ptop


# --------------------------------------------------------------- near elements
def _surface(wv):
    """Upper surface of a local wave body as (x, y) arrays (vertical scan)."""
    from shapely.geometry import Polygon, LineString
    g = Polygon(wv.body).buffer(0)
    x0, _, x1, y1 = g.bounds
    xs = np.linspace(x0, x1, 241)
    ys = np.full(len(xs), np.nan)
    for k, x in enumerate(xs):
        q = g.intersection(LineString([(x, -9), (x, y1 + 1)]))
        if not q.is_empty:
            ys[k] = q.bounds[3]
    m = np.isfinite(ys)
    return xs[m], ys[m]


def _near_swell(sc, rng, p, st, main, dirn, base_h, sea_h, hc, depth, A, peak_max):
    """A large dark foreground swell with little foam that hides the hero's
    base: wide (1.3-1.9 hero units), its crest offset toward one side of the
    hero's foot so it rises across the frame instead of standing under the
    hero as a dome. Height set so its surface is at least hc over the foot
    window, the crest at most peak_max (the offset shrinks until both hold).
    Its own keyed stream; a fixed number of draws."""
    wv, x0, S = main
    sw = W.sample_swell(rng, 0.6 * p["energy"])
    sw.update(back_tail=3.0, front_tail=3.0, tail_drop=0.0, lift=rng.uniform(0.0, 0.2))
    s_sw = S * rng.uniform(1.3, 1.9)
    sdir = dirn if rng.uniform() < 0.6 else -dirn
    sgn = 1 if rng.uniform() < 0.5 else -1
    off0 = rng.uniform(0.3, 0.75)
    swv = W.Wave(rng, sw)
    sx, sy = _surface(swv)
    top = float(sy.max())
    lx_top = float(sx[np.argmax(sy)])
    a, b = C._foot_window(main, dirn, base_h, sea_h)
    win = np.linspace(a, b, 25)
    vy, x = None, None
    for off in np.linspace(off0, 0.0, 16):
        xc = 0.5 * (a + b) + sgn * off * s_sw
        x_ = xc - sdir * lx_top * s_sw                 # placement x that puts the crest at xc
        yl = np.interp((win - x_) / (sdir * s_sw), sx, sy, left=0.0, right=0.0)
        if yl.min() <= 0.05 * top:
            continue
        vy_ = (hc + 0.04) / (s_sw * yl.min())
        x, vy = x_, vy_
        if -0.04 + vy_ * s_sw * top <= peak_max:
            break
    if vy is None:                                     # degenerate: crest under the foot
        x, vy = 0.5 * (a + b) - sdir * lx_top * s_sw, (hc + 0.04) / (s_sw * top)
    vy = min(vy, (peak_max + 0.04) / (s_sw * top))
    v2 = st.get("sea") == "v2"
    plw = WA.Placement(float(x), -0.04, s_sw, sdir, depth, 0.0, vy=float(vy))
    WA.emit_wave(sc, swv, plw,
                 dict(st, bands=0.0, crest_foam=0.12, foam=0.12, engraving=st["engraving"] * 0.6,
                      swell_bands=5 if v2 else st.get("solo_bands", 0)), rng)
    if v2:
        _swell_riders(sc, rng, swv, plw, st, A)
    return dict(x=float(x), s=float(s_sw), vy=float(vy), dir=int(sdir), peak=float(-0.04 + vy * s_sw * top))


def _swell_riders(sc, rng, swv, plw, st, A):
    """sea=v2: 1-3 small non-breaking swells with lit crests on a near swell
    (SEA.md §3.5). One draw from the swell's stream after it is emitted, so
    the swell itself is unchanged; no foam."""
    from . import seamarks as SM
    r = np.random.default_rng(int(rng.integers(2 ** 62)))
    pal = WA.colors(sc.palette, 0.0)
    top = plw(swv.top)
    h_ref = float(np.clip(0.02 * plw.S * plw.vy / 0.5, 0.008, 0.024))
    sc.meta["swell_riders"] = SM.riders(sc, r, top, int(np.argmax(top[:, 1])), A, h_ref,
                                        SM.band_color(pal, 0, 4, True), SM.mix(pal["pale"], pal["light"], 0.3),
                                        plw.depth, st["stripe"] * 1.6)


def _corner_swell(sc, rng, p, st, main, dirn, base_h, sea_h, depth, A, peak_max=0.7):
    """framed, round 2: a large dark banded swell in the foreground, cut by
    the bottom edge and by the side edge ahead of the hero's lip, rising
    diagonally toward that corner (its crest near or just beyond the edge,
    so the rounded shoulder shows). The slope comes down across the hero's
    face (hiding share f_ov of the hero's height at the face foot), keeps
    clear of the lip tip, still covers the front half of the foot window
    (foot_cover handles the rest) and runs out under the bottom edge.
    Fitted by a search over the swell's scale and crest offset, preferred
    values first; vertical stretch from the face-cover target. Own keyed
    stream, a fixed number of draws. Returns None when nothing fits."""
    wv, x0, S = main
    sw = W.sample_swell(rng, 0.6 * p["energy"])
    sw.update(back_tail=3.0, front_tail=3.0, tail_drop=0.0, lift=rng.uniform(0.0, 0.2))
    f_pref = rng.uniform(0.18, 0.3)                    # share of the hero's height hidden at the face foot
    s_pref = rng.uniform(1.1, 1.7)                     # preferred swell scale (hero units)
    o_pref = rng.uniform(-0.1, 0.15)                   # crest beyond (+) / inside (-) the side edge, swell units
    sdir = dirn if rng.uniform() < 0.5 else -dirn
    swv = W.Wave(rng, sw)
    sx, sy = _surface(swv)
    itop = int(np.argmax(sy))
    lx_top, top = float(sx[itop]), float(sy[itop])
    lipdir = -dirn
    x_e = 0.0 if lipdir < 0 else A
    a, b = C._foot_window(main, dirn, base_h, sea_h)
    x_f, x_w = (a, b) if dirn > 0 else (b, a)          # face foot, back end of the foot window
    x_w2 = x_f + 0.5 * (x_w - x_f)
    pl = WA.Placement(x0, base_h, S, dirn)
    tip = pl(np.asarray(wv.lip)[-1]) if wv.lip is not None else np.array([x_f, sea_h + 0.5 * S])
    inward = -lipdir * sdir                            # local sign of (x - lx_top) going into the frame

    def y_at(xc, x_pl, s_sw, vy):
        yl = np.interp((np.asarray(xc) - x_pl) / (sdir * s_sw), sx, sy, left=0.0, right=0.0)
        return -0.04 + vy * s_sw * yl

    cands = [(s_rel, o, f) for s_rel in np.linspace(0.8, 2.6, 19) for o in np.linspace(-0.15, 0.3, 10)
             for f in (f_pref, 0.75 * f_pref + 0.03, 0.14)]
    cands.sort(key=lambda c: abs(c[0] - s_pref) / 0.6 + abs(c[1] - o_pref) / 0.15 + abs(c[2] - f_pref) / 0.08)
    x_far = A - x_e                                    # the opposite side edge
    # first pass: a wedge (the slope runs out under the bottom edge before the
    # opposite side); second pass: any slope that meets the other rules
    for wedge, s_rel, o, f in [(True,) + c for c in cands] + [(False,) + c for c in cands]:
        s_sw = S * s_rel
        x_pl = x_e + lipdir * o * s_sw - sdir * lx_top * s_sw
        lf = (x_f - x_pl) / (sdir * s_sw)
        if (lf - lx_top) * inward < 0:
            continue
        yl_f = float(np.interp(lf, sx, sy, left=0.0, right=0.0))
        if yl_f <= 0.05 * top:
            continue
        vy = (sea_h + f * S + 0.04) / (s_sw * yl_f)
        if not (0.15 <= vy <= 1.2):
            continue
        y_w = float(y_at(x_w2, x_pl, s_sw, vy))
        y_t = float(y_at(tip[0], x_pl, s_sw, vy))
        y_pk = -0.04 + vy * s_sw * top
        if y_w < sea_h + 0.02 or y_t > tip[1] - 0.05 or y_pk > peak_max:
            continue
        if wedge and float(y_at(x_far, x_pl, s_sw, vy)) > 0.0:
            continue
        v2 = st.get("sea") == "v2"
        plw = WA.Placement(float(x_pl), -0.04, s_sw, sdir, depth, 0.0, vy=float(vy))
        WA.emit_wave(sc, swv, plw,
                     dict(st, bands=0.0, crest_foam=0.04, foam=0.04, engraving=st["engraving"] * 0.6,
                          # sea=v2: graded body (deep under the crest, lighter down the slope)
                          flat_body=0 if v2 else 1, swell_bands=5 if v2 else 3), rng)
        if v2:
            _swell_riders(sc, rng, swv, plw, st, A)
        return dict(x=float(x_pl), s=float(s_sw), vy=float(vy), dir=int(sdir), f_ov=float(f), crest_out=float(o), wedge=wedge,
                    peak=float(y_pk), y_edge=float(y_at(x_e, x_pl, s_sw, vy)), y_back=float(y_w),
                    y_under_tip=float(y_t), tip_y=float(tip[1]))
    return None


def _near_breaker(sc, rng, p, st, main, dirn, base_h, sea_h, Sc, depth, A, seed):
    """framed, rare: a foamed near breaker whose back covers the hero's foot."""
    wv, x0, S = main
    s = Sc * rng.uniform(0.5, 0.7)
    a, b = C._foot_window(main, dirn, base_h, sea_h)
    face = a if dirn > 0 else b                     # the hero's face side of its foot
    x = float(face - dirn * 0.1 * s)
    base = min(sea_h + 0.03 - 0.7 * s, -0.04)
    sec = C.section_over(p, seed, "mon", ("near", 0), False, max(-0.04 - base, 0.0) / s,
                         back_max=C._back_room(x, s, dirn, A))
    C.breaker(sc, rng, p, st, x, base, s, dirn, depth, 0.0, **sec)
    return dict(x=x, s=s, base=base)


# --------------------------------------------------------------- monumental
def monumental(sc, p, seed, lay):
    A = p["aspect"]
    pal = sc.palette
    r = R.stream(seed, "mon", "layout")
    st = C.style_dict(p)
    dirn = C._dir(p, r)
    portrait = A < 0.95
    ultra = A >= 2.2
    ar = R.stream(seed, "mon", "archetype", lay)
    info = sc.meta.setdefault("layout_info", {})
    info["layout"] = lay
    if p["horizon"] >= 0:
        yh = p["horizon"]
    else:
        yh = r.uniform(*HORIZON[lay][1 if portrait else 0])
    # the classic hero draws (base, side), remapped below
    u_y0 = r.uniform()
    u_side = r.uniform()
    y0c = -0.1 + 0.12 * u_y0
    Sc = (0.86 - y0c) / 1.2 * (0.72 + 0.28 * p["scale"])
    Sc = min(Sc, A * 0.95) if portrait else min(Sc, A * 0.62)

    if lay == "close":
        k = ar.uniform(1.4, 1.9)
        S, hd = k * Sc, 0.25
        y0 = 0.97 - 1.25 * S                       # provisional; the crop fit sets it
        xc = A * 0.5
        info.update(k=float(k))
    elif lay == "framed":
        # round 2: the hero near classic scale, lower, behind a corner swell
        hc = ar.uniform(0.1, 0.17) if portrait else ar.uniform(0.06, 0.12)   # hero's waterline
        yh = max(yh, hc + 0.14) if p["horizon"] < 0 else yh
        S = Sc * ar.uniform(0.85, 1.0)
        t = ((yh - hc) / (yh + 0.05)) ** (1 / 1.35)
        hd = float(np.clip(1 - t, 0.08, 0.6))
        side = (0.56 + 0.14 * u_side) if not ultra else (0.45 + 0.15 * u_side)
        xc = A * side if dirn > 0 else A * (1 - side)
        y0 = None
        info.update(hc=float(hc), hd=hd)
    else:  # far
        hd = ar.uniform(0.3, 0.45)
        S = ar.uniform(0.28, 0.4) * (0.72 + 0.28 * p["scale"]) * (1.15 if ultra else 1.0)
        S = min(S, A * 0.5)
        side = (0.55 + 0.15 * u_side) if portrait else (0.5 + 0.18 * u_side)
        xc = A * side if dirn > 0 else A * (1 - side)
        y0 = None
        info.update(hd=float(hd))
    on_row = lay in ("framed", "far")
    hold = dict(y0=y0)

    def base_fn(kind, d, s):
        sea = C._row_y(yh, -0.05, d)
        yb = sea - s * 0.15
        if kind == "main":
            return (yb if on_row else hold["y0"]), sea
        if kind == "twin":
            return yb, sea
        if kind == "fore":
            return min(yb, -0.06), sea
        return yb, sea

    def view_min(kind, base, sea, s):
        if lay == "far" and kind == "main":
            f = float(p.get("tip_view", 0.0))
            if f <= 0:
                return None
            sl = (sea - base) / s          # tip >= waterline + f x (crest - waterline), local; same cap
            return min(sl + f * (1.0 - sl), 0.65)
        vm = C._view_min(p, kind, sea, base, s, yh)
        if lay == "close" and kind == "main" and hold.get("tip"):
            vm = max(vm or 0.0, float(hold["tip"]))
        return vm

    def sec_fn(kind, i, x, s, wd, base, sea):
        bm = None if (lay == "close" and kind == "main") else C._back_room(x, s, wd, A)
        return C.section_over(p, seed, "mon", (kind, i), kind in ("main", "twin"), (sea - base) / s,
                              back_max=bm, view_min=view_min(kind, base, sea, s))

    # ---- plan: the classic draws from mon/waves, in the classic order
    br = R.stream(seed, "mon", "waves")
    plan = []
    lo_d = max(0.45, hd + 0.06)
    hi_d = max(0.8, lo_d + 0.1)
    for k_ in range(int(1 + 3 * p["density"] * A)):
        d = br.uniform(0.45, 0.8)
        xf = br.uniform(0, A)
        sf = br.uniform(0.03, 0.07)
        d = lo_d + (d - 0.45) / 0.35 * (hi_d - lo_d)
        plan.append(("far", d, xf, sf * (1.2 - d) * (1.3 if lay == "far" else 1.0)))
    plan.append(("main", hd, xc, S))
    twin_p = 0.35 * (0.5 + p["density"]) * (1.6 if (lay == "far" and ultra) else 1.0)
    if br.uniform() < twin_p:
        tx, ts = br.uniform(1.25, 1.7), br.uniform(0.38, 0.55)
        twin_txs = (tx, ts)
        if lay != "close":                       # behind a close-up wall it would read as a stray
            plan.append(("twin", hd + 0.17, xc - dirn * S * tx, S * ts))
    nf = 1 + int(br.uniform() < 0.5 + 0.4 * p["density"])
    if br.uniform() < 0.25 * (1.2 - p["density"]):
        nf = 0
    fore = []
    for k_ in range(nf):
        fx = br.uniform(0.75, 1.2) if k_ == 0 else br.uniform(0.3, 0.9)
        fs = br.uniform(0.22, 0.4)
        fore.append((k_, fx, fs))
    plan.sort(key=lambda t: -t[1])
    trough = p.get("section", "flat") == "trough"
    if lay == "close":                           # fore waves are added after the crop fit (they need x)
        if nf == 0 and trough and p.get("solo_swell", 1):
            plan.append(("solo", 0.045, 0.0, S))
        elif nf > 0 and trough and p.get("foot_cover", 0):
            plan.append(("foot", 0.035, 0.0, S))
    elif lay == "framed":
        plan.append(("near", 0.04, 0.0, S))
        if trough and p.get("foot_cover", 0):
            plan.append(("foot", 0.035, 0.0, S))
    else:  # far
        if ar.uniform() < 0.7:
            plan.append(("near", 0.04, 0.0, S))
        # no foot_cover in far (round 2): the hero's face ends on a row in
        # front of it, which a low swell at the foot cannot hide; ~1 s a seed

    def set_main(x, s, y0n):
        hold["y0"] = y0n
        for i, t in enumerate(plan):
            if t[0] == "main":
                plan[i] = ("main", t[1], x, s)

    # ---- close: crop rule (curl and lip tip in frame), fitted on replays.
    # Round 2 (COMPOSITION.md §9): the hero's marks are emitted on a scratch
    # scene so the fit sees the real crest outline (foam crown included) and
    # the lowest hanging claw. Measured with the mark controls at their
    # defaults (FIT_MARKS), so foam/fringe/... never move the frame.
    #   crest: either clearly inside the frame (margin m_in) or clearly cut by
    #     the top edge (c_cut above it); the cut needs a larger hero and is
    #     used only where the curl still fits the width, else margin.
    #   pocket: no closed horseshoe of sky between body, lip and sea line:
    #     the lowest claw must hang at least CLOSE_OPEN of the pocket height
    #     (horizon .. underside apex) above the horizon; if not, the tip is
    #     raised (view_min steps up to the solver cap)
    if lay == "close":
        f_open = u_side
        crng = R.stream(seed, "mon", "archetype", "close", "crop")
        want_cut = crng.uniform() < CLOSE_CUT_P
        m_in = crng.uniform(0.08, 0.12)
        c_cut = crng.uniform(0.06, 0.14)
        S_req = S
        fit = None
        # (_mass_only: the fit reads only the body + foam mass; speed only)
        st_fit = dict(C.style_dict(dict(p, **{k: C.DEFAULTS[k] for k in FIT_MARKS})), _mass_only=1)
        mass_memo = {}      # (wave, placement, stream state) -> hero mass (speed only)

        def fit_close(tip_min, S, xc):
            hold["tip"] = tip_min
            sea_c = C._row_y(yh, -0.05, hd)
            cut = want_cut
            fit = None
            for it in range(5):
                scr = Scene(A, pal)
                _, hw = _replay(plan, p, seed, dirn, base_fn, sec_fn, emit=(scr, st_fit, mass_memo))
                y0_now = hold["y0"]
                M = _fit_mass(scr, mass_memo)
                topm = (M.bounds[3] - y0_now) / S                 # crest outline, local
                fwd, bk, _, tipy = _curl_box(hw)
                S_w = (A - 0.06) / (bk - fwd)
                if cut:
                    # base on the waterline, crest c_cut above the frame top
                    S_new = (1 + c_cut - sea_c) / max(topm - 0.15, 0.3)
                    if S_new > min(S_w, 1.25 * S_req):
                        cut = False
                if not cut:
                    S_v = (1 - m_in - 0.03) / max(topm - tipy + 0.25, 0.5)
                    S_new = min(S_req, S_w, S_v)
                free = A - 0.06 - (bk - fwd) * S_new
                edge = 0.03 + max(free, 0.0) * (0.25 + 0.6 * f_open)   # forward edge from the open side
                xn = edge - fwd * S_new if dirn > 0 else A - edge + fwd * S_new
                if cut:
                    y0n = sea_c - 0.15 * S_new
                else:   # never a base above the waterline
                    y0n = min(1 - m_in - topm * S_new, sea_c - 0.15 * S_new)
                fit = dict(S_req=float(S_req), S=float(S_new), width_limited=bool(S_w <= S_new + 1e-9),
                           x=float(xn), y0=float(y0n), crest="cut" if cut else "margin", tip_min=tip_min)
                done_ = abs(S_new - S) < 1e-4 and abs(xn - xc) < 1e-4 and abs(y0n - (y0_now or 0)) < 1e-4
                S, xc = S_new, xn
                set_main(xc, S, y0n)
                if done_:
                    break
            # pocket check on the fitted hero
            scr = Scene(A, pal)
            _, hw = _replay(plan, p, seed, dirn, base_fn, sec_fn, emit=(scr, st_fit, mass_memo))
            tip = WA.Placement(xc, hold["y0"], S, dirn)(np.asarray(hw.lip)[-1])
            op, low, ptop = _openness(_fit_mass(scr, mass_memo), tip, S, yh)
            fit.update(open=round(float(op), 3), yh=float(yh))
            return fit, S, xc, op, low, ptop

        for tip_min in CLOSE_TIPS:
            fit, S, xc, op, low, ptop = fit_close(tip_min, S, xc)
            if op >= CLOSE_OPEN:
                break
        # still closed at the tip cap: the frame cuts the face low (the
        # horizon drops, so the sea line under the pocket goes down or out
        # of the frame), at most twice
        for _ in range(2):
            if op >= CLOSE_OPEN or ptop is None:
                break
            yh_new = max((low - CLOSE_OPEN * ptop) / (1 - CLOSE_OPEN) - 0.01, -0.04)
            if yh_new >= yh - 1e-3:
                break
            yh = float(yh_new)
            fit, S, xc, op, low, ptop = fit_close(CLOSE_TIPS[-1], S, xc)
            fit["horizon_lowered"] = True
        info["fit"] = fit
        if fit.get("horizon_lowered"):
            # the foot is out of frame: nothing for a solo swell or foreground
            # waves to cover, and they would close the pocket from below
            plan = [t for t in plan if t[0] not in ("solo", "foot")]
            fore = []
        # foreground waves at the classic hero's scale (the echo is re-placed
        # at the hero's face in the callback, as in classic)
        for k_, fx, fs in fore:
            x_f = xc - dirn * S * fx if k_ == 0 else xc + dirn * Sc * fx
            plan.append(("fore", 0.05 - 0.01 * k_, x_f, Sc * fs))

    # ---- framed: the hero is near classic scale; keep its claws and crest
    # inside the width (portrait), shifting it first and shrinking it only if
    # the curl is wider than the frame
    if lay == "framed":
        for it in range(3):
            _, hw = _replay(plan, p, seed, dirn, base_fn, sec_fn)
            fwd = _curl_box(hw)[0]
            if (0.15 - fwd) * S > A - 0.04:
                S = (A - 0.04) / (0.15 - fwd)
            lo, hi = sorted([xc + dirn * fwd * S, xc + dirn * 0.15 * S])
            dx = (0.02 - lo) if lo < 0.02 else ((A - 0.02 - hi) if hi > A - 0.02 else 0.0)
            if abs(dx) < 1e-4 and it > 0:
                break
            xc += dx
            set_main(xc, S, None)
        for i, t in enumerate(plan):              # the twin follows the hero
            if t[0] == "twin":
                plan[i] = ("twin", t[1], xc - dirn * S * twin_txs[0], S * twin_txs[1])
        info.update(fit_x=float(xc), fit_S=float(S))

    # the build's geometry stream (created here so the safe_area search can
    # replay on copies of it; creating it draws nothing)
    wrng = R.stream(seed, "mon", "geometry")
    sa_info = None
    if C.SA.given(p):
        plan, xc, S, sa_info = _safe_layout(lay, plan, p, seed, dirn, A, xc, S, Sc, hold, base_fn, sec_fn,
                                            wrng, portrait, ultra)
    plan = _unpeek(plan, p, seed, dirn, yh, A, base_fn, sec_fn)

    # the sky is drawn here, not where yh is drawn: close may lower the
    # horizon in its fit (no ops are emitted before this point; own stream)
    SEA.sky(sc, R.stream(seed, "mon", "sky"), A, yh, pal)
    info["yh"] = float(yh)

    # ---- accent: same draws from mon/accent; probabilities and sizes per archetype
    fwd_edge = xc - dirn * 0.75 * S
    if lay == "close":
        _, hw = _replay(plan, p, seed, dirn, base_fn, sec_fn)
        fwd_edge = xc + dirn * _curl_box(hw)[0] * S
    open_x = fwd_edge / 2 if dirn > 0 else (fwd_edge + A) / 2
    sr = R.stream(seed, "mon", "accent")
    sun_p = dict(close=0.3, framed=0.55, far=0.55)[lay]
    land_p = dict(close=0.5, framed=1.01, far=0.9)[lay]
    want_sun = p["sun"] == 1 or (p["sun"] < 0 and sr.uniform() < sun_p)
    if want_sun:
        rad = sr.uniform(0.035, 0.06)
        sx = float(np.clip(open_x + sr.uniform(-0.1, 0.1) * A, 3 * rad, A - 3 * rad))
        sy = yh + sr.uniform(0.15, 0.4) * (0.6 if lay == "far" else 1.0)
        SEA.disk(sc, (sx, min(sy, 0.92)), rad, pal["accent"])
    if sr.uniform() < land_p:
        big = 1.6 if lay in ("framed", "far") else 1.0
        lx = float(np.clip(open_x + sr.uniform(-0.25, 0.1) * min(A, 1.5), 0.05, A - 0.2))
        w_ = sr.uniform(0.1, 0.3) * big
        SEA.land(sc, sr, lx - 0.12, lx + w_, yh, sr.uniform(0.01, 0.03) * big, pal, fade=0.6)
    if sr.uniform() < 0.6:
        SEA.mist_band(sc, sr, -0.1, A * sr.uniform(0.4, 0.7), yh + sr.uniform(0.25, 0.5) * (0.6 if lay == "far" else 1.0),
                      0.03, pal, alpha=0.6)

    # ---- build
    done = set()
    main_holder = {}
    near_d = 0.04
    m_entry = next(t for t in plan if t[0] == "main")
    base_h, sea_h = base_fn("main", m_entry[1], m_entry[3])
    info.update(S=float(S), x=float(xc), base=float(base_h), sea=float(sea_h), yh=float(yh))

    def cb(depth):
        for i, (kind, d, x, s) in enumerate(plan):
            if i in done or (depth >= 0 and d < depth):
                continue
            done.add(i)
            base, sea = base_fn(kind, d, s)
            wd = dirn
            if kind == "far":
                wd = dirn if wrng.uniform() < 0.8 else -dirn
            if kind in ("far", "main", "twin", "fore"):
                sec = sec_fn(kind, i, x, s, wd, base, sea)
            if kind in ("main", "twin"):
                sc.meta.setdefault("hero_depths", []).append(0.2 if kind == "main" else d)
            if kind == "main":
                lj = dict(lip_join=1) if p.get("lip_join", 0) else {}
                wv = C.breaker(sc, wrng, p, st, x, base, s, dirn, 0.2, 0.0, hero=True, back_tail=3.0, **sec, **lj)
                main_holder["wv"] = (wv, x, s)
                C._sea_reg(sc, "main", wv, x, base, s, dirn, 0.2)
                info["tip_min"] = float(wv.p.get("min_tip", 0.0))
                info["tip"] = float(np.asarray(wv.lip)[-1][1]) if wv.lip is not None else None
                pl = WA.Placement(x, base, s, dirn)
                if wv.lip is not None:
                    info["tip_xy"] = [float(v) for v in pl(np.asarray(wv.lip)[-1])]
                if lay == "close":          # crop rule on the hero actually built
                    fw, bk, tp, _ = _curl_box(wv)
                    xs = sorted([float(pl(np.array([fw, 0.0]))[0]), float(pl(np.array([bk, 0.0]))[0])])
                    # the crest is placed by its own rule (margin or cut); the
                    # crop rule keeps the lip, the claws and the pocket apex
                    tp = float(np.asarray(wv.inner)[:, 1].max()) + 0.05
                    ytop = float(base + tp * s)
                    info["curl_box"] = [xs[0], xs[1], ytop]
                    info["curl_in_frame"] = bool(xs[0] >= 0 and xs[1] <= A and ytop <= 1.0)
                C._riders(sc, wrng, p, st, wv, WA.Placement(x, base, s, dirn, 0.18, 0.0))
            elif kind == "twin":
                tw = C.breaker(sc, wrng, p, st, x, base, s, dirn, d, d * p["aerial"] * 0.4, hero=True, back_tail=2.0, **sec)
                C._sea_reg(sc, "twin", tw, x, base, s, dirn, d)
            elif kind == "near" and "wv" in main_holder:
                nr = R.stream(seed, "mon", "near")
                if lay == "framed" and ar.uniform() < NEAR_BREAKER_P:
                    info["near"] = dict(kind="breaker", **_near_breaker(sc, nr, p, st, main_holder["wv"], dirn,
                                                                        base_h, sea_h, Sc, near_d, A, seed))
                else:
                    cs = None
                    if lay == "framed":
                        cs = _corner_swell(sc, nr, p, st, main_holder["wv"], dirn, base_h, sea_h, near_d, A,
                                           peak_max=yh + CORNER_PEAK)
                    if cs is not None:
                        info["near"] = dict(kind="corner", **cs)
                    elif lay == "framed":      # nothing fits: the round-1 swell, on its own stream
                        nr1 = R.stream(seed, "mon", "near", "fallback")
                        hc_ = sea_h + 0.06
                        info["near"] = dict(kind="swell", **_near_swell(sc, nr1, p, st, main_holder["wv"], dirn,
                                                                        base_h, sea_h, hc_, near_d, A, hc_ + 0.1))
                    else:                      # far: a low near swell, below the hero's row
                        hc_ = ar.uniform(0.06, 0.12)
                        pk = min(hc_ + 0.08, sea_h - 0.02)
                        info["near"] = dict(kind="swell", **_near_swell(sc, nr, p, st, main_holder["wv"], dirn,
                                                                        base_h, sea_h, hc_, near_d, A, pk))
                sc.meta.setdefault("hero_depths", []).append(near_d)
            elif kind == "foot" and "wv" in main_holder:
                C._foot_cover(sc, R.stream(seed, "mon", "solo"), p, st, main_holder["wv"], dirn, base_h, sea_h, A)
            elif kind == "solo" and "wv" in main_holder:
                # sized from the classic hero scale, not the enlarged close-up hero
                C._solo_swell(sc, R.stream(seed, "mon", "solo"), p, st, main_holder["wv"], dirn, base_h, sea_h, d,
                              grow=Sc / S)
            elif kind == "fore":
                if sec and abs(d - 0.05) < 1e-12 and "wv" in main_holder:
                    x = C._echo_x(main_holder["wv"], dirn, base_h, sea_h, s)
                fw = C.breaker(sc, wrng, p, st, x, base, s, dirn, d, 0.0, **sec)
                C._sea_reg(sc, "fore", fw, x, base, s, dirn, d)
            elif kind == "far":
                i0 = len(sc.ops)
                bw = C.breaker(sc, wrng, p, st, x, base, s, wd, d, d * p["aerial"] * 0.8, crest_foam=0.3, **sec)
                C._sea_reg(sc, "far", bw, x, base, s, wd, d, i0)

    st_rows = dict(st, dir_bias=1.0 if dirn > 0 else 0.0)
    C._mon_rows(sc, seed, p, A, yh, st_rows, pal, cb)
    if p.get("sun_hero", 0):
        C._sun_off_hero(sc, A, yh)
    if sa_info is not None:
        C._safe_mon_report(sc, p, sa_info, main_holder, base_h, dirn, yh, A)


def _safe_layout(lay, plan, p, seed, dirn, A, xc, S, Sc, hold, base_fn, sec_fn, wrng, portrait, ultra):
    """safe_area for the archetypes: move the hero (x, base, scale) within the
    archetype's own ranges so its lip, tip and crest clear the zones.
      close   x over the crop fit's forward-edge range, base down to 0.12
              lower, scale down to the archetype's smallest close-up (1.4 Sc)
      framed  x over its side range, scale down to 0.85 Sc; base on its row
      far     x over its side range, scale down to its smallest hero; base on its row
    Waves placed from the hero (twin, foreground) follow it. No draws."""
    from . import safearea as SA
    zones = SA.Zones(p["safe_area"], A)
    y00 = hold.get("y0")
    mi = next(i for i, t in enumerate(plan) if t[0] == "main")

    def replay(pl_, y0_):
        keep = hold["y0"]
        hold["y0"] = y0_
        try:
            _, hw = _replay(pl_, p, seed, dirn, base_fn, sec_fn, r=wrng)
            if hw is None:
                return None
            _, d, x, s = pl_[mi]
            return hw, x, base_fn("main", d, s)[0], s
        finally:
            hold["y0"] = keep

    def xr(lo, hi):                 # a side range -> canvas x, current x included
        a, b = sorted([A * lo, A * hi] if dirn > 0 else [A * (1 - hi), A * (1 - lo)])
        return min(a, xc), max(b, xc)
    if lay == "close":
        h = replay(plan, y00)
        fwd, bk, _, _ = _curl_box(h[0])
        free = max(A - 0.06 - (bk - fwd) * S, 0.0)
        e = (0.03 + free * 0.25, 0.03 + free * 0.85)
        xs = sorted([e[0] - fwd * S, e[1] - fwd * S] if dirn > 0 else [A - e[0] + fwd * S, A - e[1] + fwd * S])
        x_r, b_r, k_r = (min(xs[0], xc), max(xs[1], xc)), (y00 - 0.12, y00), (min(1.0, 1.4 * Sc / S), 1.0)
    elif lay == "framed":
        x_r = xr(*((0.45, 0.6) if ultra else (0.56, 0.7)))
        b_r, k_r = (0.0, 0.0), (min(1.0, 0.85 * Sc / S), 1.0)
    else:
        x_r = xr(*((0.55, 0.7) if portrait else (0.5, 0.68)))
        s_lo = 0.28 * (0.72 + 0.28 * p["scale"]) * (1.15 if ultra else 1.0)
        b_r, k_r = (0.0, 0.0), (min(1.0, s_lo / S), 1.0)
    cur = (xc, y00 if lay == "close" else 0.0, 1.0)

    def place(c):
        x2, b, k = c
        S2 = S * k
        pl_ = C._remap_plan(plan, xc, S, x2, S2, kinds=("main", "twin", "fore"))
        y0_ = b if lay == "close" else y00
        keep = hold["y0"]
        hold["y0"] = y0_
        base = base_fn("main", pl_[mi][1], S2)[0]
        hold["y0"] = keep
        return pl_, x2, S2, y0_, base
    cands = C._hero_cands(cur, (x_r, b_r, k_r))
    c, status = C._safe_hero(zones, cands, place, replay, dirn)
    plan2, x2, S2, y02, _ = place(c)
    hold["y0"] = y02
    moves = {} if c == cur else dict(hero=dict(x=[round(cur[0], 4), round(c[0], 4)],
                                               base=[round(cur[1], 4), round(c[1], 4)],
                                               scale=[1.0, round(c[2], 4)]))
    sc_info = dict(zones=zones, status=status, moves=moves)
    return plan2, x2, S2, sc_info
