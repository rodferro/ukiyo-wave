"""Approach C — material lines advected through a vortex flow.

Initially horizontal, stacked lines (layers of water) are transported by a
field of Lamb-Oseen vortices plus a background shear. Because a flow map is a
diffeomorphism the lines never cross, so the regions between consecutive
lines are valid bands that can be filled alternately (suminagashi-like).
Vortices near the free surface roll it up into Kelvin-Helmholtz-like curls,
which read as stylised breaking crests."""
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
