"""Robustness contact sheets: many seeds per composition, finished prints.

  python tools/robustness.py [--n 30] [--model carved] [--out docs/img/assessment]
  python tools/robustness.py --cases monumental:7,turbulent:21 --models v1,crown,carved
  python tools/robustness.py --comps monumental,turbulent --set bands_model=chart --tag _chart --out experiments/chart/robustness

Seeds 1..15 use the composition defaults (automatic palette). Seeds 16..n
cycle through a fixed table of variations (energy, foam, scale, intricacy,
fringe, palette), so the sheet also covers the parameter space. Every tile is
labelled with seed, palette and the variation applied, so a failure can be
reproduced with `python -m ukiyo.cli --comp C --seed S --set k=v ...`.
"""
import argparse, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw
from ukiyo import compose, render, palettes

VARIATIONS = [
    dict(energy=0.25), dict(energy=0.95), dict(foam=0.2), dict(foam=1.0),
    dict(scale=0.3), dict(scale=1.0), dict(intricacy=0.2), dict(intricacy=1.0),
    dict(fringe=0.1), dict(chaos=0.9), dict(curl=0.9, crest=0.9),
    dict(palette="sumi"), dict(palette="storm"), dict(palette="night"), dict(palette="sekka"),
]


def params_for(comp, seed, base=None):
    p = dict(composition=comp, seed=seed, **(base or {}))
    if seed > 15:
        p.update(VARIATIONS[(seed - 16) % len(VARIATIONS)])
    return p


def tile(p, model, W=720, H=450, extra=None):
    sc = compose.build(dict(p, aspect=W / H, foam_model=model, **(extra or {})))
    im = Image.fromarray(render.render(sc, W, H, "finished", seed=int(p["seed"]), finish_opts=sc.meta["params"]["finish"]))
    return im, sc.meta["palette"]


def label(p, pal):
    extra = " ".join(f"{k}={v}" for k, v in p.items() if k not in ("composition", "seed"))
    return f"{p['composition'][:3]} {p['seed']} · {pal} {extra}"


def sheet(tiles, labels, cols, out, tw=360, th=225):
    rows = (len(tiles) + cols - 1) // cols
    S = Image.new("RGB", (cols * (tw + 6) + 6, rows * (th + 22) + 6), (236, 230, 214))
    d = ImageDraw.Draw(S)
    for i, (t, l) in enumerate(zip(tiles, labels)):
        x, y = 6 + (i % cols) * (tw + 6), 6 + (i // cols) * (th + 22)
        S.paste(t.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 2, y + th + 3), l, fill=(50, 50, 50))
    S.save(out, quality=88)
    print(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=30)
    ap.add_argument("--model", default="carved")
    ap.add_argument("--comps", default=",".join(compose.COMPOSITIONS))
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "img", "assessment"))
    ap.add_argument("--cases", default=None, help="comp:seed list for a model comparison sheet")
    ap.add_argument("--models", default="v1,crown,carved")
    ap.add_argument("--name", default="cases")
    ap.add_argument("--tiles", default=None, help="also save each tile here (full 720x450)")
    ap.add_argument("--set", action="append", default=[], help="extra key=value for every tile, e.g. bands_model=chart")
    ap.add_argument("--tag", default="", help="suffix for the sheet file names")
    ap.add_argument("--aspect", type=float, default=1.6, help="composition aspect (tiles are 450 px high)")
    a = ap.parse_args()
    import json
    extra = {}
    for kv in a.set:
        k, v = kv.split("=", 1)
        try:
            v = json.loads(v)
        except Exception:
            pass
        extra[k] = v
    os.makedirs(a.out, exist_ok=True)
    if a.cases:
        models = a.models.split(",")
        tiles, labels = [], []
        for cs in a.cases.split(","):
            c, s = cs.split(":")
            p = params_for(c, int(s))
            for m in models:
                im, pal = tile(p, m, extra=extra)
                tiles.append(im); labels.append(f"{m}: " + label(p, pal))
        sheet(tiles, labels, len(models), os.path.join(a.out, f"{a.name}.jpg"), 520, 325)
    else:
        for comp in a.comps.split(","):
            tiles, labels = [], []
            for s in range(1, a.n + 1):
                p = params_for(comp, s)
                im, pal = tile(p, a.model, W=int(round(450 * a.aspect)), H=450, extra=extra)
                if a.tiles:
                    os.makedirs(a.tiles, exist_ok=True)
                    im.save(os.path.join(a.tiles, f"{comp}_{s}.png"))
                tiles.append(im); labels.append(label(p, pal))
            cols = 6 if a.aspect >= 1.2 else 10 if a.aspect < 0.8 else 8
            cols = 5 if a.aspect > 2.0 else cols
            sheet(tiles, labels, cols, os.path.join(a.out, f"seeds_{comp}_{a.model}{a.tag}.jpg"),
                  int(round(225 * a.aspect)), 225)
