"""Command line: python -m ukiyo.cli --comp monumental --seed 7 -W 2400 -H 1500 -o out.png"""
import argparse, json, time
from PIL import Image
from . import compose, render


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--params", help="JSON file with generation parameters")
    ap.add_argument("--comp", default=None, choices=compose.COMPOSITIONS)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--palette", default=None)
    ap.add_argument("-W", type=int, default=2400)
    ap.add_argument("-H", type=int, default=1500)
    ap.add_argument("--mode", default="finished", choices=["silhouette", "foam", "flat", "finished"])
    ap.add_argument("--set", action="append", default=[], help="key=value overrides, e.g. --set energy=0.9")
    ap.add_argument("-o", "--out", default="out.png")
    ap.add_argument("--save-params", default=None)
    a = ap.parse_args()
    prm = json.load(open(a.params)) if a.params else {}
    if a.comp: prm["composition"] = a.comp
    if a.seed is not None: prm["seed"] = a.seed
    if a.palette: prm["palette"] = a.palette
    for kv in a.set:
        k, v = kv.split("=", 1)
        try: v = json.loads(v)
        except Exception: pass
        prm[k] = v
    prm["aspect"] = a.W / a.H
    t0 = time.time()
    sc = compose.build(prm)
    t1 = time.time()
    img = render.render(sc, a.W, a.H, a.mode, seed=int(sc.meta["params"]["seed"]), finish_opts=sc.meta["params"]["finish"])
    t2 = time.time()
    Image.fromarray(img).save(a.out)
    if a.save_params:
        lay = compose.layout_resolved(sc)
        sa = {"safe_area_report": sc.meta["safe_area"]} if "safe_area" in sc.meta else {}
        json.dump(dict(sc.meta["params"], **({"layout_resolved": lay} if lay else {}), **sa), open(a.save_params, "w"), indent=2)
    print(f"{a.out}: geometry {t1-t0:.2f}s raster {t2-t1:.2f}s  {sc.stats()} palette={sc.meta['palette']}")


if __name__ == "__main__":
    main()
