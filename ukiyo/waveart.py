"""Emission of a constructed Wave into a Scene: body bokashi, engraved
internal structure, key-block lines and foam."""
import numpy as np
from . import geom as G
from . import foam as F
from .rng import Noise1D


def mix(a, b, t):
    return tuple(float(x * (1 - t) + y * t) for x, y in zip(a, b))


class Placement:
    """Local wave frame -> canvas. `shear` (riders only) drops the part behind
    the crest (local x > 0) by shear * x, so a small wave's back follows the
    slope of the big wave it rides instead of jutting out horizontally;
    the crest, lip and face (x <= 0) are untouched."""
    def __init__(self, x0, y0, S, dir=1, depth=0.0, fade=0.0, vy=1.0, shear=0.0):
        self.x0, self.y0, self.S, self.dir, self.depth, self.fade, self.vy = x0, y0, S, dir, depth, fade, vy
        self.shear = shear

    def __call__(self, P):
        P = np.asarray(P, float)
        y = P[..., 1] * self.vy
        if self.shear:
            y = y + self.shear * np.maximum(P[..., 0], 0.0)
        return np.stack([self.x0 + self.dir * P[..., 0] * self.S, self.y0 + y * self.S], -1)


def colors(pal, fade, target="mist"):
    t = pal[target]
    return {k: mix(v, t, fade) if k not in ("paper",) else v for k, v in pal.items()}


def stroke_family(rng, curve, nrm, depth_fn, n, frange, s, sa_fn, sb_fn, width, chaos, envelope_pow=0.5,
                  place=None):
    """Lay out n tapered strokes following `curve` at fractional depths.
    `place(indices, f) -> (points, width_scale)` replaces the default
    placement (offset by depth_fn * f along nrm); it must not draw random
    numbers, so the stream is consumed identically either way.
    Returns list of (centerline, widths)."""
    out = []
    for k in range(n):
        f0 = frange[0] + (frange[1] - frange[0]) * ((k + rng.uniform(0.15, 0.85)) / n) ** 1.15
        sa, sb = sa_fn(rng, f0), sb_fn(rng, f0)
        if sb - sa < 0.03:
            continue
        sel = (s >= sa) & (s <= sb)
        if sel.sum() < 4:
            continue
        nz = Noise1D(rng, 4, 1.2, 1.1, 0.05 * (0.4 + chaos))
        ss = s[sel]
        f = np.clip(f0 + nz(ss), 0.03, 0.97)
        D = depth_fn(sel)
        if place is None:
            c, wsc = curve[sel] + nrm[sel] * (D * f)[:, None], 1.0
        else:
            c, wsc = place(np.where(sel)[0], f)
        t = (ss - sa) / (sb - sa)
        w = width * rng.uniform(0.55, 1.35) * G.taper(t, rng.uniform(0.05, 0.3), rng.uniform(0.2, 0.5))
        w = w * np.clip(D / (D.max() + 1e-9), 0.05, 1) ** envelope_pow * wsc
        out.append((G.smooth(c, 6), w))
    return out


def body_bands(rng, wv, chaos=0.4, fmax=1.9):
    """Broad flat stripes in the (sigma, depth) frame of the top surface, as
    in the banded water of woodblock prints.

    Each band has a width profile that can pinch to zero over part of its
    length, so the two neighbours (same tone parity) merge, the way carved
    stripes run together. Depth fraction f is measured in units of the local
    depth budget D, so bands converge into the lip tip with the engraving.
    Returns [(polygon, tone)] with tone 0 at the surface and growing inward;
    odd bands are the lighter member of each pair.
    """
    s, D, nb = wv.top_depth()
    top = wv.top
    tn = G.lnormals(top)
    L = s[-1]
    u = s / L
    # offsets deeper than the local radius of curvature fold over themselves
    # (swallowtails) where the surface is concave toward the water; clamp
    # by a windowed maximum of curvature, as for the lip underside
    kap = np.abs(G.curvature(G.smooth(top, 4)))
    win = 25
    kmax_w = np.array([kap[max(0, i - win):i + win + 1].max() for i in range(len(kap))])
    # the windowed maximum is a step function; smooth it so the limit (and
    # band ends) vary continuously instead of cutting bands square
    kk = 61
    kmax_w = np.convolve(np.pad(kmax_w, kk // 2, mode="edge"), np.ones(kk) / kk, mode="valid")
    kmax_w = np.maximum(kmax_w, kap)
    dlim = 0.8 / np.maximum(kmax_w, 1e-6)
    out = []
    f_prev = np.full(len(s), rng.uniform(0.04, 0.09))   # dark rim under the surface
    k = 0
    while f_prev.min() < fmax and k < 40:
        base = rng.uniform(0.035, 0.09) * (1 + 0.5 * k / 10) * (1.6 if k % 2 == 0 else 1.0)
        nz = Noise1D(rng, 3, 2.0, 1.2, 0.45 * (0.4 + chaos))
        width = base * np.clip(1 + nz(u), 0.15, 2.2)
        if k % 2 == 1 and rng.uniform() < 0.45:
            # light band pinches out over a stretch: dark neighbours merge
            a = rng.uniform(-0.2, 0.8)
            b = a + rng.uniform(0.15, 0.5)
            pinch = 1 - np.clip(np.minimum((u - a) / 0.08, (b - u) / 0.08), 0, 1)
            width = width * pinch
        # taper to nothing before the curvature limit instead of a hard cut
        room = (dlim * 0.97 - D * f_prev) / np.maximum(D * 0.2, 1e-6)
        width = width * np.clip(room, 0, 1) ** 0.7
        f_next = f_prev + width
        inner = top + tn * np.minimum(D * f_prev, dlim)[:, None]
        outer = top + tn * np.minimum(D * f_next, dlim)[:, None]
        sel = (width > 1e-4) & (D * f_prev < dlim * 0.97)
        if sel.sum() > 3:
            # split into contiguous runs so pinched bands become separate pieces
            idx = np.where(sel)[0]
            runs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1)
            for r in runs:
                if len(r) > 3:
                    out.append((np.concatenate([inner[r], outer[r][::-1]]), k))
        f_prev = f_next
        k += 1
    return out


CHART_KMAX = 24     # band slots drawn per wave, used or not (fixed draw count)


def chart_bands(rng, wv, chaos=0.4, cap=0.8, bulge=0.1, join=0.0, ends_rng=None):
    """Bands as strips between iso-v lines of the wave's cross-section chart
    (Wave.chart), so they run up the back, over the crest into the lip and
    down the face as one body of water, converging at the lip tip.

    Same vocabulary as body_bands: two-tone parity (even = dark block, wider),
    irregular widths, light bands that pinch out so the dark neighbours
    merge, a thin rim of body colour under the surface. The bands partition
    v from the rim to the inner surface, renormalised at every u. Where the
    water is deep (more than `cap` local units from both surfaces, measured
    along the ruling) a band narrows to its centre line and ends, so the
    deep body stays plain bokashi; bands also fade in above the chart's base.

    Random draws: a fixed block (2 + CHART_KMAX * 11) whatever the geometry,
    so the stream position after this call never depends on the result.
    Returns [(polygon, tone, edge)] like body_bands plus a key-edge flag.

    ends_rng (experimental, band_ends=1): a separate generator; about half
    the bands then start or end partway along u, so heroes do not all show
    the same full-length fan. The v partition is NOT changed (changing it
    shifts every other band sideways): an ending band is eaten from its
    rim side by the tone of its neighbour k-1 over a smooth ramp, so it
    tapers against band k+1 while k-1 widens. 3 draws per slot from
    ends_rng, none from rng.
    The band layout (idx, V) is kept on the wave as wv._bandV for marks
    that follow the bands (chart_iso).
    """
    ch = wv.chart(bulge, join=join)
    K = 2 * int(rng.integers(6, 11))                    # 12..20 bands
    rim = rng.uniform(0.012, 0.03)                       # local units
    slots = []
    for k in range(CHART_KMAX):
        base = rng.uniform(0.6, 1.4) * (1.6 if k % 2 == 0 else 1.0)
        nz = Noise1D(rng, 3, 2.0, 1.2, 0.45 * (0.4 + chaos))          # 6 draws
        pinch = rng.uniform() < 0.45
        a = rng.uniform(-0.2, 0.8)
        b = a + rng.uniform(0.15, 0.5)
        edge = rng.uniform() < 0.35
        slots.append((base, nz, pinch and k % 2 == 1, a, b, edge))
    idx = np.arange(ch.i0, len(ch.u))
    u = ch.u[idx]
    uu = (u - ch.u0) / max(1 - ch.u0, 1e-9)              # 0 at the chart base, 1 at the tip
    d = ch.d[idx]
    ends = None
    if ends_rng is not None:
        ends = [(ends_rng.uniform(), ends_rng.uniform(0.12, 0.7), ends_rng.uniform(0.1, 0.25)) for _ in range(CHART_KMAX)]
    W = []
    for k, (base, nz, pinch, a, b, _) in enumerate(slots[:K]):
        w = base * np.clip(1 + nz(uu), 0.15, 2.2)
        if pinch:
            w = w * (1 - np.clip(np.minimum((uu - a) / 0.08, (b - uu) / 0.08), 0, 1))
        W.append(w)
    eat = np.zeros((K, len(u)))                          # fraction of band k taken by band k-1
    if ends is not None:
        for k in range(1, K):                            # the rim-side band always runs full length
            m, at, ramp = ends[k]
            if m < 0.28:                                 # starts partway (born on the back or at the crest)
                e = np.clip((at + ramp - uu) / ramp, 0, 1)
            elif m < 0.56:                               # ends partway (dies before the lip)
                e = np.clip((uu - at - 0.25) / ramp, 0, 1)
            else:
                continue
            eat[k] = e * e * (3 - 2 * e)
    W = np.array(W)
    cum = np.vstack([np.zeros(len(u)), np.cumsum(W, 0)])
    v0 = np.clip(rim / np.maximum(d, 1e-9), 0, 0.3)
    V = v0 + (1 - v0) * cum / np.maximum(cum[-1], 1e-12)
    wv._bandV = (idx, V)
    wv._bandU = ch.u[idx]       # chart u depends on the outer curve only (not on join)
    wv._bandEat = eat
    wv._iso_slots = {}
    fade_in = np.clip(uu / 0.04, 0, 1)
    out = []
    for k in range(K):
        lo, hi = V[k], V[k + 1]
        vm, h = 0.5 * (lo + hi), 0.5 * (hi - lo)
        room = np.clip((cap - ch.depth(idx, vm)) / (0.3 * cap), 0, 1) ** 0.7 * fade_in
        h = h * room
        sel = (h > 1e-5) & (d * h > 2e-4)
        if sel.sum() <= 3:
            continue
        lo2 = vm - h + 2 * h * eat[k]
        if eat[k].any():
            # the part of band k taken by k-1, drawn in k-1's tone
            for r in _runs(sel & (eat[k] > 1e-4)):
                Q0, Q1 = ch.at(idx[r], vm[r] - h[r]), ch.at(idx[r], lo2[r])
                out.append((np.concatenate([Q0, Q1[::-1]]), k - 1, False))
            sel = sel & (eat[k] < 1 - 1e-4)
        ii = np.where(sel)[0]
        for r in np.split(ii, np.where(np.diff(ii) > 1)[0] + 1):
            if len(r) > 3:
                P0 = ch.at(idx[r], lo2[r])
                P1 = ch.at(idx[r], vm[r] + h[r])
                out.append((np.concatenate([P0, P1[::-1]]), k, slots[k][5]))
    return out


def swell_bands(rng, wv, chaos=0.4, mode=1):
    """Bands for a low non-breaking swell (the solo swell). Offsets of the
    top along its normal fold at a squashed crest, so these are *vertical*
    offsets of the top curve, which is a graph y(x) for a swell and cannot
    fold. Each band covers its own stretch around the crest and tapers out
    at both ends, so they start and end partway. Also returns a pale crest
    line (centreline, width in stripe units) just under the surface.
    Fixed draw count: 2 + 6 * 10."""
    top = wv.top
    x, y = top[:, 0], top[:, 1]
    ic = int(np.argmax(y))
    xc, H = x[ic], max(y[ic], 0.2)
    n = int(rng.integers(4, 7)) if mode in (1, 3) else int(rng.integers(2, 4))     # one draw either way
    rim = rng.uniform(0.02, 0.04) * H
    out, f = [], np.full(len(x), rim)
    for k in range(6):
        base = rng.uniform(0.05, 0.11) * H * (1.5 if k % 2 == 0 else 1.0)
        nz = Noise1D(rng, 3, 2.0, 1.2, 0.35 * (0.4 + chaos))            # 6 draws
        la, lb = rng.uniform(0.5, 1.6), rng.uniform(0.5, 1.6)           # reach behind / ahead of the crest
        if k >= n:
            continue
        d = x - xc
        reach = np.where(d < 0, -d / la, d / lb)                        # 1 at the band's ends
        w = base * np.clip(1 + nz(d), 0.3, 1.8) * np.clip((1 - reach) / 0.35, 0, 1) ** 0.8
        g = f + w
        sel = np.where((w > 1e-4) & (y - g > -0.02))[0]
        if len(sel) > 3:
            for r in np.split(sel, np.where(np.diff(sel) > 1)[0] + 1):
                if len(r) > 3:
                    P0 = np.stack([x[r], y[r] - f[r]], 1)
                    P1 = np.stack([x[r], y[r] - g[r]], 1)
                    out.append((np.concatenate([P0, P1[::-1]]), k))
        f = g
    d = x - xc
    span = 0.9
    sel = np.abs(d) < span
    crest = None
    if sel.sum() > 3:
        c = np.stack([x[sel], y[sel] - 0.45 * rim], 1)
        crest = (G.smooth(c, 4), 3.0 * G.taper(np.linspace(0, 1, sel.sum()), 0.35, 0.35))
    return out, crest


def _band_color(pal, k, kmax):
    """Two-block tone scheme: even bands are the dark block (deep, drifting a
    little toward mid with depth), odd bands the lighter block (mid near the
    surface, reaching light only deep in the body)."""
    t = min(1.0, (k // 2) / max(kmax / 2, 1))
    if k % 2 == 0:
        return mix(pal["deep"], pal["mid"], 0.45 * t)
    return mix(pal["mid"], pal["light"], 0.15 + 0.6 * t ** 1.5)


def _clipper(body):
    """Clip stroke polygons to the water body so that no engraving escapes."""
    from shapely.geometry import Polygon
    from shapely import prepared
    poly = Polygon(body).buffer(0)
    pp = prepared.prep(poly)

    def clip(ring):
        g = Polygon(ring)
        if not g.is_valid:
            g = g.buffer(0)
        if pp.contains(g):
            return [ring]
        out = []
        inter = g.intersection(poly)
        for part in getattr(inter, "geoms", [inter]):
            if part.geom_type == "Polygon" and part.area > 0:
                out.append(np.asarray(part.exterior.coords))
        return out
    return clip


def emit_wave(sc, wv, pl, st, rng, tagz=0.0):
    # Take a fixed number of draws from the caller's stream and give bands,
    # engraving/key lines and foam private generators. How many random
    # numbers each of those uses then never shifts later geometry, whatever
    # the artistic controls (bands, engraving, foam, fringe...) are set to.
    seeds = rng.integers(2 ** 62, size=3)
    brng = np.random.default_rng(int(seeds[0]))
    frng = np.random.default_rng(int(seeds[2]))
    rng = np.random.default_rng(int(seeds[1]))
    pal = colors(sc.palette, pl.fade)
    clip = _clipper(wv.body)
    S = pl.S
    X = pl
    lw = st["lw"] / S
    stripe = st["stripe"] / S
    rim = st["rim"] / S
    lst = dict(st, rim=rim, minw=st["minw"] / S, _S=S)
    dep = pl.depth
    # st["_mass_only"] (layout fits, speed only): emit only the body and the
    # foam-tagged marks. Everything else is still computed where it draws
    # random numbers or annotates the wave (bands, engraving strokes), so the
    # body and foam come out exactly as in a full emission; pure outputs
    # (band, tone, bokashi, engraving and key-line fills) are skipped.
    mo = bool(st.get("_mass_only"))
    top_y = pl.y0 + 1.15 * S
    # ------------------------------------------------------------ body
    stops = [(0.0, pal["deep"], 1), (0.45, mix(pal["deep"], pal["mid"], 0.6), 1), (1.0, pal["mid"], 1)]
    if st.get("flat_body"):
        stops = [(0.0, pal["deep"], 1), (0.7, pal["deep"], 1), (1.0, mix(pal["deep"], pal["mid"], 0.5), 1)]
    if st.get("riding"):
        stops = [(0.0, pal["deep"], 1), (0.55, mix(pal["deep"], pal["mid"], 0.5), 0.95), (1.0, pal["mid"], 0.0)]
        sc.grad(X(wv.body), (pl.x0, top_y), (pl.x0, pl.y0 + 0.15 * S), stops, "body", depth=dep)
        sc.ops[-1]["a"] = 0.5   # translucent: does not hide key lines beneath
    else:
        sc.grad(X(wv.body), (pl.x0, top_y), (pl.x0, pl.y0 - 0.25 * S), stops, "body", depth=dep)
    nbands = st.get("bands", 0.0)
    # experimental: bands (and the top engraving family) in the wave's
    # cross-section chart instead of offsets of the top curve
    chart_on = st.get("bands_model", "offset") == "chart" and wv.breaking
    if nbands > 0 and not st.get("flat_body") and chart_on:
        bands = chart_bands(brng, wv, st["chaos"], join=st.get("chart_join", 0.0),
                            ends_rng=np.random.default_rng([int(seeds[0]), 17]) if st.get("band_ends") else None)
        kmax = max(k for _, k, _ in bands) if bands else 1
        for poly, k, edge in ([] if mo else bands):
            col = _band_color(pal, k, kmax)
            a = nbands * (0.8 if st.get("riding") else 1.0)
            for q in clip(poly):
                sc.fill(X(q), col, "band", alpha=a, depth=dep)
            if k % 2 == 1 and edge:
                n2 = len(poly) // 2
                ew = lw * 0.5 * G.taper(np.linspace(0, 1, n2), 0.15, 0.15) * nbands
                for q in clip(G.ribbon(poly[:n2], ew)):
                    sc.fill(X(q), pal["ink"], "contour", layer="key", depth=dep)
        if mo:
            pass
        elif st.get("band_tone") == 2:
            # experimental (band_tone=2): a gentle darkening gradient on the
            # dark bands only (about half of band_tone=1); light bands stay
            # flat and crisp, so the two-tone contrast survives dark palettes
            for q in _tone_on_dark(wv, pal, bands, nbands, st.get("chart_join", 0.0)):
                for qq in clip(q[0]):
                    sc.fill(X(qq), q[1], "band", alpha=q[2], depth=dep)
        elif st.get("band_tone"):
            # experimental (band_tone=1): darker under the lip and in the
            # hollow, lighter on the back; no random draws
            for poly, col, ta in chart_tone(wv, pal, nbands, join=st.get("chart_join", 0.0)):
                for q in clip(poly):
                    sc.fill(X(q), col, "band", alpha=ta, depth=dep)
    elif nbands > 0 and not st.get("flat_body"):
        bands = body_bands(brng, wv, st["chaos"])
        kmax = max(k for _, k in bands) if bands else 1
        for poly, k in bands:
            col = _band_color(pal, k, kmax)
            a = nbands * (0.8 if st.get("riding") else 1.0)
            for q in clip(poly):
                sc.fill(X(q), col, "band", alpha=a, depth=dep)
            if k % 2 == 1 and brng.uniform() < 0.35:
                n2 = len(poly) // 2
                edge = poly[:n2]
                tt = np.linspace(0, 1, n2)
                ew = lw * 0.5 * G.taper(tt, 0.15, 0.15) * nbands
                for q in clip(G.ribbon(edge, ew)):
                    sc.fill(X(q), pal["ink"], "contour", layer="key", depth=dep)
    if st.get("swell_bands") and not wv.breaking:
        # experimental (solo_bands=1): bands and a pale crest line on the solo
        # swell, from their own generator so no other draw moves
        srng = np.random.default_rng([int(seeds[0]), 13])
        mode = int(st.get("swell_bands"))
        if mode in (4, 5):
            # sea=v2 (docs/SEA.md §3.5): converging, pinching bands and a
            # broken lit crest; 4 = quiet (solo / foot cover), 5 = near swell
            from . import seamarks as SM
            SM.swell_marks(sc, X, clip, wv, pal, st, srng, dep, mode == 5, stripe, lw, rim)
            sb, crest = [], None
        else:
            sb, crest = swell_bands(srng, wv, st["chaos"], mode)
        kmax = max([k for _, k in sb] + [1])
        for poly, k in sb:
            if mode == 2:
                # solo_bands=2: 2-3 low-contrast bands in the sea rows' own
                # colours, so the swell supports the hero instead of competing
                col = mix(pal["deep"], pal["mid"], 0.5) if k % 2 == 0 else mix(pal["mid"], pal["light"], 0.3)
                a = 0.6
            elif mode == 3:
                # solo_bands=3 (layout=framed near swell): dark bands, deep and
                # ink-deep, so the near water reads close and heavy; no crest line
                col = mix(pal["deep"], pal["ink"], 0.4) if k % 2 == 0 else mix(pal["deep"], pal["mid"], 0.3)
                a = 0.9
            else:
                col, a = _band_color(pal, k, kmax), 1.0
            for q in clip(poly):
                sc.fill(X(q), col, "band", alpha=a, depth=dep)
        if crest is not None and mode != 3:
            c, w = crest
            for q in clip(G.ribbon(c, w * stripe)):
                sc.fill(X(q), pal["pale"], "contour", alpha=0.9, depth=dep)
    s, D, nb = wv.top_depth()
    top = wv.top
    tn = G.lnormals(top)
    Sig = s[-1]
    s_c = s[nb - 1]
    # ------------------------------------------------------------ face bokashi
    if wv.lip is not None and not st.get("flat_body") and not mo:
        face = wv.face
        fn = G.lnormals(face)
        sf = G.arclen(face)
        u = sf / sf[-1]
        for k in range(14):
            e = 0.02 + 0.022 * k
            env = G.taper(u, 0.35, 0.3, 1.0, 1.0) * e * np.clip((u - 0.08) / 0.1, 0, 1)
            for q in clip(G.one_sided(face, env, fn)):
                sc.fill(X(q), pal["light"], "contour", alpha=0.06, depth=dep)
    # ------------------------------------------------------------ engraving
    eng = st["engraving"]
    det = np.clip(S / 0.45, 0.25, 1.6)
    # with banded bodies the bands carry the volume; hairlines only accent
    thin = 1 - 0.7 * (st.get("bands", 0.0) if not st.get("flat_body") else 0.0)
    n1 = int(eng * (10 + 26 * st["intricacy"]) * det ** 0.7 * thin)
    if n1 > 0:
        lip_end = Sig if wv.lip is not None else s[-1]

        def sa_fn(r, f):
            return max(0.0, s_c - r.uniform(0.1, 1.4) * (1.2 - f))

        def sb_fn(r, f):
            if wv.lip is not None and r.uniform() < 0.8:
                return lip_end * (1 - r.uniform(0.005, 0.05))
            return min(s_c + r.uniform(-0.2, 0.6), lip_end)

        place = _chart_place(wv, join=st.get("chart_join", 0.0), iso=st.get("chart_iso", 0)) if chart_on and st.get("chart_engraving", 1) else None
        fam = _two_pass(rng, place, lambda r, pl_: stroke_family(r, top, tn, lambda sel: D[sel], n1, (0.07, 0.95), s,
                                                                 sa_fn, sb_fn, stripe, st["chaos"], place=pl_))
        for c, w in fam:
            r = rng.uniform()
            if mo:
                continue
            if r < st.get("ink_lines", 0.25):
                for q in clip(G.ribbon(c, w * 0.55)):
                    sc.fill(X(q), pal["ink"], "contour", layer="key", depth=dep)
            else:
                col = pal["light"] if r < 0.85 else pal["pale"]
                for q in clip(G.ribbon(c, w)):
                    sc.fill(X(q), col, "contour", alpha=0.9, depth=dep)
    if wv.lip is not None and eng > 0:
        inner = wv.inner
        inn = G.lnormals(inner)
        si = G.arclen(inner)
        j_face = len(wv.lip) - wv.join  # index where face starts in inner
        s_face0 = si[min(j_face, len(si) - 1)]
        s_tr = si[min(j_face + len(wv.face) - 1, len(si) - 1)]
        n2 = int(eng * (6 + 14 * st["intricacy"]) * det ** 0.7 * thin)
        thick_face = 0.28
        place2 = _chart_place_inner(wv, si, thick_face, join=st.get("chart_join", 0.0), iso=st.get("chart_iso", 0)) \
            if chart_on and st.get("chart_engraving", 1) and st.get("chart_iso", 0) else None
        fam2 = _two_pass(rng, place2, lambda r_, pl_: stroke_family(
            r_, inner, inn, lambda sel: np.full(sel.sum(), thick_face), n2, (0.06, 0.95), si,
            lambda r, f: s_face0 + r.uniform(0.02, 0.1) if r.uniform() < 0.5 else r.uniform(s_face0, s_tr * 0.9),
            lambda r, f: min(s_tr + r.uniform(0.0, 0.6), si[-1]), stripe * 0.8, st["chaos"], 0.0, place=pl_))
        for c, w in fam2:
            if rng.uniform() < 0.18 * st["foam"] + 0.05:  # foam trails on the face
                for a, b in _dashes(rng, len(c)):
                    seg = c[a:b]
                    if len(seg) > 3:
                        ww = w[a:b] * 0 + stripe * rng.uniform(0.8, 1.6)
                        ww = ww * G.taper(np.linspace(0, 1, len(seg)), 0.2, 0.4)
                        sc.fill(X(G.ribbon(seg, ww)), pal["foam"], "foam", depth=dep)
            elif not mo:
                for q in clip(G.ribbon(c, w)):
                    sc.fill(X(q), pal["light"], "contour", alpha=0.85, depth=dep)
    # ------------------------------------------------------------ key lines
    if mo:      # rng is not used after the key lines; foam has its own stream
        _emit_lip_foam(sc, wv, st, lst, frng, seeds, X, pal, dep)
        return
    nk = Noise1D(rng, 5, 2.0, 1.0, 0.35)
    k_top = np.abs(G.smooth(G.curvature(top)[:, None].repeat(2, 1), 6)[:, 0])
    wt = lw * (0.75 + nk(s)) * (1 + 0.6 * np.clip(k_top / 8, 0, 1))
    wt = wt * np.clip(s / 0.25, 0, 1) * (G.taper(s / Sig, 0.02, 0.03) if wv.lip is not None else 1)
    if st.get("riding"):   # riders: key line only near their own crest
        wt = wt * np.clip(1 - (s_c - s) / 0.5, 0, 1)
    sc.fill(X(G.ribbon(top, np.maximum(wt, 0))), pal["ink"], "key", layer="key", depth=dep)
    if wv.lip is not None:
        inner = wv.inner
        si = G.arclen(inner)
        uu = si / si[-1]
        wi = lw * (0.6 + 1.4 * np.exp(-((uu - 0.25) / 0.25) ** 2)) * (0.8 + nk(si + 3))
        wi = wi * G.taper(uu, 0.03, 0.12)
        sc.fill(X(G.ribbon(inner, np.maximum(wi, 0))), pal["ink"], "key", layer="key", depth=dep)
    # ------------------------------------------------------------ foam
    _emit_lip_foam(sc, wv, st, lst, frng, seeds, X, pal, dep)


def _emit_lip_foam(sc, wv, st, lst, frng, seeds, X, pal, dep):
    """emit_wave's foam section (its own stream frng)."""
    if wv.lip is not None and st["foam"] > 0:
        # the baseline impact foam always consumes the foam stream first, so
        # the lip foam is identical whichever impact model is selected
        imp = F.impact_foam(frng, wv, lst)
        lip = F.lip_foam(frng, wv, lst)
        if "impact" in F.foam_features(lst)[1]:
            imp = F.impact_splash(np.random.default_rng([int(seeds[2]), 7]), wv, lst, lip)
        if not st.get("cap_windows", 1):
            # experimental (cap_windows=0, F4): delete the blue cap windows.
            # They are still generated (their draws consumed), only not drawn.
            imp.holes, lip.holes = [], []
        for fs in (imp, lip):
            _emit_foam(sc, fs, X, pal, dep)
    elif st.get("crest_foam", 0) > 0:
        _emit_foam(sc, swell_foam(frng, wv, lst), X, pal, dep)


def _band_v(wv, u, phi):
    """Chart v of band coordinate phi (0 = rim side, 1 = inner surface,
    linear in band index) at chart parameters u, from the layout saved by
    chart_bands; plain v = phi if the wave has no chart bands."""
    bv = getattr(wv, "_bandV", None)
    if bv is None:
        return phi
    idx, V = bv
    K = V.shape[0] - 1
    # u of the band layout, saved by chart_bands. (This used to call
    # wv.chart() with join=0 just to read u; u does not depend on join, so
    # marks were always placed on the bands' chart, but the call replaced
    # the cached band chart and forced a rebuild.)
    uu = getattr(wv, "_bandU", None)
    if uu is None:
        uu = wv.chart().u[idx]
    x = np.clip(phi, 0, 1) * K
    k = np.clip(np.floor(x).astype(int), 0, K - 1)
    fr = x - k
    lo = np.array([np.interp(u_, uu, V[kk]) for u_, kk in zip(np.atleast_1d(u), np.atleast_1d(k))])
    hi = np.array([np.interp(u_, uu, V[kk + 1]) for u_, kk in zip(np.atleast_1d(u), np.atleast_1d(k))])
    return lo + np.atleast_1d(fr) * (hi - lo)


_ISO_SLOTS = (0.5, 0.3, 0.7, 0.4, 0.6, 0.35, 0.65, 0.45, 0.55)


def _iso_phi(f, K, used=None, mode=1):
    """One band coordinate per stroke: the band of the stroke's mean depth,
    at a position inside the middle 30-70% of that band, so the line runs
    along its band and never crosses an edge. Successive strokes in the
    same band take the next slot of a fixed sequence (`used` counts them),
    so they spread across the band instead of bundling."""
    x = float(np.mean(f)) * K
    k = min(int(x), K - 1)
    if used is None:
        return (k + 0.3 + 0.4 * (x - k)) / K
    n = used.get(k, 0)
    used[k] = n + 1
    if mode == 2:
        # chart_iso=2: van der Corput slots over 15-85% of the band, so any
        # number of lines in a band stays evenly spread (1/2, 1/4, 3/4, ...)
        return (k + 0.15 + 0.7 * _vdc(n + 1)) / K
    return (k + _ISO_SLOTS[n % len(_ISO_SLOTS)]) / K


def _iso2_slot(place, f, K):
    """chart_iso=2: evenly spaced lines per band. A counting pass (on a copy
    of the generator, see _two_pass) tallies the strokes per band; the real
    pass puts the j-th of n strokes of a band at (j + 1/2)/n across the
    middle 76% of it. Returns phi, or None while counting."""
    x = float(np.mean(f)) * K
    k = min(int(x), K - 1)
    if place.counting:
        place.tally[k] = place.tally.get(k, 0) + 1
        return None
    j = place.seen.get(k, 0)
    place.seen[k] = j + 1
    n = max(place.totals.get(k, 1), j + 1)
    return (k + 0.12 + 0.76 * (j + 0.5) / n) / K


def _two_pass(rng, place, call):
    """Run a stroke family once on a deep copy of `rng` with `place` in
    counting mode, then for real; the real stream is consumed exactly as in
    a single pass."""
    import copy
    if place is None or not getattr(place, "iso2", False):
        return call(rng, place)
    place.counting, place.tally = True, {}
    call(copy.deepcopy(rng), place)
    place.counting, place.totals, place.seen = False, dict(place.tally), {}
    return call(rng, place)


def _vdc(n):
    q, d = 0.0, 0.5
    while n:
        q += d * (n & 1)
        n >>= 1
        d *= 0.5
    return q


def _band_room(wv, ch, u, phi, K, wmin=0.05):
    """Width scale for an iso stroke: fades to zero where its band narrows
    (a band ending partway), so the lines inside end with it instead of
    converging into a bundle. wmin in local units."""
    k = min(int(phi * K), K - 1)
    lo = _band_v(wv, u, np.full(len(u), k / K))
    hi = _band_v(wv, u, np.full(len(u), (k + 1) / K))
    bw = np.interp(u, ch.u, ch.d) * np.abs(hi - lo)
    eat = getattr(wv, "_bandEat", None)
    keep = 1.0
    if eat is not None and k < eat.shape[0]:
        idx, _ = wv._bandV
        keep = 1 - np.interp(u, ch.u[idx], eat[k])        # lines end with a band that ends
    return np.clip(bw / wmin, 0, 1) ** 0.8 * np.clip(keep / 0.3, 0, 1)


def _iso_used(wv):
    """Per-wave slot counters shared by both engraving families."""
    if getattr(wv, "_iso_slots", None) is None:
        wv._iso_slots = {}
    return wv._iso_slots


def _crest_fade(ch, u):
    """Engraving thins out near the crest (chart_iso)."""
    return 0.2 + 0.8 * np.clip(np.abs(u - ch.uC) / 0.07, 0, 1) ** 1.5


def _chart_place_inner(wv, si, thick, cap=0.8, bulge=0.1, join=0.0, iso=1):
    """chart_iso: the face engraving family (laid out along the inner curve,
    arc length si from the tip) mapped into the chart. A stroke at inner arc
    length s and depth fraction f of `thick` goes to the chart u paired with
    s, on the band iso-line through its depth. No random draws."""
    ch = wv.chart(bulge, join=join)
    K = wv._bandV[1].shape[0] - 1 if getattr(wv, "_bandV", None) is not None else 16

    def place(ii, f):
        t = ch.Lin - si[ii]                                  # from the front tail, as Chart.T
        u = np.interp(t, ch.T, ch.u)
        d = np.interp(u, ch.u, ch.d)
        v_mean = float(np.clip(1 - np.mean(f * thick / np.maximum(d, 1e-6)), 0.02, 0.98))
        if iso == 2:
            phi = _iso2_slot(place, v_mean, K)
            if phi is None:
                return ch.flow(u, np.full(len(u), v_mean)), np.ones(len(u))
        else:
            phi = _iso_phi(v_mean, K, _iso_used(wv), iso)
        v = _band_v(wv, u, np.full(len(u), phi))
        P = ch.flow(u, v)
        room = np.clip((cap - np.interp(u, ch.u, ch.d) * np.minimum(v, 1 - v)) / (0.3 * cap), 0, 1) ** 0.7
        return P, room * (u >= ch.u0) * _crest_fade(ch, u) * _band_room(wv, ch, u, phi, K) * (1.4 if iso == 2 else 1.0)
    place.iso2, place.counting = iso == 2, False
    return place


def chart_tone(wv, pal, nbands=1.0, bulge=0.1, join=0.0, n_dark=12, n_light=6):
    """band_tone: tone along the chart, as nested translucent level sets of
    a tone field (nested regions, so no seams between steps).

        dark  T = A(u) (0.25 + 0.75 v^1.5)   A: 0 on the back -> 1 from the
                                             cavity foot to the tip
        light L = (1 - A(u)) (1 - v) fade(u) lighter on the back

    so the water is darkest under the lip and in the hollow (the inner side
    from the cavity on) and lightest on the back. No random draws.
    Returns [(polygon, colour, alpha)]."""
    ch = wv.chart(bulge, join=join)
    idx = np.arange(ch.i0, len(ch.u))
    u = ch.u[idx]
    uu = (u - ch.u0) / max(1 - ch.u0, 1e-9)
    uE = (ch.anchors_u[2] - ch.u0) / max(1 - ch.u0, 1e-9)
    A = np.clip((uu - 0.15) / max(uE - 0.15, 0.05), 0, 1)
    A = A * A * (3 - 2 * A)
    fade = np.clip(uu / 0.08, 0, 1)
    out = []
    dark = mix(pal["deep"], pal["ink"], 0.35)
    a_d = (1 - (1 - 0.5 * nbands) ** (1 / n_dark))
    for j in range(1, n_dark + 1):
        c = j / (n_dark + 1)
        vc = np.where(A > 1e-6, np.clip((c / np.maximum(A, 1e-6) - 0.25) / 0.75, 0, None) ** (1 / 1.5), 2.0)
        sel = vc < 0.995
        for r in _runs(sel):
            P0, P1 = ch.at(idx[r], vc[r]), ch.at(idx[r], np.ones(len(r)))
            out.append((np.concatenate([P0, P1[::-1]]), dark, a_d))
    a_l = (1 - (1 - 0.3 * nbands) ** (1 / max(n_light, 1)))
    Lmax = (1 - A) * fade
    for j in range(1, n_light + 1):
        c = j / (n_light + 1)
        vc = 1 - c / np.maximum(Lmax, 1e-6)
        sel = vc > 0.005
        for r in _runs(sel):
            P0, P1 = ch.at(idx[r], np.zeros(len(r))), ch.at(idx[r], vc[r])
            out.append((np.concatenate([P0, P1[::-1]]), pal["light"], a_l))
    return out


def _tone_on_dark(wv, pal, bands, nbands=1.0, join=0.0, strength=0.25):
    """band_tone=2: the dark level sets of chart_tone (no light layer) at
    `strength` total, intersected with the dark (even-tone) band pieces."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    dark = [Polygon(p).buffer(0) for p, k, _ in bands if k % 2 == 0]
    if not dark:
        return []
    D = unary_union(dark)
    out = []
    n_dark = 12
    a = 1 - (1 - strength * nbands) ** (1 / n_dark)
    for poly, col, _ in chart_tone(wv, pal, nbands, join=join, n_dark=n_dark, n_light=0):
        g = Polygon(poly).buffer(0).intersection(D)
        for part in getattr(g, "geoms", [g]):
            if part.geom_type == "Polygon" and part.area > 1e-9:
                out.append((np.asarray(part.exterior.coords), col, a))
    return out


def _runs(sel):
    ii = np.where(sel)[0]
    if len(ii) == 0:
        return []
    return [r for r in np.split(ii, np.where(np.diff(ii) > 1)[0] + 1) if len(r) > 3]


def _chart_place(wv, cap=0.8, bulge=0.1, join=0.0, iso=0):
    """Engraving placement in the cross-section chart: depth fraction f is
    used directly as v, so the lines fan from the back over the crest and
    meet in the lip tip like the chart bands. Widths fade where the water is
    deeper than `cap` from both surfaces and below the chart base. No
    random draws."""
    ch = wv.chart(bulge, join=join)
    K = wv._bandV[1].shape[0] - 1 if getattr(wv, "_bandV", None) is not None else 16

    def place(ii, f):
        if iso:
            # chart_iso: the stroke runs on one iso-line of the band
            # coordinate (inside its band, never across an edge), thinner
            # near the crest
            if iso == 2:
                phi = _iso2_slot(place, np.clip(f, 0, 1), K)
                if phi is None:
                    return ch.at(ii, np.clip(f, 0, 1)), np.ones(len(ii))
            else:
                phi = _iso_phi(np.clip(f, 0, 1), K, _iso_used(wv), iso)
            v = _band_v(wv, ch.u[ii], np.full(len(ii), phi))
            fade = np.clip((ch.u[ii] - ch.u0) / max(0.04 * (1 - ch.u0), 1e-9), 0, 1)
            room = np.clip((cap - ch.depth(ii, v)) / (0.3 * cap), 0, 1) ** 0.7
            return ch.at(ii, v), room * fade * _crest_fade(ch, ch.u[ii]) * _band_room(wv, ch, ch.u[ii], phi, K) * (1.4 if iso == 2 else 1.0)
        f = np.clip(f, 0.0, 1.0)
        fade = np.clip((ch.u[ii] - ch.u0) / max(0.04 * (1 - ch.u0), 1e-9), 0, 1)
        room = np.clip((cap - ch.depth(ii, f)) / (0.3 * cap), 0, 1) ** 0.7
        return ch.at(ii, f), room * fade
    place.iso2, place.counting = iso == 2, False
    return place


def _dashes(rng, n):
    out = []
    i = rng.integers(0, max(1, n // 4))
    while i < n - 3:
        L = rng.integers(4, max(6, n // 5))
        out.append((i, min(n, i + L)))
        i += L + rng.integers(3, max(5, n // 6))
    return out


def _emit_foam(sc, fs, X, pal, dep):
    for p in fs.ink:
        sc.fill(X(p), pal["ink"], "foamkey", layer="key", depth=dep)
    for p in fs.foam:
        sc.fill(X(p), pal["foam"], "foam", depth=dep)
    lo = pal.get("foamlo") or mix(pal["foam"], pal["light"], 0.6)
    for g in fs.groups:
        for rr in g["ink"]:
            sc.multi([X(r) for r in rr], pal["ink"], "foamkey", layer="key", depth=dep)
        for rr in g["foam"]:
            sc.multi([X(r) for r in rr], pal["foam"], "foam", depth=dep)
        for rr in g["pale"]:
            sc.multi([X(r) for r in rr], lo, "foam", depth=dep)
        for r in g["cuts"]:
            sc.fill(X(r), pal["ink"], "foamkey", layer="key", depth=dep)
    for ink, p, hi in fs.seq:
        sc.fill(X(ink), pal["ink"], "foamkey", layer="key", depth=dep)
        if hi is None:
            sc.fill(X(p), pal["foam"], "foam", depth=dep)
        else:
            sc.fill(X(p), lo, "foam", depth=dep)
            sc.fill(X(hi), pal["foam"], "foam", depth=dep)
    for ink, hole in fs.holes:
        sc.fill(X(ink), pal["ink"], "foamkey", layer="key", depth=dep)
        sc.fill(X(hole), pal["deep"], "foam", depth=dep)
    if fs.drops:
        xy = X(np.array([d[0] for d in fs.drops]))
        r = np.array([d[1] for d in fs.drops]) * X.S
        sc.dots(xy, r, pal["foam"], "spray", depth=dep)


def swell_foam(rng, wv, st):
    """Spilling crest on a non-breaking swell: a lace of small claws."""
    fs = F.FoamSet()
    top = wv.top
    s = G.arclen(top)
    tn = G.lnormals(top)
    tt = G.tangents(top)
    th = np.arctan2(tt[:, 1], tt[:, 0])
    ic = np.argmax(top[:, 1])
    rim, minw = st["rim"], st["minw"]
    span = 0.25 + 0.4 * st["foam"]
    sel = np.where(np.abs(s - s[ic]) < span)[0]
    pos = s[sel[0]]
    while pos < s[sel[-1]]:
        i = np.searchsorted(s, pos)
        w = 0.035 * (1 - abs(pos - s[ic]) / span) + minw
        L = w * rng.uniform(2, 5)
        F.claw(rng, fs, top[i] + tn[i] * w * 0.3, th[i] - rng.uniform(0.2, 0.8), L, w,
               rng.uniform(1.0, 2.2), 1, 2, rim, minw, 1.0, st["chaos"])
        pos += L * rng.uniform(0.4, 0.9)
    return fs
