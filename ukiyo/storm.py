"""storm=v2 (docs/TURBULENT.md, Phase 1): the turbulent composition plan.

A crowd with a leader instead of an even field of equal breakers:

  focal     one dominant breaker on a third (left or right), near (cut by the
            frame bottom) or in the middle ground; its visible height above
            its own row is FOCAL_H (frame heights), capped at 0.5.
  companion sometimes a smaller wave next to it, leaning the same way,
            0.5-0.68 of its size (so the focal stays >= 1.45x the next).
  crowd     waves in 1-3 clusters behind the focal, centres apart from it
            and from each other, so open troughs fall between them; sizes
            from a skewed distribution (many small, few large) scaled by
            perspective at their depth; never deeper than CROWD_D[1]
            (the far rows carry no full breakers).
  middle    2-4 smaller waves between the crowd and the horizon (round 2):
            small cresting (spilling, short-lipped) breakers, depth up to
            MID_D[1], sizes shrinking with distance; the far rows keep no
            full (plunging) breakers.
  stages    building (non-breaking swell), cresting (short spilling lip),
            plunging (full lip); plunging is a minority of the crowd.

Pure plan: one keyed stream (seed, "tur", "plan") and a fixed number of
draws, whatever the aspect or density. Sizes are relative; compose turns
them into wave scales once the focal wave's geometry is known.
"""
import numpy as np

FOCAL_H = dict(landscape=(0.28, 0.42), portrait=(0.22, 0.3))    # visible height above its row, frame heights
FOCAL_NEAR_D, FOCAL_MID_D = (0.03, 0.12), (0.18, 0.32)
COMP_S = (0.5, 0.68)
CROWD_D = (0.06, 0.66)          # crowd depth: from just behind the focal to the end of the middle ground
CROWD_W = (0.3, 0.85, 1.6)      # crowd size relative to the focal (perspective-free): lo, hi, skew power
CROWD_STAGES = ("building", "cresting", "plunging")
CROWD_P = (0.3, 0.32, 0.38)
AGAINST = 0.15                  # share of the crowd leaning against the wind
NMAX, NCL, NCAND = 16, 3, 6
HORIZON = dict(landscape=(0.66, 0.84), portrait=(0.72, 0.86))
MID_D = (0.66, 0.8)                         # middle-ground band (far rows, beyond, stay free)
MID_W = (0.5, 0.9)                          # middle-ground size relative to the focal (perspective-free)
MID_GAP = 0.14                              # min x separation between middle-ground waves (frame widths)
MIDMAX = 4
COMP_GAP = (0.12, 0.4)                      # companion behind the focal's back: gap, in focal scales


def persp(d):
    """Apparent size of a wave at depth d relative to one at depth 0 (rows
    follow y - yh ~ (1 - d)^1.35)."""
    return float((1.0 - d) ** 1.35)


def crowd_n(A, density):
    return int(np.clip(round((1.5 + 2.0 * A) * (0.6 + 0.8 * density)), 2, NMAX))


def n_clusters(A, u):
    if A < 0.95:
        return 1 + int(u < 0.5)
    if A > 2.0:
        return 3
    return 2 + int(u < 0.5)


def plan(r, A, density, dirn):
    """The storm plan. r: the plan stream. Returns a dict with the horizon
    and the focal (visible height H), the optional companion (offset dx in
    focal scales, size rel) and the crowd (x, depth, size rel to the focal
    wave scale) and the middle ground. Fixed draws: 12 + 1 + NCL * (2 + NCAND)
    + NCL + NMAX * 7 + 1 + MIDMAX * 6 + 1 (the middle-ground draws, then the
    companion gap, come last, so every earlier value is as before)."""
    portrait = A < 0.95
    asp = "portrait" if portrait else "landscape"
    u = r.uniform(size=12)
    side = 1 if u[0] < 0.5 else -1
    xf = A * (0.5 + side * (0.14 + 0.06 * u[1]))
    # portrait: never near; with the width cap a bottom-cut focal shows only
    # its crest and the frame reads as empty sea (s10, s25 at 0.625)
    near = (not portrait) and u[2] < 0.5
    lo, hi = FOCAL_NEAR_D if near else FOCAL_MID_D
    df = lo + (hi - lo) * u[3]
    h0 = FOCAL_H[asp][0] + (FOCAL_H[asp][1] - FOCAL_H[asp][0]) * u[4]
    focal = dict(id="focal", stage="plunging" if u[5] < 0.7 else "cresting", x=xf, d=df, H=h0, dirn=dirn)
    out = dict(aspect=asp, near=near, focal=focal, companion=None, crowd=[], clusters=[],
               horizon=HORIZON[asp][0] + (HORIZON[asp][1] - HORIZON[asp][0]) * u[11])
    if u[6] < 0.55:
        cs = COMP_S[0] + (COMP_S[1] - COMP_S[0]) * u[7]
        csd = 1 if u[8] < 0.5 else -1
        out["companion"] = dict(id="companion", stage="plunging" if u[10] < 0.5 else "cresting",
                                dx=csd * (0.45 + 0.45 * u[9]), d=min(df + 0.03 + 0.06 * u[10], 0.6),
                                rel=cs, dirn=dirn)
    # clusters: centres away from the focal and from each other
    ncl = n_clusters(A, r.uniform())
    cl = r.uniform(size=(NCL, 2 + NCAND))
    centres = []
    for j in range(NCL):
        cand = 0.04 * A + 0.92 * A * cl[j, 2:]
        ok = [c for c in cand if abs(c - xf) > 0.2 * A and all(abs(c - q[0]) > 0.24 * A for q in centres)]
        cx = ok[0] if ok else float(cand[np.argmax(np.abs(cand - xf))])
        cd = df + 0.07 + 0.3 * cl[j, 0]
        spread = (0.07 + 0.08 * cl[j, 1]) * max(A, 1.0) ** 0.5
        if j < ncl:
            centres.append((float(cx), float(min(cd, CROWD_D[1] - 0.06)), float(spread)))
    out["clusters"] = centres
    n = crowd_n(A, density)
    wts = r.uniform(0.3, 1.0, size=NCL)[:ncl]
    cum = np.cumsum(wts) / wts.sum()
    m = r.uniform(size=(NMAX, 7))
    for k in range(NMAX):
        if k >= n:
            continue
        j = int(np.searchsorted(cum, m[k, 0]))
        cx, cd, spread = centres[min(j, ncl - 1)]
        x = cx + (2 * m[k, 1] - 1) * spread
        d = float(np.clip(cd + (2 * m[k, 2] - 1) * 0.09, df + 0.06, CROWD_D[1]))
        w = CROWD_W[0] + (CROWD_W[1] - CROWD_W[0]) * m[k, 3] ** CROWD_W[2]
        st = CROWD_STAGES[int(np.searchsorted(np.cumsum(CROWD_P), m[k, 4] * 0.99999))]
        dd = -dirn if m[k, 5] < AGAINST else dirn
        out["crowd"].append(dict(id=f"c{k}", stage=st, x=float(x), d=d, rel=float(w * persp(d) / persp(df)),
                                 dirn=dd, cluster=min(j, ncl - 1)))
    # middle ground: between the crowd and the horizon, shrinking with distance
    out["middle"] = []
    nmid = 2 + int(r.uniform() * 2.9999)
    mu = r.uniform(size=(MIDMAX, 6))
    xs = []
    for j in range(MIDMAX):
        if j >= nmid:
            continue
        x = A * (0.05 + 0.9 * mu[j, 0])
        if any(abs(x - q) < MID_GAP * A for q in xs):
            x = A * (0.05 + 0.9 * mu[j, 1])
        xs.append(x)
        d = MID_D[0] + (MID_D[1] - MID_D[0]) * mu[j, 2]
        w = MID_W[0] + (MID_W[1] - MID_W[0]) * mu[j, 3]
        # small spilling breakers read as white crests at distance; squashed
        # swells there read as hazy humps (whale backs, islands) - rejected
        stage = "cresting"
        dd = -dirn if mu[j, 5] < AGAINST else dirn
        out["middle"].append(dict(id=f"m{j}", stage=stage, x=float(x), d=float(d),
                                  rel=float(w * persp(d) / persp(df)), dirn=dd))
    # the companion's gap to the focal's back, in focal scales (sea phase)
    g = r.uniform()
    if out["companion"] is not None:
        out["companion"]["gap"] = float(COMP_GAP[0] + (COMP_GAP[1] - COMP_GAP[0]) * g)
    return out
