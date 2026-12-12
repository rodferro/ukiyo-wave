"""Foam as a carved, multi-scale structure attached to the wave geometry.

Breaking-lip foam uses the *crown* model (`lip_crown`, default), which derives
placement, size and orientation from the lip's local geometry:

  frame    : tangent, normal, curvature, thickness and a breaking-activity
             field (how far the lip has turned past horizontal, and its bend)
  cap      : one continuous sheet on the outer lip surface, deeper where the
             lip is active, with a gently scalloped inner edge
  talons   : hooked fingers rooted inside the cap (so cap and finger are one
             mass), ranked major / medium / minor by activity, with gaps for
             negative space; curvature inherited from the lip, lean by rank;
             combs of secondary and tertiary talons on their convex edges
  spray    : streams and elongated drops launched from talon tips along the
             lip's motion; the dot field is concentrated along those streams
  impact   : churned foam mass where the plunging lip meets the trough

`foam_model` selects alternatives for comparison: "peel" (fingers hug the
lip), "free" (random lean and hook) and "v1" (the previous band + grooves +
fronds model, `lip_foam_v1`). Features are appended with '+':
"+merge" (cap and fingers carved as one mass, see carve.py), "+impact"
(lobed landing splash, `impact_splash`), "+collide" (hook-overlap
resolution), "+cluster" (clustered hierarchy with open bays), "+lod"
(scale-aware simplification). "carved" = crown with all five, the default
set in compose.style_dict. See docs/FOAM.md.

All shapes are produced in the wave's local frame. Each foam piece is drawn
twice: first enlarged in ink (key block), later in foam colour, so the key
line is a rim that thins with the shape and overlaps merge cleanly.
"""
import numpy as np
from . import geom as G
from .rng import Noise1D


class FoamSet:
    def __init__(self):
        self.ink = []      # polygons drawn in key ink (below)
        self.foam = []     # polygons drawn in foam colour (above)
        self.holes = []    # (ink_poly, hole_poly) blue windows (drawn last)
        self.drops = []    # (xy, r)
        self.tips = []     # (point, heading, width)
        self.seq = []      # (ink_poly, foam_poly) drawn one after another so
                           # overlapping fingers keep their carved outlines
        self.groups = []   # merged carved masses (see carve_group), drawn
                           # after the bulk foam and before `seq`

    def add(self, poly, ink_poly=None):
        self.foam.append(poly)
        if ink_poly is not None:
            self.ink.append(ink_poly)

    def add_seq(self, poly, ink_poly, hi=None):
        # hi: optional highlight polygon drawn in foam white over a pale-blue
        # base (two-tone foam); without it the piece is plain foam colour
        self.seq.append((ink_poly, poly, hi))


def claw(rng, fs, base, heading, L, width, curl, depth, maxdepth, rim, minw,
         sense=1.0, chaos=0.4):
    n = max(10, int(L / 0.0035))
    eps = rng.uniform(0.15, 0.6)
    pw = rng.uniform(1.2, 2.4)
    norm = eps + 1 / (pw + 1)
    nz = Noise1D(rng, 3, 2.0, 1.0, 0.25 * chaos)
    kap = lambda u: sense * curl / L * (eps + u ** pw) / norm * (1 + nz(u))
    c, th = G.spiral(base, heading, L, kap, n)
    u = np.linspace(0, 1, n)
    bul = rng.uniform(0.0, 0.5)
    wp = width * (1 - u) ** rng.uniform(0.7, 1.2) * (1 + bul * np.exp(-((u - 0.22) / 0.15) ** 2))
    wp = wp * (0.55 + 0.45 * np.clip(u / 0.12, 0, 1) ** 0.5)       # rounded root
    nrm = G.lnormals(c)
    fade = np.clip((u - 0.04) / 0.22, 0, 1) ** 1.5                   # rim emerges from the mass
    fs.add_seq(G.ribbon(c, wp, nrm), G.ribbon(c, wp + 2 * rim * fade * (1 - u) ** 0.6, nrm))
    fs.tips.append((c[-1], th[-1], width, depth))
    if depth >= maxdepth:
        return
    # children from the convex (outer) side
    outer = -nrm * sense
    nch = rng.poisson(0.6 + 0.6 * (maxdepth - depth))
    for _ in range(nch):
        t = rng.uniform(0.15, 0.6)
        i = int(t * (n - 1))
        cw = wp[i] * rng.uniform(0.45, 0.75)
        if cw < 5 * minw:
            continue
        b = c[i] + outer[i] * wp[i] * 0.1
        hd = th[i] - sense * rng.uniform(0.25, 1.0)
        cl = L * (1 - t) * rng.uniform(0.35, 0.7)
        claw(rng, fs, b, hd, cl, cw, curl * rng.uniform(0.7, 1.3), depth + 1, maxdepth,
             rim * 0.85, minw, sense, chaos)
    # occasional fork at the tip: two talons diverging
    if rng.uniform() < 0.3 and depth < maxdepth:
        i = int(rng.uniform(0.6, 0.8) * (n - 1))
        cw = wp[i] * 0.8
        if cw > 3 * minw:
            hd = th[i] - sense * rng.uniform(0.3, 0.7)
            claw(rng, fs, c[i], hd, L * rng.uniform(0.25, 0.45), cw, curl * 0.8,
                 depth + 1, maxdepth, rim * 0.85, minw, sense, chaos)


def frond(rng, fs, base, heading, L, width, rim, minw, sense=1.0, level=0, maxlevel=2, chaos=0.4):
    """Print-style foam lobe: a stalk whose convex edge carries a row of short,
    tightly hooked fingers, which may carry smaller fingers in turn.

    Differs from `claw` in proportion and rhythm rather than kind: fingers
    are short (2-3 widths), hook through 150-240 degrees so that a closed
    pocket of the colour beneath shows inside the curl, sit side by side at
    regular spacing along the parent, and are two-tone: a pale-blue base
    with a white highlight shifted to the convex edge and the tip.
    """
    n = max(12, int(L / 0.003))
    if level == 0:
        turn = rng.uniform(1.0, 2.0)
    else:
        turn = rng.uniform(2.6, 4.2)
    pw = rng.uniform(1.6, 3.0)
    eps = rng.uniform(0.1, 0.35)
    norm = eps + 1 / (pw + 1)
    nz = Noise1D(rng, 2, 1.5, 1.0, 0.12 * chaos)
    kap = lambda u: sense * turn / L * (eps + u ** pw) / norm * (1 + nz(u))
    c, th = G.spiral(base, heading, L, kap, n)
    u = np.linspace(0, 1, n)
    belly = 0.25 + 0.2 * (level == 0)
    wp = width * (1 - u) ** rng.uniform(0.75, 1.0) * (1 + belly * np.exp(-((u - 0.3) / 0.2) ** 2))
    wp = wp * (0.6 + 0.4 * np.clip(u / 0.1, 0, 1) ** 0.5)
    nrm = G.lnormals(c)
    outer = -nrm * sense
    fade = np.clip((u - 0.03) / 0.18, 0, 1) ** 1.3 if level > 0 else np.ones(n)
    ink = G.ribbon(c, wp + 2 * rim * fade * (1 - u) ** 0.4, nrm)
    body = G.ribbon(c, wp, nrm)
    hon = np.clip((u - 0.12) / 0.25, 0, 1)
    hi_c = c + outer * (wp * 0.18)[:, None]
    hi = G.ribbon(hi_c, wp * 0.8 * hon + 1e-6, nrm)
    fs.add_seq(body, ink, hi)
    fs.tips.append((c[-1], th[-1], width, level))
    if level >= maxlevel:
        return
    # a regular row of fingers along the convex edge, growing toward the tip
    t = rng.uniform(0.04, 0.12) if level == 0 else rng.uniform(0.12, 0.25)
    while t < 0.9:
        i = int(t * (n - 1))
        cw = wp[i] * (rng.uniform(0.5, 0.68) if level == 0 else rng.uniform(0.42, 0.58))
        if cw < 4 * minw:
            break
        b = c[i] + outer[i] * wp[i] * 0.55
        hd = th[i] - sense * rng.uniform(0.55, 1.15)
        fl = cw * rng.uniform(1.9, 2.7)
        frond(rng, fs, b, hd, fl, cw, rim * 0.85, minw, sense, level + 1, maxlevel, chaos)
        t += cw * rng.uniform(1.5, 2.1) / L


def spray_field(rng, fs, wv, st):
    """Print-style spray: an even scatter of white dots around the falling lip.

    Candidates are drawn in a box around the crest and accepted with a
    density that decays with distance from the lip (exponential, scale
    `lam`) and is stronger in front of and below the lip, where spray falls.
    A Poisson-disk rule (minimum spacing proportional to the dot radii)
    makes the scatter even rather than clumped. Radii come from three sizes
    weighted toward small. Dots lie over sky and body alike, as gofun dots
    printed on top of the blues.
    """
    amount = st.get("dots", 0.0)
    if amount <= 0 or wv.lip is None:
        return
    from scipy.spatial import cKDTree
    top = wv.top
    s, D, nb = wv.top_depth()
    lip = top[nb - 1:]
    tree = cKDTree(G.resample(lip, n=400) if len(lip) > 3 else lip)
    tip = lip[-1]
    crest = top[nb - 1]
    x0, x1 = min(tip[0], crest[0]) - 0.75, max(tip[0], crest[0]) + 0.35
    y0, y1 = -0.02, crest[1] + 0.45
    lam = 0.09 + 0.08 * st["energy"]
    rbase = st["rim"] * 1.6
    sizes = np.array([1.0, 1.6, 2.5]) * rbase
    probs = np.array([0.6, 0.3, 0.1])
    ncand = int(6000 * amount)
    P = np.column_stack([rng.uniform(x0, x1, ncand), rng.uniform(y0, y1, ncand)])
    d, _ = tree.query(P)
    # falling side: in front of the crest (travel is toward -x in local
    # coordinates) and below the crest height
    front = np.clip((crest[0] - P[:, 0]) / 0.3, 0, 1)
    below = np.clip((crest[1] + 0.1 - P[:, 1]) / 0.4, 0, 1)
    # the hollow: in front of the face, behind the lip tip, under the lip
    hollow = (P[:, 0] > tip[0]) & (P[:, 0] < crest[0]) & (P[:, 1] < crest[1]) & (P[:, 1] > 0.05)
    above_sea = np.clip(P[:, 1] / 0.12, 0, 1)
    dens = np.exp(-d / lam) * (0.06 + 0.94 * front * below) * above_sea
    dens = np.where(hollow, np.maximum(dens, 0.35 * np.exp(-d / (2.5 * lam))), dens)
    keep = rng.uniform(size=ncand) < dens * (0.35 + 0.65 * amount)
    P = P[keep]
    R = rng.choice(sizes, size=len(P), p=probs) * rng.uniform(0.8, 1.15, len(P))
    # Poisson-disk thinning on a hash grid
    cell = sizes.max() * 4
    grid = {}
    acc = []
    for p, r in zip(P, R):
        gx, gy = int(p[0] // cell), int(p[1] // cell)
        ok = True
        for ix in (gx - 1, gx, gx + 1):
            for iy in (gy - 1, gy, gy + 1):
                for q, rq in grid.get((ix, iy), ()):
                    if (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 < (2.6 * (r + rq)) ** 2:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            grid.setdefault((gx, gy), []).append((p, r))
            acc.append((p, r))
    fs.drops.extend(acc)


def droplets(rng, fs, p0, heading, r0, speed, n, g=1.6, rmin=0.0, rmax=0.011):
    r0 = min(r0, rmax)
    v = np.array([np.cos(heading), np.sin(heading)]) * speed
    t = rng.uniform(0.04, 0.1)
    r = r0
    for _ in range(n):
        pos = p0 + v * t + 0.5 * np.array([0, -g]) * t * t
        if r < rmin:
            break
        fs.drops.append((pos, r * rng.uniform(0.7, 1.1)))
        t *= rng.uniform(1.25, 1.7)
        r *= rng.uniform(0.6, 0.85)


def blob(rng, c, r, ang=0.0, elong=1.0, rough=0.15, n=40):
    k = np.arange(2, 7)
    a = rng.normal(0, 1, 5) * rough / k ** 0.9
    ph = rng.uniform(0, 2 * np.pi, 5)
    wob = lambda t: (a[None] * np.sin(k[None] * t[:, None] + ph[None])).sum(1)
    return G.ellipse(c, r * elong, r, ang, n, wob)


def lip_foam_v1(rng, wv, st):
    """Foam for a breaking wave in local coords. st: style dict with
    rim, minw, foam (complexity 0..1), intricacy, chaos, energy."""
    fs = FoamSet()
    top = wv.top
    s, D, nb = wv.top_depth()
    tn = G.lnormals(top)          # points into the water
    tt = G.tangents(top)
    th = np.arctan2(tt[:, 1], tt[:, 0])
    Sig = s[-1]
    s_c = s[nb - 1]               # crest
    lipL = Sig - s_c
    fx, inten, chaos = st["foam"], st["energy"], st["chaos"]
    rim, minw = st["rim"], st["minw"]
    # --------------------------------------------------------------- band
    s0 = s_c - rng.uniform(0.15, 0.45) * (0.6 + inten)
    u = np.clip((s - s_c) / lipL, -1, 1)
    frac = np.where(u < 0, 0.0, 0.3 + 0.22 * fx) + 0.5 * np.clip((u - 0.8) / 0.2, 0, 1) ** 1.5
    frac = np.minimum(frac, 1.0)
    dmax = wv.p["thick"]
    back_ramp = np.clip((s - s0) / max(s_c - s0, 1e-3), 0, 1) ** 1.5
    d = np.where(u < 0, back_ramp * dmax * (0.25 + 0.2 * fx), np.minimum(frac * np.maximum(D, 0), dmax))
    d = np.maximum(d, 0)
    d = np.convolve(np.pad(d, 15, mode="edge"), np.ones(31) / 31, mode="valid")
    sel = s >= s0
    ss = s[sel]
    # inner edge: smooth low-frequency undulation (the carving comes from grooves)
    ne = Noise1D(rng, 4, 2.5, 1.3, 0.45)
    m = np.clip(0.8 + ne(ss), 0.35, 1.1)
    dd = d[sel] * m
    P = top[sel]
    N = tn[sel]
    band = np.concatenate([P - N * rim * 0.2, (P + N * dd[:, None])[::-1]])
    band_ink = np.concatenate([P - N * rim * 1.2, (P + N * (dd[:, None] + rim * 0.6))[::-1]])
    fs.add(band, band_ink)
    # grooves: flow-aligned blue channels cut from the water side into the
    # foam, tapering towards the lip tip -> foam fingers pointing backwards
    ths = th[sel]
    ngro = int(rng.poisson(lipL * (6 + 12 * fx) * (0.6 + st["intricacy"])))
    for _ in range(ngro):
        a = rng.uniform(0, 1) ** 0.8
        i0 = int(a * (len(ss) - 1))
        if dd[i0] < 3 * minw:
            continue
        f0 = rng.uniform(0.25, 1.0) ** 0.7          # depth fraction inside band
        glen = rng.uniform(0.12, 0.45) * (0.5 + dmax / 0.25) * (1.3 - f0 * 0.5)
        i1 = min(len(ss) - 1, np.searchsorted(ss, ss[i0] + glen))
        if i1 - i0 < 4:
            continue
        idx = np.arange(i0, i1)
        t = (ss[idx] - ss[i0]) / max(ss[i1 - 1] - ss[i0], 1e-6)
        ng = Noise1D(rng, 2, 0.8, 1.0, 0.06)
        ff = np.clip(f0 + ng(t) - 0.15 * t * rng.uniform(-1, 1), 0.1, 1.1)
        c = P[idx] + N[idx] * (dd[idx] * ff)[:, None]
        gw = dd[idx] * rng.uniform(0.025, 0.08) * (1 - t) ** rng.uniform(0.8, 1.4) * np.clip(t / 0.15, 0.2, 1)
        if gw.max() < minw:
            continue
        nr = G.lnormals(c)
        fs.holes.append((G.ribbon(c, gw + 0.7 * rim * (1 - t) ** 0.5, nr), G.ribbon(c, gw, nr)))
    # small elongated openings in thick parts of the band
    nholes = int(rng.poisson(lipL * (1 + 4 * fx)))
    for _ in range(nholes):
        i = rng.integers(0, len(ss))
        depth_i = dd[i]
        if depth_i < 0.05:
            continue
        cen = P[i] + N[i] * depth_i * rng.uniform(0.3, 0.6)
        Wd = depth_i * rng.uniform(0.025, 0.05)
        el = rng.uniform(4, 9)
        ang = ths[i] + rng.normal(0, 0.1)
        fs.holes.append((blob(rng, cen, Wd + rim, ang, (Wd * el + rim) / (Wd + rim), 0.0, 28),
                         blob(rng, cen, Wd, ang, el, 0.15, 28)))
    # --------------------------------------------------------------- islands
    nisl = int(rng.poisson(lipL * (6 + 16 * fx) * (0.5 + st["intricacy"])))
    for _ in range(nisl):
        i = rng.integers(0, len(ss))
        base_d = dd[i]
        if base_d < 0.02:
            continue
        depth_i = base_d * rng.uniform(1.05, 1.7)
        if depth_i > D[sel][i] * 0.95:
            continue
        cen = P[i] + N[i] * depth_i
        r = base_d * rng.uniform(0.03, 0.08) * (1.8 - depth_i / base_d)
        if r < minw * 1.5:
            continue
        el = rng.uniform(2.0, 5.0)
        ang = ths[i] + rng.normal(0, 0.15)
        fs.add(blob(rng, cen, r, ang, el, 0.2, 24), blob(rng, cen, r + rim, ang, (r * el + rim) / (r + rim), 0.0, 24))
    # --------------------------------------------------------------- claws
    lip_idx = np.where(u >= 0)[0]
    pos = rng.uniform(0.08, 0.2)
    claw_scale = (0.2 + 0.2 * fx) * (0.6 + 0.6 * inten) * (lipL / 1.2) ** 0.5 * (dmax / 0.24)
    maxdepth = 1 + int(round(2 * st["intricacy"]))
    while pos < 0.97:
        i = lip_idx[min(int(pos * (len(lip_idx) - 1)), len(lip_idx) - 1)]
        env = np.exp(-((pos - rng.uniform(0.45, 0.75)) / 0.35) ** 2)
        L = min(claw_scale * (0.35 + 0.9 * env) * rng.lognormal(0, 0.35), claw_scale * 1.3)
        w = max(d[i] * rng.uniform(0.7, 1.2), minw * 5)
        L = min(L, w * rng.uniform(2.2, 3.8))          # talons, not hairs
        hd = th[i] - rng.uniform(0.25, 0.9)
        curl = rng.uniform(1.8, 3.2) * (0.8 + 0.4 * st.get("style", 0.3))
        if pos > 0.32 and rng.uniform() < st.get("fringe", 0.0):
            # lobes hang off the falling lip only; on the rising part they
            # would stand up into the sky
            fw = w * rng.uniform(0.85, 1.15)
            frond(rng, fs, top[i] + tn[i] * fw * 0.5, th[i] - rng.uniform(0.15, 0.6),
                  fw * rng.uniform(2.4, 3.4), fw, rim * 1.6, minw, 1.0, 0, maxdepth, chaos)
            pos += max(0.02, fw / lipL * rng.uniform(1.1, 1.6))
        else:
            claw(rng, fs, top[i] + tn[i] * w * 0.6, hd, L, w, curl, 0, maxdepth, rim, minw, 1.0, chaos)
            pos += max(0.02, w / lipL * rng.uniform(0.8, 1.8))
    # terminal burst: the lip end dissolves into a fan of claws
    tipi = len(top) - 1
    nb_ = 2 + rng.poisson(1 + 3 * fx)
    for k in range(nb_):
        w = dmax * rng.uniform(0.2, 0.4)
        L = min(claw_scale * rng.uniform(0.35, 0.8), w * 3.5)
        hd = th[tipi] + rng.uniform(-0.9, 0.2)
        j = tipi - rng.integers(0, max(2, int(0.08 * len(lip_idx))))
        if rng.uniform() < st.get("fringe", 0.0):
            frond(rng, fs, top[j] + tn[j] * w * 0.3, hd, w * rng.uniform(2.2, 3.0), w, rim * 1.6, minw, 1.0, 0, maxdepth, chaos)
        else:
            claw(rng, fs, top[j] + tn[j] * w * 0.3, hd, L, w, rng.uniform(1.6, 3.0), 0, maxdepth, rim, minw, 1.0, chaos)
    # spilling nubs on the back near the crest
    for _ in range(rng.poisson(2 + 4 * fx)):
        i = rng.integers(np.searchsorted(s, s0 + 0.3 * (s_c - s0)), max(nb, np.searchsorted(s, s0) + 2))
        w = max(min(d[i] * 0.35, 0.025), minw * 2)
        L = w * rng.uniform(1.5, 3.0)
        claw(rng, fs, top[i] + tn[i] * w * 0.3, th[i] - rng.uniform(0.3, 0.9), L, w,
             rng.uniform(0.8, 1.8), maxdepth, maxdepth, rim, minw, 1.0, chaos)
    # --------------------------------------------------------------- spray
    spray_field(rng, fs, wv, st)
    for (pt, hd, w, dep) in list(fs.tips):
        if rng.uniform() < 0.1 + 0.3 * inten:
            droplets(rng, fs, pt, hd + rng.normal(0, 0.25), w * rng.uniform(0.25, 0.5),
                     rng.uniform(0.3, 0.8), rng.integers(1, 5), rmin=minw * 0.6)
    nspray = int(st["spray"] * lipL * (15 + 50 * inten))
    for _ in range(nspray):
        uu = rng.uniform(0.25, 1.0) ** 0.7
        i = lip_idx[int(uu * (len(lip_idx) - 1))]
        hd = th[i] - rng.uniform(0.2, 1.3)
        p0 = top[i] - tn[i] * rng.uniform(0.0, 0.25) * claw_scale
        droplets(rng, fs, p0, hd, rng.uniform(0.002, 0.008) * (0.6 + inten), rng.uniform(0.2, 0.9),
                 rng.integers(1, 4), rmin=minw * 0.5)
    return fs


def impact_foam(rng, wv, st):
    """Churned foam where the lip lands: a cumulus of many small lobes rising
    from the trough, crowned by short curling claws."""
    fs = F_ = FoamSet()
    if wv.lip is None:
        return fs
    rim, minw, fx, inten = st["rim"], st["minw"], st["foam"], st["energy"]
    tip = wv.lip[-1]
    T = wv.trough
    cx = tip[0] + rng.uniform(-0.12, 0.05)
    width = rng.uniform(0.25, 0.5) * (0.6 + 0.6 * inten)
    height = width * rng.uniform(0.25, 0.5)
    n = int((25 + 50 * fx) * (0.5 + inten))
    tops = []
    for k in range(n):
        x = rng.normal(0, 0.33) * width
        prof = height * np.exp(-(x / (0.6 * width)) ** 2)
        y = rng.uniform(-0.3, 1.0) * prof
        rr = rng.uniform(0.01, 0.028) * (0.6 + inten) * (1.2 - y / max(prof, 1e-3) * 0.5)
        c = np.array([cx + x, y])
        b = blob(rng, c, rr, rng.uniform(0, np.pi), rng.uniform(1.0, 1.6), 0.18, 32)
        fs.add(b, b + (b - c) * (rim / rr))
        if y > 0.6 * prof:
            tops.append((c, rr))
    for c, rr in tops:
        if rng.uniform() < 0.7:
            hd = np.pi / 2 + rng.uniform(-0.1, 1.0)
            claw(rng, fs, c + [0, rr * 0.5], hd, rr * rng.uniform(2.0, 4.0), rr * 0.8, rng.uniform(1.2, 2.4),
                 1, 2, rim, minw, 1.0, st["chaos"])
    for (pt, hd, w, dep) in list(fs.tips):
        if rng.uniform() < 0.3:
            droplets(rng, fs, pt, hd, w * 0.5, 0.5, rng.integers(1, 4), rmin=minw * 0.5)
    return fs


# =====================================================================
# Crown model: geometry-driven, hierarchical crest foam
# =====================================================================
#
#   frame    : tangent, normal, curvature, lip thickness and a breaking
#              activity field along the top curve (where the lip has turned
#              past horizontal and is throwing water forward)
#   cap      : one continuous sheet on the outer lip surface whose depth grows
#              with activity; its inner edge is torn into flow-aligned
#              tongues that trail back into the blue
#   talons   : primary hooked fingers rooted *inside* the cap, so cap and
#              finger are one mass; sized by activity in a major / medium /
#              minor rhythm with deliberate gaps (negative space); each one
#              carries a comb of secondary talons on its convex edge, large
#              secondaries carry tertiary ones
#   spray    : streams launched from talon tips along the lip's motion,
#              detached fragments shed beyond the largest talons, and the
#              print-style dot field concentrated along those streams


def lip_frame(wv):
    top = wv.top
    s, D, nb = wv.top_depth()
    tn = G.lnormals(top)
    tt = G.tangents(top)
    th = np.unwrap(np.arctan2(tt[:, 1], tt[:, 0]))
    kap = G.smooth(G.curvature(G.smooth(top, 3))[:, None].repeat(2, 1), 6)[:, 0]
    s_c = s[nb - 1]
    lipL = s[-1] - s_c
    u = np.clip((s - s_c) / lipL, -1, 1)
    th_c = th[nb - 1]
    # how far the lip has turned past its launch heading, and past horizontal
    turned = np.clip((th - th_c) / 1.6, 0, 1)
    past_h = np.clip((th - (np.pi - 0.15)) / 1.1, 0, 1)
    bend = np.clip(np.abs(kap) * wv.p["thick"] / 1.2, 0, 1)
    act = np.where(u > 0, (0.25 * turned + 0.55 * past_h + 0.2 * bend), 0.0)
    act = act * np.clip((1 - u) / 0.12, 0, 1) ** 0.7          # the very tip is too thin
    act = np.convolve(np.pad(act, 20, mode="edge"), np.ones(41) / 41, mode="valid")
    return dict(top=top, s=s, D=D, nb=nb, tn=tn, th=th, kap=kap, u=u, s_c=s_c, lipL=lipL, act=act)


def talon(rng, fs, base, heading, L, w0, turn, level, maxlevel, rim, minw, sense=1.0,
          chaos=0.4, comb=0.7, two_tone=True, out=None, sink=None):
    """Hooked finger: nearly straight at the root, curvature ramping into a
    pointed hook (generalised Euler spiral). Its convex edge carries a comb
    of smaller talons hooking the same way. Returns (points, headings, widths)."""
    n = max(14, int(L / 0.0025))
    pw = rng.uniform(2.0, 3.4)
    eps = rng.uniform(0.04, 0.18)
    norm = eps + 1 / (pw + 1)
    nz = Noise1D(rng, 2, 1.5, 1.0, 0.1 * chaos)
    kap = lambda u: sense * turn / L * (eps + u ** pw) / norm * (1 + nz(u))
    c, th = G.spiral(base, heading, L, kap, n)
    u = np.linspace(0, 1, n)
    # full at the root, a slight shoulder, then a long taper to a sharp point
    wp = w0 * (1 - u) ** rng.uniform(0.9, 1.2) * (1 + 0.05 * np.exp(-((u - 0.25) / 0.18) ** 2))
    wp = wp * (0.45 + 0.55 * np.clip(u / 0.1, 0, 1) ** 0.5)          # rounded root
    nrm = G.lnormals(c)
    outer = -nrm * sense
    fade = np.clip((u - 0.06) / 0.2, 0, 1) ** 1.3
    # the rim emerges from inside the mass: narrower than the body at the root
    ink = G.ribbon(c, np.maximum(wp + 2 * rim * fade * (1 - u) ** 0.35 - 3 * rim * (1 - fade), 1e-6), nrm)
    body = G.ribbon(c, wp, nrm)
    hi = None
    if two_tone:
        # white over the whole finger except a thin pale crescent along the
        # concave (inner) edge, the shadowed side of the curl
        lo = 0.22 * np.clip((u - 0.1) / 0.25, 0, 1) * np.clip((1 - u) / 0.15, 0, 1)
        e_out = c + outer * (wp * 0.5)[:, None]
        e_in = c - outer * (wp * (0.5 - lo))[:, None]
        hi = np.concatenate([e_out, e_in[::-1]])
    if sink is None:
        fs.add_seq(body, ink, hi)
    else:
        sink.append(dict(kind="finger", c=c, th=th, w=wp, u=u, outer=outer, level=level,
                         body=body, ink=ink, lo=_crescent(c, wp, outer, u) if two_tone else None))
    fs.tips.append((c[-1], th[-1], w0, level))
    if out is not None:
        out.append(dict(c=c, th=th, w=wp, level=level, L=L, w0=w0))
    if level >= maxlevel:
        return c, th, wp
    # comb of secondary talons on the convex edge; largest in the middle
    t = rng.uniform(0.2, 0.32) if level == 0 else rng.uniform(0.3, 0.42)
    tmax = 0.85 if level == 0 else 0.75
    k = 0
    while t < tmax:
        i = int(t * (n - 1))
        env = 0.7 + 0.3 * np.sin(np.pi * (t - 0.2) / (tmax - 0.15))
        cw = wp[i] * rng.uniform(0.55, 0.75) * env * (0.8 + 0.3 * comb)
        if cw < 3.5 * minw:
            t += 0.08
            continue
        if rng.uniform() < 0.15 + 0.6 * comb or (k == 0 and comb > 0.4):
            b = c[i] + outer[i] * wp[i] * 0.28
            hd = th[i] - sense * rng.uniform(0.45, 0.95)
            talon(rng, fs, b, hd, cw * rng.uniform(2.7, 3.8), cw, rng.uniform(2.4, 3.6),
                  level + 1, maxlevel, rim * 0.8, minw, sense, chaos, comb, two_tone, out, sink)
            k += 1
        t += cw * rng.uniform(1.25, 1.9) / L
    return c, th, wp


def crest_cap(rng, fs, F, st, s0):
    """Continuous cap on the outer lip surface. Returns its depth profile."""
    top, s, D, tn, th, u, act = F["top"], F["s"], F["D"], F["tn"], F["th"], F["u"], F["act"]
    s_c, lipL = F["s_c"], F["lipL"]
    fx, rim, minw = st["foam"], st["rim"], st["minw"]
    dmax = st["_thick"]
    frac = np.where(u < 0, 0.0, 0.2 + 0.12 * fx + 0.2 * act) + 0.5 * np.clip((u - 0.85) / 0.15, 0, 1) ** 1.5
    back_ramp = np.clip((s - s0) / max(s_c - s0, 1e-3), 0, 1) ** 1.6
    d = np.where(u < 0, back_ramp * dmax * (0.18 + 0.15 * fx), np.minimum(frac * np.maximum(D, 0), dmax))
    d = np.convolve(np.pad(np.maximum(d, 0), 15, mode="edge"), np.ones(31) / 31, mode="valid")
    # irregular but low-amplitude edge: a mid-frequency tear, stronger where active
    ne = Noise1D(rng, 4, 3.0, 1.2, 0.25)
    m = np.clip(0.88 + ne(s), 0.55, 1.1)
    # torn inner edge: teeth whose deep point trails backward against the flow
    # (a slow rise toward the tip, then a sharp step back): foam dragged back
    tooth = np.zeros_like(s)
    k_s = s0 + rng.uniform(0, 0.05)
    while k_s < s[-1]:
        i = min(np.searchsorted(s, k_s), len(s) - 1)
        ln = max(d[i], 0.02) * rng.uniform(1.6, 3.2)
        amp = rng.uniform(0.1, 0.4) * (0.5 + 0.5 * fx) * (1 - 0.5 * np.clip(u[i], 0, 1))
        t = (s - k_s) / ln
        # smooth skewed scallop; summed (not max) so the valleys stay round
        q = rng.uniform(0.55, 0.7)
        prof = np.where(t < q, np.sin(np.clip(t / q, 0, 1) * np.pi / 2) ** 2,
                        np.cos(np.clip((t - q) / (1 - q), 0, 1) * np.pi / 2) ** 2) * (t > 0) * (t < 1)
        tooth = tooth + amp * prof
        k_s += ln * rng.uniform(0.85, 1.5)
    dd = d * m * (1 + tooth)
    sel = s >= s0
    P, N, ddd = top[sel], tn[sel], dd[sel]
    fs.add(np.concatenate([P - N * rim * 0.2, (P + N * ddd[:, None])[::-1]]),
           np.concatenate([P - N * rim * 1.2, (P + N * (ddd[:, None] + rim * 0.6))[::-1]]))
    # a few slender openings in the thick part of the cap (blue windows)
    ss = s[sel]
    for _ in range(int(rng.poisson(lipL * (1 + 3 * fx)))):
        i = rng.integers(0, len(ss))
        if ddd[i] < 0.05 or st.get("_lod", 1.0) < 0.5:
            continue
        cen = P[i] + N[i] * ddd[i] * rng.uniform(0.35, 0.6)
        Wd = ddd[i] * rng.uniform(0.03, 0.05)
        el = rng.uniform(4, 8)
        ang = th[sel][i] + rng.normal(0, 0.08)
        fs.holes.append((blob(rng, cen, Wd + rim, ang, (Wd * el + rim) / (Wd + rim), 0.0, 28),
                         blob(rng, cen, Wd, ang, el, 0.15, 28)))
    return dd


def _crescent(c, wp, outer, u):
    """Pale shadow strip along the concave edge of a finger (two-tone)."""
    lo = 0.22 * np.clip((u - 0.1) / 0.25, 0, 1) * np.clip((1 - u) / 0.15, 0, 1)
    e_in = c - outer * (wp * 0.5)[:, None]
    e_lo = c - outer * (wp * (0.5 - lo))[:, None]
    return np.concatenate([e_in, e_lo[::-1]])


def foam_features(st):
    """'crown' -> baseline; 'crown+merge+lod' -> features; 'carved' -> all."""
    m = st.get("foam_model", "crown")
    parts = m.split("+")
    feats = set(parts[1:])
    if parts[0] == "carved":
        feats |= {"impact", "merge", "collide", "cluster", "lod"}
    return parts[0], feats


def lod_detail(st):
    """0 (distant, a few bold strokes) .. 1 (hero) from the wave's canvas scale."""
    S = st.get("_S", 0.6)
    return float(np.clip((S - 0.04) / 0.36, 0, 1))


def _hook_overlap(a, b):
    """Area of overlap between the hook halves of two finger previews,
    relative to the smaller hook."""
    ga, gb = a["_hook"], b["_hook"]
    if ga is None or gb is None or not ga.intersects(gb):
        return 0.0
    return ga.intersection(gb).area / max(min(ga.area, gb.area), 1e-12)


def _preview(sub, base, hd, L, w, turn, chaos):
    import copy
    from .carve import to_geom
    sink = []
    talon(copy.deepcopy(sub), FoamSet(), base, hd, L, w, turn, 0, 0, 0.0, 1e-9, 1.0, chaos, 0.0, False, None, sink)
    n = sink[0]
    m = n["u"] > 0.45
    hook = G.ribbon(n["c"][m], n["w"][m]) if m.sum() > 3 else None
    n["_hook"] = to_geom(hook) if hook is not None else None
    return n


def lip_crown(rng, wv, st):
    F = lip_frame(wv)
    fs = FoamSet()
    top, s, D, tn, th, u, act = F["top"], F["s"], F["D"], F["tn"], F["th"], F["u"], F["act"]
    s_c, lipL, nb = F["s_c"], F["lipL"], F["nb"]
    fx, inten, chaos = st["foam"], st["energy"], st["chaos"]
    rim, minw = st["rim"], st["minw"]
    dmax = wv.p["thick"]
    model, feats = foam_features(st)
    lod = "lod" in feats
    det = lod_detail(st) if lod else 1.0
    st = dict(st, _thick=dmax, _detail=det)
    comb = st.get("fringe", 0.7)
    two_tone = comb > 0.3
    maxlevel = 1 + int(round(1.4 * st["intricacy"]))
    if lod:
        # legibility: no sub-finger narrower than ~3.5 px per 1000 px of
        # frame height; branching depth and the finger budget fall with size
        minw = max(minw, 0.0035 / st.get("_S", 0.6) / 3.5)
        maxlevel = min(maxlevel, 0 if det < 0.22 else (1 if det < 0.6 else maxlevel))
        if det < 0.5:
            two_tone = two_tone and det > 0.3
        # constant-width rims swallow small fingers: thin them with scale so a
        # distant crest stays a white shape with a fine edge, not a scribble
        rim = rim * (0.5 + 0.5 * det)
        st.update(minw=minw, rim=rim, dots=st.get("dots", 0.0) * (0.25 + 0.75 * det))
    exag = 1.0 + 0.7 * (1 - det) if lod else 1.0   # small waves: bolder, fewer fingers
    s0 = s_c - rng.uniform(0.2, 0.45) * (0.6 + inten)
    dd = crest_cap(rng, fs, F, dict(st, _lod=det) if lod else st, s0)
    merge = "merge" in feats
    pieces = []
    if merge:
        pieces.append(dict(kind="cap", body=fs.foam.pop(), ink=fs.ink.pop()))
    collide = "collide" in feats or "_subrng" in feats
    cluster = "cluster" in feats
    cf = Noise1D(rng, 3, 1.6, 1.2, 1.0) if cluster else None
    # ------------------------------------------------ primary talons
    lip_idx = np.where(u >= 0)[0]
    scale = (0.75 + 0.35 * fx) * (0.7 + 0.5 * inten)
    sites = []
    pos = s_c + lipL * rng.uniform(0.12, 0.22)
    prev = "minor"
    run_major = 0
    while pos < s_c + lipL * 0.93:
        i = min(np.searchsorted(s, pos), len(s) - 1)
        a = act[i]
        if a < 0.22:
            pos += lipL * 0.03
            continue
        r = rng.uniform()
        if cluster:
            # clustered rhythm instead of a hard 'no two majors' rule: a slow
            # cluster field raises the odds of majors and tightens spacing
            cl = float(np.clip(0.5 + cf((s[i] - s_c) / lipL), 0, 1))
            pmaj = np.clip((a - 0.3) * 1.4 + 0.45 * (cl - 0.5), 0, 0.75) * (0.35 if run_major >= 2 else 1.0)
            cls = "major" if r < pmaj else ("medium" if r < 0.75 else "minor")
        elif prev != "major" and r < np.clip((a - 0.3) * 1.4, 0, 0.7):
            cls = "major"
        elif r < 0.75:
            cls = "medium"
        else:
            cls = "minor"
        rw = {"major": rng.uniform(0.42, 0.55), "medium": rng.uniform(0.26, 0.34), "minor": rng.uniform(0.15, 0.21)}[cls]
        w = max(max(D[i], dd[i]) * rw * (0.8 + 0.4 * a), 5 * minw)
        L = w * {"major": rng.uniform(3.2, 4.4), "medium": rng.uniform(2.6, 3.4), "minor": rng.uniform(2.2, 3.0)}[cls]
        L *= scale * (0.55 + 0.6 * a)
        L = min(L, w * 3.6)
        if model == "crown" or model == "carved":
            lean = {"major": rng.uniform(0.3, 0.5), "medium": rng.uniform(0.12, 0.3), "minor": rng.uniform(0.0, 0.15)}[cls]
            tilt = 0.1 + 0.35 * a + lean
            hook = {"major": rng.uniform(2.0, 2.8), "medium": rng.uniform(1.7, 2.4), "minor": rng.uniform(1.4, 2.0)}[cls]
            turn = max(F["kap"][i], 0) * L * 1.1 + hook * (0.85 + 0.3 * st.get("style", 0.3))
        elif model == "peel":
            tilt = 0.1 + 0.45 * a + rng.normal(0, 0.08)
            turn = max(F["kap"][i], 0) * L * 1.1 + rng.uniform(1.6, 2.6) * (0.85 + 0.3 * st.get("style", 0.3))
        else:
            tilt = rng.uniform(0.35, 0.8) + 0.25 * (cls == "major")
            turn = rng.uniform(2.6, 3.6) * (0.85 + 0.3 * st.get("style", 0.3))
        keep_site = True
        if lod:
            # distant crests: minors vanish into the cap, the rest grow bolder
            if cls == "minor" and det < 0.55:
                keep_site = False
            elif cls == "medium" and det < 0.35:
                keep_site = False
            w, L, turn = w * exag, L * exag ** 0.6, turn * (1 + 0.15 * (1 - det))
        sub = np.random.default_rng(rng.integers(2 ** 62)) if collide else None
        if keep_site:
            sites.append((i, cls, w, L, tilt, turn, sub))
        if cluster:
            gap = (rng.uniform(0.1, 0.5) if cls != "major" else rng.uniform(0.3, 0.8)) * (1.4 - 0.8 * cl)
            if rng.uniform() < 0.12:
                gap += rng.uniform(0.8, 1.6)      # occasional open bay of negative space
            run_major = run_major + 1 if cls == "major" else 0
        else:
            gap = rng.uniform(0.15, 0.6) if cls != "major" else rng.uniform(0.5, 1.1)
        pos += w * (0.9 + gap)
        prev = cls
    # terminal: the lip end continues as two or three diminishing talons
    tipi = len(top) - 1
    w_t = max(dmax * rng.uniform(0.18, 0.26), 5 * minw)
    nterm = rng.integers(2, 4)
    if lod and det < 0.4:
        nterm = min(nterm, 2)
    for k in range(nterm):
        j = tipi - int((0.03 + 0.05 * k) * len(lip_idx))
        wk = w_t * 0.75 ** k * (exag if lod else 1.0)
        sites.append((j, "tip", wk, wk * rng.uniform(2.6, 3.4), rng.uniform(-0.2, 0.35), rng.uniform(2.2, 3.0),
                      np.random.default_rng(rng.integers(2 ** 62)) if collide else None))
    order = sorted(sites, key=lambda z: -z[0])
    if "collide" in feats:
        order = _resolve_hooks(order, top, tn, th, D, chaos)
    talons = []
    sink = pieces if merge else None
    for (i, cls, w, L, tilt, turn, sub) in order:
        base = top[i] + tn[i] * min(w * 0.5, max(D[i], 1e-3) * 0.45)
        hd = th[i] - tilt
        rec = []
        ml = maxlevel if cls in ("major", "medium") else max(1 if not lod else 0, maxlevel - 1)
        cb = comb * np.clip(0.3 + act[i], 0, 1) if cls != "tip" else comb
        talon(sub if sub is not None else rng, fs, base, hd, L, w, turn, 0, ml,
              rim * (1.25 if cls == "major" else 1.0), minw, 1.0, chaos, cb, two_tone, rec, sink)
        talons.append((i, cls, w, L, hd, rec))
    fs.primaries = [(cls, rec[0]) for (i, cls, w, L, hd, rec) in talons]
    # spilling nubs on the back near the crest (small, sparse)
    for _ in range(rng.poisson(1 + 2 * fx)):
        i = rng.integers(np.searchsorted(s, s0 + 0.4 * (s_c - s0)), max(nb, np.searchsorted(s, s0) + 2))
        w = max(min(dd[i] * 0.5, 0.025), minw * 4)
        ang_ = rng.uniform(0.3, 0.7)          # same draw order as the baseline
        Ln = w * rng.uniform(2.0, 3.0)
        tn_ = rng.uniform(1.8, 2.6)
        if lod and w * st.get("_S", 0.6) < 0.004:
            continue
        talon(rng, fs, top[i] + tn[i] * w * 0.4, th[i] - ang_, Ln, w,
              tn_, 1, 1, rim, minw, 1.0, chaos, comb, two_tone, None, sink)
    if merge:
        from .carve import carve_group
        g = carve_group(pieces, rim, hole_min=st.get("hole_min", 2.5),
                        hole_abs=st.get("hole_rel", 0.0) * wv.p["thick"], hole_round=st.get("hole_round", 0))
        if g is not None:
            fs.groups.append(g)
    # ------------------------------------------------ spray and fragments
    rays = []
    frag_ok = not lod or det > 0.4
    for (i, cls, w, L, hd, rec) in talons:
        if cls == "minor" and rng.uniform() < 0.6:
            continue
        p0 = rec[0]
        c, thc = p0["c"], p0["th"]
        j = int(0.55 * (len(c) - 1))
        launch = 0.5 * (thc[j] + th[i]) - rng.uniform(0.1, 0.4)
        launch = max(launch, np.pi - 0.3)      # spray falls forward; it barely rises
        start = c[j] - G.lnormals(c)[j] * p0["w"][j] * 0.6
        if act[i] * (1.0 if cls != "minor" else 0.5) > rng.uniform(0.2, 0.7) or cls == "major":
            rays.append((start, launch, w, act[i]))
        if cls in ("major", "tip") and act[i] > 0.45 and rng.uniform() < 0.25 + 0.4 * act[i] * fx:
            v = np.array([np.cos(launch), np.sin(launch)])
            q = start + v * w * rng.uniform(0.9, 1.4)
            r = w * rng.uniform(0.07, 0.11)
            for m in range(rng.integers(1, 4)):
                if r < 3 * minw:
                    break
                ang = np.arctan2(v[1], v[0])
                el = rng.uniform(1.5, 2.2)
                b1 = blob(rng, q, r, ang, el, 0.1, 24)
                b2 = blob(rng, q, r + 0.45 * rim, ang, (r * el + 0.45 * rim) / (r + 0.45 * rim), 0.0, 24)
                if frag_ok:
                    fs.add_seq(b1, b2)
                q = q + v * r * rng.uniform(5.0, 8.0) + np.array([0, -0.3]) * r * m
                v = G.rot(v, rng.uniform(-0.25, 0.0))
                r *= rng.uniform(0.55, 0.75)
    for (p0, launch, w, a) in rays:
        for kk in range(1 + int(rng.uniform() < 0.6)):
            droplets(rng, fs, p0, launch + rng.normal(0, 0.12), w * rng.uniform(0.12, 0.2),
                     rng.uniform(0.45, 0.85), rng.integers(3, 7), g=1.2, rmin=minw * 0.6)
    spray_streams(rng, fs, rays, st)
    return fs


def _resolve_hooks(order, top, tn, th, D, chaos):
    """Geometry-aware adjustment of primary fingers, in draw order.

    Each finger is previewed (with a copy of its private generator, so the
    preview is exactly what will be drawn) and compared with the fingers
    already placed. Hook-on-hook overlap is what reads as an awkward tangle;
    a hook lying over a neighbour's root or over the cap is a wanted, nested
    overlap and costs nothing. Candidates vary curvature, lean and length a
    little; the cheapest wins, with a small bias toward the original so most
    fingers keep their drawn character.
    """
    cands = [(1.0, 0.0, 1.0), (0.85, 0.0, 1.0), (1.15, 0.0, 1.0), (1.0, 0.15, 1.0),
             (1.0, -0.15, 1.0), (1.0, 0.0, 0.85), (0.85, 0.12, 0.9), (1.15, -0.12, 0.9)]
    placed = []
    out = []
    for (i, cls, w, L, tilt, turn, sub) in order:
        base = top[i] + tn[i] * min(w * 0.5, max(D[i], 1e-3) * 0.45)
        best = None
        for ci, (mt, dt, ml) in enumerate(cands):
            pv = _preview(sub, base, th[i] - (tilt + dt), L * ml, w, turn * mt, chaos)
            cost = sum(_hook_overlap(pv, q) for q in placed[-6:]) + 0.03 * ci
            if best is None or cost < best[0]:
                best = (cost, ci, pv, (tilt + dt, turn * mt, L * ml))
            if ci == 0 and cost < 0.02:
                break
        _, ci, pv, (tl, tr, Lk) = best
        placed.append(pv)
        out.append((i, cls, w, Lk, tl, tr, sub))
    return out


def spray_streams(rng, fs, rays, st):
    """Print-style dot field concentrated along spray rays: each ray is a
    ballistic arc; dots thin out and spread with distance along it."""
    amount = st.get("dots", 0.0)
    if amount <= 0 or not rays:
        return
    from scipy.spatial import cKDTree
    pts, spread = [], []
    for (p0, launch, w, a) in rays:
        v = np.array([np.cos(launch), np.sin(launch)]) * 0.7
        t = np.linspace(0, 0.55, 40)
        P = p0[None] + v[None] * t[:, None] + np.array([0, -0.6])[None] * t[:, None] ** 2
        pts.append(P)
        spread.append(0.01 + 0.05 * t / 0.55)
    P = np.concatenate(pts)
    lam = np.concatenate(spread)
    tree = cKDTree(P)
    lo, hi = P.min(0) - 0.1, P.max(0) + 0.1
    rbase = st["rim"] * 1.5
    sizes = np.array([1.0, 1.6, 2.4]) * rbase
    probs = np.array([0.6, 0.3, 0.1])
    ncand = int(5000 * amount * (1 + len(rays) / 10))
    C = np.column_stack([rng.uniform(lo[0], hi[0], ncand), rng.uniform(lo[1], hi[1], ncand)])
    d, j = tree.query(C)
    dens = np.exp(-d / lam[j]) * np.clip(C[:, 1] / 0.12, 0, 1)
    keep = rng.uniform(size=ncand) < dens * (0.25 + 0.4 * amount)
    C = C[keep]
    R = rng.choice(sizes, size=len(C), p=probs) * rng.uniform(0.8, 1.15, len(C))
    acc = []
    cell = sizes.max() * 4
    grid = {}
    for p, r in zip(C, R):
        gx, gy = int(p[0] // cell), int(p[1] // cell)
        ok = all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= (2.4 * (r + rq)) ** 2
                 for ix in (gx - 1, gx, gx + 1) for iy in (gy - 1, gy, gy + 1) for q, rq in grid.get((ix, iy), ()))
        if ok:
            grid.setdefault((gx, gy), []).append((p, r))
            acc.append((p, r))
    fs.drops.extend(acc)


def _landing(wv):
    """Where the falling lip meets the water: a ray from the lip tip along
    its heading bent by gravity, intersected with the face and front water.
    Returns landing point, outward surface normal, forward direction along
    the surface (the way the lip travels), fall distance and incoming dir."""
    from shapely.geometry import LineString, Point
    tip = wv.lip[-1]
    tt = G.tangents(wv.lip)[-3]
    d = 0.5 * tt + 0.5 * np.array([0.0, -1.0])
    d /= np.linalg.norm(d)
    surf = wv.inner[-(len(wv.face) + 39):]
    S = LineString(surf)
    hit = S.intersection(LineString([tip + d * 0.02, tip + d * 3.0]))
    pts = [np.asarray(g.coords)[0] for g in getattr(hit, "geoms", [hit]) if not g.is_empty]
    if pts:
        Lp = min(pts, key=lambda q: np.linalg.norm(q - tip))
    else:
        Lp = np.asarray(S.interpolate(S.project(Point(tip + d * tip[1]))).coords)[0]
    j = int(np.argmin(np.linalg.norm(surf - Lp, axis=1)))
    T = G.tangents(surf)
    # a lip landing on the steep lower face churns down to its foot: slide to
    # the first point ahead (down the face) where the water is nearly level
    step = 1 if (len(surf) - 1 - j) > 0 and surf[min(j + 3, len(surf) - 1), 1] <= surf[j, 1] else -1
    j0, travelled = j, 0.0
    while 0 < j + step < len(surf) - 1 and abs(T[j, 1]) > 0.3 and travelled < 0.22:
        travelled += float(np.linalg.norm(surf[j + step] - surf[j]))
        j += step
    Lp = surf[j]
    ts = T[j]
    nrm = np.array([-ts[1], ts[0]])
    if nrm @ d > 0:
        nrm = -nrm
    fwd = ts if ts @ d > 0 else -ts
    if fwd[0] > 0.3:                         # the throw continues forward (-x)
        fwd = np.array([-1.0, 0.0])
    return Lp, nrm, fwd, float(np.linalg.norm(tip - Lp)), d, surf, j


def impact_splash(rng, wv, st, lipfs=None):
    """Impact foam in the crown's vocabulary, laid out from the landing point.

      mound     : a low churned base on the water at the landing point,
                  stretched in the direction the lip travels
      lobes     : outward-spreading hooked lobes rising from the mound; those
                  leaning forward curl forward-and-down, those leaning back
                  curl back, so the splash opens like a crown; the largest
                  lean slightly forward (the throw), sizes fall off sideways
      ribbons   : torn foam sheets running away along the water surface,
                  broken into tapered dashes, forward farther than back
      windows   : a few curved blue slits inside the mound (churned water)
      splash    : droplet streams from the largest lobe tips, and a few drops
                  falling from the lip tip toward the landing point
    """
    fs = FoamSet()
    if wv.lip is None:
        return fs
    rim, minw, fx, inten, chaos = st["rim"], st["minw"], st["foam"], st["energy"], st["chaos"]
    _, feats = foam_features(st)
    lod = "lod" in feats
    det = lod_detail(st) if lod else 1.0
    if lod:
        minw = max(minw, 0.0035 / st.get("_S", 0.6) / 3.5)
    comb = st.get("fringe", 0.7)
    two_tone = comb > 0.3 and det > 0.3
    Lp, nrm, fwd, fall, d, surf, j0 = _landing(wv)
    up = nrm * 0.3 + np.array([0.0, 1.0]) * 0.7
    up /= np.linalg.norm(up)
    fwd = 0.5 * fwd + 0.5 * np.array([-1.0, 0.0])
    fwd /= np.linalg.norm(fwd)
    side = np.sign(up[0] * fwd[1] - up[1] * fwd[0]) or 1.0     # +1 if fwd is CCW of up
    H = np.clip(0.3 * fall + 0.55 * wv.p["thick"], 0.08, 0.4) * (0.6 + 0.5 * inten) * (0.8 + 0.35 * fx)
    H *= 1 + 0.3 * (1 - det)
    merge = "merge" in feats
    pieces = []
    # ---------------------------------------------------------------- mound
    ang = np.arctan2(fwd[1], fwd[0])
    cen = Lp + up * H * 0.08 + fwd * H * 0.2
    rx, ry = H * rng.uniform(0.5, 0.65), H * rng.uniform(0.16, 0.22)
    t = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    nz = Noise1D(rng, 4, 1.0, 1.0, 0.12)
    rr = 1 + nz(t / (2 * np.pi)) * (0.6 + chaos)
    ex, ey = np.cos(t) * rx * rr, np.sin(t) * ry * rr
    # local frame: x along fwd, y along the surface normal (not `up`)
    nloc = np.array([-fwd[1], fwd[0]])
    if nloc @ up < 0:
        nloc = -nloc
    # underside: shallow scallops hanging into the water instead of a straight
    # cut, so the mass reads as foam lying on the surface, not a slab
    low = ey < 0
    scal = np.abs(np.sin(t * rng.uniform(4.0, 6.5) + rng.uniform(0, 6.28))) ** 0.7
    ey = np.where(low, -ry * (0.12 + 0.18 * scal) * np.abs(np.sin(t)) ** 0.5, ey)
    mound = cen + np.outer(ex, fwd) + np.outer(ey, nloc)
    mound_ink = cen + np.outer(ex * (1 + rim / rx), fwd) + np.outer(ey * (1 + rim / ry) - rim * 0.3, nloc)
    if merge:
        pieces.append(dict(kind="cap", body=mound, ink=mound_ink))
    else:
        fs.add_seq(mound, mound_ink)
    # ---------------------------------------------------------------- lobes
    nl = int(np.clip(round((6 + 5 * fx) * (0.5 + 0.5 * det) + rng.uniform(-1, 1.5)), 3, 12))
    phis = np.sort(rng.uniform(-1.3, 1.5, nl))
    # keep a little spacing between neighbouring angles (no fused lobes)
    for k in range(1, nl):
        phis[k] = max(phis[k], phis[k - 1] + 0.11)
    phis = phis - max(0, phis[-1] - 1.55)
    ml = 0 if det < 0.3 else 1
    lobe_rec = []
    order = np.argsort(-np.abs(phis - 0.4))                # outer lobes first, central on top
    for k in order:
        phi = phis[k]
        prof = np.exp(-((phi - 0.4) / 0.85) ** 2)
        L = H * rng.uniform(0.55, 0.9) * (0.55 + 0.45 * prof) * (1 + 0.25 * (1 - det))
        w = L * rng.uniform(0.36, 0.46)
        if w < 4 * minw:
            continue
        hd = np.arctan2(up[1], up[0]) + side * phi
        sense = side if phi > -0.1 else -side
        # roots spread across the base; side lobes sit low and lean out over
        # the water, so the splash opens outward instead of standing as a tuft
        root = Lp + fwd * H * 0.6 * np.sin(phi) + up * H * (0.02 + 0.1 * prof)
        rec = []
        talon(rng, fs, root, hd, L, w, rng.uniform(2.6, 3.4) * (1 + 0.15 * (1 - det)), 0, ml,
              rim, minw, sense, chaos, comb * 0.6, two_tone, rec, pieces if merge else None)
        lobe_rec.append((L, rec[0], sense))
    # -------------------------------------------------------------- ribbons
    sj = np.arange(len(surf))
    for direction, reach in ((1, rng.uniform(1.4, 2.6)), (-1, rng.uniform(0.4, 0.9))):
        if direction == -1 and rng.uniform() < 0.4:
            continue
        nrb = 1 + int(rng.uniform() < 0.5 + 0.3 * fx) + int(direction == 1 and rng.uniform() < 0.4)
        if det < 0.4:
            nrb = min(nrb, 1)
        for kk in range(nrb):
            # walk along the surface polyline away from the landing point
            sgn = 1 if (surf[min(j0 + 5, len(surf) - 1)] - surf[j0]) @ (fwd * direction) > 0 else -1
            idx = sj[j0::sgn] if sgn > 0 else sj[j0::-1]
            path = surf[idx]
            sl = G.arclen(path)
            a0 = rx * (0.8 if direction == 1 else 0.6) + H * rng.uniform(0.0, 0.2)
            a1 = a0 + H * reach * rng.uniform(0.6, 1.0)
            m = (sl > a0) & (sl < a1)
            if m.sum() < 6:
                continue
            c = path[m].copy()
            tt_ = np.linspace(0, 1, len(c))
            cn = G.lnormals(c)
            if (cn @ np.array([0.0, 1.0])).mean() < 0:
                cn = -cn
            lift = H * (0.03 + 0.05 * kk) * (1 - 0.6 * tt_)
            c = c + cn * lift[:, None] + cn * (Noise1D(rng, 3, 2.0, 1.0, H * 0.02)(tt_))[:, None]
            wmax = H * rng.uniform(0.09, 0.13) * (1 - 0.3 * kk)
            # torn: dashes separated by gaps that grow away from the impact
            p = rng.uniform(0, 0.05)
            while p < 0.95:
                ln = rng.uniform(0.12, 0.3) * (1 - 0.4 * p)
                q = min(p + ln, 1.0)
                sel = (tt_ >= p) & (tt_ <= q)
                if sel.sum() >= 4:
                    cc = c[sel]
                    tl = np.linspace(0, 1, sel.sum())
                    ww = wmax * (1 - p) ** 0.9 * np.sin(np.pi * np.clip(tl, 0, 1)) ** 0.6 + 1e-6
                    if ww.max() > 2.5 * minw:
                        body = G.ribbon(cc, ww)
                        ink = G.ribbon(cc, ww + 2 * rim * np.sin(np.pi * tl) ** 0.4)
                        if merge:
                            pieces.append(dict(kind="ribbon", body=body, ink=ink))
                        else:
                            fs.add_seq(body, ink)
                p = q + rng.uniform(0.04, 0.14) * (0.6 + p)
    if merge:
        from .carve import carve_group
        g = carve_group(pieces, rim, hole_min=st.get("hole_min", 2.5),
                        hole_abs=st.get("hole_rel", 0.0) * wv.p["thick"], hole_round=st.get("hole_round", 0))
        if g is not None:
            fs.groups.append(g)
    # -------------------------------------------------------------- windows
    if False:   # curved blue slits read as eyes and smiles: rejected
        for _ in range(rng.integers(1, 4)):
            phi = rng.uniform(-0.6, 1.0)
            cc0 = Lp + fwd * H * rng.uniform(-0.2, 0.6) + up * H * rng.uniform(0.12, 0.3)
            hd = np.arctan2(up[1], up[0]) + side * phi
            Lw = H * rng.uniform(0.18, 0.32)
            cw_, _ = G.spiral(cc0, hd, Lw, lambda uu: np.full_like(uu, side * 2.2 / Lw), 24)
            tw = np.linspace(0, 1, 24)
            ww = H * rng.uniform(0.025, 0.04) * np.sin(np.pi * tw) ** 0.8 + 1e-6
            fs.holes.append((G.ribbon(cw_, ww + 1.4 * rim * np.sin(np.pi * tw) ** 0.5), G.ribbon(cw_, ww)))
    # --------------------------------------------------------------- splash
    rays = []
    for (L, n, sense) in sorted(lobe_rec, key=lambda z: -z[0])[:3]:
        c, thc = n["c"], n["th"]
        jj = int(0.5 * (len(c) - 1))
        launch = thc[jj] - sense * rng.uniform(0.0, 0.3)
        start = c[jj] - G.lnormals(c)[jj] * sense * n["w"][jj] * 0.5
        rays.append((start, launch, n["w"][0], 0.7))
        droplets(rng, fs, start, launch, n["w"][0] * rng.uniform(0.12, 0.18), rng.uniform(0.4, 0.7),
                 rng.integers(2, 6), g=1.4, rmin=minw * 0.6)
    # a few drops falling from the lip tip toward the landing point: the
    # visual link between the falling foam and the splash
    tip = wv.lip[-1]
    for k in range(rng.integers(2, 5) if det > 0.3 else 1):
        tq = rng.uniform(0.2, 0.75)
        q = tip + (Lp + up * H * 0.6 - tip) * tq + rng.normal(0, 0.01, 2)
        r = H * rng.uniform(0.012, 0.022) * (1 - 0.4 * tq)
        if r > 2 * minw:
            fs.drops.append((q, r))
    spray_streams(rng, fs, rays, dict(st, dots=st.get("dots", 0.0) * 0.6))
    return fs


def lip_foam(rng, wv, st):
    if st.get("foam_model", "crown") == "v1":
        return lip_foam_v1(rng, wv, st)
    return lip_crown(rng, wv, st)
