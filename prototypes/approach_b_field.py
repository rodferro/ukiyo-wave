"""Approach B — implicit field / level sets (raster prototype).

The sea surface is the zero level set of phi(p) = y - h(x) evaluated in a
domain-warped space: around a few 'twirl' centres near crests the domain is
rotated by an angle that decays with distance, which drags the iso-surface
into overhanging curls. Internal contours are simply other iso-levels of the
same field (so they automatically follow the curl). Foam is a thresholded
fbm noise restricted to a band just below the surface near the twirls.
"""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from scipy import ndimage
from ukiyo import palettes


def fbm(rng, H, W, octaves=5, base=8):
    out = np.zeros((H, W), np.float32)
    amp = 1.0
    for o in range(octaves):
        g = rng.standard_normal((base * 2 ** o + 3, int(base * 2 ** o * W / H) + 3)).astype(np.float32)
        z = ndimage.zoom(g, (H / (g.shape[0] - 3), W / (g.shape[1] - 3)), order=3)[:H, :W]
        out[:z.shape[0], :z.shape[1]] += amp * z
        amp *= 0.55
    return out / out.std()


def render(seed=1, W=1500, H=940, mode="flat"):
    rng = np.random.default_rng(seed)
    pal = palettes.get("edo")
    A = W / H
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    x = xs / H
    y = 1 - ys / H
    # twirl centres sit just below big crests
    tw = []
    for k in range(rng.integers(2, 4)):
        tw.append((rng.uniform(0.15, A - 0.15), rng.uniform(0.35, 0.6), rng.uniform(0.12, 0.22), rng.uniform(2.0, 3.5) * rng.choice([-1, 1])))
    xw, yw = x.copy(), y.copy()
    for (cx, cy, R, ang) in tw:
        dx, dy = xw - cx, yw - cy
        r2 = dx * dx + dy * dy
        a = ang * np.exp(-r2 / R ** 2)
        c, s = np.cos(a), np.sin(a)
        xw, yw = cx + c * dx - s * dy, cy + s * dx + c * dy
    # surface height: sum of trochoid-like peaks, tallest at the twirls
    h = 0.3 + 0.02 * np.sin(xw * 25)
    for (cx, cy, R, ang) in tw:
        h = h + 0.25 * np.exp(-((xw - cx) / (R * 1.4)) ** 2)
    phi = yw - h
    gy, gx = np.gradient(phi)
    gn = np.hypot(gx, gy) * H + 1e-6
    sd = phi / gn * 1.0   # approx signed distance in canvas units
    img = np.zeros((H, W, 3), np.float32)
    sky = np.array(pal["sky_bot"])[None, None] * (1 - y[..., None]) + np.array(pal["sky_top"])[None, None] * y[..., None]
    water = sd < 0
    depth = np.clip(-sd / 0.25, 0, 1)[..., None]
    wcol = np.array(pal["deep"]) * (1 - depth) + np.array(pal["mid"]) * depth
    img = np.where(water[..., None], wcol, sky)
    if mode == "silhouette":
        img = np.where(water[..., None], 0.12, 1.0) * np.ones(3)
        return (img * 255).astype(np.uint8)
    # internal contours: iso-lines of the same field
    if mode in ("flat",):
        band = np.abs(np.sin(-phi * 90)) < 0.12
        img = np.where((band & water & (sd > -0.25))[..., None], np.array(pal["light"]), img)
    # foam: fbm threshold inside a band below the surface near twirls
    n = fbm(rng, H, W)
    near = np.zeros((H, W), np.float32)
    for (cx, cy, R, ang) in tw:
        near = np.maximum(near, np.exp(-((x - cx) ** 2 + (y - cy - 0.1) ** 2) / (R * 1.5) ** 2))
    foam = (sd > -0.05 * near) & (sd < 0.01) & (n > 0.2 - 0.8 * near) & (near > 0.2)
    img = np.where(foam[..., None], np.array(pal["foam"]), img)
    # key line: |sd| small
    key = np.abs(sd) < 0.0018
    img = np.where(key[..., None], np.array(pal["ink"]), img)
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


if __name__ == "__main__":
    for seed in (1, 2):
        for mode in ("silhouette", "flat"):
            Image.fromarray(render(seed, mode=mode)).save(f"out/approachB_{seed}_{mode}.png")
