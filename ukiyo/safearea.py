"""Safe areas (safe_area, off by default).

A composition input that marks parts of the frame where nothing important
should go (a lock-screen clock, a dock), and optionally a region the focal
elements must stay inside (the part of a square iPad wallpaper visible in
both orientations).

    safe_area = [[x0, y0, x1, y1], ...]                      # avoid only
    safe_area = {"avoid": [[x0, y0, x1, y1], ...],
                 "inside": [x0, y0, x1, y1]}                 # + keep-inside

Rectangles are frame fractions with the origin at the TOP-LEFT and y going
down (screen convention): [0, 0, 1, 0.1] is the top tenth of the frame.

With it set, each composition moves its focal elements (monumental: the
hero's lip, tip and crest, and the sun/moon; turbulent: the leader's lip,
tip and crest; ornamental: the spiral centres; atmospheric: the sun/moon)
out of the zones by adjusting their placement inside the archetype's own
ranges, without new random draws. Sea, sky, body bands, background waves
and spray may cross the zones. If nothing fits, the closest placement is
used and logged. The outcome goes to sc.meta["safe_area"].

Focal elements are measured as generous shapes in a wave's local units
(scaled with the wave), see hero_local().
"""
import logging
import numpy as np

log = logging.getLogger("ukiyo.safe_area")
TOL = 1e-5          # intrusion (canvas units^2) below which an element counts as clear

# focal shapes, local wave units (crest height ~ 1)
LIP_PAD = 0.05      # around the lip polyline
TIP_PAD = 0.12      # around the lip tip (claws hang ahead of it)
CREST_DROP = 0.15   # the crest region: body above (top - CREST_DROP) ...
CREST_PAD = 0.08    # ... padded for the foam crown
DISK_PAD = 1.3      # sun/moon: radius x DISK_PAD
SPIRAL_PAD = 1.5    # spiral centre: vortex core radius x SPIRAL_PAD


def given(p):
    return bool(p.get("safe_area"))


def normalize(sa):
    """safe_area -> {"avoid": [[x0,y0,x1,y1], ...], "inside": [..] | None} (frame fractions, y down)."""
    if not sa:
        return None
    if isinstance(sa, dict):
        avoid, inside = sa.get("avoid") or [], sa.get("inside")
    else:
        avoid, inside = sa, None
    out = []
    for r in avoid:
        x0, y0, x1, y1 = [float(v) for v in r]
        if not (x1 > x0 and y1 > y0):
            raise ValueError(f"safe_area rectangle {r!r} is empty (need x0 < x1, y0 < y1)")
        out.append([x0, y0, x1, y1])
    if inside is not None:
        inside = [float(v) for v in inside]
    return dict(avoid=out, inside=inside)


class Zones:
    """The safe area in canvas units (x in [0, A], y up from the frame bottom)."""

    def __init__(self, sa, A):
        from shapely.geometry import box
        self.spec = normalize(sa)
        self.A = A
        cv = lambda r: (r[0] * A, 1 - r[3], r[2] * A, 1 - r[1])
        self.avoid = [box(*cv(r)) for r in self.spec["avoid"]]
        self.rects = [cv(r) for r in self.spec["avoid"]]
        ins = self.spec["inside"]
        self.inside = box(*cv(ins)) if ins else None
        self.in_rect = cv(ins) if ins else None
        self.frame = box(0, 0, A, 1)

    def intrusion(self, g):
        """Area of shape g inside an avoid zone, plus the area of its visible
        part (within the frame) outside the keep-inside region."""
        if g is None or g.is_empty:
            return 0.0
        v = sum(g.intersection(z).area for z in self.avoid)
        if self.inside is not None:
            v += g.intersection(self.frame).difference(self.inside).area
        return float(v)

    def disk_intrusion(self, c, r):
        """Analytic penetration of a disk (centre c, radius r): 0 when clear.
        Sum of depths into avoid rectangles and beyond the keep-inside edges."""
        x, y = c
        v = 0.0
        for (x0, y0, x1, y1) in self.rects:
            dx = max(x0 - x, 0.0, x - x1)
            dy = max(y0 - y, 0.0, y - y1)
            d = np.hypot(dx, dy)
            inside = x0 <= x <= x1 and y0 <= y <= y1
            v += r + min(x - x0, x1 - x, y - y0, y1 - y) if inside else max(r - d, 0.0)
        if self.in_rect is not None:
            x0, y0, x1, y1 = self.in_rect
            # how far the disk's visible part (clipped to the frame) reaches
            # past each edge of the keep-inside region
            for lo, val, hi, fhi in ((x0, x, x1, self.A), (y0, y, y1, 1.0)):
                v += max(lo - max(val - r, 0.0), 0.0) + max(min(val + r, fhi) - hi, 0.0)
        return float(v)


# ------------------------------------------------------------------ focal shapes
def hero_local(wv):
    """A breaking wave's focal shapes in local units: lip, tip, crest."""
    from shapely.geometry import Polygon, Point, LineString, box
    out = {}
    B = np.asarray(wv.body)
    if wv.lip is not None and len(wv.lip) >= 2:
        L = np.asarray(wv.lip)
        out["lip"] = LineString(L).buffer(LIP_PAD)
        out["tip"] = Point(L[-1]).buffer(TIP_PAD)
    top = float(B[:, 1].max())
    body = Polygon(B).buffer(0)
    cr = body.intersection(box(-99, top - CREST_DROP, 99, top + 1))
    out["crest"] = cr.buffer(CREST_PAD) if not cr.is_empty else Point(np.asarray(wv.crest)).buffer(CREST_PAD)
    return out


def place(local, pl):
    """Local shapes -> canvas through a waveart.Placement (x0, y0, S, dir, vy)."""
    from shapely import affinity
    m = [pl.dir * pl.S, 0, 0, pl.S * pl.vy, pl.x0, pl.y0]
    return {k: affinity.affine_transform(g, m) for k, g in local.items()}


def disk_shape(c, r):
    from shapely.geometry import Point
    return Point(*c).buffer(r * DISK_PAD)


def check(zones, shapes):
    """{name: shape} -> ({name: {"clear", "intrusion"}}, total intrusion)."""
    el, tot = {}, 0.0
    for k, g in shapes.items():
        v = zones.intrusion(g)
        el[k] = dict(clear=bool(v <= TOL), intrusion=round(v, 7))
        tot += v
    return el, tot


# ------------------------------------------------------------------ search
def grid(lo, hi, v0, n):
    """n values over [lo, hi] plus the current value v0 (clipped into it)."""
    if hi < lo:
        lo, hi = hi, lo
    vals = set(np.round(np.linspace(lo, hi, n), 9).tolist()) if hi > lo else {round(lo, 9)}
    vals.add(round(float(np.clip(v0, lo, hi)), 9))
    return sorted(vals)


def search(cands, approx, exact, max_verify=8):
    """Pick a placement. cands: [(cost, c)] with the current placement at
    cost 0 first. approx(c) -> intrusion (cheap estimate); exact(c) ->
    intrusion (the real placement). Returns (c, intrusion, status) with
    status "kept" (the current placement is clear), "moved" or "fallback"
    (nothing clear was found; the least-intruding verified placement)."""
    c0 = cands[0][1]
    v0 = exact(c0)
    if v0 <= TOL:
        return c0, v0, "kept"
    scored = sorted(((approx(c) > TOL, approx(c) if approx(c) > TOL else 0.0, cost, i, c)
                     for i, (cost, c) in enumerate(cands[1:], 1)), key=lambda t: t[:4])
    best = (v0, 0.0, c0)
    for bad, a, cost, i, c in scored[:max_verify]:
        v = exact(c)
        if v <= TOL:
            return c, v, "moved"
        if v < best[0] - 1e-12:
            best = (v, cost, c)
    return best[2], best[0], "fallback"


def plain(v):
    """JSON-safe copy (numpy scalars -> Python numbers)."""
    if isinstance(v, dict):
        return {k: plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [plain(x) for x in v]
    if isinstance(v, np.generic):
        return v.item()
    return v


def report(zones, shapes, status, moves=None):
    moves = plain(moves or {})
    el, tot = check(zones, shapes)
    out = dict(safe_area=zones.spec, elements=el, all_clear=all(e["clear"] for e in el.values()),
               placement=status, moves=moves or {})
    if status == "fallback" or not out["all_clear"]:
        log.warning("safe_area: focal element(s) %s not clear (placement %s)",
                    [k for k, e in el.items() if not e["clear"]], status)
    return out


def merge(sc, part):
    """Fold one part of a composition's report into sc.meta["safe_area"]."""
    cur = sc.meta.get("safe_area")
    if cur is None:
        sc.meta["safe_area"] = part
        return
    cur["elements"].update(part["elements"])
    cur["moves"].update(part["moves"])
    cur["all_clear"] = all(e["clear"] for e in cur["elements"].values())
    rank = dict(kept=0, moved=1, fallback=2)
    if rank.get(part["placement"], 0) > rank.get(cur["placement"], 0):
        cur["placement"] = part["placement"]


# ------------------------------------------------------------------ the sun/moon
def disk_pass(sc, A, yh, zones, hero=None, gap=0.5, name="sun"):
    """Move each sun/moon disk (already drawn) out of the zones: the nearest
    position that is in the open sky (inside the frame, above the horizon),
    off the hero union `hero` (gap x radius, as sun_hero) and clear of the
    zones; if none, the least-intruding such position. Translation of
    finished ops only: no random draws."""
    from shapely.geometry import Point
    disks, dops = sc.meta.get("disks", []), sc.meta.get("disk_ops", [])
    shapes, moves, status = {}, {}, "kept"
    for j, ((cx, cy), r) in enumerate(disks):
        rp = r * DISK_PAD
        lo_x, hi_x, lo_y, hi_y = 1.5 * r, A - 1.5 * r, yh + 1.2 * r, 1 - 1.5 * r

        def ok(x, y):
            return lo_x <= x <= hi_x and lo_y <= y <= hi_y and (hero is None or hero.distance(Point(x, y)) > r * (1 + gap))

        v0 = zones.disk_intrusion((cx, cy), rp)
        best = (v0, (cx, cy))
        if v0 > TOL:
            found = None
            for rho in np.arange(0.01, 1.5 * max(A, 1.0), 0.01):
                for ang in np.linspace(0, 2 * np.pi, 48, endpoint=False):
                    x, y = cx + rho * np.cos(ang), cy + rho * np.sin(ang)
                    v = zones.disk_intrusion((x, y), rp)
                    if v < best[0] - 1e-9 and ok(x, y):
                        best = (v, (x, y))
                        if v <= TOL:
                            found = (x, y)
                            break
                if found:
                    break
            st = "moved" if found else "fallback"
            if best[1] != (cx, cy):
                dx, dy = best[1][0] - cx, best[1][1] - cy
                for i in dops[j] if j < len(dops) else []:
                    sc.ops[i]["pts"] = sc.ops[i]["pts"] + np.array([dx, dy])
                disks[j] = ((float(best[1][0]), float(best[1][1])), r)
                moves[f"{name}{j or ''}"] = [round(dx, 5), round(dy, 5)]
            else:
                st = "fallback"
            status = st if st == "fallback" or status == "kept" else status
        shapes[f"{name}{j or ''}"] = disk_shape(disks[j][0], r)
    return shapes, moves, status
