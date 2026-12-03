import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from ukiyo import wave as W, rng as R, palettes, scene as S, render as Rd
sc = S.Scene(1.5, palettes.get('edo'))
for i in range(12):
    r = R.stream(int(sys.argv[1]) if len(sys.argv) > 1 else 0, 'w', i)
    p = (W.sample_hero if i >= 8 else W.sample_breaker)(r, curl=(i % 4) / 3, crest=(i // 4) / 2)
    p.update(below=0.1, back_tail=0.05, front_tail=0.05, back_len=1.0)
    w = W.Wave(r, p)
    cx, cy = 0.28 + (i % 4) * 0.33, 0.7 - (i // 4) * 0.32
    T = lambda P: np.stack([cx + P[:, 0] * 0.13, cy + P[:, 1] * 0.13], 1)
    sc.fill(T(w.body), 'deep', 'body')
Image.fromarray(Rd.render(sc, 1200, 800, 'silhouette')).save('out/test_wave.png')
