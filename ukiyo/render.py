"""Rasterisation (cairo) and the procedural woodblock finishing pass.

Proof modes
  silhouette : water shapes only, monochrome, thin paper separation lines
  foam       : flat water + foam/spray + foam key lines, no contours/texture
  flat       : complete composition in flat pigment, crisp, no print texture
  finished   : flat + paper, fibres, granulation, uneven inking, wood grain,
               dry-brush key block and slight plate misregistration
"""
import numpy as np
import cairo
from scipy import ndimage
from . import rng as R

SIL_TAGS = {"body", "sea", "swell"}
FOAM_TAGS = {"body", "sea", "swell", "foam", "foamkey", "spray", "sky"}


def _path(ctx, pts, H):
    x = pts[:, 0] * H
    y = (1 - pts[:, 1]) * H
    ctx.move_to(x[0], y[0])
    for i in range(1, len(x)):
        ctx.line_to(x[i], y[i])
    ctx.close_path()


def _rgb(pal, c):
    return pal[c] if isinstance(c, str) else c


def draw(scene, W, H, mode="flat", skip_key=False, key_only=False):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    pal = scene.palette
    if not key_only:
        bg = (1, 1, 1) if mode == "silhouette" else pal["paper"]
        ctx.set_source_rgb(*bg)
        ctx.paint()
    sep = max(1.0, 0.0016 * H)
    for o in scene.ops:
        tag = o["tag"]
        if mode == "silhouette" and tag not in SIL_TAGS:
            continue
        if mode == "foam" and tag not in FOAM_TAGS:
            continue
        is_key = o["layer"] == "key"
        if skip_key and is_key:
            continue
        if key_only:
            if is_key:
                ctx.set_operator(cairo.OPERATOR_OVER)
                ctx.set_source_rgba(1, 1, 1, o.get("a", 1.0))
            else:
                if o.get("a", 1.0) < 0.999 or o["k"] == "dots":
                    continue  # translucent washes / spray do not hide the key block
                ctx.set_operator(cairo.OPERATOR_CLEAR)
        k = o["k"]
        if k in ("fill", "grad", "multi"):
            if k == "multi":
                ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
                for p in o["polys"]:
                    _path(ctx, p, H)
            else:
                ctx.set_fill_rule(cairo.FILL_RULE_WINDING)
                _path(ctx, o["pts"], H)
            if not key_only:
                if mode == "silhouette":
                    shade = 0.12 + 0.55 * o.get("depth", 0.0)
                    ctx.set_source_rgb(shade * 0.9, shade * 0.95, shade)
                    ctx.fill_preserve()
                    ctx.set_source_rgb(1, 1, 1)
                    ctx.set_line_width(sep)
                    ctx.stroke()
                    continue
                if k == "grad":
                    (x0, y0), (x1, y1) = o["p0"], o["p1"]
                    g = cairo.LinearGradient(x0 * H, (1 - y0) * H, x1 * H, (1 - y1) * H)
                    for t, c, a in o["stops"]:
                        g.add_color_stop_rgba(t, *_rgb(pal, c), a)
                    ctx.set_source(g)
                else:
                    c = _rgb(pal, o["c"])
                    if mode == "foam" and tag in ("body", "sea", "swell"):
                        c = pal["mid"]
                    ctx.set_source_rgba(*c, o["a"])
            ctx.fill()
        elif k == "dots":
            if not key_only:
                ctx.set_source_rgba(*_rgb(pal, o["c"]), o["a"])
            xy, r = o["xy"], o["r"]
            for (x, y), rr in zip(xy, r):
                ctx.new_sub_path()
                ctx.arc(x * H, (1 - y) * H, max(rr * H, 0.35), 0, 2 * np.pi)
            ctx.fill()
    surf.flush()
    a = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    return a  # BGRA premultiplied


def _to_rgb(a):
    return a[:, :, [2, 1, 0]].astype(np.float32) / 255.0


def _noise(rng, H, W, scale_px, aniso=(1.0, 1.0)):
    sy = max(scale_px * aniso[1], 1.0)
    sx = max(scale_px * aniso[0], 1.0)
    gh, gw = int(H / sy) + 4, int(W / sx) + 4
    g = rng.standard_normal((gh, gw)).astype(np.float32)
    z = ndimage.zoom(g, (H / (gh - 3), W / (gw - 3)), order=3, prefilter=False)
    z = z[:H, :W]
    if z.shape != (H, W):
        z = np.pad(z, ((0, H - z.shape[0]), (0, W - z.shape[1])), mode="edge")
    return z / (z.std() + 1e-6)


def _fibres(seed, W, H, aspect, strength):
    r = R.stream(seed, "fibres")
    surf = cairo.ImageSurface(cairo.FORMAT_A8, W, H)
    ctx = cairo.Context(surf)
    n = int(2600 * aspect)
    for _ in range(n):
        x, y = r.uniform(0, aspect), r.uniform(0, 1)
        L = r.uniform(0.006, 0.035)
        th = r.uniform(0, np.pi)
        bend = r.normal(0, 0.6)
        ctx.set_line_width(max(0.5, H * r.uniform(0.00025, 0.0007)))
        ctx.set_source_rgba(0, 0, 0, r.uniform(0.25, 1.0))
        pts = []
        for t in np.linspace(-0.5, 0.5, 6):
            a = th + bend * t
            pts.append((x + np.cos(a) * L * t, y + np.sin(a) * L * t))
        ctx.move_to(pts[0][0] * H, (1 - pts[0][1]) * H)
        for p in pts[1:]:
            ctx.line_to(p[0] * H, (1 - p[1]) * H)
        ctx.stroke()
    surf.flush()
    stride = surf.get_stride()
    f = np.ndarray((H, stride), np.uint8, surf.get_data())[:, :W].astype(np.float32) / 255
    return f


DEFAULT_FINISH = dict(paper=1.0, grain=1.0, uneven=1.0, woodgrain=1.0, misreg=1.0, drybrush=1.0)


def finish(scene, W, H, seed=0, f=None):
    f = dict(DEFAULT_FINISH, **(f or {}))
    pal = scene.palette
    rng = R.stream(seed, "finish")
    color = _to_rgb(draw(scene, W, H, "flat", skip_key=True))
    keyA = draw(scene, W, H, "flat", key_only=True)[:, :, 3].astype(np.float32) / 255
    # misregistration of the colour plates against the key block
    off = f["misreg"] * 0.0007 * H
    if off > 0.3:
        ang = rng.uniform(0, 2 * np.pi)
        color = ndimage.shift(color, (off * np.sin(ang), off * np.cos(ang), 0), order=1, mode="nearest")
    # transmittance is measured against a neutral ivory sheet, so that a
    # coloured ground (e.g. Rinpa gold) behaves like an opaque pigment layer
    paper = np.array([0.94, 0.905, 0.83], np.float32)
    T = np.clip(color / paper, 0, 1.08)
    d = np.clip(1 - T.mean(2), 0, 1)       # pigment load
    # paper body: low frequency mottling + fibres
    pt = 1 + f["paper"] * (0.018 * _noise(rng, H, W, 0.06 * H) + 0.008 * _noise(rng, H, W, 0.006 * H))
    fib = _fibres(seed, W, H, scene.aspect, f["paper"])
    pt = pt * (1 + f["paper"] * 0.05 * fib * np.sign(rng.uniform(-0.3, 1)))
    # uneven ink deposition (large soft blotches, more visible in heavy pigment)
    m = _noise(rng, H, W, 0.09 * H)
    T = 1 - (1 - T) * (1 + f["uneven"] * 0.04 * m)[..., None]
    # wood grain of the block, strongly anisotropic, visible in flat fills
    wg = _noise(rng, H, W, 0.0035 * H, aniso=(40.0, 1.0)) + 0.5 * _noise(rng, H, W, 0.0012 * H, aniso=(25.0, 1.0))
    T = T * (1 + f["woodgrain"] * 0.018 * wg * np.clip(d * 2.2, 0, 1))[..., None]
    # pigment granulation (Prussian blue settles into the paper tooth)
    g = _noise(rng, H, W, max(0.00045 * H, 0.8))
    g2 = _noise(rng, H, W, 0.0025 * H)
    T = T * (1 + f["grain"] * (0.10 * g + 0.05 * g2) * d)[..., None]
    out = paper * pt[..., None] * np.clip(T, 0, 1.1)
    # key block: dry-brush starvation where the block met the paper unevenly
    k = _noise(rng, H, W, 0.0015 * H, aniso=(6.0, 1.0)) + 0.6 * _noise(rng, H, W, 0.02 * H)
    starve = np.clip(0.5 + 0.35 * k, 0, 1)
    K = np.clip(keyA * 1.15, 0, 1) * (1 - f["drybrush"] * 0.3 * (1 - starve) ** 2)
    ink = np.array(pal["ink"], np.float32)
    out = out * (1 - K[..., None]) + (ink * pt[..., None]) * K[..., None]
    return np.clip(out, 0, 1)


def render(scene, W, H, mode="finished", seed=0, finish_opts=None):
    if mode == "finished":
        img = finish(scene, W, H, seed, finish_opts)
    else:
        img = _to_rgb(draw(scene, W, H, mode))
    return (img * 255 + 0.5).astype(np.uint8)
