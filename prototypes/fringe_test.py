"""Same wave, same seed: talon foam (fringe=0) vs print-style hooked fronds (fringe=1)."""
import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from ukiyo import wave as W, rng as R, palettes, scene as S, render as Rd, waveart as A
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
mode = sys.argv[2] if len(sys.argv) > 2 else 'flat'
Wd = int(sys.argv[3]) if len(sys.argv) > 3 else 1200
imgs = []
for fr in (0.0, 1.0):
    sc = S.Scene(1.5, palettes.get('edo'))
    sc.grad(np.array([[0,0],[1.5,0],[1.5,1],[0,1]]), (0,1), (0,0.3), [(0,'sky_top',1),(1,'sky_bot',1)], 'sky')
    r = R.stream(seed, 'w')
    wv = W.Wave(r, W.sample_hero(r, energy=0.7, style=0.3, curl=0.5, crest=0.7, chaos=0.4))
    st = dict(lw=0.0022, stripe=0.0035, rim=0.0016, minw=0.0005, engraving=0.8, foam=0.8, intricacy=0.8,
              chaos=0.4, energy=0.7, spray=0.6, style=0.3, fringe=fr)
    A.emit_wave(sc, wv, A.Placement(1.05, 0.0, 0.8, 1), st, r)
    imgs.append(Rd.render(sc, Wd, Wd * 2 // 3, mode, seed))
Image.fromarray(np.concatenate(imgs, 1)).save(f'out/ref/fringe_{seed}_{mode}.png')
