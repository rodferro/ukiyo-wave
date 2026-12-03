"""Silhouette proofs must be pixel-identical when only artistic (non-geometric)
controls change. Prints the fraction of differing pixels per control."""
import sys; sys.path.insert(0, '.')
import numpy as np
from ukiyo import compose as C, render as Rd
CONTROLS = dict(dots=[0.0, 1.0], bands=[0.0, 1.0], fringe=[0.0, 1.0], engraving=[0.0, 1.0], foam=[0.1, 1.0])
for comp, seed in [("monumental", 5), ("monumental", 1), ("turbulent", 8), ("atmospheric", 3)]:
    for k, vals in CONTROLS.items():
        ims = []
        for v in vals:
            sc = C.build(dict(composition=comp, seed=seed, aspect=1.6, **{k: v}))
            ims.append(Rd.render(sc, 640, 400, "silhouette", seed)[..., 0] < 128)
        print(f"{comp:12s} s{seed:<3d} {k:10s} differing pixels: {(ims[0] != ims[1]).mean():.4f}")
