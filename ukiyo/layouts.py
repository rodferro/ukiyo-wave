"""Experimental monumental layout archetypes (docs/COMPOSITION.md).

layout=classic (or absent) never reaches this module: compose.monumental runs
unchanged, byte for byte. layout=close|framed|far forces an archetype;
layout=auto draws one from the keyed stream ("mon", "archetype") with
aspect-dependent weights.

The archetype path draws the same values, in the same order, from the
existing streams (mon/layout, accent, waves, geometry, rows, sky, solo) and
remaps them into its own ranges; values an archetype does not use are still
drawn and discarded. Archetype-only choices come from
("mon", "archetype", <name>). New plan elements use semantic section keys.

  close   the frame cuts a larger hero: lip tip and curl kept in frame
          (crop rule), back and foot run off the frame; low horizon
  framed  a smaller hero in the middle distance, its base hidden by a large
          dark foreground swell with little foam; distant land for scale.
          Rarely (near_breaker) a foamed near breaker instead of the swell
  far     a high horizon; a small hero on its own sea row, with rows in front;
          tip_view measured against the hero's own height
"""
import copy
import numpy as np
from . import rng as R, sea as SEA, wave as W, waveart as WA
from . import compose as C

ARCHETYPES = ("classic", "close", "framed", "far")
# auto weights by aspect class (COMPOSITION.md §4; provisional)
WEIGHTS = dict(portrait=(0.25, 0.25, 0.25, 0.25), landscape=(0.35, 0.20, 0.30, 0.15),
               ultrawide=(0.35, 0.10, 0.30, 0.25))
# horizon ranges (landscape, portrait)
HORIZON = dict(close=((0.10, 0.20), (0.16, 0.26)), framed=((0.34, 0.46), (0.44, 0.56)),
               far=((0.55, 0.68), (0.60, 0.72)))
NEAR_BREAKER_P = 0.15          # framed: share of seeds with a foamed near breaker instead of the swell


def aspect_class(A):
    return "portrait" if A < 0.95 else ("ultrawide" if A >= 2.2 else "landscape")


def choose(p, seed, A):
    """Resolved archetype name for these params (no draws unless layout=auto)."""
    lay = p.get("layout", "classic") or "classic"
    if lay == "auto":
        u = R.stream(seed, "mon", "archetype").uniform()
        cw = np.cumsum(WEIGHTS[aspect_class(A)])
        lay = ARCHETYPES[min(int(np.searchsorted(cw / cw[-1], u, side="right")), len(ARCHETYPES) - 1)]
    if lay not in ARCHETYPES:
        raise ValueError(f"unknown layout {lay!r}; known: auto, {', '.join(ARCHETYPES)}")
    return lay


# --------------------------------------------------------------- replay
def _replay(plan, p, seed, dirn, base_fn, sec_fn, upto="main"):
    """Rebuild, on a copy of the geometry stream, the waves drawn before the
    hero (far breakers, twin) and the hero itself, exactly as the build
    callback will (same draws, same section keys). Returns ({i: (wave, dir)}
    for far breakers, hero wave or None)."""
    r = R.stream(seed, "mon", "geometry")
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
        wv = W.Wave(r, bp)
        r.integers(2 ** 62, size=3)                     # emit_wave's draw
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
    WA.emit_wave(sc, swv, WA.Placement(float(x), -0.04, s_sw, sdir, depth, 0.0, vy=float(vy)),
                 dict(st, bands=0.0, crest_foam=0.12, foam=0.12, engraving=st["engraving"] * 0.6,
                      swell_bands=st.get("solo_bands", 0)), rng)
    return dict(x=float(x), s=float(s_sw), vy=float(vy), dir=int(sdir), peak=float(-0.04 + vy * s_sw * top))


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
    SEA.sky(sc, R.stream(seed, "mon", "sky"), A, yh, pal)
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
        hc = ar.uniform(0.16, 0.26) if portrait else ar.uniform(0.11, 0.19)
        yh = max(yh, hc + 0.14) if p["horizon"] < 0 else yh
        S = Sc * ar.uniform(0.6, 0.78)
        t = ((yh - (hc - 0.03)) / (yh + 0.05)) ** (1 / 1.35)
        hd = float(np.clip(1 - t, 0.12, 0.6))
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
        return C._view_min(p, kind, sea, base, s, yh)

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
        if trough and p.get("foot_cover", 0):
            plan.append(("foot", 0.035, 0.0, S))

    def set_main(x, s, y0n):
        hold["y0"] = y0n
        for i, t in enumerate(plan):
            if t[0] == "main":
                plan[i] = ("main", t[1], x, s)

    # ---- close: crop rule (curl and lip tip in frame), fitted on replays
    if lay == "close":
        f_open = u_side
        fit = None
        S_req = S
        for it in range(4):
            _, hw = _replay(plan, p, seed, dirn, base_fn, sec_fn)
            fwd, bk, top, tipy = _curl_box(hw)
            S_w = (A - 0.06) / (bk - fwd)
            S_v = (0.97 - 0.03) / max(top - tipy + 0.25, 0.5)  # keep the tip and some face below it in frame
            S_new = min(S_req, S_w, S_v)
            free = A - 0.06 - (bk - fwd) * S_new
            edge = 0.03 + max(free, 0.0) * (0.25 + 0.6 * f_open)   # forward edge from the open side
            xn = edge - fwd * S_new if dirn > 0 else A - edge + fwd * S_new
            # crest top at the frame top, but never a base above the waterline
            # (a smaller, width-limited hero stays rooted in the sea)
            sea_c = C._row_y(yh, -0.05, hd)
            y0n = min(0.97 - top * S_new, sea_c - 0.15 * S_new)
            fit = dict(S_req=float(S_req), S=float(S_new), width_limited=bool(S_w < min(S_req, S_v)), x=float(xn), y0=float(y0n))
            if abs(S_new - S) < 1e-4 and abs(xn - xc) < 1e-4 and abs(y0n - (hold["y0"] or 0)) < 1e-4:
                break
            S, xc = S_new, xn
            set_main(xc, S, y0n)
        info["fit"] = fit
        # foreground waves at the classic hero's scale (the echo is re-placed
        # at the hero's face in the callback, as in classic)
        for k_, fx, fs in fore:
            x_f = xc - dirn * S * fx if k_ == 0 else xc + dirn * Sc * fx
            plan.append(("fore", 0.05 - 0.01 * k_, x_f, Sc * fs))

    plan = _unpeek(plan, p, seed, dirn, yh, A, base_fn, sec_fn)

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
    wrng = R.stream(seed, "mon", "geometry")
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
                info["tip_min"] = float(wv.p.get("min_tip", 0.0))
                info["tip"] = float(np.asarray(wv.lip)[-1][1]) if wv.lip is not None else None
                pl = WA.Placement(x, base, s, dirn)
                if wv.lip is not None:
                    info["tip_xy"] = [float(v) for v in pl(np.asarray(wv.lip)[-1])]
                if lay == "close":          # crop rule on the hero actually built
                    fw, bk, tp, _ = _curl_box(wv)
                    xs = sorted([float(pl(np.array([fw, 0.0]))[0]), float(pl(np.array([bk, 0.0]))[0])])
                    ytop = float(base + tp * s)
                    info["curl_box"] = [xs[0], xs[1], ytop]
                    info["curl_in_frame"] = bool(xs[0] >= 0 and xs[1] <= A and ytop <= 1.0)
                C._riders(sc, wrng, p, st, wv, WA.Placement(x, base, s, dirn, 0.18, 0.0))
            elif kind == "twin":
                C.breaker(sc, wrng, p, st, x, base, s, dirn, d, d * p["aerial"] * 0.4, hero=True, back_tail=2.0, **sec)
            elif kind == "near" and "wv" in main_holder:
                nr = R.stream(seed, "mon", "near")
                if lay == "framed" and ar.uniform() < NEAR_BREAKER_P:
                    info["near"] = dict(kind="breaker", **_near_breaker(sc, nr, p, st, main_holder["wv"], dirn,
                                                                        base_h, sea_h, Sc, near_d, A, seed))
                else:
                    if lay == "framed":
                        hc_, pk = info["hc"], info["hc"] + (0.14 if portrait else 0.10)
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
                C.breaker(sc, wrng, p, st, x, base, s, dirn, d, 0.0, **sec)
            elif kind == "far":
                C.breaker(sc, wrng, p, st, x, base, s, wd, d, d * p["aerial"] * 0.8, crest_foam=0.3, **sec)

    st_rows = dict(st, dir_bias=1.0 if dirn > 0 else 0.0)
    SEA.sea_rows(sc, R.stream(seed, "mon", "rows"), A, yh, -0.06, int(8 + 8 * p["density"]),
                 0.012 + 0.03 * p["energy"], st_rows, pal, foam=0.3 * p["energy"] * p["foam"],
                 ripple=0.5 + 0.5 * p["engraving"], callback=cb)
    if p.get("sun_hero", 0):
        C._sun_off_hero(sc, A, yh)
