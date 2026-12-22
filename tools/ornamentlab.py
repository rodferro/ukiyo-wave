"""Matched F7 proofs. Run python tools/ornamentlab.py OUT [--full].

The review set covers six portraits, the four curated recipes and the
two crest treatments. --full adds seeds 1-30 in both orientations.
"""
import argparse
from copy import copy
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from ukiyo import compose, render  # noqa: E402

MODES = ("silhouette", "flat", "foam", "finished")
PAPER = "#f2eee4"
INK = "#1e3446"
FONT = ImageFont.load_default(size=14)


def field_only(v1):
    """Use the actual v1 prefix, including field claws and gofun chains."""
    field = copy(v1)
    for i, op in enumerate(v1.ops):
        if op["k"] == "grad" and op["tag"] == "body":
            field.ops = v1.ops[:i]
            break
    return field


def compare(params):
    v1 = compose.build(dict(params, ornament="v1"))
    v2 = compose.build(dict(params, ornament="v2"))
    return v1, field_only(v1), v2


def raster(sc, size, mode):
    p = sc.meta["params"]
    return Image.fromarray(render.render(sc, *size, mode, seed=p["seed"], finish_opts=p["finish"]))


def panel(label, scenes, size, width, mode):
    h = round(width * size[1] / size[0])
    panel = Image.new("RGB", (3 * width + 8, h + 27), PAPER)
    d = ImageDraw.Draw(panel)
    names = [f"{label}    v1", "field alone", "v2   /   fold" if scenes[-1].meta["ornament_fold"] else "v2"]
    for i, (sc, name) in enumerate(zip(scenes, names)):
        x = i * (width + 4)
        d.text((x, 5), name, font=FONT, fill=INK)
        im = raster(sc, size, mode)
        panel.paste(im.resize((width, h), Image.Resampling.LANCZOS), (x, 27))
    return panel


def sheet(path, tiles, cols):
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    gap = 20
    w = (tiles[0].width + gap) * cols + gap
    h = sum(row[0].height + gap for row in rows) + gap
    out = Image.new("RGB", (w, h), PAPER)
    y = gap
    for row in rows:
        for i, tile in enumerate(row):
            out.paste(tile, (gap + i * (tile.width + gap), y))
        y += row[0].height + gap
    out.save(path, quality=93, subsampling=0)


def accents(out, cases):
    # Native flat crops from 960 x 1536, including the nearest turn.
    tiles = []
    for seed, x, y in [(20, 120, 315), (21, 245, 152), (25, 305, 395), (26, 80, 248)]:
        lines = cases[seed][-1]
        if not lines.meta["ornament_fold"]:
            continue
        group = compose.build(dict(lines.meta["params"], ornament_dots=1))
        tile = Image.new("RGB", (1288, 387), PAPER)
        for i, sc in enumerate((lines, group)):
            name = "two lines" if i == 0 else "two lines + five dots"
            ImageDraw.Draw(tile).text((648 * i, 5), f"s{seed}    {name}", font=FONT, fill=INK)
            im = raster(sc, (960, 1536), "flat")
            tile.paste(im.crop((x, y, x + 640, y + 360)), (648 * i, 27))
        tiles.append(tile)
    sheet(out / "crest.jpg", tiles, 1)


def proofs(out, full=False):
    out.mkdir(parents=True, exist_ok=True)
    targets = (20, 21, 25, 26, 1, 3)
    portrait = {s: compare(dict(seed=s, composition="ornamental", aspect=.625)) for s in targets}
    curated = []
    for n in range(9, 13):
        recipe = next((ROOT / "docs/img/curated").glob(f"{n:02}_ornamental_*.json"))
        params = json.loads(recipe.read_text())
        size = (640, 640) if n == 11 else (round(480 * params["aspect"]), 480)
        curated.append((f"{n:02}   s{params['seed']}", compare(params), size))
    for mode in MODES:
        tiles = [panel(f"s{s}", portrait[s], (480, 768), 235, mode) for s in targets]
        sheet(out / f"targets-{mode}.jpg", tiles, 2)
        tiles = [panel(label, scenes, size, 440, mode) for label, scenes, size in curated]
        sheet(out / f"curated-{mode}.jpg", tiles, 1)
    accents(out, portrait)
    if full:
        for name, size, width in (("portrait", (480, 768), 135), ("landscape", (768, 480), 208)):
            pages = {mode: [] for mode in MODES}
            for seed in range(1, 31):
                scenes = portrait.get(seed) if name == "portrait" else None
                if scenes is None:
                    scenes = compare(dict(seed=seed, composition="ornamental", aspect=size[0] / size[1]))
                for mode in pages:
                    pages[mode].append(panel(f"s{seed}", scenes, size, width, mode))
            for mode, tiles in pages.items():
                sheet(out / f"{name}-{mode}.jpg", tiles, 3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    proofs(args.out, args.full)
