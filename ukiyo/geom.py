"""Curve utilities. All geometry lives in normalised canvas units
(height = 1, y up). Rasterisation happens only in render.py."""
import numpy as np

TAU = 2 * np.pi


def seglen(p):
    return np.hypot(*np.diff(p, axis=0).T)


def arclen(p):
    return np.concatenate([[0.0], np.cumsum(seglen(p))])


def resample(p, step=None, n=None):
    s = arclen(p)
    L = s[-1]
    if n is None:
        n = max(4, int(np.ceil(L / step)) + 1)
    t = np.linspace(0, L, n)
    return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)


def tangents(p):
    d = np.gradient(p, axis=0)
    n = np.hypot(d[:, 0], d[:, 1])[:, None]
    return d / np.maximum(n, 1e-12)


def lnormals(p):
    """Left-hand normals (tangent rotated +90 deg)."""
    t = tangents(p)
    return np.stack([-t[:, 1], t[:, 0]], 1)


def curvature(p):
    d1 = np.gradient(p, axis=0)
    d2 = np.gradient(d1, axis=0)
    num = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]
    den = np.maximum(np.hypot(d1[:, 0], d1[:, 1]) ** 3, 1e-12)
    return num / den


def smooth(p, iters=2, keep_ends=True):
    p = p.copy()
    for _ in range(iters):
        q = p.copy()
        q[1:-1] = 0.25 * p[:-2] + 0.5 * p[1:-1] + 0.25 * p[2:]
        if not keep_ends:
            q[0], q[-1] = p[0], p[-1]
        p = q
    return p


def spiral(p0, theta0, L, kappa, n=200):
    """Integrate a curve of given curvature profile kappa(u), u in [0,1]
    (a generalised Euler spiral). Returns points and headings."""
    u = np.linspace(0, 1, n)
    k = kappa(u)
    ds = L / (n - 1)
    th = theta0 + np.concatenate([[0], np.cumsum(0.5 * (k[1:] + k[:-1]) * ds)])
    dx = np.cos(th) * ds
    dy = np.sin(th) * ds
    x = p0[0] + np.concatenate([[0], np.cumsum(0.5 * (dx[1:] + dx[:-1]))])
    y = p0[1] + np.concatenate([[0], np.cumsum(0.5 * (dy[1:] + dy[:-1]))])
    return np.stack([x, y], 1), th


def ribbon(c, w, nrm=None):
    """Closed polygon of a stroke with centreline c and width profile w."""
    if nrm is None:
        nrm = lnormals(c)
    w = np.broadcast_to(w, (len(c),))[:, None] * 0.5
    return np.concatenate([c + nrm * w, (c - nrm * w)[::-1]])


def one_sided(c, w, nrm=None):
    """Polygon between the curve c and its offset by w along nrm."""
    if nrm is None:
        nrm = lnormals(c)
    w = np.broadcast_to(w, (len(c),))[:, None]
    return np.concatenate([c, (c + nrm * w)[::-1]])


def bezier(P, n=100):
    P = np.asarray(P, float)
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1]
            + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3])


def ellipse(c, rx, ry, ang=0.0, n=24, wobble=None):
    t = np.linspace(0, TAU, n, endpoint=False)
    r = 1.0 if wobble is None else 1 + wobble(t)
    x = np.cos(t) * rx * r
    y = np.sin(t) * ry * r
    ca, sa = np.cos(ang), np.sin(ang)
    return np.stack([c[0] + ca * x - sa * y, c[1] + sa * x + ca * y], 1)


def rot(v, a):
    c, s = np.cos(a), np.sin(a)
    return np.stack([c * v[..., 0] - s * v[..., 1], s * v[..., 0] + c * v[..., 1]], -1)


def taper(u, a=0.12, b=0.35, pa=0.7, pb=1.0):
    """Width envelope: rises over [0,a], falls over [1-b,1]."""
    u = np.asarray(u, float)
    up = np.clip(u / max(a, 1e-6), 0, 1) ** pa
    dn = np.clip((1 - u) / max(b, 1e-6), 0, 1) ** pb
    return np.minimum(up, dn)
