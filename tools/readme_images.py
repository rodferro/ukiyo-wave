"""Web-sized README images, cut from the curated plates.

  python tools/readme_images.py

Writes docs/img/readme/:
  top.jpg          plate 01, 1600 px wide (the image under the README title)
  tile_NN.jpg      plates 17, 07, 10, 13 at 600 px wide, all cropped to the same
                   16:10 frame so the README row lines up
  social.jpg       1280 x 640 social preview from plate 01 (upload it in the
                   repository settings; GitHub does not read it from the repo)

Rerun it when the curated plates change (tools/gallery.py curated). Nothing is
rendered: the plates are only cropped and resized with Pillow. Each JPEG is
saved at the highest quality that keeps it under MAX_BYTES.
"""
import glob, os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CURATED = os.path.join(ROOT, "docs", "img", "curated")
OUT = os.path.join(ROOT, "docs", "img", "readme")
MAX_BYTES = 250_000
TOP, TOP_W = "01", 1600
TILES, TILE_W, TILE_RATIO = ("17", "07", "10", "13"), 600, 16 / 10
SOCIAL = "01", (1280, 640), 0.3    # plate, size, vertical crop position (0 top .. 1 bottom)


def plate(no):
    hits = sorted(glob.glob(os.path.join(CURATED, f"{no}_*.jpg")))
    if not hits:
        sys.exit(f"no curated plate {no} in {CURATED}")
    return Image.open(hits[0]).convert("RGB")


def crop_ratio(im, ratio, pos=0.5):
    """Largest crop of the given width/height ratio; pos places it along the
    axis that is cut (0 = top/left, 0.5 = centre, 1 = bottom/right)."""
    W, H = im.size
    if W / H > ratio:
        w = round(H * ratio)
        x = round((W - w) * pos)
        return im.crop((x, 0, x + w, H))
    h = round(W / ratio)
    y = round((H - h) * pos)
    return im.crop((0, y, W, y + h))


def save(im, name):
    path = os.path.join(OUT, name)
    for q in range(90, 49, -4):
        im.save(path, "JPEG", quality=q, optimize=True, progressive=True)
        if os.path.getsize(path) <= MAX_BYTES:
            break
    print(f"{os.path.relpath(path, ROOT)}  {im.size[0]}x{im.size[1]}  q{q}  "
          f"{os.path.getsize(path) // 1024} KB")


def width(im, w):
    return im.resize((w, round(im.size[1] * w / im.size[0])), Image.LANCZOS)


def main():
    os.makedirs(OUT, exist_ok=True)
    save(width(plate(TOP), TOP_W), "top.jpg")
    for no in TILES:
        save(width(crop_ratio(plate(no), TILE_RATIO), TILE_W), f"tile_{no}.jpg")
    no, size, pos = SOCIAL
    save(crop_ratio(plate(no), size[0] / size[1], pos).resize(size, Image.LANCZOS), "social.jpg")


if __name__ == "__main__":
    main()
