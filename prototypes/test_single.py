import sys, time; sys.path.insert(0, '.')
import numpy as np
from PIL import Image
from ukiyo import wave as W, rng as R, palettes, scene as S, render as Rd, waveart as A
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 0
mode = sys.argv[2] if len(sys.argv) > 2 else 'flat'
sc = S.Scene(1.5, palettes.get('edo'))
sc.grad(np.array([[0,0],[1.5,0],[1.5,1],[0,1]]), (0,1), (0,0.3), [(0,'sky_top',1),(1,'sky_bot',1)], 'sky')
r = R.stream(seed, 'w')
p = W.sample_breaker(r, energy=0.7, curl=0.5, crest=0.8)
wv = W.Wave(r, p)
st = dict(lw=0.0022, stripe=0.0035, rim=0.0015, minw=0.0005, engraving=0.8, foam=0.8, intricacy=0.8, chaos=0.4, energy=0.7, spray=0.6)
A.emit_wave(sc, wv, A.Placement(0.95, 0.08, 0.62, 1), st, r)
t = time.time()
import os; Wd=int(os.environ.get("W",1500)); img = Rd.render(sc, Wd, Wd*2//3, mode, seed)
print(sc.stats(), time.time() - t)
Image.fromarray(img).save(f'out/single_{seed}_{mode}.png')
