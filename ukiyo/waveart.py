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


def chart_bands(rng, wv, chaos=0.4, cap=0.8, bulge=0.1):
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
    """
    ch = wv.chart(bulge)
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
    W = []
    for base, nz, pinch, a, b, _ in slots[:K]:
        w = base * np.clip(1 + nz(uu), 0.15, 2.2)
        if pinch:
            w = w * (1 - np.clip(np.minimum((uu - a) / 0.08, (b - uu) / 0.08), 0, 1))
        W.append(w)
    W = np.array(W)
    cum = np.vstack([np.zeros(len(u)), np.cumsum(W, 0)])
    v0 = np.clip(rim / np.maximum(d, 1e-9), 0, 0.3)
    V = v0 + (1 - v0) * cum / np.maximum(cum[-1], 1e-12)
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
        ii = np.where(sel)[0]
        for r in np.split(ii, np.where(np.diff(ii) > 1)[0] + 1):
            if len(r) > 3:
                P0 = ch.at(idx[r], vm[r] - h[r])
                P1 = ch.at(idx[r], vm[r] + h[r])
                out.append((np.concatenate([P0, P1[::-1]]), k, slots[k][5]))
    return out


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
        bands = chart_bands(brng, wv, st["chaos"])
        kmax = max(k for _, k, _ in bands) if bands else 1
        for poly, k, edge in bands:
            col = _band_color(pal, k, kmax)
            a = nbands * (0.8 if st.get("riding") else 1.0)
            for q in clip(poly):
                sc.fill(X(q), col, "band", alpha=a, depth=dep)
            if k % 2 == 1 and edge:
                n2 = len(poly) // 2
                ew = lw * 0.5 * G.taper(np.linspace(0, 1, n2), 0.15, 0.15) * nbands
                for q in clip(G.ribbon(poly[:n2], ew)):
                    sc.fill(X(q), pal["ink"], "contour", layer="key", depth=dep)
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
    s, D, nb = wv.top_depth()
    top = wv.top
    tn = G.lnormals(top)
    Sig = s[-1]
    s_c = s[nb - 1]
    # ------------------------------------------------------------ face bokashi
    if wv.lip is not None and not st.get("flat_body"):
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

        place = _chart_place(wv) if chart_on and st.get("chart_engraving", 1) else None
        fam = stroke_family(rng, top, tn, lambda sel: D[sel], n1, (0.07, 0.95), s, sa_fn, sb_fn,
                            stripe, st["chaos"], place=place)
        for c, w in fam:
            r = rng.uniform()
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
        fam2 = stroke_family(
            rng, inner, inn, lambda sel: np.full(sel.sum(), thick_face), n2, (0.06, 0.95), si,
            lambda r, f: s_face0 + r.uniform(0.02, 0.1) if r.uniform() < 0.5 else r.uniform(s_face0, s_tr * 0.9),
            lambda r, f: min(s_tr + r.uniform(0.0, 0.6), si[-1]), stripe * 0.8, st["chaos"], 0.0)
        for c, w in fam2:
            if rng.uniform() < 0.18 * st["foam"] + 0.05:  # foam trails on the face
                for a, b in _dashes(rng, len(c)):
                    seg = c[a:b]
                    if len(seg) > 3:
                        ww = w[a:b] * 0 + stripe * rng.uniform(0.8, 1.6)
                        ww = ww * G.taper(np.linspace(0, 1, len(seg)), 0.2, 0.4)
                        sc.fill(X(G.ribbon(seg, ww)), pal["foam"], "foam", depth=dep)
            else:
                for q in clip(G.ribbon(c, w)):
                    sc.fill(X(q), pal["light"], "contour", alpha=0.85, depth=dep)
    # ------------------------------------------------------------ key lines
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


def _chart_place(wv, cap=0.8, bulge=0.1):
    """Engraving placement in the cross-section chart: depth fraction f is
    used directly as v, so the lines fan from the back over the crest and
    meet in the lip tip like the chart bands. Widths fade where the water is
    deeper than `cap` from both surfaces and below the chart base. No
    random draws."""
    ch = wv.chart(bulge)

    def place(ii, f):
        f = np.clip(f, 0.0, 1.0)
        fade = np.clip((ch.u[ii] - ch.u0) / max(0.04 * (1 - ch.u0), 1e-9), 0, 1)
        room = np.clip((cap - ch.depth(ii, f)) / (0.3 * cap), 0, 1) ** 0.7
        return ch.at(ii, f), room * fade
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
