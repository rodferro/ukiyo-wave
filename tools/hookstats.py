"""Count awkward hook-on-hook overlaps among primary fingers, per foam model.

  python tools/hookstats.py [--models crown,crown+_subrng,crown+collide] [--n 20]
"""
import argparse, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from ukiyo import compose as C, wave as W, foam as F, geom as G, rng as R
from ukiyo.carve import to_geom


def hook(n):
    m = np.linspace(0, 1, len(n["c"])) > 0.45
    return to_geom(G.ribbon(n["c"][m], n["w"][m])) if m.sum() > 3 else None


ap = argparse.ArgumentParser()
ap.add_argument("--models", default="crown,crown+_subrng,crown+collide,crown+cluster,crown+cluster+collide")
ap.add_argument("--n", type=int, default=20)
a = ap.parse_args()
for model in a.models.split(","):
    tangles, sev, nprim, t = [], [], [], 0.0
    for kind in ("hero", "breaker"):
        for seed in range(1, a.n + 1):
            p = C.resolve(dict(seed=seed, foam_model=model))
            st = C.style_dict(p)
            r = R.stream(seed, "foamlab", kind)
            fn = W.sample_hero if kind == "hero" else W.sample_breaker
            wv = W.Wave(r, fn(r, energy=p["energy"], style=p["style"], curl=p["curl"], crest=p["crest"], chaos=p["chaos"]))
            S = 0.6
            lst = dict(st, rim=st["rim"] / S, minw=st["minw"] / S, _S=S)
            t0 = time.time()
            fs = F.lip_foam(np.random.default_rng(seed), wv, lst)
            t += time.time() - t0
            hs = [hook(n) for _, n in fs.primaries]
            k, worst = 0, 0.0
            for i in range(len(hs)):
                for j in range(i + 1, len(hs)):
                    if hs[i] is None or hs[j] is None or not hs[i].intersects(hs[j]):
                        continue
                    ov = hs[i].intersection(hs[j]).area / max(min(hs[i].area, hs[j].area), 1e-12)
                    if ov > 0.12:
                        k += 1
                        worst = max(worst, ov)
            tangles.append(k); sev.append(worst); nprim.append(len(hs))
    print(f"{model:28s} primaries/wave {np.mean(nprim):5.1f}  tangled pairs/wave {np.mean(tangles):4.2f}  "
          f"waves with tangles {np.mean(np.array(tangles) > 0) * 100:3.0f}%  worst overlap {np.mean(sev):.2f}  foam time {t / (2 * a.n) * 1000:4.0f} ms")
