"""Marks shared by the non-breaking water of sea=v2 (docs/SEA.md): the
pinching bands of near rows and swells, crest treatments (lit edge, broken
key line, fringe cluster, flecks) and the small waves riding a near swell.

Every function takes its own generator and draws a fixed number of values
whatever the geometry or the mark controls, so a caller can hand it a private
generator without anything else moving. Geometry is in the caller's frame
(canvas units for rows, the wave's local frame for swells, with X mapping it).
"""
import numpy as np
from . import geom as G
from . import foam as F
from .rng import Noise1D

BANDS_MAX = 6
PINCH_MAX = 2


def mix(a, b, t):
    return tuple(float(x * (1 - t) + y * t) for x, y in zip(a, b))


def pinch_bands(rng, x, ytop, crests, reach, total, n, chaos=0.4, rim=None, prof=None, along=None):
    """Bands under a graph surface y = ytop(x) that converge toward its
    crest(s): band k is the strip between ytop - f_k and ytop - f_{k+1},
    with f the running sum of the band widths. Each width
      w_k(x) = base_k * g(x) * noise_k(x) * ends_k(x) * pinch_k(x)
    where g = (0.2 + 0.8 * min(dist / reach, 1))^gamma grows from the crest
    over the whole `reach` (so the strips fan out down the slope instead of
    running parallel to it), or the caller's `prof` (rows pass their own
    smooth crest profile). Every band starts and ends partway along the
    surface (ends_k ramps to 0 over a fifth of the reach), so a band tapers
    out and its neighbours meet; light (odd) bands also pinch to zero at up
    to PINCH_MAX points. Widths are scaled so the stack reaches `total`
    below the surface at its widest.
    Swell mode (`along=(va, vb, conv)`): the bands run mostly along the
    swell's length over its visible span [va, vb] and converge gently
    toward several off-centre points `conv` (each band shifts them by its
    own jitter, so no two bands share an apex and no symmetric fan forms);
    the width floor is high (0.5) and each band's ends are placed along the
    length, not symmetric about a crest. Two more draws per band.
    Fixed draw count: 2 + BANDS_MAX * (9 + 2 * PINCH_MAX) (+ 2 * BANDS_MAX
    in swell mode).
    Returns [(polygon, k)] in the caller's frame."""
    x = np.asarray(x, float)
    ytop = np.asarray(ytop, float)
    crests = np.atleast_1d(np.asarray(crests, float))
    reach = np.broadcast_to(np.asarray(reach, float), x.shape)
    rim_ = total * rng.uniform(0.03, 0.07) if rim is None else rim + 0.0 * rng.uniform()
    span = max(float(x[-1] - x[0]), 1e-6)
    gam = rng.uniform(0.9, 1.3)
    dist = np.min(np.abs(x[:, None] - crests[None, :]), 1) if len(crests) else np.full(len(x), 1e9)
    dn = np.clip(dist / np.maximum(reach, 1e-6), 0, 1.6)
    g = (0.2 + 0.8 * np.clip(dn, 0, 1)) ** gam if prof is None else np.asarray(prof, float)
    ws, fulls = [], []
    for k in range(BANDS_MAX):
        base = rng.uniform(0.7, 1.3) * (1.5 if k % 2 == 0 else 1.0) * (0.6 if k == 0 else 1.0)
        nz = Noise1D(rng, 2, 1.5 / span, 1.0, 0.45 * (0.5 + chaos))         # 4 draws
        d0, d1, edge = rng.uniform(0.0, 0.3), rng.uniform(0.75, 1.5), 0.2
        ends = np.clip((dn - d0) / edge, 0, 1) * np.clip((d1 - dn) / edge, 0, 1) if k > 0 else np.ones(len(x))
        gk_ = g
        if along is not None:
            va, vb, conv = along
            L = max(vb - va, 1e-6)
            sp_ = L / max(len(conv), 1)
            jit, a0 = rng.uniform(-0.35, 0.35), rng.uniform(-0.25, 0.4)
            cj = np.asarray(conv, float) + jit * sp_
            # smooth dips (gaussian), smooth ends (smoothstep): a kink in a
            # band's width reads as a corner, a chevron or a wedge
            dip = np.max(np.exp(-((x[:, None] - cj[None, :]) / (0.45 * sp_)) ** 2), 1)
            gk_ = (1.0 - 0.35 * dip) ** gam
            t = (x - va) / L
            a1 = a0 + 0.55 + 0.6 * abs(jit) + 0.4 * (d1 - 0.75)
            ss = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
            ends = ss((t - a0) / 0.3) * ss((a1 - t) / 0.3) if k > 0 else np.ones(len(x))
        pin = np.ones(len(x))
        for _ in range(PINCH_MAX):
            xp, pw = rng.uniform(x[0], x[-1]), rng.uniform(0.05, 0.14) * span
            if k % 2 == 1:
                pin = pin * (np.clip(np.abs(x - xp) / pw, 0, 1) ** 0.8 if along is None
                             else 1 - np.exp(-(1.6 * (x - xp) / pw) ** 2))
        nzx = nz(x) * (0.5 if along is not None else 1.0)         # swell lanes: calmer widths
        full = base * gk_ * np.clip(1 + nzx, 0.4, 1.6)
        ws.append(full * ends * pin)
        fulls.append(full)
    W = np.array(ws[:n])
    scale = (total - rim_) / max(float(W.sum(0).max()), 1e-9)
    out, f = [], np.full(len(x), rim_)
    if along is not None:
        # swell mode: each band keeps its lane (lane centres from the full
        # widths, so a band that ends leaves a gap instead of shifting the
        # bands below), offset from a smoothed top so the lanes follow the
        # swell's run, not every bend of its outline
        from scipy.ndimage import gaussian_filter1d
        Wf = np.array(fulls[:n])
        sc_f = (total - rim_) / max(float(Wf.sum(0).max()), 1e-9)
        dx = max(float(np.median(np.diff(x))), 1e-9)
        ys_ = gaussian_filter1d(ytop, max(0.08 * (along[1] - along[0]) / dx, 1.0), mode="nearest")
        ys_ = np.minimum(ys_, ytop)
        c0 = np.full(len(x), rim_)
        for k in range(n):
            cm = c0 + 0.5 * Wf[k] * sc_f
            hw = 0.5 * W[k] * sc_f
            sel = np.where(hw > 1e-5)[0]
            for r in np.split(sel, np.where(np.diff(sel) > 1)[0] + 1) if len(sel) else []:
                if len(r) > 3:
                    P0 = np.stack([x[r], ys_[r] - (cm[r] - hw[r])], 1)
                    P1 = np.stack([x[r], ys_[r] - (cm[r] + hw[r])], 1)
                    out.append((np.concatenate([P0, P1[::-1]]), k))
            c0 = c0 + Wf[k] * sc_f
        return out
    for k in range(n):
        gk = f + W[k] * scale
        sel = np.where(gk - f > 1e-5)[0]
        for r in np.split(sel, np.where(np.diff(sel) > 1)[0] + 1) if len(sel) else []:
            if len(r) > 3:
                P0 = np.stack([x[r], ytop[r] - f[r]], 1)
                P1 = np.stack([x[r], ytop[r] - gk[r]], 1)
                out.append((np.concatenate([P0, P1[::-1]]), k))
        f = gk
    return out


def _dark(pal):
    """0 for mid-toned palettes, up to 1 for dark ones (deep luminance
    below 0.19: sumi, storm, night)."""
    c = pal["deep"]
    lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    return float(np.clip((0.19 - lum) / 0.04, 0, 1))


def band_color(pal, k, n, strong=True):
    """Darkest just under the crest, lighter down the slope; two-tone parity.
    In dark palettes the light bands are lifted so the two tones still read
    at thumbnail size."""
    t = k / max(n - 1, 1)
    dk = _dark(pal)
    if strong:      # near swell / near rows
        if k % 2 == 0:
            return mix(pal["deep"], pal["ink"], 0.35 * (1 - t))
        return mix(pal["deep"], pal["light"], 0.3 + 0.3 * t + 0.3 * dk)
    if k % 2 == 0:  # quiet (solo / foot-cover swell)
        return mix(pal["deep"], pal["mid"], 0.3 + 0.4 * t)
    return mix(pal["mid"], pal["light"], 0.2 + 0.3 * t + 0.3 * dk)


def lit_edge(sc, seg, below, w, col, depth, alpha=0.85, X=None):
    """A pale ribbon just under a crest segment, tapered at both ends."""
    if len(seg) < 4:
        return
    nrm = G.lnormals(seg)
    nrm = np.where(nrm[:, 1:2] > 0, -nrm, nrm)              # pointing down into the water
    c = seg + nrm * below
    t = np.linspace(0, 1, len(c))
    poly = G.ribbon(G.smooth(c, 2), w * G.taper(t, 0.3, 0.3))
    sc.fill(X(poly) if X is not None else poly, col, "contour", alpha=alpha, depth=depth)


def key_seg(sc, seg, w, col, depth, X=None):
    """A key-line piece on a crest: width swells toward its middle."""
    if len(seg) < 4:
        return
    t = np.linspace(0, 1, len(seg))
    poly = G.ribbon(seg, w * G.taper(t, 0.25, 0.35))
    sc.fill(X(poly) if X is not None else poly, col, "key", layer="key", depth=depth)


def flecks(sc, rng, pts, size, col, depth, n_max=2, p=0.5, X=None):
    """Up to n_max small white specks at the given candidate points.
    Fixed draw count: 4 * n_max. Returns the number drawn."""
    cnt = 0
    for _ in range(n_max):
        u, q, rx, ang = rng.uniform(), rng.uniform(), rng.uniform(0.6, 1.4), rng.uniform(-0.4, 0.4)
        if u > p or not len(pts):
            continue
        c = pts[min(int(q * len(pts)), len(pts) - 1)]
        e = G.ellipse(c, size * 1.8 * rx, size * rx, ang, 16)
        sc.fill(X(e) if X is not None else e, col, "foam", depth=depth)
        cnt += 1
    return cnt


def fringe(sc, rng, line, s, i0, i1, up, h, dirn, st, pal, depth, emit_foam, ident):
    """A small crest fringe on one crest stretch (indices i0..i1 of `line`):
    2-4 short hooked fingers spilling to the travel side, largest at the
    crest, smaller forward, each rooted in a low tapered mound on the crest
    so the foam grows from the water (foam.claw at small scale, no
    children). `h` is the finger width. Draw count is not fixed: give it a
    private generator. Returns the mound area (canvas units^2)."""
    sel = np.arange(i0, i1)
    if len(sel) < 6 or h < st["minw"] * 3:
        return 0.0
    rim = st["rim"] * (1 - 0.5 * depth)
    t = (s[sel] - s[sel[0]]) / max(s[sel[-1]] - s[sel[0]], 1e-9)
    tf = t if dirn > 0 else 1 - t                        # 0 at the back, 1 at the front
    mound = 0.45 * h * np.sin(np.pi * np.clip(tf, 0, 1)) ** 0.9
    below, rr = 0.6, rim
    if (sc.meta.get("params") or {}).get("fringe_root", 0):
        # fringe_root=1 (docs/SEA.md §14): the root tapers into the crest
        # line like the fingers do - thinner, its ends drawn out to nothing
        # (sin^2.5), and it lies on the line (only a sliver below it, under
        # the rim), so no solid white wedge hangs at the fringe's base.
        # Shape only: no draws.
        mound = 0.3 * h * np.sin(np.pi * np.clip(tf, 0, 1)) ** 2.5
        below = 0.1
        rr = rim * np.sin(np.pi * np.clip(tf, 0, 1))[:, None] ** 1.2     # the ink tapers with it: no blunt band ends
    P = line[sel]
    fs = F.FoamSet()
    fs.add(np.concatenate([P + up[sel] * mound[:, None], (P - up[sel] * mound[:, None] * below)[::-1]]),
           np.concatenate([P + up[sel] * (mound[:, None] + rr), (P - up[sel] * (mound[:, None] * below + rr))[::-1]]))
    tt = G.tangents(line)
    th = np.arctan2(tt[:, 1], tt[:, 0])
    n = int(rng.integers(2, 5))
    for q in range(n):
        f = 0.35 + 0.55 * (q + rng.uniform(0.2, 0.8)) / n        # from the crest forward
        j = sel[int(np.clip(f if dirn > 0 else 1 - f, 0, 1) * (len(sel) - 1))]
        w = h * (1.0 - 0.45 * q / max(n - 1, 1)) * rng.uniform(0.8, 1.1)
        if w < st["minw"] * 3:
            continue
        lift = rng.uniform(0.6, 1.1)
        # forward and down over the crest, curling back under (a hook)
        hd, sense = (th[j] + lift, -1.0) if dirn > 0 else (th[j] + np.pi - lift, 1.0)
        F.claw(rng, fs, line[j] + up[j] * w * 0.2, hd, w * rng.uniform(2.2, 3.2), w,
               rng.uniform(1.6, 2.6), 1, 1, rim, st["minw"], sense, st["chaos"])
    emit_foam(sc, fs, ident, pal, depth)
    return float(np.trapezoid(mound * 1.6, s[sel]))


def _simple(ring):
    """A ring as one simple polygon: unchanged when valid; else (the
    sheared lower edge crossing itself on a tight curve) the outline of the
    largest piece of its repair, so no white ever carries a hole."""
    from shapely.geometry import Polygon
    from shapely import make_valid
    P = Polygon(ring)
    if P.is_valid:
        return ring
    g = make_valid(P)
    polys = [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and q.area > 0]
    if not polys:
        return None
    return np.asarray(max(polys, key=lambda q: q.area).exterior.coords)[:-1]


def crest_break(sc, rng, line, i0, i1, up, h, dirn, st, pal, depth, lift=1.0, tear=True, drops=0, wmul=None):
    """The crest breaking (docs/TURBULENT.md §16): white lying along one
    crest stretch (indices i0..i1 of `line`, the row's line; the stretch
    starts at or just behind the crest and runs down the front, dirn), part
    of the crest, not an object on it. One simple polygon: its top edge is
    the row line itself (slightly crowned by `lift`), so the line runs into
    the white; its lower edge spills down the front face in uneven tongues,
    thickest toward the front. Ink only along that lower edge, open at
    both ends (no closed outline, no cuts, no holes). With `tear`, its
    upwind end tears into 2-4 short dashes trailing along the back slope,
    and `drops` droplets fly downwind off the front. `h` is the band's
    greatest depth; `wmul` (one value per index i0..i1) scales it along the
    stretch (a long run: heaviest at the break, thinning to its ends).
    Private generator; draws not fixed. Returns the white area (canvas
    units^2)."""
    sel = np.arange(i0, i1)
    if len(sel) < 6 or h < st["minw"] * 2:
        return 0.0
    P, U = line[sel], up[sel]
    s = G.arclen(P)
    L = max(s[-1], 1e-9)
    t = s / L
    tf = t if dirn > 0 else 1 - t                         # 0 upwind (back), 1 downwind (front)
    # thickness: from a thin start at the crest the mass grows down the
    # front, a short rounded end; the lower edge in 2-5 uneven tongues
    env = G.taper(tf, rng.uniform(0.3, 0.5), rng.uniform(0.1, 0.2), 1.2, 0.6)
    nt = rng.uniform(1.5, 2.5) + 2.5 * min(L / (12 * h), 1.0)
    p1, p2 = rng.uniform(0, 2 * np.pi, 2)
    tongue = np.abs(np.sin(np.pi * nt * tf + p1)) ** 1.5
    rag = 0.6 + 0.55 * tongue + 0.08 * np.sin(np.pi * rng.uniform(7, 11) * tf + p2)
    thick = h * env * rag
    if wmul is not None:
        thick = thick * np.asarray(wmul, float)
    # the crest tipping over: the top lifts off the line toward the front
    fr = np.clip((tf - 0.45) / 0.45, 0, 1)
    crown = h * lift * (0.12 * env ** 0.8 + 0.12 * fr * fr * (3 - 2 * fr) * env ** 0.5)
    top = P + U * crown[:, None]
    # foam sliding down a moving face: the tongues lean downwind
    T = G.tangents(P) * (1.0 if dirn > 0 else -1.0)
    low = P - U * thick[:, None] + T * (0.4 * thick)[:, None]
    body = np.concatenate([top, low[::-1]])
    body = _simple(body)
    if body is None:
        return 0.0
    sc.fill(body, pal["foam"], "foam", depth=depth)
    # ink: the lower (leading) edge only, a one-sided stroke tapering at both ends
    wi = st["rim"] * (1 - 0.5 * depth) * 1.3 * np.clip(env / 0.35, 0, 1) ** 0.8
    if wi.max() > st["minw"] * 0.5:
        sc.fill(G.one_sided(G.smooth(low, 1), wi, -U), pal["ink"], "foamkey", layer="key", depth=depth)
    area = float(np.trapezoid(thick + crown, s))
    if tear:
        # the trailing (upwind) end torn into short dashes along the back slope
        n = len(line)
        step = -1 if dirn > 0 else 1                      # index direction upwind
        jb = sel[0] if dirn > 0 else sel[-1]
        ds = float(np.mean(G.seglen(P))) if len(P) > 1 else 1e-3
        for q in range(int(rng.integers(2, 5))):
            a0 = L * rng.uniform(-0.05, 0.25) + q * L * rng.uniform(0.05, 0.12)   # start, upwind of the band's back
            ls = L * rng.uniform(0.12, 0.3) * (1 - 0.15 * q)
            ja = jb + step * int(round(a0 / ds)) + int(round(L * 0.3 * (dirn > 0) * 0 / ds))
            jz = ja + step * max(int(round(ls / ds)), 4)
            idx = np.arange(ja, jz, step)
            idx = idx[(idx >= 0) & (idx < n)]
            if len(idx) < 4:
                continue
            u = np.linspace(0, 1, len(idx))
            off = h * (0.1 + 0.35 * u + 0.15 * q) * rng.uniform(0.7, 1.2)
            cpts = line[idx] - up[idx] * off[:, None]
            w = h * rng.uniform(0.16, 0.3) * (1 - 0.15 * q) * G.taper(u, 0.1, 0.7, 0.6, 1.2)
            if w.max() < st["minw"]:
                continue
            sc.fill(G.ribbon(cpts, w), pal["foam"], "foam", depth=depth)
            area += float(np.trapezoid(w, u * ls))
    if drops:
        tt = G.tangents(line)
        jf = sel[-1] if dirn > 0 else sel[0]
        jc = sel[int(0.4 * (len(sel) - 1))] if dirn > 0 else sel[int(0.6 * (len(sel) - 1))]
        c0 = line[jc] + up[jc] * h * 0.5
        tj = tt[jf] * np.sign(dirn)
        for q in range(drops):
            f = (q + rng.uniform(0.2, 0.8)) / drops
            c = c0 + tj * L * 0.7 * f + up[jc] * h * (0.8 * f - 0.6 * f * f + rng.normal(0, 0.15))
            r_ = h * 0.13 * (1 - 0.5 * f) * rng.uniform(0.6, 1.2)
            if r_ > st["minw"] * 0.5:
                sc.fill(G.ellipse(c, r_ * 1.5, r_, float(np.arctan2(tj[1], tj[0])), 10), pal["foam"], "foam", depth=depth)
    return area


def riders(sc, rng, top, crest_i, A, h_ref, col, edge_col, depth, w_edge, n_max=3):
    """1-3 small non-breaking swells riding a near swell (canvas frame):
    each a small lit crest band on the swell's surface, a little below its
    top edge (low asymmetric ridge, height ~h_ref, about 6-10x as wide as
    tall, a lit band under it and a darker sliver above), no foam. Skipped
    when it would leave the frame.
    Fixed draw count: 1 + 5 * n_max. Returns the bumps' crest points."""
    n = int(rng.integers(1, n_max + 1))
    top = np.asarray(top, float)
    x, y = top[:, 0], top[:, 1]
    yc = y[crest_i]
    # the slope on the side that stays longest inside the frame
    sides = []
    for idx in (np.arange(crest_i, -1, -1), np.arange(crest_i, len(top))):
        vis = idx[(x[idx] > 0.02) & (x[idx] < A - 0.02) & (y[idx] < 0.98) & (y[idx] > 0.0)]
        sides.append(vis)
    side = max(sides, key=len)
    out = []
    for k in range(n_max):
        f, hw, hh, sk, ph = (rng.uniform(0.2, 0.8), rng.uniform(0.035, 0.07), rng.uniform(0.6, 1.2),
                             rng.uniform(0.25, 0.45), rng.uniform())
        if k >= n or len(side) < 20:
            continue
        # spread along the slope: one per slot, jittered inside it
        j = side[int(np.clip((k + f) / n, 0.05, 0.95) * (len(side) - 1))]
        xc_, h = x[j], h_ref * hh
        if yc - y[j] < 2 * h:               # too close to the swell's own crest
            continue
        # on the swell's surface, below its top edge (not on the outline):
        # a small ridge with a lit band under it, tapered at both ends
        off = h * (2.0 + 2.5 * ph)
        xs = np.linspace(xc_ - hw, xc_ + hw, 60)
        yt = np.interp(xs, x, y) if x[-1] > x[0] else np.interp(xs, x[::-1], y[::-1])
        u = (xs - xs[0]) / (xs[-1] - xs[0])
        # asymmetric hump: crest at sk of its width
        bump = np.clip(np.where(u < sk, np.sin(0.5 * np.pi * u / sk), np.cos(0.5 * np.pi * (u - sk) / (1 - sk))), 0, 1) ** 1.6
        ridge = np.stack([xs, yt - off + h * bump], 1)
        if (ridge[:, 1] < 0.0).any() or (ridge[:, 0] < 0).any() or (ridge[:, 0] > A).any():
            continue
        # an open shape, not a lens: the lit band tapers to a point at the
        # steep (front) end and dissolves along the long back slope (a
        # gradient to alpha 0, no closed outline); the darker back sits over
        # the crest and the front only (rim on one side)
        th_ = (0.35 * h + w_edge) * np.clip(bump, 0, 1) ** 0.5 * np.clip(u / 0.15, 0, 1) ** 0.8
        lit = np.concatenate([ridge, (ridge - [0, 1] * th_[:, None])[::-1]])
        x_c, x_b = float(xs[int(sk * 59)]), float(xs[-1])
        sc.grad(lit, (x_c, 0), (x_b, 0), [(0, edge_col, 0.9), (0.55, edge_col, 0.5), (1, edge_col, 0.0)],
                "contour", depth=depth)
        fr_ = u <= min(sk + 0.15, 1.0)
        bt = 0.25 * th_[fr_] * np.clip((sk + 0.15 - u[fr_]) / 0.15, 0, 1) ** 0.7
        back = np.concatenate([ridge[fr_] + [0, 1] * bt[:, None], ridge[fr_][::-1]])
        sc.fill(back, col, "band", alpha=0.8, depth=depth)
        out.append(ridge[int(sk * 59)])
    return out


def swell_marks(sc, X, clip, wv, pal, st, rng, dep, strong, stripe, lw, rim):
    """sea=v2 marks on a non-breaking swell (waveart swell_bands 4 quiet, 5
    strong), in the wave's local frame: pinching bands converging toward the
    crest (darkest under it), a broken lit edge and a broken key line along
    the crest, and on the strong (near) swell up to two flecks.
    Fixed draw count from `rng` (a private generator)."""
    top = np.asarray(wv.top, float)
    o = np.argsort(top[:, 0])
    x, y = top[o, 0], top[o, 1]
    keep = np.concatenate([[True], np.diff(x) > 1e-9])
    x, y = x[keep], y[keep]
    ic = int(np.argmax(y))
    xc, H = float(x[ic]), max(float(y[ic]), 0.2)
    n = int(rng.integers(4, 7)) if strong else int(rng.integers(2, 4))
    # converge over the part of the slope that is in frame (a near swell is
    # often many frame widths long, its crest near an edge)
    P = X(np.stack([x, y], 1))
    vis = (P[:, 0] >= 0) & (P[:, 0] <= sc.aspect) & (P[:, 1] >= 0) & (P[:, 1] <= 1)
    reach = max(float(np.abs(x[vis] - xc).max()) if vis.any() else 0.0, 0.3 * (x[-1] - x[0]) / 3, 0.2)
    # several off-centre convergence points along the visible span (one
    # apex at the crest reads as a road in perspective)
    va_, vb_ = (float(x[vis].min()), float(x[vis].max())) if vis.sum() > 4 else (float(x[0]), float(x[-1]))
    nconv = 2 + int(rng.uniform() < 0.5)
    cu = rng.uniform(0.2, 0.8, 3)                           # fixed draw count
    conv = [va_ + (vb_ - va_) * (i + cu[i]) / nconv for i in range(nconv)]
    bands = pinch_bands(rng, x, y, [xc], reach, (0.9 if strong else 0.6) * H, n, st["chaos"], rim=rim * 1.5,
                        along=(va_, vb_, conv))
    for poly, k in bands:
        col = band_color(pal, k, n, strong)
        for q in clip(poly):
            sc.fill(X(q), col, "band", alpha=0.92 if strong else 0.6, depth=dep)
    # crest edge: 2-3 lit pieces and 1-2 key pieces along the part of the
    # top that is in frame (a corner swell's crest is often outside it)
    edge = mix(pal["pale"], pal["light"], 0.3)
    vx = x[vis] if vis.sum() > 4 else x
    va, vb = float(vx.min()), float(vx.max())
    reach = 0.5 * (vb - va)
    mid_ = 0.5 * (va + vb)
    for j in range(3):
        c, L, w = rng.uniform(-0.9, 0.9), rng.uniform(0.25, 0.55), rng.uniform(0.7, 1.3)
        if j >= (3 if strong else 2):
            continue
        m = (np.abs(x - (mid_ + c * reach)) < 0.5 * L * reach)
        if m.sum() > 4:
            seg = np.stack([x[m], y[m]], 1)
            nrm = G.lnormals(seg)
            nrm = np.where(nrm[:, 1:2] > 0, -nrm, nrm)
            t = np.linspace(0, 1, m.sum())
            poly = G.ribbon(G.smooth(seg + nrm * rim * 1.4, 2), stripe * (4.0 if strong else 2.4) * w * G.taper(t, 0.3, 0.3))
            for q in clip(poly):
                sc.fill(X(q), edge, "contour", alpha=0.85 if strong else 0.6, depth=dep)
    for j in range(2):
        c, L, w = rng.uniform(-1, 1), rng.uniform(0.15, 0.4), rng.uniform(0.6, 1.1)
        if not strong and j > 0:
            continue
        m = (np.abs(x - (mid_ + c * reach)) < 0.5 * L * reach)
        if m.sum() > 4:
            seg = np.stack([x[m], y[m]], 1)
            t = np.linspace(0, 1, m.sum())
            sc.fill(X(G.ribbon(seg, lw * w * G.taper(t, 0.25, 0.35))), pal["ink"], "key", layer="key", depth=dep)
    pts = np.stack([x, y - rim * 3], 1)[np.abs(x - xc) < reach]
    flecks(sc, rng, pts, stripe * 1.3, pal["foam"], dep, n_max=2, p=0.4 if strong else 0.0, X=X)
