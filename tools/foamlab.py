"""Foam laboratory: isolated, close-up diagnostic renders of breaking-wave foam.

Builds single waves (hero and ordinary breakers) in an empty scene and renders
them framed on the lip, so foam geometry can be judged without sky, sea rows,
paper texture or neighbouring waves.

  python tools/foamlab.py sheet  OUT.jpg [--seeds 1,2,3,4] [--mode flat|sil|full] [--nospray]
  python tools/foamlab.py one    OUT.png --seed 3 [--kind hero|breaker|small] [-W 1600]

Modes
  sil   : foam silhouette only: water body flat mid-blue, every foam piece pure
          white, no key lines, no spray, no engraving (pure shape reading)
  flat  : foam proof: flat body, foam two-tone + key rims (+ spray unless --nospray)
  full  : the wave as emitted in the artwork (bands, engraving, key lines), flat colour
"""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw
from ukiyo import compose as C, wave as W, waveart as WA, render as Rd, palettes
from ukiyo import rng as R
from ukiyo.scene import Scene

KINDS = dict(hero=(W.sample_hero, 1.0), breaker=(W.sample_breaker, 1.0), small=(W.sample_breaker, 1.0))


def build_wave_scene(seed, kind="hero", params=None, aspect=1.5):
    p = C.resolve(dict(params or {}, seed=seed))
    st = C.style_dict(p)
    pal = palettes.get("edo")
    sc = Scene(aspect, pal)
    r = R.stream(seed, "foamlab", kind)
    fn = KINDS[kind][0]
    bp = fn(r, energy=p["energy"], style=p["style"], curl=p["curl"], crest=p["crest"], chaos=p["chaos"])
    bp["tail_drop"] = 0.5
    wv = W.Wave(r, bp)
    # frame the lip: crest at (0,1) local, tip somewhere at x<0. Fit lip+crest box.
    lip = wv.lip
    xs = np.concatenate([lip[:, 0], [0.4]])
    ys = np.concatenate([lip[:, 1], [0.0]])
    x0, x1 = xs.min() - 0.35, xs.max() + 0.25
    y0, y1 = ys.min() - 0.1, ys.max() + 0.3
    # canvas height 1 shows y range; S so that (y1-y0)*S ~ 1, and width fits
    S = min(1.0 / (y1 - y0), aspect / (x1 - x0))
    if kind == "small":
        S *= 0.35   # same wave rendered small: thumbnail / distant behaviour
    # dir=-1 flips x: keep travel to the left as in the local frame (dir=+1)
    cx = aspect / 2 - S * (x0 + x1) / 2
    cy = 0.5 - S * (y0 + y1) / 2
    pl = WA.Placement(cx, cy, S, 1, 0.2, 0.0)
    sc.fill(np.array([[-1, -1], [aspect + 1, -1], [aspect + 1, 2], [-1, 2]]), "paper", "sky")
    WA.emit_wave(sc, wv, pl, st, R.stream(seed, "foamlab", "emit"))
    return sc, wv, pl


def render_mode(sc, Wpx, Hpx, mode, nospray=False):
    pal = sc.palette
    ops = sc.ops
    if mode == "sil":
        keep = []
        for o in ops:
            t = o["tag"]
            if t in ("body",):
                keep.append(dict(o, k="fill", c=(0.30, 0.42, 0.58), a=1.0))
            elif t == "sky":
                keep.append(o)
            elif t == "foam" and o["k"] != "dots":
                c = o["c"]
                # holes are drawn in 'deep' after foam: keep them as water
                if c == pal["deep"]:
                    keep.append(dict(o, c=(0.30, 0.42, 0.58)))
                else:
                    keep.append(dict(o, c=(1, 1, 1), a=1.0))
        sc2 = Scene(sc.aspect, pal); sc2.ops = keep
        return Rd.render(sc2, Wpx, Hpx, "flat")
    if mode == "flat":
        keep = [o for o in ops if o["tag"] in ("sky", "body", "foam", "foamkey", "spray") and
                not (nospray and o["tag"] == "spray")]
        keep = [dict(o, k="fill", c=pal["mid"], a=1.0) if o["tag"] == "body" else o for o in keep]
        sc2 = Scene(sc.aspect, pal); sc2.ops = keep
        return Rd.render(sc2, Wpx, Hpx, "flat")
    ops2 = [o for o in ops if not (nospray and o["tag"] == "spray")]
    sc2 = Scene(sc.aspect, pal); sc2.ops = ops2
    return Rd.render(sc2, Wpx, Hpx, "flat")


SCALES = (0.6, 0.32, 0.17, 0.09, 0.05, 0.03)


def ladder_scene(seed, params=None, scales=SCALES, kind="breaker"):
    """The same wave at decreasing canvas scales, side by side, as hero and
    distant breakers appear together in a composition."""
    p = C.resolve(dict(params or {}, seed=seed))
    st = C.style_dict(p)
    pal = palettes.get("edo")
    A = 3.0
    sc = Scene(A, pal)
    sc.fill(np.array([[-1, -1], [A + 1, -1], [A + 1, 2], [-1, 2]]), "paper", "sky")
    x = 0.05
    for S in scales:
        r = R.stream(seed, "foamlab", kind)
        fn = KINDS[kind][0]
        bp = fn(r, energy=p["energy"], style=p["style"], curl=p["curl"], crest=p["crest"], chaos=p["chaos"])
        bp.update(tail_drop=0.5, back_tail=0.3, front_tail=0.3, below=0.6)
        wv = W.Wave(r, bp)
        xs = wv.top[:, 0]
        x0 = x - S * (wv.lip[:, 0].min() - 0.1)
        WA.emit_wave(sc, wv, WA.Placement(x0, 0.12, S, 1, 0.2, 0.0), st, R.stream(seed, "foamlab", "emit"))
        x = x0 + S * 1.4 + 0.04
    return sc


def ladder(out, seeds, mode, params=None, W=2700):
    H = int(W / 3.0)
    ims = []
    for s in seeds:
        sc = ladder_scene(s, params)
        ims.append(Image.fromarray(render_mode(sc, W, H, mode)))
    S = Image.new("RGB", (W, H * len(ims)))
    for k, im in enumerate(ims):
        S.paste(im, (0, k * H))
    S.save(out, quality=92)
    print(out)


def sheet(out, seeds, kinds, mode, nospray, tw=640, params=None):
    th = int(tw / 1.5)
    tiles = []
    for kind in kinds:
        for s in seeds:
            sc, wv, pl = build_wave_scene(s, kind, params)
            im = Image.fromarray(render_mode(sc, tw, th, mode, nospray))
            ImageDraw.Draw(im).text((6, 4), f"{kind} s{s}", fill=(20, 20, 20))
            tiles.append(im)
    cols = len(seeds)
    rows = len(kinds)
    S = Image.new("RGB", (cols * (tw + 6) + 6, rows * (th + 6) + 6), (200, 196, 186))
    for i, t in enumerate(tiles):
        S.paste(t, (6 + (i % cols) * (tw + 6), 6 + (i // cols) * (th + 6)))
    S.save(out, quality=90)
    print(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["sheet", "one", "ladder"])
    ap.add_argument("out")
    ap.add_argument("--seeds", default="1,2,3,4")
    ap.add_argument("--kinds", default="hero,breaker")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--kind", default="hero")
    ap.add_argument("--mode", default="flat", choices=["sil", "flat", "full"])
    ap.add_argument("--nospray", action="store_true")
    ap.add_argument("-W", type=int, default=1500)
    ap.add_argument("--tw", type=int, default=640)
    ap.add_argument("--set", action="append", default=[])
    a = ap.parse_args()
    prm = {}
    for kv in a.set:
        k, v = kv.split("=", 1)
        try:
            prm[k] = float(v)
        except ValueError:
            prm[k] = v
    if a.cmd == "ladder":
        ladder(a.out, [int(x) for x in a.seeds.split(",")], a.mode, prm, a.W)
    elif a.cmd == "sheet":
        sheet(a.out, [int(x) for x in a.seeds.split(",")], a.kinds.split(","), a.mode, a.nospray, a.tw, prm)
    else:
        sc, *_ = build_wave_scene(a.seed, a.kind, prm)
        Image.fromarray(render_mode(sc, a.W, int(a.W / 1.5), a.mode, a.nospray)).save(a.out)
        print(a.out)
