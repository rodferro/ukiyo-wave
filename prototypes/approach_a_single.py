"""Approach A — spine & lip construction, same brief: one dominant wave."""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from ukiyo import palettes, scene as S, render as Rd, sea as SEA, wave as W, waveart as WA, compose as C, rng as R


def build(seed=1, A=1.6):
    sc = S.Scene(A, palettes.get("edo"))
    rng = R.stream(seed, "a-single")
    SEA.sky(sc, rng, A, 0.3, sc.palette)
    p = C.resolve({})
    st = C.style_dict(p)
    sc.fill(np.array([[-0.1, 0.3], [A + 0.1, 0.3], [A + 0.1, -0.1], [-0.1, -0.1]]), "mid", "sea")
    wv = W.Wave(rng, W.sample_hero(rng))
    WA.emit_wave(sc, wv, WA.Placement(A * 0.6, 0.0, 0.6, 1), st, rng)
    return sc


if __name__ == "__main__":
    for seed in (1, 2):
        sc = build(seed)
        for mode in ("silhouette", "flat"):
            Image.fromarray(Rd.render(sc, 1500, 940, mode)).save(f"out/approachA_{seed}_{mode}.png")
