"""Approach C — material lines advected through a vortex flow.

Initially horizontal, stacked lines (layers of water) are transported by a
field of Lamb-Oseen vortices plus a background shear. Consecutive lines
bound alternating bands (suminagashi-like). The continuous flow preserves
their order, but the sampled polygons can cross in tight cores (W09).
Vortices near the free surface roll it up into Kelvin-Helmholtz-like curls,
which read as stylised breaking crests."""
from dataclasses import dataclass

import numpy as np
from . import geom as G


def velocity(P, vort, shear, y_s):
    u = np.zeros_like(P)
    for (cx, cy, gam, rc) in vort:
        d = P - np.array([cx, cy])
        r2 = (d ** 2).sum(1) + 1e-12
        k = gam / (2 * np.pi) * (1 - np.exp(-r2 / rc ** 2)) / r2
        u[:, 0] += -d[:, 1] * k
        u[:, 1] += d[:, 0] * k
    u[:, 0] += shear * np.tanh((P[:, 1] - y_s) / 0.08)
    return u


def advect_lines(lines, vort, shear, y_s, T=1.0, steps=120, max_seg=0.004, max_pts=60000):
    dt = T / steps
    for _ in range(steps):
        out = []
        for L in lines:
            k1 = velocity(L, vort, shear, y_s)
            k2 = velocity(L + 0.5 * dt * k1, vort, shear, y_s)
            L = L + dt * k2
            # adaptive refinement keeps the curves smooth as they stretch
            seg = np.hypot(*np.diff(L, axis=0).T)
            if len(L) < max_pts and (seg > max_seg).any():
                idx = np.where(seg > max_seg)[0]
                mids = 0.5 * (L[idx] + L[idx + 1])
                L = np.insert(L, idx + 1, mids, axis=0)
            out.append(L)
        lines = out
    return lines


def marble(rng, A, y_s, depth, n_lines, vort, shear=0.15, T=1.0, steps=120, margin=0.4):
    xs = np.linspace(-margin, A + margin, int((A + 2 * margin) / 0.004))
    ys = y_s - depth * (np.arange(n_lines) / max(n_lines - 1, 1)) ** 1.2
    lines = [np.stack([xs, np.full_like(xs, y)], 1) for y in ys]
    return advect_lines(lines, vort, shear, y_s, T, steps)


def _section(line, x):
    """Heights where a vertical cut meets a material line, from the sky down."""
    p, q = line[:-1], line[1:]
    crosses = (p[:, 0] < x) != (q[:, 0] < x)
    p, q = p[crosses], q[crosses]
    return np.sort(p[:, 1] + (x - p[:, 0]) * (q[:, 1] - p[:, 1]) / (q[:, 0] - p[:, 0]))[::-1]


def _open_bay(lines, nose, run):
    """Require two broad bands above a common strip of paper under the turn.

    The first gap can be a hairline between coils. Look through the whole
    return, but don't count paper below an unrelated, much deeper whorl.
    """
    floor, roof = 0., 1.
    for x in nose[0] + run * np.array([.2, .3, .4, .5]):
        y = _section(lines[0], x)
        gaps = [(hi - lo, hi, lo) for hi, lo in zip(y[1::2], y[2::2]) if hi > nose[1] - .18]
        if not gaps:
            return False
        _, hi, lo = max(gaps)
        floor, roof = max(floor, lo), min(roof, hi)
        if roof - floor < .05:
            return False
    # The deeper bands turn back sooner. Check their clearance on the
    # shoulder. Each line refines independently, so compare at a common x.
    for x in nose[0] + run * np.array([.4, .5, .6, .7]):
        layers = [_section(line, x) for line in lines[:5]]
        if any(not len(layer) for layer in layers):
            return False
        y = layers[0]
        heights = [*(layer[0] for layer in layers), y[1] if len(y) > 1 else 0.]
        if np.any(-np.diff(heights) < .0025):
            return False
    return True


def _nose_curvature(top, index):
    """Peak absolute curvature of the inked turn, in inverse canvas heights.

    The first backwards tangent can be a few samples past the tightest
    point. Measure either side at fixed arc spacing, since advection
    refines each segment independently. Leave two samples for derivatives.
    """
    edge = G.smooth(top, 2)
    s = G.arclen(edge)
    t = s[index] + .002 * np.arange(-8, 9)
    arc = np.stack([np.interp(t, s, v) for v in edge.T], axis=1)
    return np.max(np.abs(G.curvature(arc)[2:-2]))


@dataclass(frozen=True)
class Scroll:
    """One shoulder of the upper envelope, with its signed run back from the nose."""
    nose: np.ndarray
    run: float
    centre: np.ndarray
    radii: np.ndarray
    lift: np.ndarray

    def bend(self, points):
        # One compact deformation for all layers. It vanishes with zero
        # slope on the boundary, leaving the centres and lower field fixed.
        r2 = np.sum(((points - self.centre) / self.radii) ** 2, axis=1)
        return points + np.maximum(1 - r2, 0)[:, None] ** 2 * self.lift

    @property
    def bounds(self):
        return (*self.centre - self.radii, *self.centre + self.radii)

    def fits(self, lines):
        """Recheck the opening and the actual sampled segments in the fold."""
        from shapely.geometry import MultiLineString
        from shapely.ops import clip_by_rect
        # Clip without noding the lines. A crossing outside this window
        # (W09) should neither change nor disqualify an open shoulder.
        patch = clip_by_rect(MultiLineString(lines), *self.bounds)
        return patch.is_simple and _open_bay(lines, self.nose, self.run)

    def crest_paths(self, lines):
        """Two adjacent paths under the dot chains where the shoulder is thick
        enough. Return arc lengths increasing away from the nose, zero at
        the centre cut. Each path has its own adaptive sample spacing.
        """
        arcs = []
        for line in lines[1:8]:
            path = G.smooth(line, 2)
            left = path[:, 0] < self.centre[0]
            crossings = np.flatnonzero(left[:-1] & ~left[1:])
            if not len(crossings):
                break
            i = crossings[np.argmax(path[crossings, 1])]
            if path[i, 1] < self.bounds[1]:
                break
            s = G.arclen(path)
            s -= s[i]
            if self.run < 0:
                s, path = -s[::-1], path[::-1]
            arcs.append((s, path))
        return arcs[-2:]


def open_scroll(lines, vort, nv, big, direction, aspect):
    """Find the widest exposed shoulder with room for a blunt return."""
    top = lines[0]
    tx, ty = G.tangents(top).T
    peaks = np.flatnonzero((ty[:-1] >= 0) & (ty[1:] < 0) & (tx[:-1] > 0))
    backwards = np.flatnonzero(tx < 0)
    candidates = []
    for i in peaks:
        # Travel left or right from the apex to the first reversal in x.
        k = np.searchsorted(backwards, i) - (direction > 0)
        if not 0 <= k < len(backwards):
            continue
        j = backwards[k]
        nose = top[j]
        run, rise = top[i] - nose
        if direction * run < .25 or rise < .12:
            continue
        if not all(.025 < x < aspect - .025 for x in (nose[0], top[i, 0])):
            continue
        section = _section(top, top[i, 0])
        if not len(section) or abs(section[0] - top[i, 1]) > .005:
            continue
        slot = min(range(nv), key=lambda j: abs(vort[j][0] - nose[0]))
        candidates.append((abs(run), slot == big, j, run, rise))

    for _, _, j, run, rise in sorted(candidates, reverse=True):
        nose = top[j]
        if not _open_bay(lines, nose, run):
            continue
        # A turn tighter than one nominal stripe reads as a point when
        # the shoulder leans into it and the two pale lines pick it out.
        if _nose_curvature(top, j) > 1 / .003:
            continue
        centre = nose + np.array([.40 * run, .80 * rise])
        radii = np.array([.90 * abs(run), .65 * rise])
        # Shrink the support before it can touch a frame edge or any core.
        x, y = centre
        room = min(1., min(x, aspect - x) / radii[0], min(y, 1 - y) / radii[1],
                   *(np.linalg.norm((centre - v[:2]) / radii) for v in vort))
        if room < .55:
            continue
        radii *= room
        # In elliptical coordinates the bump's steepest slope is < 1.54.
        # Keep the displacement small compared with both radii.
        lift = np.array([-.10 * run, .08 * rise]) * room
        return Scroll(nose, run, centre, radii, lift)
