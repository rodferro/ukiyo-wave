"""Wallpaper candidates for a device, in two passes.

  # preview: every seed small, one contact sheet per composition
  python tools/wallpaper.py --device ipad-pro-13 --comp monumental,ornamental --seeds 1-24
  # final: only the picks, at the device's full size
  python tools/wallpaper.py --device ipad-pro-13 --pick monumental:5,ornamental:3

Each device preset gives the pixel size, how the device shows the image and
the parts of the screen its system UI covers (lock-screen clock, dock, ...).
Those become the composition's safe_area (ukiyo/safearea.py) unless
--no-safe-area is given: the focal elements are placed clear of them.
--overlay draws the zones faintly on the contact sheets only (a debug aid;
never on the final images).

Outputs (in --out, default wallpapers/):
  contact_<device>_<comp>.jpg     contact sheet, tiles labelled "comp sN"
  contact_<device>_<comp>.json    per seed: the safe-area outcome
  ukiyo_<device>_<comp>_s<seed>.jpg (or .png with --png) + .json params

The generator is called the same way as the CLI (compose.build, then
render.render); the tool adds nothing to the artwork.
"""
import argparse
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import Image, ImageDraw, ImageFont  # noqa: E402
from ukiyo import compose, render  # noqa: E402


# ------------------------------------------------------------------ presets
# Zones are rectangles [x0, y0, x1, y1] in frame fractions, origin top-left,
# y down; approximate and generous. Checked against the 2025-26 layouts
# (iOS/iPadOS 26, macOS 26, One UI 8): see README "Wallpapers".

def _ipad(long_px, short_px):
    """Square image, side = the screen's long edge, so it fills the screen in
    either orientation. Portrait shows the central columns, landscape the
    central rows; focal elements stay inside both (the central square).
    Zones are given per orientation in screen fractions, then mapped."""
    m = (1 - short_px / long_px) / 2

    def portrait(r):        # screen (portrait) -> image: x squeezed into the central columns
        x0, y0, x1, y1 = r
        return [m + x0 * (1 - 2 * m), y0, m + x1 * (1 - 2 * m), y1]

    def landscape(r):       # screen (landscape) -> image: y squeezed into the central rows
        x0, y0, x1, y1 = r
        return [x0, m + y0 * (1 - 2 * m), x1, m + y1 * (1 - 2 * m)]
    # (the status bars are outside the keep-inside square already; lock-screen
    # widgets are optional: the zones cover the clock and date, the widget
    # row under the portrait clock, and the dock)
    avoid = [
        portrait([0.2, 0.04, 0.8, 0.28]),       # lock clock and date (top centre), widget row under it
        portrait([0.08, 0.88, 0.92, 1.0]),      # dock, home indicator
        landscape([0.03, 0.06, 0.4, 0.36]),     # lock clock and date: upper left in landscape (iPadOS 17+)
        landscape([0.12, 0.86, 0.88, 1.0]),     # dock, home indicator
    ]
    return dict(size=(long_px, long_px), shape="square",
                display=f"square {long_px}px, fills the {short_px}x{long_px} screen in both orientations "
                        f"(portrait crops the sides, landscape the top and bottom)",
                avoid=[[round(v, 4) for v in r] for r in avoid], inside=[round(m, 4), round(m, 4),
                                                                         round(1 - m, 4), round(1 - m, 4)])


IPHONE = [[0.0, 0.0, 1.0, 0.06],            # status bar, Dynamic Island
          [0.06, 0.06, 0.94, 0.30],         # lock clock, date and widget row (iOS 26 clock can stretch)
          [0.0, 0.86, 1.0, 1.0]]            # flashlight/camera buttons, home indicator, dock
# desktops: the menu bar and the dock / taskbar only (the lock screen is
# seen briefly; the desktop is what the wallpaper is for)
MAC = [[0.0, 0.0, 1.0, 0.035],              # menu bar
       [0.12, 0.9, 0.88, 1.0]]              # dock (centred)
DESKTOP_4K = [[0.0, 0.0, 1.0, 0.035],       # menu bar (macOS)
              [0.0, 0.92, 1.0, 1.0]]        # dock (macOS) or taskbar (Windows, full width)
ULTRAWIDE = [[0.0, 0.0, 1.0, 0.04],         # menu bar
             [0.0, 0.91, 1.0, 1.0]]         # dock or taskbar
ONEUI = [[0.0, 0.0, 1.0, 0.05],             # status bar, camera hole
         [0.04, 0.05, 0.96, 0.32],          # lock clock, date and widgets (One UI 8: adaptive, can move)
         [0.34, 0.74, 0.66, 0.86],          # under-display fingerprint area
         [0.0, 0.84, 1.0, 1.0]]             # lock shortcuts, dock, navigation bar

PRESETS = {
    "ipad-pro-13": _ipad(2752, 2064),
    "ipad-pro-11": _ipad(2420, 1668),
    "iphone-pro-max": dict(size=(1320, 2868), shape="portrait", display="portrait, the screen's own size",
                           avoid=IPHONE, inside=None),
    "iphone-pro": dict(size=(1206, 2622), shape="portrait", display="portrait, the screen's own size",
                       avoid=IPHONE, inside=None),
    "galaxy-s25": dict(size=(1080, 2340), shape="portrait",
                       display="portrait, native 19.5:9; One UI home wallpapers do not scroll",
                       avoid=ONEUI, inside=None),
    "galaxy-s25-plus": dict(size=(1440, 3120), shape="portrait",
                            display="portrait, native 19.5:9; One UI home wallpapers do not scroll",
                            avoid=ONEUI, inside=None),
    "mac-5k": dict(size=(5120, 2880), shape="landscape", display="landscape 16:9, the screen's own size",
                   avoid=MAC, inside=None),
    "4k": dict(size=(3840, 2160), shape="landscape", display="landscape 16:9, the screen's own size",
               avoid=DESKTOP_4K, inside=None),
    "ultrawide": dict(size=(3440, 1440), shape="landscape", display="landscape 21.5:9, the screen's own size",
                      avoid=ULTRAWIDE, inside=None),
}


def safe_area_of(preset):
    sa = dict(avoid=preset["avoid"])
    if preset.get("inside"):
        sa["inside"] = preset["inside"]
    return sa


# ------------------------------------------------------------------ rendering
def build_params(comp, seed, W, H, palette=None, sets=(), safe_area=None):
    """Parameters exactly as ukiyo.cli assembles them (--set values JSON-parsed)."""
    prm = dict(composition=comp, seed=int(seed))
    if palette:
        prm["palette"] = palette
    if safe_area:
        prm["safe_area"] = safe_area
    for kv in sets:
        k, v = kv.split("=", 1)
        try:
            v = json.loads(v)
        except Exception:
            pass
        prm[k] = v
    prm["aspect"] = W / H
    return prm


def render_one(prm, W, H, mode="finished"):
    """compose.build + render.render, as the CLI. Returns (uint8 image, scene)."""
    sc = compose.build(prm)
    img = render.render(sc, W, H, mode, seed=int(sc.meta["params"]["seed"]), finish_opts=sc.meta["params"]["finish"])
    return img, sc


def record(sc, extra):
    lay = compose.layout_resolved(sc)
    out = dict(sc.meta["params"], palette_resolved=sc.meta["palette"], **({"layout_resolved": lay} if lay else {}))
    if "safe_area" in sc.meta:
        out["safe_area_report"] = sc.meta["safe_area"]
    out.update(extra)
    return out


def _revision():
    try:
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], capture_output=True,
                               text=True, cwd=ROOT).stdout.strip()
        return rev + ("+dirty" if dirty else "")
    except Exception:
        return None


def _preview_job(job):
    comp, seed, W, H, palette, sets, sa = job
    t = time.time()
    img, sc = render_one(build_params(comp, seed, W, H, palette, sets, sa), W, H)
    rep = sc.meta.get("safe_area")
    return comp, seed, img, rep, compose.layout_resolved(sc), time.time() - t


def _final_job(job):
    comp, seed, W, H, palette, sets, sa, path, png, quality, extra = job
    t = time.time()
    img, sc = render_one(build_params(comp, seed, W, H, palette, sets, sa), W, H)
    im = Image.fromarray(img)
    if png:
        im.save(path)
    else:
        im.save(path, quality=quality, subsampling=0, optimize=True)
    meta = record(sc, dict(extra, file=os.path.basename(path), width=W, height=H, mode="finished",
                           format="png" if png else f"jpeg q{quality}", seconds=round(time.time() - t, 2)))
    json.dump(meta, open(os.path.splitext(path)[0] + ".json", "w"), indent=2)
    return path, sc.meta.get("safe_area"), time.time() - t


# ------------------------------------------------------------------ contact sheets
def overlay(im, sa, alpha=70):
    """Debug only: the safe zones drawn faintly over a preview tile (red
    fill for avoid zones, a thin outline for the keep-inside region)."""
    W, H = im.size
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for x0, y0, x1, y1 in sa.get("avoid", []):
        d.rectangle([x0 * W, y0 * H, x1 * W - 1, y1 * H - 1], fill=(220, 40, 40, alpha), outline=(220, 40, 40, 160))
    if sa.get("inside"):
        x0, y0, x1, y1 = sa["inside"]
        d.rectangle([x0 * W, y0 * H, x1 * W - 1, y1 * H - 1], outline=(255, 255, 255, 200), width=max(1, W // 240))
    return Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB")


def contact_sheet(tiles, tw, th, title):
    """tiles: [(label, PIL image, mark)]; mark: '' or a short flag. A tile
    marked "not clear" also gets a small red corner."""
    n = len(tiles)
    cols = max(1, min(n, round(math.sqrt(n * 1.6 * (th + 24) / tw))))
    rows = math.ceil(n / cols)
    pad, lab, head = 8, 24, 34
    sheet = Image.new("RGB", (cols * (tw + pad) + pad, head + rows * (th + lab + pad) + pad), (238, 232, 218))
    d = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=15)
    d.text((pad, 9), title, fill=(30, 30, 30), font=ImageFont.load_default(size=17))
    for i, (label, im, mark) in enumerate(tiles):
        x = pad + (i % cols) * (tw + pad)
        y = head + (i // cols) * (th + lab + pad)
        sheet.paste(im, (x, y))
        d.text((x + 2, y + th + 4), label, fill=(30, 30, 30), font=font)
        if mark:
            w = d.textlength(mark, font=font)
            d.text((x + tw - w - 2, y + th + 4), mark, fill=(170, 30, 30), font=font)
        if mark == NOT_CLEAR:
            c = max(10, tw // 12)
            d.polygon([(x + tw - c, y), (x + tw, y), (x + tw, y + c)], fill=(200, 30, 30))
    return sheet


NOT_CLEAR = "not clear"


def _mark(rep):
    if not rep:
        return ""
    if rep.get("placement") == "unsupported":
        return "n/a"
    if not rep.get("all_clear"):
        return NOT_CLEAR
    return "moved" if rep.get("placement") == "moved" else ""


def _label(comp, seed, rep):
    """Tile label: "comp sN", plus the archetype retry when it was kept."""
    lr = (rep or {}).get("layout_retry")
    if lr and lr["cleared"]:
        tried = [s["layout"] for s in lr["steps"]] if "steps" in lr else [lr["tried"]]
        return f"{comp} s{seed} " + ">".join([lr["auto"], *tried])
    return f"{comp} s{seed}"


# ------------------------------------------------------------------ main
def parse_seeds(s):
    out = []
    for part in s.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def parse_size(s):
    w, h = s.lower().split("x")
    return int(w), int(h)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--device", required=True, choices=sorted(PRESETS))
    ap.add_argument("--comp", default=",".join(compose.COMPOSITIONS), help="compositions, comma separated")
    ap.add_argument("--seeds", default="1-24", help="e.g. 1-24 or 1,3,5")
    ap.add_argument("--pick", default=None, help="final pass: comp:seed list, e.g. monumental:5,ornamental:3")
    ap.add_argument("--palette", default=None)
    ap.add_argument("--set", action="append", default=[], help="key=value overrides (as the CLI)")
    ap.add_argument("--size", default=None, help="WxH, overrides the preset's size")
    ap.add_argument("--out", default="wallpapers")
    ap.add_argument("--png", action="store_true", help="lossless PNG instead of JPEG")
    ap.add_argument("--quality", type=int, default=92, help="JPEG quality")
    ap.add_argument("--no-safe-area", action="store_true", help="do not pass the preset's zones as safe_area")
    ap.add_argument("--overlay", action="store_true", help="debug: draw the zones on the contact sheets")
    ap.add_argument("--only-clear", action="store_true",
                    help="previews: leave out seeds whose focal elements could not be cleared")
    ap.add_argument("--preview", type=int, default=420, help="preview tile long edge, px")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 4)
    ap.add_argument("--tag", default="", help="suffix for output names (e.g. _nosafe)")
    a = ap.parse_args(argv)

    dev = PRESETS[a.device]
    W, H = parse_size(a.size) if a.size else dev["size"]
    sa = None if a.no_safe_area else safe_area_of(dev)
    os.makedirs(a.out, exist_ok=True)
    rev = _revision()
    t0 = time.time()

    if a.pick:
        picks = []
        for item in a.pick.split(","):
            c, s = item.strip().split(":")
            if c not in compose.COMPOSITIONS:
                ap.error(f"unknown composition {c!r}")
            picks.append((c, int(s)))
        extra = dict(device=a.device, display=dev["display"], revision=rev,
                     command="python tools/wallpaper.py " + " ".join(argv if argv is not None else sys.argv[1:]))
        jobs = [(c, s, W, H, a.palette, a.set, sa,
                 os.path.join(a.out, f"ukiyo_{a.device}_{c}_s{s}{a.tag}.{'png' if a.png else 'jpg'}"),
                 a.png, a.quality, extra) for c, s in picks]
        with ProcessPoolExecutor(min(a.jobs, len(jobs))) as ex:
            for path, rep, dt in ex.map(_final_job, jobs):
                print(f"{path}  {dt:.1f}s  safe_area: {_summary(rep)}")
        print(f"{len(jobs)} final image(s) at {W}x{H} in {time.time() - t0:.1f}s")
        return

    comps = [c.strip() for c in a.comp.split(",") if c.strip()]
    for c in comps:
        if c not in compose.COMPOSITIONS:
            ap.error(f"unknown composition {c!r}")
    seeds = parse_seeds(a.seeds)
    k = a.preview / max(W, H)
    tw, th = max(1, round(W * k)), max(1, round(H * k))
    jobs = [(c, s, tw, th, a.palette, a.set, sa) for c in comps for s in seeds]
    res = {}
    with ProcessPoolExecutor(a.jobs) as ex:
        for c, s, img, rep, lay, dt in ex.map(_preview_job, jobs):
            res[(c, s)] = (img, rep, lay)
    for c in comps:
        tiles, summary = [], {}
        skipped = []
        for s in seeds:
            img, rep, lay = res[(c, s)]
            summary[s] = dict(layout_resolved=lay, safe_area=rep)
            if a.only_clear and _mark(rep) == NOT_CLEAR:
                skipped.append(s)
                continue
            im = Image.fromarray(img)
            if a.overlay and sa:
                im = overlay(im, sa)
            tiles.append((_label(c, s, rep), im, _mark(rep)))
        if not tiles:
            print(f"{c}: no seed cleared; no contact sheet")
            continue
        title = (f"{a.device} {W}x{H}  {c}  seeds {a.seeds}" + ("" if sa else "  (no safe area)")
                 + ("  [zones overlaid]" if a.overlay and sa else "")
                 + (f"  (only clear: {len(skipped)} left out)" if a.only_clear else ""))
        path = os.path.join(a.out, f"contact_{a.device}_{c}{a.tag}.jpg")
        contact_sheet(tiles, tw, th, title).save(path, quality=90)
        json.dump(dict(device=a.device, size=[W, H], preview=[tw, th], revision=rev, safe_area=sa,
                       seeds={str(k_): v for k_, v in summary.items()}),
                  open(os.path.splitext(path)[0] + ".json", "w"), indent=1)
        print(path)
    print(f"{len(jobs)} previews ({tw}x{th}) in {time.time() - t0:.1f}s on {a.jobs} processes")


def _summary(rep):
    if not rep:
        return "off"
    bad = [k for k, e in rep.get("elements", {}).items() if not e["clear"]]
    return f"{rep.get('placement')}" + (f", not clear: {', '.join(bad)}" if bad else ", all clear")


if __name__ == "__main__":
    main()
