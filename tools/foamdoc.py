"""Round-2 foam comparison images for docs/FOAM.md.

  python tools/foamdoc.py merge hooks impact lod comp thumb hires

Each argument writes one image to docs/img/foam/r2_*.  'hires' renders
monumental 12 at 5760x3600 twice (crown, carved) and takes ~20 s.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tools"))
import numpy as np
from PIL import Image, ImageDraw
from ukiyo import compose, render
import foamlab as FL
O = os.path.join(ROOT, "docs", "img", "foam") + os.sep
BG = (200, 196, 186)

def lab(seed, model, kind="hero", W=1500, mode="flat", crop=None):
    sc, *_ = FL.build_wave_scene(seed, kind, dict(foam_model=model))
    im = Image.fromarray(FL.render_mode(sc, W, int(W / 1.5), mode))
    if crop: im = im.crop(tuple(int(c * s) for c, s in zip(crop, (im.width, im.height) * 2)))
    return im

def comp(c, s, model, W, crop=None, **ex):
    sc = compose.build(dict(composition=c, seed=s, aspect=1.6, foam_model=model, **ex))
    im = Image.fromarray(render.render(sc, W, int(W / 1.6), "finished", seed=s, finish_opts=sc.meta["params"]["finish"]))
    if crop: im = im.crop(tuple(int(c_ * s_) for c_, s_ in zip(crop, (im.width, im.height) * 2)))
    return im

def grid(rows, labels, out, tw):
    th = int(rows[0][0].height * tw / rows[0][0].width)
    S = Image.new("RGB", (len(rows[0]) * (tw + 6) + 6, len(rows) * (th + 6) + 6 + 22), BG)
    d = ImageDraw.Draw(S)
    for j, l in enumerate(labels): d.text((10 + j * (tw + 6), 6), l, fill=(20, 20, 20))
    for i, r in enumerate(rows):
        for j, im in enumerate(r): S.paste(im.resize((tw, th), Image.LANCZOS), (6 + j * (tw + 6), 28 + i * (th + 6)))
    S.save(O + out, quality=88); print(out)

what = sys.argv[1:]
if "merge" in what:
    cr = (0.05, 0.05, 0.55, 0.6)
    grid([[lab(s, m, crop=cr) for m in ("crown", "crown+merge")] for s in (3, 5)], ["crown", "crown+merge"], "r2_merge.jpg", 700)
if "hooks" in what:
    cr = (0.17, 0.08, 0.5, 0.6)
    grid([[lab(s, m, crop=cr) for m in ("crown", "crown+collide", "crown+cluster+collide")] for s in (1, 6, 8)],
         ["crown", "crown+collide", "crown+cluster+collide"], "r2_hooks.jpg", 520)
if "impact" in what:
    grid([[comp(c, s, m, 2400, crop) for m in ("crown", "crown+impact")] for c, s, crop in
          (("monumental", 5, (0.05, 0.55, 0.6, 1.0)), ("monumental", 12, (0.1, 0.6, 0.55, 0.95)), ("monumental", 1, (0.0, 0.55, 0.6, 1.0)))],
         ["crown", "crown+impact"], "r2_impact.jpg", 760)
if "lod" in what:
    rows = []
    for s in (2, 6):
        for m in ("crown", "crown+lod"):
            im = Image.fromarray(FL.render_mode(FL.ladder_scene(s, dict(foam_model=m)), 3600, 1200, "flat"))
            rows.append([im.crop((int(0.36 * 3600), int(0.66 * 1200), 3600, int(0.97 * 1200)))])
    grid(rows, ["native-size crop of the ladder, S = 0.17, 0.09, 0.05, 0.03; rows: s2 crown, s2 crown+lod, s6 crown, s6 crown+lod"],
         "r2_lod.jpg", 2304)
if "comp" in what:
    grid([[comp(c, s, m, 1200, **ex) for m in ("crown", "carved")] for c, s, ex in
          (("monumental", 5, {}), ("monumental", 12, {}), ("turbulent", 8, {}), ("turbulent", 11, dict(energy=0.35)), ("ornamental", 5, {}))],
         ["crown", "carved"], "r2_compare_finished.jpg", 720)
if "thumb" in what:
    grid([[comp(c, s, m, 320) for m in ("crown", "carved")] for c, s in (("monumental", 5), ("turbulent", 8), ("turbulent", 3))],
         ["crown (thumbnail)", "carved (thumbnail)"], "r2_thumbs.png", 320)
if "hires" in what:
    a = comp("monumental", 12, "crown", 5760); b = comp("monumental", 12, "carved", 5760); W, Hh = a.size
    box = (int(0.2 * W), int(0.38 * Hh), int(0.2 * W) + 1500, int(0.38 * Hh) + 1100)
    box2 = (int(0.17 * W), int(0.68 * Hh), int(0.17 * W) + 1500, int(0.68 * Hh) + 1100)
    grid([[a.crop(box), b.crop(box)], [a.crop(box2), b.crop(box2)]], ["crown, 5760 px print crop", "carved"], "r2_hires.jpg", 900)
