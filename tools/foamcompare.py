"""Side-by-side comparison of foam models on full compositions.

  python tools/foamcompare.py OUT.jpg [--mode flat|finished] [--items monumental:5,turbulent:8]
                              [--models v1,crown] [-W 1200] [--crop x0,y0,x1,y1]

--crop takes fractions of the frame, e.g. 0.3,0.1,0.8,0.6, to compare a detail.
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw
from ukiyo import compose, render

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--mode", default="flat")
ap.add_argument("--items", default="monumental:5,monumental:1,monumental:7,turbulent:8,turbulent:3,ornamental:3")
ap.add_argument("--models", default="v1,crown")
ap.add_argument("-W", type=int, default=1200)
ap.add_argument("--aspect", type=float, default=1.6)
ap.add_argument("--crop", default=None)
ap.add_argument("--tile", type=int, default=0, help="tile width in the sheet (0 = W)")
a = ap.parse_args()
W, H = a.W, int(a.W / a.aspect)
items = [(c, int(s)) for c, s in (x.split(":") for x in a.items.split(","))]
models = a.models.split(",")
tiles = []
for comp, seed in items:
    for m in models:
        sc = compose.build(dict(composition=comp, seed=seed, aspect=a.aspect, foam_model=m))
        im = Image.fromarray(render.render(sc, W, H, a.mode, seed=seed, finish_opts=sc.meta["params"]["finish"]))
        if a.crop:
            x0, y0, x1, y1 = [float(v) for v in a.crop.split(",")]
            im = im.crop((int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)))
        ImageDraw.Draw(im).text((6, 4), f"{comp} s{seed} · {m}", fill=(20, 20, 20))
        tiles.append(im)
tw = a.tile or tiles[0].width
th = int(tiles[0].height * tw / tiles[0].width)
cols = len(models)
S = Image.new("RGB", (cols * (tw + 6) + 6, len(items) * (th + 6) + 6), (200, 196, 186))
for i, t in enumerate(tiles):
    S.paste(t.resize((tw, th), Image.LANCZOS), (6 + (i % cols) * (tw + 6), 6 + (i // cols) * (th + 6)))
S.save(a.out, quality=90)
print(a.out)
