"""sea=v2: the field of non-breaking rows (docs/SEA.md §3). sea.py (v1) is
not used or changed.

  plan     swell groups in depth (one dominant row per group of 3-5, the
           nearest group led by its dominant row), light/dark patches
           (flat printed bokashi, horizontal linear ramps), a horizon mist
           band. Own keyed stream (comp, "sea", "plan"), fixed draws.
  rows     each row is a graph y(x): a peaked profile on a chirped phase,
           under an envelope with 1-3 broad maxima (canvas units, so wider
           frames get more groups). Own keyed stream (comp, "sea", "row", k).
  waves    every breaker drawn by the depth callback is registered
           (compose._sea_reg); the next 1-3 rows dip in a trough under its
           face (lowered, humps flattened), never below its body; the row in
           front of a distant breaker gets a shoulder that covers part of its
           body tails (slab_fix=1: the tails are trimmed and the lower body
           fades into the row behind, docs/SEA.md §13). Raises never enter
           the hero's face-to-lip span. No draws.
  marks    by depth: near rows (d < 0.3) pinching bands, middle rows short
           strokes, far rows (d < 0.85) fragments on dominant rows only,
           beyond that nothing. One quiet crest treatment per row (lit edge,
           broken key line or none) over part of its humps; fringe (<= 1
           cluster) and flecks (<= 2) as accents on dominant rows. Private
           generators per mark family, so mark controls never move geometry.
  agitation  (docs/TURBULENT.md §4-5, storm=v2 only; 0 = the code path and
           draws above, unchanged) choppier rows: shorter, more chirped
           wavelength, steeper crests less flattened with depth, a higher
           amplitude floor, 2-4 envelope maxima on a lower floor, groups of
           2-4. The fringe/fleck accents give way to whitecaps limited to
           the hump (fringe seated on the crest, a lit front slope, foam
           streaks trailing down the back, spray lines off near crests), all
           toward the wind; far rows get broken flecks fading out by FAR_D.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from . import geom as G
from . import seamarks as SM
from .rng import Noise1D
from .waveart import mix, _emit_foam

T_EXP = 1.3              # row spacing in t: fewer, larger rows near the viewer
NEAR_D, MID_D, FAR_D = 0.3, 0.6, 0.85
DIP = 0.15               # trough depth, in wave scales, for the first row in front
DIP_FALL = (1.0, 0.55, 0.25)
PATCH_MAX = 3
FRINGE_CAP, FLECK_CAP = 1, 2
MID_LINES = 35                 # middle-field fine lines per row per canvas unit of width, at the front


class _Id:
    S = 1.0

    def __call__(self, P):
        return np.asarray(P, float)


IDENT = _Id()


AG_STEEP = 0.18                          # agitated rows: amplitude <= this x wavelength
HAZE_NEAR, HAZE_D = 0.35, (0.45, 0.85)   # agitated: near/middle rows keep tone; the haze ramps in over HAZE_D


def fade_of(d, aer, ag=0.0):
    """Aerial fade toward the mist at depth d (rows; storm breakers scale
    it). Agitated (ag > 0): the near and middle rows keep their tone and
    contrast (HAZE_NEAR of the fade up to HAZE_D[0]), the full haze only
    over the far rows (by HAZE_D[1])."""
    f = float(np.clip(d * aer * 1.1, 0, 0.95))
    if ag > 0:
        u = float(np.clip((d - HAZE_D[0]) / (HAZE_D[1] - HAZE_D[0]), 0, 1))
        f *= HAZE_NEAR + (1 - HAZE_NEAR) * u * u * (3 - 2 * u)
    return f


def _roles(rng, n, ag=0.0):
    """Role factor per row (index 0 = farthest). Groups of 3-5 from the
    nearest row back (2-4 when agitated); the nearest group is led by its
    nearest row. Fixed draws: 2n + 2n."""
    glen = rng.integers(3, 6, size=n)
    if ag > 0:
        glen = glen - 1
    goff = rng.uniform(size=n)
    fdom = rng.uniform(1.6, 2.2, size=n)
    fmin = rng.uniform(0.4, 0.8, size=n)
    dom = np.zeros(n, bool)
    k, g = n - 1, 0
    while k >= 0:
        L = int(glen[g])
        j = 0 if g == 0 else int(goff[g] * L)
        if k - j >= 0:
            dom[k - j] = True
        k -= L
        g += 1
    return dom, np.where(dom, fdom, fmin)


def _patches(rng, A, disks):
    """Up to PATCH_MAX patches (x centre, half width, depth range, kind,
    strength) plus an optional light column under a low sun or moon.
    Fixed draws: 1 + 7 * PATCH_MAX + 3."""
    n = int(rng.integers(1, PATCH_MAX + 1))
    out = []
    for k in range(PATCH_MAX):
        xc, hw, dc, ds = rng.uniform(0, A), rng.uniform(0.18, 0.5), rng.uniform(0.2, 0.8), rng.uniform(0.15, 0.35)
        light, a, side = rng.uniform() < 0.7, rng.uniform(0.35, 0.6), rng.uniform()
        if k < n:
            out.append(dict(xc=xc, hw=hw, d0=dc - ds / 2, d1=dc + ds / 2, light=light, a=a))
    u, f, a = rng.uniform(), rng.uniform(1.5, 3.0), rng.uniform(0.25, 0.4)
    if disks and u < 0.5:
        (cx, cy), r = disks[0]
        out.append(dict(xc=cx, hw=r * f, d0=0.45, d1=1.0, light=True, a=a))
    return out


def _profile(rng, A, y, amp, lam, sharp, chaos, depth=0.0, ag=0.0):
    """A row as a graph: xs, ys, crest indices, local half-wavelength.
    Fixed draws: 1 + 1 + 6 + 1 + 3 * 3 + 6 = 24 (agitated: 27, a fourth
    envelope maximum)."""
    xs = np.linspace(-0.15, A + 0.15, int((A + 0.3) / 0.002) + 1)
    nb = int(rng.integers(1, 4))
    floor = rng.uniform(0.15, 0.35)
    if ag > 0:                  # crests break up along the row: more maxima, a lower floor
        nb, floor = nb + 1, floor * (1 - 0.5 * ag)
    ch = Noise1D(rng, 3, (1.0 + 2.5 * ag) / 0.9, 1.0, 1.0)             # 6 draws (agitated: faster chirp)
    ph0 = rng.uniform(0, 2 * np.pi)
    env = np.zeros(len(xs))
    for j in range(4 if ag > 0 else 3):
        c, w, a = rng.uniform(-0.1, A + 0.1), rng.uniform(0.4, 1.2), rng.uniform(0.6, 1.0)
        if ag > 0:
            w *= 1 - 0.4 * ag                                              # shorter groups along the row
        if j < nb:
            env = np.maximum(env, a * np.exp(-((xs - c) / (0.5 * w)) ** 2))
    jit = Noise1D(rng, 3, 3.0 * (1 + ag), 1.0, 0.25 * (0.4 + chaos) * (1 + 1.8 * ag))   # 6 draws
    # far rows: a flatter envelope (low, even swells; isolated humps there
    # read as distant hills or spikes); agitated far rows stay irregular chop
    floor = floor + (1 - floor) * 0.65 * (1 - 0.5 * ag) * float(np.clip((depth - 0.4) / 0.35, 0, 1))
    E = floor + (1 - floor) * env
    lam_x = lam * np.exp(0.42 * (1 + 0.5 * ag) * np.clip(ch(xs), -1.2, 1.2))
    a = ph0 + np.concatenate([[0.0], np.cumsum(2 * np.pi / lam_x[:-1] * np.diff(xs))])
    p = 1.0 + 2.2 * sharp
    s = ((1 + np.cos(a)) / 2) ** p
    lo, hi = (0.6 - 0.35 * ag, 1.4 + 0.05 * ag)          # agitated: crest heights vary crest to crest
    ys = y + amp * E * (s - 0.35) * np.clip(1 + jit(xs), lo, hi)
    return xs, ys, a, E, lam_x


def _crests(a, ys, E, min_e=0.3):
    c = np.cos(a)
    idx = np.where((c[1:-1] > c[:-2]) & (c[1:-1] >= c[2:]))[0] + 1
    return idx[E[idx] > min_e]


def _top_profile(P, xs):
    """Upper outline of a polygon sampled on xs (NaN outside its x range)."""
    P = np.asarray(P, float)
    dx = xs[1] - xs[0]
    b = np.clip(((P[:, 0] - xs[0]) / dx).astype(int), 0, len(xs) - 1)
    h = np.full(len(xs), -np.inf)
    np.maximum.at(h, b, P[:, 1])
    ok = np.isfinite(h)
    if ok.sum() < 2:
        return np.full(len(xs), np.nan)
    i0, i1 = np.where(ok)[0][[0, -1]]
    out = np.full(len(xs), np.nan)
    out[i0:i1 + 1] = np.interp(np.arange(i0, i1 + 1), np.where(ok)[0], h[ok])
    return out


# slab_fix (docs/SEA.md §13): a distant breaker's body polygon closes far
# below its waterline (flat tails, vertical ends, a bottom at y=-3), in its
# own lighter tone. Under slab_fix its lower body fades (bokashi, opaque)
# from its own colour at SLAB_TOP into the colour of the row behind it at
# SLAB_FADE, and its tails end in a taper: every non-foam op is cut above a
# curve that is flat under the hump (the run of the top outline above
# SLAB_ON holding its peak) and rises by a smoothstep over SLAB_TAPER
# beyond it to SLAB_TOP, so nothing is left of the tails. Bands, engraving
# and key lines are cut at SLAB_MARK. Local units (wave scales); no draws.
SLAB_ON, SLAB_TOP, SLAB_FADE, SLAB_SKIRT, SLAB_MARK, SLAB_TAPER = 0.05, 0.2, -0.3, -0.35, 0.05, 0.5
SLAB_MARKS = ("band", "contour", "key")
SLAB_OVERLAP = 0.05          # share of the skirt-to-row band on another wave's body
SLAB_KEY_TAPER = 0.15        # key lines narrow to zero over this arc length before the mark cut


def slab_cut(wv, pl, level, n=400, with_w=False):
    """Canvas cut curve (x ascending) at `level` under the hump, or None;
    with_w: also its hump weight (1 under the hump, easing to 0)."""
    B = np.asarray(wv.body, float)
    xs = np.linspace(B[:, 0].min(), B[:, 0].max(), n)
    hb = np.nan_to_num(_top_profile(B, xs), nan=-9.0)
    on = hb > SLAB_ON
    if not on.any():
        return None
    j = int(np.argmax(hb))
    a = j - int(np.argmin(on[j::-1])) + 1 if not on[:j + 1].all() else 0
    b = j + int(np.argmin(on[j:])) - 1 if not on[j:].all() else n - 1
    dist = np.maximum(np.maximum(xs[a] - xs, xs - xs[b]), 0.0)
    u = np.clip(dist / SLAB_TAPER, 0, 1)
    w = 1 - u * u * (3 - 2 * u)               # 1 under the hump, 0 beyond the taper
    c = SLAB_TOP - (SLAB_TOP - level) * w
    C = pl(np.stack([xs, c], 1))
    o = np.argsort(C[:, 0])
    return (C[o], w[o]) if with_w else C[o]


def _clamp_poly(P, C, step):
    """Raise every point of P below the curve C onto it; edges with an end
    below it are subdivided first (step), so the new lower outline follows
    the curve. Points above it are kept as they are."""
    P = np.asarray(P, float)
    if len(P) < 3:
        return P
    cut = lambda x: np.interp(x, C[:, 0], C[:, 1])
    below = P[:, 1] < cut(P[:, 0])
    if not below.any():
        return P
    out = []
    for p0, p1, b0, b1 in zip(P, np.roll(P, -1, 0), below, np.roll(below, -1)):
        out.append(p0[None])
        if b0 or b1:
            m = int(np.ceil(np.hypot(*(p1 - p0)) / step))
            if m > 1:
                out.append(p0 + (p1 - p0) * np.linspace(0, 1, m + 1)[1:-1, None])
    R = np.concatenate(out)
    R[:, 1] = np.maximum(R[:, 1], cut(R[:, 0]))
    return R


def _taper_ribbon(P, C, run):
    """A key-line ribbon (G.ribbon: n points along one side, then the other
    side reversed) whose width eases to zero over arc length `run` before
    its centreline meets the curve C, so the line ends in a point instead
    of being sliced off by the cut. Width is only ever reduced."""
    P = np.asarray(P, float)
    n = len(P) // 2
    if n < 3 or len(P) != 2 * n:
        return P
    a, b = P[:n], P[n:][::-1]
    c, h = 0.5 * (a + b), 0.5 * (a - b)
    below = c[:, 1] < np.interp(c[:, 0], C[:, 0], C[:, 1])
    if not below.any():
        return P
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(c, axis=0).T))])
    d = np.min(np.abs(s[:, None] - s[below][None, :]), axis=1)
    u = np.clip(d / run, 0, 1)
    h = h * (u * u * (3 - 2 * u))[:, None]
    return np.concatenate([c + h, (c - h)[::-1]])


def _grad_col(o, y):
    """Colour of a vertical gradient op at canvas height y (cairo pads)."""
    y0, y1 = o["p0"][1], o["p1"][1]
    t = float(np.clip((y - y0) / (y1 - y0), 0, 1)) if y1 != y0 else 0.0
    st = o["stops"]
    if t <= st[0][0]:
        return st[0][1]
    for (ta, ca, _), (tb, cb, _) in zip(st[:-1], st[1:]):
        if ta <= t <= tb:
            return mix(ca, cb, 0.0 if tb == ta else (t - ta) / (tb - ta))
    return st[-1][1]


def _fade_stops(o, row, pl, n=24):
    """The body gradient re-anchored to end at SLAB_SKIRT: its own colour
    above SLAB_TOP (its stops kept, so unchanged there), the row's colour
    below SLAB_FADE, a smoothstep blend between; opaque throughout."""
    y0, y1 = o["p0"][1], o["p1"][1]
    y2 = pl.y0 + SLAB_SKIRT * pl.S
    yt, yf = pl.y0 + SLAB_TOP * pl.S, pl.y0 + SLAB_FADE * pl.S
    T = lambda y: (y0 - y) / (y0 - y2)
    ys = {y0 - t * (y0 - y1) for t, _, _ in o["stops"]} | {yt, yf, y2}
    ys |= set(np.linspace(yt, y2, n).tolist())
    if row is not None:
        ys |= {row["p0"][1] + t * (row["p1"][1] - row["p0"][1]) for t, _, _ in row["stops"]}
    ys = sorted((y for y in ys if y2 <= y <= y0), reverse=True)
    stops = []
    for y in ys:
        c = _grad_col(o, y)
        if row is not None and y < yt:
            u = float(np.clip((yt - y) / (yt - yf), 0, 1))
            c = mix(c, _grad_col(row, y), u * u * (3 - 2 * u))
        stops.append((float(np.clip(T(y), 0, 1)), c, 1))
    return (o["p0"], (o["p0"][0], y2)), stops


def trim_breaker(sc, i0, i1, wv, pl):
    """slab_fix for one distant breaker (ops i0..i1 at its depth): its body
    is cut at the SLAB_SKIRT curve and its gradient fades into the colour of
    the row behind it (the last row drawn before it); bands, engraving and
    key lines are cut at the SLAB_MARK curve, key lines narrowing to a point
    over SLAB_KEY_TAPER before it. Foam, foam key and spray are
    untouched; ops are edited in place (none added or removed). Returns
    the record slab_rise needs, or None (no hump, or no body op)."""
    Cs, Cm = slab_cut(wv, pl, SLAB_SKIRT), slab_cut(wv, pl, SLAB_MARK)
    if Cs is None:
        return None
    step = 0.03 * pl.S
    for i in range(i0, i1):
        o = sc.ops[i]
        if o.get("depth") != pl.depth:
            continue
        if o["tag"] in SLAB_MARKS:
            if o["tag"] == "key" and "pts" in o:
                o["pts"] = _taper_ribbon(o["pts"], Cm, SLAB_KEY_TAPER * pl.S)
            if "pts" in o:
                o["pts"] = _clamp_poly(o["pts"], Cm, step)
            elif "polys" in o:
                o["polys"] = [_clamp_poly(q, Cm, step) for q in o["polys"]]
    bi = next((i for i in range(i0, i1) if sc.ops[i]["tag"] == "body" and sc.ops[i]["k"] == "grad"
               and sc.ops[i].get("depth") == pl.depth), None)
    if bi is None:
        return None
    row = next((o for o in reversed(sc.ops[:i0]) if o["tag"] == "swell" and o["k"] == "grad"
                and o.get("depth", 0) > pl.depth), None)
    o = sc.ops[bi]
    (o["p0"], o["p1"]), o["stops"] = _fade_stops(o, row, pl)
    o["pts"] = _clamp_poly(o["pts"], Cs, step)
    return dict(i0=i0)


def slab_rise(sc, e, xs, ys, cover=0.05, cap=2.0, slope=3.0):
    """slab_fix, at the first row drawn in front of a trimmed breaker. Over
    open sea its faded skirt already ends in the colour of the row behind.
    If instead the skirt stands over another wave drawn before it (a twin,
    the hero, a farther breaker), more than SLAB_OVERLAP of the band between
    the skirt and this row lies on that wave's body: the row then rises in
    a broad swell (width `slope` x its height on each side) to `cover` above
    the skirt under the hump, capped at `cap` wave scales. Returns the
    raise (or None). Geometry only; no draws."""
    from shapely.geometry import Polygon, Point
    from shapely import make_valid, union_all
    from shapely.prepared import prep
    pl, S = e["pl"], e["pl"].S
    Cs, w = slab_cut(e["wv"], pl, SLAB_SKIRT, with_w=True)
    hump = w > 0.5
    if not hump.any():
        return None
    xa, xb = float(Cs[hump, 0].min()), float(Cs[hump, 0].max())
    behind = [make_valid(Polygon(o["pts"])) for o in sc.ops[:e["slab"]["i0"]]
              if o["tag"] == "body" and o["k"] == "grad" and o.get("depth", 0) > pl.depth and len(o["pts"]) > 2]
    sk = lambda x: np.interp(x, Cs[:, 0], Cs[:, 1])
    rw = lambda x: np.interp(x, xs, ys)
    qx = np.linspace(xa, xb, 24)
    pts = [(x, rw(x) + f * (sk(x) - rw(x))) for x in qx if sk(x) > rw(x) for f in (0.15, 0.4, 0.65, 0.9)]
    if not behind or not pts:
        return None
    B = prep(union_all([g.buffer(0) for g in behind]))
    if np.mean([B.contains(Point(q)) for q in pts]) <= SLAB_OVERLAP:
        return None
    m = (xs >= xa) & (xs <= xb)
    rz = np.zeros(len(xs))
    rz[m] = np.clip(sk(xs[m]) + cover * S - ys[m], 0, cap * S)
    h = float(rz.max())
    if h <= 0:
        return None
    ia, ib = np.where(m)[0][[0, -1]]
    W = max(slope * h, 0.5 * S)
    for side, i_, sl in ((-1, ia, slice(0, ia)), (1, ib, slice(ib + 1, None))):
        u = np.clip(np.abs(xs[sl] - xs[i_]) / W, 0, 1)
        rz[sl] = np.maximum(rz[sl], rz[i_] * (1 - u * u * (3 - 2 * u)))
    return rz


def _wave_info(e, y_row):
    """Face foot, lip tip and body polygon of a registered wave, canvas."""
    wv, pl = e["wv"], e["pl"]
    if wv.lip is None:
        return None
    face = pl(wv.face)
    tip = pl(np.asarray(wv.lip)[-1])
    j = int(np.argmin(np.abs(face[:, 1] - y_row)))
    xf = float(face[j, 0]) if face[:, 1].min() <= y_row else float(face[np.argmin(face[:, 1]), 0])
    return xf, tip, pl(wv.body)


WC_CAP = (10, 7)           # whitecaps per row: near, middle
WC_P = (1.0, 0.85)         # share of humps whitecapped at full agitation: dominant, other rows
WC_MIN = 0.1               # a hump whitecaps only if it stands this high (share of the row amplitude)
SPRAY_CAP = 2              # spray lines per near row
WC_HMAX = 0.032            # whitecap band depth cap (frame heights; near, before the depth factor)
WC_ASP = 7                 # whitecap: length >= WC_ASP x band depth (fragments: 6)
RUN_W = (0.3, 1.05)        # long runs: band depth at their ends, at the break (share of h)
BREAK_W = (0.5, 1.1)       # short breaks: the same, milder
WC_KIND = (0.4, 0.7)       # whitecap variety: short break below, long run below, fragments above
OW_K = 1.0                 # a breaker masks this row's whitecaps only if its foot is within OW_K amplitudes above the crest
SPENT_P = 0.75             # share of registered breakers (at full agitation) leaving a spent-wave patch


def _mark(sc, n0, kind):
    """Label the ops drawn since n0 as one sea mark (visible-area measures);
    `mark_id` tells the ops of one mark from its neighbours (curl_clip).
    Metadata only: the drawing is unchanged."""
    m = sc.meta["mark_seq"] = sc.meta.get("mark_seq", 0) + 1
    for o in sc.ops[n0:]:
        o["mark"] = kind
        o["mark_id"] = m


def curl_opening(wv):
    """A breaker's curl opening in its local frame (no draws): the region
    under the lip, bounded by the lip underside and the face (wv.inner, from
    the tip back past the cavity) and closed by the vertical chord from the
    face back up to the tip. None for a wave with no overhang."""
    if wv is None or wv.inner is None or wv.lip is None:
        return None
    inn, tx = wv.inner, float(wv.lip[-1][0])
    xs = inn[:, 0]
    k = int(np.argmax(xs > tx + 1e-9))
    back = np.nonzero(xs[k:] <= tx)[0] if xs[k] > tx else []
    if not len(back):
        return None
    m = k + int(back[0])
    a, b = inn[m - 1], inn[m]
    q = a + (tx - a[0]) / (b[0] - a[0]) * (b - a)
    return np.vstack([inn[:m], q])


CURL_MARKS = ("whitecap", "patch")
CURL_COVER = ("swell", "body", "sea")   # opaque fills that hide what is drawn before them
CURL_MIN = 4e-5            # visible canvas area (frame heights squared) a mark must show in an opening (~90 px² at 1500 px high)


def curl_clip(sc, brk, mode=1):
    """curl_clip=1, after the sea is drawn: a whitecap or spent-wave patch
    on a row behind a breaker that shows through the breaker's curl opening
    is not drawn; its ops are dropped whole, because a cut at the opening's
    chord would leave a straight-edged stub under the lip. 'Shows' means
    the mark's area inside the opening, less every opaque row or body drawn
    after it (CURL_COVER), exceeds CURL_MIN. brk: [(id, wv, pl, depth)] for
    the breakers; their ops carry o["brk"] = id. Uses only the breakers' own
    geometry, no draws. mode=2 (comparison): instead of dropping them,
    cut the openings out of those marks' fills (the rest stays, with a
    straight edge at the chord). Returns {mark kind: number dropped/cut}."""
    from shapely.geometry import Polygon
    from shapely import union_all
    ops = sc.ops
    first = {}
    for i, o in enumerate(ops):
        if "brk" in o and o["brk"] not in first:
            first[o["brk"]] = i
    covers = [(i, o) for i, o in enumerate(ops) if o["tag"] in CURL_COVER and o["k"] in ("fill", "grad")
              and o.get("a", 1.0) >= 1.0]
    poly = lambda P: Polygon(P).buffer(0)
    area, holes = {}, {}
    for bid, wv, pl, depth in brk:
        loc = curl_opening(wv)
        if loc is None or bid not in first:
            continue
        hole = poly(pl(loc))
        if hole.is_empty:
            continue
        i0 = first[bid]
        x0, y0, x1, y1 = hole.bounds
        for i in range(i0):
            o = ops[i]
            if o.get("mark") not in CURL_MARKS or o.get("depth", 0.0) <= depth or o["k"] != "fill":
                continue
            P = o["pts"]
            if P[:, 0].max() < x0 or P[:, 0].min() > x1 or P[:, 1].max() < y0 or P[:, 1].min() > y1:
                continue
            g = poly(P).intersection(hole)
            if g.area <= 0:
                continue
            cov = [poly(c["pts"]) for j, c in covers if j > i]
            cov = [c for c in cov if c.intersects(g)]
            if cov:
                g = g.difference(union_all(cov))
            key = (o["mark"], o["mark_id"])
            area[key] = area.get(key, 0.0) + g.area
            holes.setdefault(o["mark_id"], []).append(hole)
    drop = {m for (k, m), a in area.items() if a > CURL_MIN}
    if drop and mode == 2:
        new = []
        for o in ops:
            if o.get("mark_id") in drop and o["k"] == "fill":
                g = poly(o["pts"]).difference(union_all(holes[o["mark_id"]]))
                for q in getattr(g, "geoms", [g]):
                    if q.geom_type == "Polygon" and q.area > 0:
                        new.append(dict(o, pts=np.asarray(q.exterior.coords)[:-1]))
            else:
                new.append(o)
        sc.ops[:] = new
    elif drop:
        sc.ops[:] = [o for o in ops if o.get("mark_id") not in drop]
    out = {k: sum(1 for (kk, m), a in area.items() if kk == k and m in drop) for k in CURL_MARKS}
    sc.meta["curl_dropped"] = out
    return out


def _whitecaps(sc, rng, meta, k, depth, dom, ag, wind, line, xs, ys, y, amp, E, ci, lam_x, nomark, band, st, pal,
               fd, deep, light):
    """Agitated crests (docs/TURBULENT.md §5.2): whitecaps limited to the
    hump, toward the wind. Each is the crest itself breaking
    (seamarks.crest_break: white along the row line, mostly on the wind
    side, ink on its lower edge only, its top tearing downwind) over a lit
    front slope; a short break, a longer run or 2-3 fragments; behind it sometimes 1-3 foam streaks trailing
    down the back slope; off a few near crests a short row of spray
    droplets. Far rows: broken flecks fading out by FAR_D. Private
    generator; draws not fixed."""
    ok = ci[~nomark[ci]]
    if not len(ok):
        return
    foam_c = mix(pal["foam"], pal["mist"], fd * 0.5)
    if depth >= MID_D:
        u_d = (depth - MID_D) / (FAR_D - MID_D)
        n0 = len(sc.ops)
        nfl = SM.flecks(sc, rng, line[ok] + [0, 0.0015], 0.0013 * (1 - 0.5 * depth), mix(foam_c, pal["mist"], 0.3 * u_d),
                        depth, n_max=6, p=ag * 0.75 * (1 - u_d))
        _mark(sc, n0, "fleck")
        meta["accents"] += [dict(row=k, kind="fleck")] * nfl
        return
    near = depth < NEAR_D
    cap = WC_CAP[0 if near else 1]
    p_wc = min(1.0, 1.3 * ag * WC_P[0 if dom else 1] * float(np.clip(st["foam"] / 0.7, 0, 1.3))
               * (1 - 0.35 * depth / MID_D))
    # the humps that actually stand up (crest heights vary crest to crest)
    hgt = (ys[ok] - y) / max(amp, 1e-9)
    order = ok[np.argsort(-hgt)][np.sort(hgt)[::-1] > WC_MIN]
    nrm = G.lnormals(line)
    up = np.where(nrm[:, 1:2] < 0, -nrm, nrm)
    sarc = G.arclen(line)
    fpal = dict(pal, deep=deep, foam=foam_c, ink=mix(pal["ink"], pal["mist"], fd * 0.6))
    dx = xs[1] - xs[0]
    cnt = nspray = 0
    taken = np.zeros(len(xs), bool)
    for i in order:
        u, hf, lf, us, ns_, sp_ = (rng.uniform() for _ in range(6))
        if cnt >= cap or u > p_wc:
            continue
        L = lam_x[i]
        # the band's depth, sized from the wavelength (the amplitude is
        # capped by steepness); the near ones capped (none reads as an object)
        h = float(np.clip(L * (0.08 + 0.05 * E[i] * hf), 0.004, WC_HMAX)) * (1 - 0.5 * depth)
        if h < st["minw"] * 3:
            continue
        # variety: a short break, a longer run, or fragments along the crest
        kind = "break" if lf < WC_KIND[0] else ("run" if lf < WC_KIND[1] else "frag")
        ln = L * (rng.uniform(0.5, 0.65) if kind == "break" else rng.uniform(0.75, 0.95) if kind == "run"
                  else rng.uniform(0.7, 0.9))
        # along the crest line from the crest down the wind side (white on
        # both flanks of a peak reads as a gull or a snow cap); the back is
        # the torn dashes
        back, front = min(0.1 * ln, 0.08 * L), min(0.9 * ln, 0.95 * L)
        # long and thin: a band deeper than 1/WC_ASP of its length reads as an object
        h = min(h, (back + front) / WC_ASP)
        lo_, hi_ = sorted((xs[i] - wind * back, xs[i] + wind * front))
        mm = np.where((xs >= lo_) & (xs <= hi_))[0]
        if len(mm) < 7 or nomark[mm].any():
            continue
        # stop short of a whitecap already on this row: two touching read as
        # one long even ribbon (s11 portrait)
        tk = np.where(taken[mm])[0]
        if len(tk):
            seq_ = mm if wind > 0 else mm[::-1]
            first = np.where(taken[seq_])[0][0]
            mm = np.sort(seq_[:max(first - int(0.12 * L / dx), 0)])
            if len(mm) < 7 or abs(xs[mm[-1]] - xs[mm[0]]) < 0.3 * L:
                continue
            h = min(h, abs(xs[mm[-1]] - xs[mm[0]]) / WC_ASP)
            if kind == "run":
                kind = "break"
        taken[mm] = True
        # the lit front slope the white grows out of
        mf = np.where((xs * wind >= xs[i] * wind) & (xs * wind <= (xs[i] + wind * 0.3 * L) * wind))[0]
        n0 = len(sc.ops)
        if len(mf) > 4:
            SM.lit_edge(sc, line[mf], h * 1.2 + st["rim"], st["stripe"] * (1.6 - 1.2 * depth),
                        mix(pal["pale"] if near else pal["light"], pal["mist"], fd * 0.7), depth, alpha=0.8 - 0.4 * depth)
        # the white: the crest itself breaking (seamarks.crest_break), the
        # row's line running into it, ink on its lower edge only
        nd = int(rng.integers(0, 4)) if near else 0
        if kind == "frag":
            # 2-3 pieces along the stretch with gaps, shrinking downwind
            npc = int(rng.integers(2, 4))
            cuts = np.sort(rng.uniform(0.15, 0.85, npc - 1))
            edges = np.concatenate([[0.0], cuts, [1.0]])
            seq = mm if wind > 0 else mm[::-1]
            for q in range(npc):
                a_, b_ = edges[q] + 0.06, edges[q + 1] - 0.06
                part = np.sort(seq[int(a_ * (len(seq) - 1)):int(b_ * (len(seq) - 1)) + 1])
                if len(part) >= 6:
                    hp = min(h * (0.85 - 0.2 * q) * rng.uniform(0.8, 1.1), abs(xs[part[-1]] - xs[part[0]]) / 6)
                    meta["fringe_area"] += SM.crest_break(sc, rng, line, part[0], part[-1] + 1, up, hp, wind, st,
                                                          fpal, depth, tear=q == npc - 1, drops=nd if q == npc - 1 else 0)
        elif kind == "run":
            # a long run: heaviest at the break (near the crest), thinning to
            # both ends, cut by 0-2 gaps (an even band reads as a ribbon)
            seq = mm if wind > 0 else mm[::-1]                      # upwind -> downwind
            u_ = np.linspace(0, 1, len(seq))
            pk, wd = rng.uniform(0.2, 0.4), rng.uniform(0.25, 0.4)
            prof = RUN_W[0] + (RUN_W[1] - RUN_W[0]) * np.exp(-((u_ - pk) / wd) ** 2) * np.clip(u_ / 0.08, 0, 1)
            ng = int(rng.choice([0, 1, 1, 2]))
            gaps = np.sort(rng.uniform(0.3, 0.85, ng))
            gw = rng.uniform(0.04, 0.08, ng)
            edges = [0.0] + [g for c, w_ in zip(gaps, gw) for g in (c - w_ / 2, c + w_ / 2)] + [1.0]
            for q in range(ng + 1):
                a_, b_ = edges[2 * q], edges[2 * q + 1]
                if b_ - a_ < 0.08:
                    continue
                j0_, j1_ = int(a_ * (len(seq) - 1)), int(b_ * (len(seq) - 1)) + 1
                part, pw = seq[j0_:j1_], prof[j0_:j1_]
                if wind < 0:
                    part, pw = part[::-1], pw[::-1]
                if len(part) >= 6:
                    meta["fringe_area"] += SM.crest_break(sc, rng, line, part[0], part[-1] + 1, up, h, wind, st, fpal,
                                                          depth, tear=q == 0, drops=nd if q == ng else 0, wmul=pw)
        else:
            # a short break: heaviest near the crest too, milder
            u_ = np.linspace(0, 1, len(mm)) if wind > 0 else np.linspace(1, 0, len(mm))
            pk, wd = rng.uniform(0.3, 0.5), rng.uniform(0.35, 0.5)
            prof = BREAK_W[0] + (BREAK_W[1] - BREAK_W[0]) * np.exp(-((u_ - pk) / wd) ** 2)
            meta["fringe_area"] += SM.crest_break(sc, rng, line, mm[0], mm[-1] + 1, up, h, wind, st, fpal, depth,
                                                  drops=nd, wmul=prof)
        _mark(sc, n0, "whitecap")
        cnt += 1
        meta["accents"].append(dict(row=k, kind="whitecap"))
        # foam streaks trailing down the back slope (upwind of the crest)
        if us < 0.55:
            for q in range(1 + int(ns_ * 2.999)):
                a0 = (0.06 + 0.12 * q + 0.05 * rng.uniform()) * L
                Ls = L * rng.uniform(0.25, 0.55) * (1 - 0.2 * q)
                x0, x1 = xs[i] - wind * a0, xs[i] - wind * (a0 + Ls)
                m2 = (xs >= min(x0, x1)) & (xs <= max(x0, x1))
                if m2.sum() < 5 or nomark[m2].any():
                    continue
                seg = line[m2]
                tl = np.abs(seg[:, 0] - x0) / max(Ls, 1e-9)
                off = (0.12 + 0.35 * tl + 0.1 * q) * max(amp * E[i], 2 * dx)
                cpts = np.stack([seg[:, 0], seg[:, 1] - off], 1)
                w = st["stripe"] * (0.9 - 0.5 * depth) * rng.uniform(0.6, 1.0) * G.taper(np.linspace(0, 1, len(cpts)), 0.2, 0.5)
                sc.fill(G.ribbon(G.smooth(cpts, 2), w), mix(foam_c, light, 0.35), "contour",
                        alpha=0.65 * (1 - 0.5 * depth / MID_D), depth=depth)
                _mark(sc, len(sc.ops) - 1, "streak")
                meta["accents"].append(dict(row=k, kind="streak"))
        # spray: a short row of droplets blown off a near crest, downwind
        if near and nspray < SPRAY_CAP and sp_ < 0.45 * ag:
            # sized as before the crest-break whitecaps (round 4), not from the thin band
            h = float(np.clip(L * (0.14 + 0.1 * E[i] * hf), 0.01, 0.06)) * (1 - 0.55 * depth)
            front = min(0.85 * h * (10.0 + 6.0 * lf), 0.38 * L)
            c0 = line[i] + [wind * 0.4 * front, 0.8 * h]
            nd = int(rng.integers(5, 10))
            run = L * rng.uniform(0.25, 0.45)
            n0 = len(sc.ops)
            for q in range(nd):
                f = (q + rng.uniform(0.2, 0.8)) / nd
                c = c0 + [wind * run * f, h * (1.2 * f - 2.0 * f * f) + rng.normal(0, 0.3 * h)]
                r_ = h * 0.22 * (1 - 0.6 * f) * rng.uniform(0.6, 1.2)
                sc.fill(G.ellipse(c, r_ * 1.6, r_, 0.0, 12), foam_c, "foam", depth=depth)
            _mark(sc, n0, "spray")
            nspray += 1
            meta["accents"].append(dict(row=k, kind="spray"))


def _spent(sc, rng, meta, k, e, line, xs, y, amp, depth, wind, nomark, up, sarc, st, fpal, foam_c, light):
    """Spent-wave stand-in (docs/TURBULENT.md §11): on the first row drawn
    in front of a registered breaker, behind its back (local +x), a foam
    patch lying in the trough - 2-4 low flat runs of broken white
    (seamarks.crest_break, untorn) - with 2-4 broken streaks trailing
    upwind (the whitecap streak). Private generator; draws not fixed."""
    wv, pl = e["wv"], e["pl"]
    if rng.uniform() > SPENT_P or wv.lip is None:
        return
    B = pl(wv.body)
    up_ = B[B[:, 1] > y]
    if not len(up_):
        return
    S, bd = pl.S, pl.dir
    xb = float(up_[np.argmax(up_[:, 0] * bd), 0])                       # its back foot on this row
    Lp = S * rng.uniform(0.5, 1.0)
    h = float(np.clip(0.12 * S, 0.006, 0.035)) * (1 - 0.4 * depth)
    if h < st["minw"] * 3:
        return
    n0 = len(sc.ops)
    nl = int(rng.integers(2, 5))
    for j in range(nl):
        c = xb + bd * Lp * (0.1 + 0.8 * (j + rng.uniform(0.2, 0.8)) / nl)
        ln = Lp * rng.uniform(0.2, 0.35)
        mm = np.where(np.abs(xs - c) <= 0.5 * ln)[0]
        if len(mm) < 7 or nomark[mm].any():
            continue
        SM.crest_break(sc, rng, line, mm[0], mm[-1] + 1, up, 0.8 * h * rng.uniform(0.6, 1.0), wind, st, fpal, depth,
                       lift=0.3, tear=False)
    for q in range(int(rng.integers(2, 5))):
        a0 = xb + bd * Lp * rng.uniform(0.2, 0.9)
        Ls = Lp * rng.uniform(0.3, 0.7)
        x1 = a0 - wind * Ls
        m2 = (xs >= min(a0, x1)) & (xs <= max(a0, x1))
        if m2.sum() < 5 or nomark[m2].any():
            continue
        seg = line[m2]
        off = max(amp, 0.004) * rng.uniform(0.15, 0.6)
        cpts = np.stack([seg[:, 0], seg[:, 1] - off], 1)
        w = st["stripe"] * (1.3 - 0.5 * depth) * rng.uniform(0.6, 1.0) * G.taper(np.linspace(0, 1, len(cpts)), 0.2, 0.5)
        sc.fill(G.ribbon(G.smooth(cpts, 2), w), mix(foam_c, light, 0.2), "contour", alpha=0.85, depth=depth)
    if len(sc.ops) > n0:
        _mark(sc, n0, "patch")
        meta["accents"].append(dict(row=k, kind="patch"))


def sea_field(sc, stream, A, yh, y_end, n, amp0, st, pal, foam=0.0, ripple=0.6, sharp=(0.4, 0.8),
              lam_scale=1.0, callback=None, sea_y=None, energy=0.6, agitation=0.0, wind=1):
    """wind: canvas x direction the agitated sea's whitecaps, streaks and
    spray travel (used only with agitation > 0)."""
    reg = sc.meta.setdefault("sea_reg", [])
    ag = float(agitation)
    prng = stream("plan")
    dom, gf = _roles(prng, n, ag)
    if ag > 0:                  # a higher floor: more rows carry weight
        gf = np.where(dom, 1 + (gf - 1) * (1 - 0.6 * ag), gf + 0.45 * ag * (1.0 - gf))   # and lower dominants
    patches = _patches(prng, A, sc.meta.get("disks"))
    mist_h, mist_a = prng.uniform(0.02, 0.05), prng.uniform(0.7, 0.9)
    aer = st.get("aerial", 0.7)
    fade_of_ = lambda d: fade_of(d, aer, ag)
    plane = np.array([[-0.1, yh], [A + 0.1, yh], [A + 0.1, y_end - 0.5], [-0.1, y_end - 0.5]])
    sc.grad(plane, (0, yh), (0, y_end), [(0, mix(pal["mid"], pal["mist"], aer), 1), (1, pal["mid"], 1)],
            "sea", depth=1.0)
    first_row = {}               # registry index -> first row index drawn after it
    tops = {}                    # registry index -> its body's top outline on the rows' xs (the same for every row)

    def top_of(i, e):
        if i not in tops:
            tops[i] = _top_profile(e["pl"](e["wv"].body), xs)
        return tops[i]
    meta = dict(rows=[], dips=[], shoulders=[], fringe_area=0.0, marks=[], accents=[])
    mist_done = False
    hero_span = None
    for k in range(n):
        u = (k + 1) / n
        t, tp = u ** T_EXP, (k / n) ** T_EXP
        y = yh - (yh - y_end) * t ** 1.35
        depth = 1.0 - t
        sp = (yh - y_end) * (t ** 1.35 - tp ** 1.35)
        if callback:
            callback(depth)
        for i in range(len(reg)):
            first_row.setdefault(i, k)
        if not mist_done and depth <= FAR_D:
            # horizon haze: one printed bokashi band over the far rows
            band = np.array([[-0.1, yh + 0.002], [A + 0.1, yh + 0.002], [A + 0.1, yh - mist_h], [-0.1, yh - mist_h]])
            sc.grad(band, (0, yh), (0, yh - mist_h), [(0, pal["mist"], mist_a), (1, pal["mist"], 0.0)],
                    "band", depth=0.95)
            mist_done = True
        r = stream("row", k)
        lam = (0.06 + 0.5 * t ** 1.3) * lam_scale * r.uniform(0.8, 1.25)
        shp = r.uniform(*sharp) * (1 - 0.6 * depth)
        if ag > 0:              # shorter, steeper: chop
            lam *= 1 - 0.35 * ag
            shp = shp / (1 - 0.6 * depth) * (1 - 0.6 * depth * (1 - 0.4 * ag))
        amp = (amp0 * (0.08 + 0.92 * t ** 1.6) + sp * 0.2) * gf[k]
        amp = min(amp, (1.6 - 0.9 * ag) * sp + 0.002)          # a dominant row never towers over its group
                                                               # (agitated: a peak above its neighbours reads as a hill)
        if ag > 0:              # steepness: a steep sinusoid reads as a row of triangles (a mountain range)
            amp = min(amp, AG_STEEP * lam)
        xs, ys, a, E, lam_x = _profile(r, A, y, amp, lam, shp, st["chaos"], depth, ag)
        mseed = int(r.integers(2 ** 62))
        # ---------------------------------------------------------- waves
        nomark = np.zeros(len(xs), bool)
        no_raise = np.zeros(len(xs), bool)
        for i, e in enumerate(reg):
            info = _wave_info(e, y)
            if info is None:
                continue
            xf, tip, body = info
            lo, hi = sorted((xf, float(tip[0])))
            if e["kind"] == "main":
                no_raise |= (xs > lo - 0.05) & (xs < hi + 0.05)
                hero_span = (lo, hi)
            since = k - first_row[i]
            if since >= len(DIP_FALL):
                continue
            s = e["pl"].S
            # one-sided trough, in front of the face: nothing behind the face
            # foot (the foot keeps its v1 rows, so foot_cover sees the same
            # foot), rising across the face foot to full depth under the lip,
            # easing out beyond the tip. The row meets the face on the rising
            # flank, so the edge across the face is a slope.
            sg = 1.0 if tip[0] >= xf else -1.0
            dd = (xs - xf) * sg                                   # distance from the face foot toward the lip
            span_ = abs(float(tip[0]) - xf)
            m0, w1, w2 = 0.03 * s, 0.35 * span_ + 0.05 * s, 0.3 * s
            sm = lambda u: np.clip(u, 0, 1) ** 2 * (3 - 2 * np.clip(u, 0, 1))
            bump = sm((dd + m0) / (w1 + m0)) * (1 - sm((dd - span_) / w2))
            m = bump > 1e-6
            if not m.any():
                continue
            c, hw = float(tip[0]), span_ + w2
            bm = body[(body[:, 0] * sg >= (xf - m0 * sg) * sg) & (body[:, 0] * sg <= (float(tip[0]) + w2 * sg) * sg)]
            yb = float(bm[:, 1].min()) if len(bm) else -9.0
            f = DIP_FALL[since]
            ys_flat = y + (ys - y) * (1 - 0.4 * bump * f)
            sel = bump > 0.3
            dmax = float(np.min((ys_flat[sel] - yb - 0.04 * s) / bump[sel])) if sel.any() else 0.0
            D = max(0.0, min(DIP * s * f, dmax))
            ys = ys_flat - D * bump
            if since == 0:
                nomark |= (xs > lo - 0.02) & (xs < hi + 0.02)
            meta["dips"].append(dict(row=k, kind=e["kind"], D=float(D), c=float(c), hw=float(hw)))
        for i, e in enumerate(reg):
            if e["kind"] != "far" or k - first_row[i] != 0 or sea_y is None:
                continue
            s = e["pl"].S
            hb = top_of(i, e)
            low = np.isfinite(hb) & (hb < sea_y(e["depth"]) + 0.3 * s)
            rz = np.where(low, np.clip(np.nan_to_num(hb) + 0.003 - ys, 0, 0.35 * s), 0.0)
            if rz.max() <= 0:
                continue
            mw = max(int(0.04 / (xs[1] - xs[0])), 3)
            rz = np.maximum(rz, gaussian_filter1d(maximum_filter1d(rz, 2 * mw + 1), mw / 2.0))
            rz[no_raise] = 0.0
            ys = ys + rz
            meta["shoulders"].append(dict(row=k, raise_max=float(rz.max())))
        for i, e in enumerate(reg):
            if e.get("slab") and k == first_row[i]:
                rz = slab_rise(sc, e, xs, ys)
                if rz is not None:
                    rz[no_raise] = 0.0
                    ys = ys + rz
                    meta.setdefault("slab_rises", []).append(dict(row=k, raise_max=float(rz.max())))
        line = np.stack([xs, ys], 1)
        spent = [i for i, e in enumerate(reg) if ag > 0 and k == first_row[i] and e["kind"] in ("far", "twin")]
        # ---------------------------------------------------------- fill
        fd = fade_of_(depth)
        deep, mid = mix(pal["deep"], pal["mist"], fd), mix(pal["mid"], pal["mist"], fd)
        light = mix(pal["light"], pal["mist"], fd * 0.8)
        top_c = deep if dom[k] else mix(deep, mid, 0.45)
        band = max(sp * 2.2, amp * 2.5)
        poly = np.concatenate([line, [[A + 0.2, y - 2.0], [-0.2, y - 2.0]]])
        sc.grad(poly, (0, y + amp * 0.5), (0, y - band), [(0, top_c, 1), (0.6, mid, 1), (1, mix(mid, light, 0.5), 1)],
                "swell", depth=depth)
        meta["rows"].append(dict(y=float(y), depth=float(depth), dominant=bool(dom[k]), amp=float(amp)))
        mk = lambda j: np.random.default_rng([mseed, j])
        # ---------------------------------------------------------- patches
        for q in patches:
            if not (q["d0"] <= depth <= q["d1"]):
                continue
            lg = float((sc.meta.get("params") or {}).get("patch_light", 1.0)) if q["light"] else 1.0
            col = mix(mix(pal["light"], pal["pale"], min(0.35 + 0.3 * (lg - 1), 0.8)), pal["mist"], fd * 0.5) \
                if q["light"] else mix(deep, pal["ink"], 0.3)
            bh = min(band * 0.75, 0.12)
            # a flat middle with a linear ramp at each end (a tent profile
            # shows a crease at its peak); one polygon with one 4-stop
            # gradient (abutting pieces leave antialiasing seams)
            av = q["a"] * (1 - 0.25 * depth)
            if ag > 0 and q["light"]:
                av *= 1 - 0.75 * min(ag / 0.75, 1.0)     # a light wash over the chop reads as haze, a pale hill (s9)
            if lg != 1.0:
                # patch_light (docs/SEA.md §14): light patches stronger (> 1:
                # more opaque, paler) or gone (0); still one flat ramped
                # gradient per row, no draws
                av = min(av * lg, 0.9)
            xa, xd = q["xc"] - q["hw"], q["xc"] + q["hw"]
            mm = (xs >= xa) & (xs <= xd)
            if mm.sum() >= 3:
                P0 = line[mm] - [0, st["rim"]]
                P1 = line[mm] - [0, bh]
                sc.grad(np.concatenate([P0, P1[::-1]]), (xa, 0), (xd, 0),
                        [(0, col, 0.0), (0.3, col, av), (0.7, col, av), (1, col, 0.0)], "band", depth=depth)
        if depth >= FAR_D:
            continue
        # ---------------------------------------------------------- marks
        ci = _crests(a, ys, E)
        ci = ci[(xs[ci] > -0.05) & (xs[ci] < A + 0.05)]
        lw = st["lw"] * (1 - 0.55 * depth)
        if depth < NEAR_D and len(ci):
            br = mk(1)
            nb = int(br.integers(3, 6))
            # widths from the row's own smooth profile: thin under its high
            # crests, wide in its troughs and flats (no V at each crest)
            hgt = np.clip((ys - (y - 0.35 * amp * E)) / np.maximum(amp * E, 1e-6), 0, 1) * E
            prof = 0.3 + 0.7 * (1 - hgt) ** 1.5
            for pb, kk in SM.pinch_bands(br, xs, ys, xs[ci], lam_x, band * 0.6, nb, st["chaos"],
                                         rim=st["rim"] * 1.5, prof=prof):
                t_ = kk / max(nb - 1, 1)
                col = mix(deep, mid, 0.1 + 0.3 * t_) if kk % 2 == 0 else mix(mid, light, 0.1 + 0.2 * t_)
                sc.fill(pb, col, "band", alpha=0.7, depth=depth)
        elif depth < MID_D and len(ci):
            sr = mk(2)
            for i in ci:
                if sr.uniform() > 0.45 * ripple:
                    continue
                for _ in range(int(sr.integers(1, 3))):
                    L = lam_x[i] * sr.uniform(0.25, 0.5)
                    off = band * sr.uniform(0.15, 0.45)
                    sgn = 1 if st.get("dir_bias", 0.5) < 0.5 else -1
                    mm = (xs >= xs[i] + min(0, sgn * L)) & (xs <= xs[i] + max(0, sgn * L))
                    if mm.sum() < 4:
                        continue
                    seg = line[mm]
                    flat = 1 - np.clip(off / band, 0, 0.85)
                    cpts = np.stack([seg[:, 0], y + (seg[:, 1] - y) * flat - off], 1)
                    tt = np.linspace(0, 1, len(cpts))
                    w = st["stripe"] * (1 - 0.6 * depth) * sr.uniform(0.3, 0.8) * G.taper(tt, 0.3, 0.4)
                    sc.fill(G.ribbon(G.smooth(cpts, 2), w), light, "contour", alpha=0.7, depth=depth)
        # fine line work following the row (middle field): denser toward
        # the front, varied in length, light lines with a few darker ones.
        # Private generator (family 6), so the other families are unchanged.
        if (NEAR_D <= depth or ag > 0) and depth < FAR_D and MID_LINES > 0:
            # agitated: the near rows get them too (internal marks following
            # the surface, not flat dark ridges)
            lr = mk(6)
            u_d = max(depth - NEAR_D, 0.0) / (FAR_D - NEAR_D)
            dens = MID_LINES * ((1 - u_d) ** 1.2 * 0.7 + 0.3) * (0.7 + 0.6 * ripple)
            nl = int(lr.poisson(dens * (A + 0.1)))
            gap = min(band, 1.3 * sp)
            dcol = mix(deep, pal["ink"], 0.25)
            nlines = nstrokes = 0
            for _ in range(nl):
                x0_, Lf, of, wf, dk = lr.uniform(-0.05, A + 0.05), lr.uniform(), lr.uniform(), lr.uniform(), lr.uniform()
                drift, cut, gp = lr.uniform(-1, 1), lr.uniform(), lr.uniform(0.25, 0.6)
                # lengths from short ticks to the odd long line (heavy tail)
                L = float(np.mean(lam_x)) * (0.15 + 1.8 * Lf ** 2.2)
                off0 = gap * (0.1 + 0.8 * of ** 1.3)
                # a long line is broken into dashes, and every line drifts in
                # offset along its length, so neighbours are never parallel
                drew = False
                nseg = 1 if L < 0.6 * float(np.mean(lam_x)) else (2 if cut < 0.6 else 3)
                bounds = np.linspace(x0_ - 0.5 * L, x0_ + 0.5 * L, nseg + 1)
                for q in range(nseg):
                    xa_, xb_ = bounds[q], bounds[q + 1] - (gp * (bounds[q + 1] - bounds[q]) if q < nseg - 1 else 0.0)
                    mm = (xs >= xa_) & (xs <= xb_)
                    if mm.sum() < 4 or nomark[mm].any():
                        continue
                    seg = line[mm]
                    tl = (seg[:, 0] - (x0_ - 0.5 * L)) / max(L, 1e-9)
                    off = np.clip(off0 + drift * 0.18 * gap * (tl - 0.5), 0.05 * gap, 0.95 * gap)
                    flat = 1 - np.clip(off / gap, 0, 0.85)
                    cpts = np.stack([seg[:, 0], y + (seg[:, 1] - y) * flat - off], 1)
                    tt = np.linspace(0, 1, len(cpts))
                    w = st["stripe"] * (1 - 0.6 * depth) * (0.25 + 0.45 * wf) * G.taper(tt, 0.3, 0.35)
                    dark = dk < 0.25
                    sc.fill(G.ribbon(G.smooth(cpts, 2), w * (0.8 if dark else 1.0)), dcol if dark else light,
                            "contour", alpha=(0.55 if dark else 0.75) * (1 - 0.35 * u_d), depth=depth)
                    nlines += 1
                    drew = True
                nstrokes += drew
            meta["mid_lines"] = meta.get("mid_lines", 0) + nlines          # dashes drawn
            meta["mid_strokes"] = meta.get("mid_strokes", 0) + nstrokes    # lines (a dashed line counts once)
        # one quiet crest treatment over part of the humps
        tr = mk(3)
        u_t, u_f, u_s = tr.uniform(), tr.uniform(0.45, 0.7), tr.uniform()
        in_light = any(q["light"] and q["d0"] <= depth <= q["d1"] for q in patches)
        if depth >= MID_D:
            wts = (0.2, 0.5, 0.3) if dom[k] else (0.0, 0.0, 1.0)
            u_f *= 0.5
        elif dom[k]:
            wts = (0.55, 0.3, 0.15) if in_light else (0.45, 0.4, 0.15)
        else:
            wts = (0.25, 0.2, 0.55)
            u_f *= 0.7
        kind = ("lit", "key", "quiet")[int(np.searchsorted(np.cumsum(wts), u_t * sum(wts), side="right").clip(0, 2))]
        if ag > 0 and kind == "key":
            kind = "lit"        # a dark line along a lone peak reads as a hill outline
        nrun = int(round(u_f * len(ci)))
        j0 = int(u_s * max(len(ci) - nrun, 0) + 0.5) if len(ci) else 0
        run = ci[j0:j0 + nrun]
        cnt = 0
        for i in run:
            g_, wj = tr.uniform(), tr.uniform(0.7, 1.3)
            if kind == "quiet" or g_ < 0.2 or nomark[i]:
                continue
            mm = (np.abs(xs - xs[i]) < 0.3 * lam_x[i]) & ~nomark
            seg = line[mm]
            if kind == "lit":
                # thin and soft away from the viewer: light (not pale) beyond the near field
                ec = pal["pale"] if depth < NEAR_D else pal["light"]
                SM.lit_edge(sc, seg, st["rim"] * (1 - 0.5 * depth) * 1.2,
                            st["stripe"] * (2.0 - 1.6 * depth) * wj, mix(ec, pal["mist"], fd * 0.7), depth,
                            alpha=0.85 - 0.5 * depth)
            else:
                SM.key_seg(sc, seg, lw * wj, mix(pal["ink"], pal["mist"], fd * 0.6), depth)
            cnt += 1
        meta["marks"].append(dict(row=k, kind=kind, n=cnt, humps=int(len(ci))))
        if spent and depth < FAR_D:
            nrm_ = G.lnormals(line)
            up_ = np.where(nrm_[:, 1:2] < 0, -nrm_, nrm_)
            sarc_ = G.arclen(line)
            fc = mix(pal["foam"], pal["mist"], fd * 0.5)
            fpal_ = dict(pal, deep=deep, foam=fc, ink=mix(pal["ink"], pal["mist"], fd * 0.6))
            for i in spent:
                _spent(sc, np.random.default_rng([mseed, 8, i]), meta, k, reg[i], line, xs, y, amp, depth, wind,
                       nomark, up_, sarc_, st, fpal_, fc, light)
        if ag > 0:
            # no whitecap where a breaker stands above this row with its
            # foot close to the crest: its white would sit on the wave's
            # body (a second lip); a breaker far behind reads behind it
            onwave = nomark.copy()
            for i, e in enumerate(reg):
                hb = top_of(i, e)
                # only its hump: the body's flat tails run far along its base
                base = sea_y(e["depth"]) if sea_y is not None else e["pl"].y0
                onwave |= (np.isfinite(hb) & (hb > base + 0.02 * e["pl"].S) & (hb > ys - 0.25 * max(amp, 1e-6))
                           & (base < ys + OW_K * max(amp, 1e-6)))
            mw = max(int(0.02 / (xs[1] - xs[0])), 1)
            onwave = maximum_filter1d(onwave.astype(np.uint8), 2 * mw + 1).astype(bool)
            _whitecaps(sc, mk(7), meta, k, depth, dom[k], ag, wind, line, xs, ys, y, amp, E, ci, lam_x, onwave,
                       band, st, pal, fd, deep, light)
            continue
        # accents on dominant rows of the near and middle field
        if depth < MID_D and dom[k] and len(ci):
            fr = mk(4)
            u_r, u_2 = fr.uniform(), fr.uniform()
            p_fr = (0.15 + 0.45 * energy) * float(np.clip(st["foam"] / 0.7, 0, 1.3))
            ok = ci[~nomark[ci]]
            if u_r < p_fr and len(ok) and FRINGE_CAP:
                i = ok[int(np.argmax(E[ok]))]
                dirn = 1 if st.get("dir_bias", 0.5) > 0.5 else -1
                # a short stretch: the fingers' width sets its length (a long
                # stretch reads as a white sliver)
                h = float(np.clip(amp * E[i] * fr.uniform(0.2, 0.3), 0.004, 0.009)) * (1 - 0.4 * depth)
                ln = h * (6.0 + 4.0 * u_2)
                lo_, hi_ = xs[i] - 0.25 * ln * dirn, xs[i] + 0.75 * ln * dirn
                mm = np.where((xs >= min(lo_, hi_)) & (xs <= max(lo_, hi_)))[0]
                if len(mm) > 6:
                    nrm = G.lnormals(line)
                    up = np.where(nrm[:, 1:2] < 0, -nrm, nrm)
                    sarc = G.arclen(line)
                    fpal = dict(pal, deep=deep, foam=mix(pal["foam"], pal["mist"], fd * 0.5),
                                ink=mix(pal["ink"], pal["mist"], fd * 0.6))
                    meta["accents"].append(dict(row=k, kind="fringe"))
                    meta["fringe_area"] += SM.fringe(sc, fr, line, sarc, mm[0], mm[-1] + 1, up, h, dirn, st, fpal,
                                                     depth, _emit_foam, IDENT)
            fk = mk(5)
            pts = line[run] if len(run) else line[ci]
            nfl = SM.flecks(sc, fk, pts + [0, 0.002], 0.0012 * (1 - 0.5 * depth),
                            mix(pal["foam"], pal["mist"], fd * 0.5), depth, n_max=FLECK_CAP, p=0.35)
            meta["accents"] += [dict(row=k, kind="fleck")] * nfl
    if callback:
        callback(-1)
    meta["hero_span"] = hero_span
    if ag > 0:
        meta.update(agitation=ag, wind=int(wind))
    sc.meta["sea_v2"] = meta
    return meta
