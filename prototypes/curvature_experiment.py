"""Unsuccessful-vs-successful: constant-curvature lips (circular arcs)
against ramped-curvature lips (generalised Euler spirals), same thickness."""
import sys
sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from ukiyo import wave as W, rng as R, palettes, scene as S, render as Rd
sc = S.Scene(2.0, palettes.get('edo'))
for row, (eps, pw, el) in enumerate([(1.0, 0.0, 0.0), (0.1, 3.0, 1.2)]):
    for i in range(4):
        r = R.stream(11, i)
        p = W.sample_hero(r)
        p.update(ramp_eps=eps, ramp_pow=pw if pw else 1.0, elbow=el, lip_wobble=0.0 if row == 0 else p["lip_wobble"],
                 droop=0.0 if row == 0 else p["droop"], below=0.1, back_tail=0.05, front_tail=0.05, back_len=1.0)
        if row == 0:
            p["ramp_pow"] = 0.0001
        wv = W.Wave(r, p)
        cx, cy = 0.3 + i * 0.47, 0.58 - row * 0.5
        sc.fill(np.stack([cx + wv.body[:, 0] * 0.17, cy + wv.body[:, 1] * 0.17], 1), 'deep', 'body')
Image.fromarray(Rd.render(sc, 1600, 800, 'silhouette')).save('out/curvature_experiment.png')
