"""Approach C — vortex-advected material lines, asked to make one dominant
breaking wave (the same brief as A and B) on a plain sea."""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from ukiyo import palettes, scene as S, render as Rd, marbling as M, geom as G, sea as SEA


def build(seed=1, A=1.6):
    rng = np.random.default_rng(seed)
    sc = S.Scene(A, palettes.get("edo"))
    SEA.sky(sc, rng, A, 0.3, sc.palette)
    y_s = 0.42
    vort = [(A * rng.uniform(0.45, 0.6), y_s + 0.02, -rng.uniform(0.5, 0.7), 0.09),
            (A * rng.uniform(0.15, 0.3), y_s, -0.15, 0.05)]
    lines = M.marble(rng, A, y_s, y_s + 0.1, 26, vort, shear=0.05, T=1.0, steps=120)
    sc.fill(np.concatenate([lines[0], [[A + 0.5, -0.3], [-0.5, -0.3]]]), "deep", "body")
    for k in range(1, len(lines) - 1, 2):
        sc.fill(np.concatenate([lines[k], lines[k + 1][::-1]]), "mid", "body", alpha=0.6)
    for L in lines[1:]:
        sc.fill(G.ribbon(G.smooth(L, 2), 0.0012), "light", "contour")
    sc.fill(G.ribbon(G.smooth(lines[0], 2), 0.0026), "ink", "key", layer="key")
    return sc


if __name__ == "__main__":
    for seed in (1, 2):
        sc = build(seed)
        for mode in ("silhouette", "flat"):
            Image.fromarray(Rd.render(sc, 1500, 940, mode)).save(f"out/approachC_{seed}_{mode}.png")
