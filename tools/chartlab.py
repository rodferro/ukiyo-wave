"""Matched proofs for the cross-section chart experiment (bands_model / section).

  python tools/chartlab.py proofs experiments/chart/baseline
  python tools/chartlab.py proofs experiments/chart/chart --set bands_model=chart
  python tools/chartlab.py sheet experiments/chart/baseline experiments/chart/chart --mode flat \
         --out experiments/chart/sheets/flat.jpg
  python tools/chartlab.py crop experiments/chart/crops/mon5_chart.png --case monumental:5 --set bands_model=chart
  python tools/chartlab.py folds --n 30            # chart Jacobian over monumental heroes

`proofs` writes <comp>_s<seed>_<mode>.png for every case and mode, a params
JSON per case and timing.json (geometry and raster seconds, same machine).
Every image in a matched pair uses the same seed, size, palette and framing;
only the --set overrides differ.
"""
import argparse, json, os, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from ukiyo import compose, render

CASES = [("monumental", s) for s in (1, 5, 9, 12, 13, 16, 20, 27)] + [("turbulent", 3), ("turbulent", 8)]
MODES = ["silhouette", "flat", "finished"]


def parse_sets(sets):
    out = {}
    for kv in sets or []:
        k, v = kv.split("=", 1)
        try:
            v = json.loads(v)
        except Exception:
            pass
        out[k] = v
    return out


def parse_cases(txt):
    if not txt:
        return CASES
    return [(c, int(s)) for c, s in (t.split(":") for t in txt.split(","))]


def build(comp, seed, W, H, over):
    t0 = time.perf_counter()
    sc = compose.build(dict(composition=comp, seed=seed, aspect=W / H, **over))
    return sc, time.perf_counter() - t0


def raster(sc, W, H, mode):
    t0 = time.perf_counter()
    img = render.render(sc, W, H, mode, seed=int(sc.meta["params"]["seed"]), finish_opts=sc.meta["params"]["finish"])
    return img, time.perf_counter() - t0


def cmd_proofs(a):
    over = parse_sets(a.set)
    os.makedirs(a.dir, exist_ok=True)
    timing = dict(W=a.W, H=a.H, set=over, cases={})
    for comp, seed in parse_cases(a.cases):
        sc, tb = build(comp, seed, a.W, a.H, over)
        rec = dict(build=tb, ops=sc.stats()["ops"], palette=sc.meta["palette"])
        for m in a.modes.split(","):
            img, tr = raster(sc, a.W, a.H, m)
            Image.fromarray(img).save(os.path.join(a.dir, f"{comp}_s{seed}_{m}.png"))
            rec[m] = tr
        json.dump(sc.meta["params"], open(os.path.join(a.dir, f"{comp}_s{seed}.json"), "w"), indent=1)
        timing["cases"][f"{comp}:{seed}"] = rec
        print(f"{comp} {seed}: build {tb:.2f}s " + " ".join(f"{m} {rec[m]:.2f}s" for m in a.modes.split(",")))
    json.dump(timing, open(os.path.join(a.dir, "timing.json"), "w"), indent=1)


def cmd_sheet(a):
    """Rows = cases, columns = the given proof directories (same mode)."""
    dirs = a.dirs
    names = a.labels.split(",") if a.labels else [os.path.basename(d.rstrip("/")) for d in dirs]
    cases = parse_cases(a.cases)
    tw, th = a.tw, int(a.tw * 750 / 1200)
    S = Image.new("RGB", (len(dirs) * (tw + 6) + 6, len(cases) * (th + 20) + 26), (236, 230, 214))
    d = ImageDraw.Draw(S)
    for j, n in enumerate(names):
        d.text((6 + j * (tw + 6) + 2, 6), n, fill=(30, 30, 30))
    for i, (comp, seed) in enumerate(cases):
        for j, dd in enumerate(dirs):
            f = os.path.join(dd, f"{comp}_s{seed}_{a.mode}.png")
            x, y = 6 + j * (tw + 6), 26 + i * (th + 20)
            if os.path.exists(f):
                S.paste(Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
            d.text((x + 2, y + th + 3), f"{comp[:3]} {seed} · {a.mode} · {names[j]}", fill=(50, 50, 50))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    S.save(a.out, quality=90)
    print(a.out)


def hero_bbox(sc):
    """Canvas bbox of the dominant wave body: the largest 'body' gradient op."""
    best = None
    for o in sc.ops:
        if o["tag"] == "body" and o["k"] == "grad":
            p = o["pts"]
            vis = p[(p[:, 1] > 0) & (p[:, 1] < 1)]
            if len(vis) < 3:
                continue
            ext = np.ptp(vis[:, 1])
            if best is None or ext > best[0]:
                best = (ext, vis.min(0), vis.max(0))
    return best[1], best[2]


def cmd_crop(a):
    """Native-resolution crop of the hero body (no resampling)."""
    comp, seed = parse_cases(a.case)[0]
    sc, _ = build(comp, seed, a.W, a.H, parse_sets(a.set))
    img, _ = raster(sc, a.W, a.H, a.mode)
    (x0, y0), (x1, y1) = hero_bbox(sc)
    # centre on the body between crest and canvas bottom, biased to the crest side
    cx = (x0 + x1) / 2 * a.H
    cy = (1 - (y0 + 0.62 * (y1 - y0))) * a.H
    w, h = a.cw, a.ch
    X0 = int(min(max(cx - w / 2, 0), a.W - w)); Y0 = int(min(max(cy - h / 2, 0), a.H - h))
    if a.at:
        X0, Y0 = (int(t) for t in a.at.split(","))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    Image.fromarray(img).crop((X0, Y0, X0 + w, Y0 + h)).save(a.out)
    print(f"{a.out}  window x{X0} y{Y0} {w}x{h} of {a.W}x{a.H}")


def cmd_folds(a):
    """Build the waves of n monumental scenes and report the chart Jacobian."""
    from ukiyo import waveart as WA
    seen = []
    orig = WA.emit_wave

    def rec(sc, wv, pl, st, rng, tagz=0.0):
        seen.append(wv)
        return orig(sc, wv, pl, st, rng, tagz)
    WA.emit_wave = rec
    try:
        rows = []
        for comp in a.comps.split(","):
            for seed in range(1, a.n + 1):
                seen.clear()
                compose.build(dict(composition=comp, seed=seed, aspect=1.6))
                for k, wv in enumerate(seen):
                    if not wv.breaking:
                        continue
                    ch = wv.chart()
                    rep = ch.fold_report()
                    rows.append((comp, seed, k, rep))
                    if rep["negative"] > 0 or not rep["finite"]:
                        print("FOLD", comp, seed, k, rep)
        neg = sum(r[3]["negative"] > 0 for r in rows)
        print(f"{len(rows)} breaking waves, {neg} with folded cells; "
              f"min J/median {min(r[3]['min_rel'] for r in rows):.4f}")
    finally:
        WA.emit_wave = orig


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("proofs")
    p.add_argument("dir"); p.add_argument("--set", action="append")
    p.add_argument("--cases"); p.add_argument("--modes", default=",".join(MODES))
    p.add_argument("-W", type=int, default=1200); p.add_argument("-H", type=int, default=750)
    p = sp.add_parser("sheet")
    p.add_argument("dirs", nargs="+"); p.add_argument("--mode", default="flat")
    p.add_argument("--labels"); p.add_argument("--cases"); p.add_argument("--tw", type=int, default=600)
    p.add_argument("--out", required=True)
    p = sp.add_parser("crop")
    p.add_argument("out"); p.add_argument("--case", default="monumental:5"); p.add_argument("--set", action="append")
    p.add_argument("--mode", default="finished"); p.add_argument("--at")
    p.add_argument("-W", type=int, default=3840); p.add_argument("-H", type=int, default=2400)
    p.add_argument("--cw", type=int, default=1400); p.add_argument("--ch", type=int, default=1000)
    p = sp.add_parser("folds")
    p.add_argument("--n", type=int, default=30); p.add_argument("--comps", default="monumental")
    a = ap.parse_args()
    dict(proofs=cmd_proofs, sheet=cmd_sheet, crop=cmd_crop, folds=cmd_folds)[a.cmd](a)
