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


def pinch_bands(rng, x, ytop, crests, reach, total, n, chaos=0.4, rim=None, prof=None):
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
    Fixed draw count: 2 + BANDS_MAX * (9 + 2 * PINCH_MAX).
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
    ws = []
    for k in range(BANDS_MAX):
        base = rng.uniform(0.7, 1.3) * (1.5 if k % 2 == 0 else 1.0) * (0.6 if k == 0 else 1.0)
        nz = Noise1D(rng, 2, 1.5 / span, 1.0, 0.45 * (0.5 + chaos))         # 4 draws
        d0, d1, edge = rng.uniform(0.0, 0.3), rng.uniform(0.75, 1.5), 0.2
        ends = np.clip((dn - d0) / edge, 0, 1) * np.clip((d1 - dn) / edge, 0, 1) if k > 0 else np.ones(len(x))
        pin = np.ones(len(x))
        for _ in range(PINCH_MAX):
            xp, pw = rng.uniform(x[0], x[-1]), rng.uniform(0.05, 0.14) * span
            if k % 2 == 1:
                pin = pin * np.clip(np.abs(x - xp) / pw, 0, 1) ** 0.8
        ws.append(base * g * np.clip(1 + nz(x), 0.4, 1.6) * ends * pin)
    W = np.array(ws[:n])
    scale = (total - rim_) / max(float(W.sum(0).max()), 1e-9)
    out, f = [], np.full(len(x), rim_)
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


def band_color(pal, k, n, strong=True):
    """Darkest just under the crest, lighter down the slope; two-tone parity."""
    t = k / max(n - 1, 1)
    if strong:      # near swell / near rows
        if k % 2 == 0:
            return mix(pal["deep"], pal["ink"], 0.35 * (1 - t))
        return mix(pal["deep"], pal["light"], 0.3 + 0.3 * t)
    if k % 2 == 0:  # quiet (solo / foot-cover swell)
        return mix(pal["deep"], pal["mid"], 0.3 + 0.4 * t)
    return mix(pal["mid"], pal["light"], 0.2 + 0.3 * t)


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
    """A short fringe on one crest stretch (indices i0..i1 of `line`): a thin
    cap spilling to the travel side with 1-3 small hooked fingers, the
    existing swell_row cap vocabulary at a smaller size. Draw count is not
    fixed: give it a private generator."""
    sel = np.arange(i0, i1)
    if len(sel) < 6 or h < st["minw"] * 2:
        return 0.0
    t = (s[sel] - s[sel[0]]) / max(s[sel[-1]] - s[sel[0]], 1e-9)
    tf = t if dirn < 0 else 1 - t
    prof = h * np.sin(np.pi * np.clip(tf, 0, 1) ** 0.8) ** 0.7
    nz = Noise1D(rng, 5, 3.0 / max(s[sel[-1]] - s[sel[0]], 1e-3), 0.7, 0.5)
    prof = prof * np.clip(1 + nz(s[sel]), 0.2, 1.6)
    rim = st["rim"] * (1 - 0.5 * depth)
    P = line[sel]
    fs = F.FoamSet()
    fs.add(np.concatenate([P + up[sel] * rim * 0.3, (P - up[sel] * prof[:, None])[::-1]]),
           np.concatenate([P + up[sel] * rim * 1.3, (P - up[sel] * (prof[:, None] + rim))[::-1]]))
    tt = G.tangents(line)
    th = np.arctan2(tt[:, 1], tt[:, 0])
    for _ in range(int(rng.integers(1, 4))):
        q = rng.uniform(0.55, 1.0)
        j = sel[int((q if dirn < 0 else 1 - q) * (len(sel) - 1))]
        w = max(h * rng.uniform(0.6, 1.0), st["minw"] * 2)
        beta = rng.uniform(0.3, 0.9)
        hd, sense = (th[j] + np.pi - beta, 1.0) if dirn > 0 else (th[j] + beta, -1.0)
        F.claw(rng, fs, line[j] - up[j] * w * 0.3, hd, w * rng.uniform(2.5, 4.0), w,
               rng.uniform(1.2, 2.2), 1, 2, rim, st["minw"], sense, st["chaos"])
    emit_foam(sc, fs, ident, pal, depth)
    return float(np.trapezoid(prof, s[sel]))


def riders(sc, rng, top, crest_i, A, h_ref, col, edge_col, depth, w_edge, n_max=3):
    """1-3 small non-breaking swells on the slope of a near swell (canvas
    frame): low asymmetric bumps (height ~h_ref, about 6-10x as wide as
    tall) on the top curve, toward its lower end inside the frame, each with
    a lit crest and no foam. They break the single clean diagonal.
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
        xs = np.linspace(xc_ - hw, xc_ + hw, 60)
        yt = np.interp(xs, x, y) if x[-1] > x[0] else np.interp(xs, x[::-1], y[::-1])
        u = (xs - xs[0]) / (xs[-1] - xs[0])
        # asymmetric hump: crest at sk of its width
        bump = np.clip(np.where(u < sk, np.sin(0.5 * np.pi * u / sk), np.cos(0.5 * np.pi * (u - sk) / (1 - sk))), 0, 1) ** 1.6
        crest = np.stack([xs, yt + h * bump], 1)
        poly = np.concatenate([crest, np.stack([xs, yt - 0.002], 1)[::-1]])
        sc.fill(poly, col, "swell", depth=depth)
        m = (u > 0.05) & (u < 0.85)
        lit_edge(sc, crest[m], h * 0.18, w_edge, edge_col, depth, alpha=0.85)
        out.append(crest[int(sk * 59)])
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
    half = 0.5 * reach
    bands = pinch_bands(rng, x, y, [xc], reach, (0.9 if strong else 0.6) * H, n, st["chaos"], rim=rim * 1.5)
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
