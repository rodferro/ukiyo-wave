"""Gallery / evaluation tooling.

  python tools/gallery.py contact   # contact sheets: every intention x many seeds; `contact turbulent` = only those
  python tools/gallery.py proofs    # silhouette / foam / flat / finished sheets; `proofs turbulent` = only those
  python tools/gallery.py curated   # curated finished artworks (+ params JSON); `curated 2,17` = only those entries
  python tools/gallery.py hires     # high-resolution prints + previews; `hires turbulent` = only those
  python tools/gallery.py timing    # generation & raster timing table

Before regenerating the curated set for a seed break, keep the old one as an
annotated tag on the last commit that holds it (git tag -a gallery-pre-<change>;
README, Earlier galleries), not as a copied folder.
"""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw
from ukiyo import compose, render

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "img")


def make(params, W, H, mode="finished"):
    p = dict(params, aspect=W / H)
    t0 = time.time()
    sc = compose.build(p)
    t1 = time.time()
    img = render.render(sc, W, H, mode, seed=int(sc.meta["params"]["seed"]), finish_opts=sc.meta["params"]["finish"])
    return Image.fromarray(img), sc, t1 - t0, time.time() - t1


def sheet(tiles, cols, tw, th, labels=None, pad=8, bg=(236, 230, 214)):
    rows = (len(tiles) + cols - 1) // cols
    lab = 18 if labels else 0
    S = Image.new("RGB", (cols * (tw + pad) + pad, rows * (th + pad + lab) + pad), bg)
    d = ImageDraw.Draw(S)
    for i, t in enumerate(tiles):
        x, y = pad + (i % cols) * (tw + pad), pad + (i // cols) * (th + pad + lab)
        S.paste(t.resize((tw, th), Image.LANCZOS), (x, y))
        if labels:
            d.text((x + 2, y + th + 3), labels[i], fill=(60, 60, 60))
    return S


def _layout(sc):
    # monumental: the archetype it was drawn with, auto or pinned (docs/COMPOSITION.md)
    lay = compose.layout_resolved(sc)
    return dict(layout_resolved=lay) if lay else {}


def _params(sc):
    return dict(sc.meta["params"], palette_resolved=sc.meta["palette"], **_layout(sc))


def _comps(only):
    """The compositions to (re)generate: all, or a comma-separated subset."""
    if not only:
        return list(compose.COMPOSITIONS)
    want = only.split(",")
    bad = [c for c in want if c not in compose.COMPOSITIONS]
    if bad:
        raise SystemExit(f"unknown composition(s): {', '.join(bad)}")
    return want


def contact(only=None):
    os.makedirs(f"{OUT}/contact", exist_ok=True)
    for comp in _comps(only):
        tiles, labels, prm = [], [], []
        for seed in range(1, 13):
            im, sc, *_ = make(dict(composition=comp, seed=seed), 640, 400, "flat")
            tiles.append(im); labels.append(f"{comp} seed {seed} · {sc.meta['palette']} {sc.meta.get('variant', '')}")
            prm.append(_params(sc))
        sheet(tiles, 4, 480, 300, labels).save(f"{OUT}/contact/contact_{comp}.jpg", quality=90)
        json.dump(prm, open(f"{OUT}/contact/contact_{comp}.json", "w"), indent=1)
        print("contact", comp)
    # aspect ratios: the same seed composed for different frames
    for comp in _comps(only):
        ims, prm = [], []
        for W, H in [(400, 600), (500, 500), (800, 500), (1050, 450)]:
            im, sc, *_ = make(dict(composition=comp, seed=4), W, H, "flat")
            ims.append(im); prm.append(_params(sc))
        json.dump(prm, open(f"{OUT}/contact/aspects_{comp}.json", "w"), indent=1)
        th = 300
        row = Image.new("RGB", (sum(int(i.width * th / i.height) + 8 for i in ims) + 8, th + 16), (236, 230, 214))
        x = 8
        for i in ims:
            w = int(i.width * th / i.height)
            row.paste(i.resize((w, th), Image.LANCZOS), (x, 8)); x += w + 8
        row.save(f"{OUT}/contact/aspects_{comp}.jpg", quality=90)


PROOF_SET = [dict(composition="monumental", seed=5), dict(composition="turbulent", seed=3),
             dict(composition="ornamental", seed=4), dict(composition="atmospheric", seed=5)]


def proofs(only=None):
    os.makedirs(f"{OUT}/proofs", exist_ok=True)
    for p in [q for q in PROOF_SET if q["composition"] in _comps(only)]:
        res = [make(p, 1200, 750, m) for m in ("silhouette", "foam", "flat", "finished")]
        tiles = [r[0] for r in res]
        json.dump(_params(res[0][1]), open(f"{OUT}/proofs/proof_{p['composition']}_{p['seed']}.json", "w"), indent=2)
        sheet(tiles, 2, 900, 562, ["silhouette proof", "foam proof", "flat colour proof", "finished print"]).save(
            f"{OUT}/proofs/proof_{p['composition']}_{p['seed']}.jpg", quality=90)
        print("proof", p)


def curated(items, only=None):
    """only: 1-based entry numbers to regenerate (default: all)."""
    os.makedirs(f"{OUT}/curated", exist_ok=True)
    for i, (p, W, H) in enumerate(items, 1):
        if only and i not in only:
            continue
        im, sc, tg, tr = make(p, W, H)
        name = f"{i:02d}_{p['composition']}_s{p['seed']}"
        im.save(f"{OUT}/curated/{name}.jpg", quality=92)
        json.dump(dict(sc.meta["params"], **_layout(sc)), open(f"{OUT}/curated/{name}.json", "w"), indent=2)
        print(name, f"{W}x{H}", f"{tg:.1f}s+{tr:.1f}s", sc.meta["palette"], _layout(sc).get("layout_resolved", ""))


def timing():
    rows = []
    for comp in compose.COMPOSITIONS:
        for (W, H) in [(1200, 750), (2400, 1500), (3840, 2400)]:
            im, sc, tg, tr = make(dict(composition=comp, seed=2), W, H, "flat")
            _, _, _, tf = make(dict(composition=comp, seed=2), W, H, "finished")
            rows.append((comp, f"{W}x{H}", f"{tg:.2f}", f"{tr:.2f}", f"{tf:.2f}", sc.stats()["ops"], sc.stats()["points"]))
            print(rows[-1])
    with open(f"{OUT}/../timing.md", "w") as f:
        f.write("| composition | size | geometry s | flat raster s | finished raster s | ops | vertices |\n|---|---|---|---|---|---|---|\n")
        for r in rows:
            f.write("| " + " | ".join(map(str, r)) + " |\n")


if __name__ == "__main__":
    cmd = sys.argv[1]
    arg = sys.argv[2] if len(sys.argv) > 2 else None
    if cmd == "contact": contact(arg)
    elif cmd == "proofs": proofs(arg)
    elif cmd == "timing": timing()


# 2026-12-13: regenerated under water=v2. `scale` dropped: on this base
# (monumental s5, layout=auto -> close) the hero's size does not depend on it,
# so the sweep showed three identical waves; the v1 sweeps are at gallery-v1.
SWEEPS = [("energy", [0.1, 0.5, 0.95]), ("style", [0.0, 0.5, 1.0]),
          ("intricacy", [0.1, 0.5, 1.0]), ("curl", [0.0, 0.5, 1.0]), ("crest", [0.0, 0.5, 1.0]),
          ("foam", [0.1, 0.5, 1.0]), ("fringe", [0.0, 0.5, 1.0]), ("bands", [0.0, 0.5, 1.0]), ("dots", [0.0, 0.5, 1.0]), ("engraving", [0.0, 0.5, 1.0]), ("chaos", [0.0, 0.5, 1.0]),
          ("density", [0.0, 0.5, 1.0]), ("line_weight", [0.5, 1.0, 1.8])]


def sweeps(base=dict(composition="monumental", seed=5)):
    os.makedirs(f"{OUT}/sweeps", exist_ok=True)
    for key, vals in SWEEPS:
        tiles = [make(dict(base, **{key: v}), 960, 600, "flat")[0] for v in vals]
        sheet(tiles, 3, 480, 300, [f"{key} = {v}" for v in vals]).save(f"{OUT}/sweeps/sweep_{key}.jpg", quality=88)
        print("sweep", key)


CURATED = [
    (dict(composition="monumental", seed=5), 2400, 1500),
    (dict(composition="monumental", seed=1, layout="classic"), 2400, 1500),   # pinned: auto picks far since the sea promotion
    (dict(composition="monumental", seed=7), 1600, 2400),
    (dict(composition="monumental", seed=12), 3360, 1440),
    (dict(composition="monumental", seed=9), 2000, 2000),
    (dict(composition="turbulent", seed=8), 2400, 1500),
    (dict(composition="turbulent", seed=3), 2400, 1500),
    (dict(composition="turbulent", seed=10), 1600, 2400),     # s11 until the storm promotion (gallery-pre-storm)
    (dict(composition="ornamental", seed=3), 2400, 1500),
    (dict(composition="ornamental", seed=5), 2400, 1500),
    (dict(composition="ornamental", seed=10), 2000, 2000),
    (dict(composition="ornamental", seed=4), 3360, 1440),
    (dict(composition="atmospheric", seed=2), 2400, 1500),
    (dict(composition="atmospheric", seed=6), 2400, 1500),
    (dict(composition="atmospheric", seed=1), 1600, 2400),
    (dict(composition="atmospheric", seed=8), 3360, 1440),
    (dict(composition="monumental", seed=27, layout="far"), 2400, 1500),     # far archetype (sea=v2), appended: no renumbering
]

HIRES = [
    ("hires_monumental_s5_7680x4800", dict(composition="monumental", seed=5), 7680, 4800),
    ("hires_ornamental_s3_7200x3086", dict(composition="ornamental", seed=3), 7200, 3086),
    ("hires_turbulent_s8_5760x3600", dict(composition="turbulent", seed=8), 5760, 3600),
    ("hires_atmospheric_s1_4800x7200", dict(composition="atmospheric", seed=1), 4800, 7200),
]


def hires(only=None):
    os.makedirs(f"{OUT}/hires", exist_ok=True)
    rows = []
    for name, p, W, H in HIRES:
        if p["composition"] not in _comps(only):
            continue
        im, sc, tg, tr = make(p, W, H)
        im.save(f"{OUT}/hires/{name}.png", optimize=False)
        im.resize((W // 4, H // 4), Image.LANCZOS).save(f"{OUT}/hires/{name}_preview.jpg", quality=90)
        json.dump(_params(sc), open(f"{OUT}/hires/{name}.json", "w"), indent=2)
        rows.append(f"| {name} | {W}x{H} | {tg:.1f} | {tr:.1f} |")
        print(rows[-1], flush=True)
    # a filtered run replaces only its own rows, in HIRES order
    path, keep = f"{OUT}/hires/timing.md", {}
    if only and os.path.exists(path):
        for line in open(path).read().splitlines()[2:]:
            keep[line.split("|")[1].strip()] = line
    keep.update({r.split("|")[1].strip(): r for r in rows})
    rows = [keep[n] for n, *_ in HIRES if n in keep]
    with open(path, "w") as f:
        f.write("| file | size | geometry s | finished raster s |\n|---|---|---|---|\n" + "\n".join(rows) + "\n")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sweeps": sweeps()
    elif cmd == "curated": curated(CURATED, {int(x) for x in sys.argv[2].split(",")} if len(sys.argv) > 2 else None)
    elif cmd == "hires": hires(sys.argv[2] if len(sys.argv) > 2 else None)
