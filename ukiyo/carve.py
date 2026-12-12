"""Merged ("carved") rendering of a foam mass.

The baseline draws every foam piece with its own ink rim, one after another.
That gives a seam wherever a finger leaves the cap, outlines that pile up
where many fingers overlap, and hairline antialiasing seams between fills of
the same colour.

`carve_group` instead treats the cap and every attached finger as one shape:

  outer contour : union of all pieces, buffered by the rim, drawn once in ink
  fill          : the union, drawn once in foam colour (enclosed negative
                  spaces stay open: they are holes of the union)
  crescents     : each finger's pale shadow strip, minus every piece drawn
                  above it (so hidden crescents do not show through)
  cuts          : ink lines only where a finger's edge lies in front of another
                  piece (below it in draw order), outside the finger's own root
                  zone, and not hidden by a piece above. These are the
                  intentional carved lines: a hook lying over its neighbour
"""
import numpy as np
import shapely
from shapely.geometry import Polygon
from . import geom as G


def _polygonal(g):
    if g.is_empty:
        return None
    if g.geom_type in ("Polygon", "MultiPolygon"):
        return g
    parts = [p for p in getattr(g, "geoms", []) if p.geom_type in ("Polygon", "MultiPolygon")]
    if not parts:
        return None
    return shapely.unary_union(parts)


def to_geom(ring):
    if ring is None or len(ring) < 3:
        return None
    g = Polygon(ring)
    if not g.is_valid:
        g = shapely.make_valid(g)
    return _polygonal(g)


def rings(g):
    """Polygon / MultiPolygon -> list of [exterior, *interiors] ring arrays."""
    out = []
    if g is None or g.is_empty:
        return out
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area <= 0:
            continue
        out.append([np.asarray(p.exterior.coords)] + [np.asarray(r.coords) for r in p.interiors])
    return out


def _runs(mask):
    idx = np.where(mask)[0]
    if len(idx) == 0:
        return []
    return [r for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1) if len(r) >= 3]


HOLE_ROUND = 0.35          # hole_round: corner radius as a share of the hole's thickness (2 * area / perimeter)


def _round_hole(h):
    """hole_round=1 (docs/ASSESSMENT.md §15): a kept hole's corners
    rounded by an opening (inset, then outset by the same radius), so a
    window bounded by crossing finger outlines reads as a soft gap rather
    than a straight-edged polygon. The result lies inside the original
    hole (the foam only grows into the corners); if the opening would split
    or erase the hole, the hole is kept as it was, so hole counts never
    change. No draws."""
    thick = 2 * h.area / max(h.length, 1e-9)
    r = HOLE_ROUND * thick
    g = h.buffer(-r, quad_segs=8).buffer(r, quad_segs=8)
    if g.is_empty or g.geom_type != "Polygon" or g.area < 0.3 * h.area:
        return h
    return Polygon(g.exterior)


def _settle_holes(U, rim, hole_min=2.5, hole_abs=0.0, hole_round=0):
    """Holes of the union are either accidental slivers (two pieces almost
    touching) or genuine enclosed negative spaces (a finger arching back
    over the cap). Slivers and specks are filled; real spaces are kept and
    returned so that they get an ink lining. A kept space must be thicker
    than both hole_min rim widths (a floor in line widths; 2.5 default) and
    hole_abs (local units; the caller passes a fraction of the wave's own
    lip thickness, so the threshold scales with the wave: water=v2 fills
    the small slits between a hero's hooks but keeps the finger gaps of a
    small breaker, which are equally few line widths wide)."""
    keep, out = [], []
    for p in getattr(U, "geoms", [U]):
        if p.geom_type != "Polygon":
            continue
        ints = []
        for r in p.interiors:
            h = Polygon(r)
            # thickness ~ 2*area/perimeter; a real space is clearly wider
            # than its own lining, and not a speck
            thick = 2 * h.area / max(h.length, 1e-9)
            if thick > max(rim * hole_min, hole_abs) and h.area > (rim * 6) ** 2:
                if hole_round:
                    h = _round_hole(h)
                    r = h.exterior
                ints.append(r)
                keep.append(h)
        out.append(Polygon(p.exterior, ints))
    return shapely.unary_union(out), keep


def carve_group(pieces, rim, cut_w=0.85, hole_min=2.5, hole_abs=0.0, hole_round=0):
    """pieces: dicts in draw order (first = bottom) with key 'body' (ring);
    fingers also carry c, w, u, outer, level and optionally 'lo' (ring)."""
    geoms = [to_geom(p["body"]) for p in pieces]
    keep = [i for i, g in enumerate(geoms) if g is not None]
    pieces = [pieces[i] for i in keep]
    geoms = [geoms[i] for i in keep]
    if not geoms:
        return None
    U = shapely.unary_union(geoms)
    U, holes = _settle_holes(U, rim, hole_min, hole_abs, hole_round)
    tree = shapely.STRtree(geoms)
    # outer contour: union of each piece's own tapered rim where it has one
    # (rims thin toward hook tips, as cut lines do), a plain buffer otherwise
    inks = [to_geom(p["ink"]) if p.get("ink") is not None else g.buffer(rim, quad_segs=4)
            for p, g in zip(pieces, geoms)]
    I = shapely.unary_union([g for g in inks if g is not None] + [U])
    # holes of I: only the kept negative spaces, inset by the lining width
    # (per-piece rims run along each piece's outer edge only, so a hole
    # bounded by the cap's inner side would otherwise be unlined)
    I = shapely.unary_union([Polygon(q.exterior) for q in getattr(I, "geoms", [I])
                             if q.geom_type == "Polygon"])
    if holes:
        I = I.difference(shapely.unary_union([h.buffer(-rim * 0.8, quad_segs=4) for h in holes]))
    grp = dict(ink=rings(I), foam=rings(U), pale=[], cuts=[])
    for k, p in enumerate(pieces):
        if p.get("kind") != "finger":
            continue
        g = geoms[k]
        near = tree.query(g.buffer(rim))
        below = [geoms[j] for j in near if j < k]
        above = [geoms[j] for j in near if j > k]
        A = shapely.unary_union(above) if above else None
        # pale crescent, hidden where a later piece covers it
        if p.get("lo") is not None:
            lo = to_geom(p["lo"])
            if lo is not None:
                if A is not None:
                    lo = _polygonal(lo.difference(A))
                grp["pale"].extend(rings(lo))
        if not below:
            continue
        B = shapely.unary_union(below)
        c, w, u, outer = p["c"], p["w"], p["u"], p["outer"]
        root_u = 0.16 if p["level"] == 0 else 0.32
        for side in (1.0, -1.0):
            e = c + outer * (w * 0.5 * side)[:, None]
            inside = shapely.contains_xy(B, e[:, 0], e[:, 1]) & (u > root_u)
            if A is not None:
                inside &= ~shapely.contains_xy(A, e[:, 0], e[:, 1])
            for r in _runs(inside):
                seg = e[r]
                t = np.linspace(0, 1, len(r))
                ww = rim * cut_w * (1 - u[r]) ** 0.3 * np.minimum(1, np.minimum(t, 1 - t) * len(r) / 3 + 0.25)
                grp["cuts"].append(G.ribbon(seg, ww))
    return grp
