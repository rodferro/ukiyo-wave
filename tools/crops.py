"""Native-resolution detail crops from the print-resolution images (no resampling).

Crop windows are given as fractions of the image (cx, cy, w_px, h_px) so they
survive a change of hires resolution. Run after `python tools/gallery.py hires`.
"""
import os, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "img", "hires")
DST = os.path.join(ROOT, "docs", "img", "crops")

# name, source stem, centre x (fraction), centre y (fraction from top), width px, height px
CROPS = [
    ("mon_claws", "hires_monumental_s5_7680x4800", 0.46, 0.66, 1600, 1100),
    ("mon_crest", "hires_monumental_s5_7680x4800", 0.56, 0.32, 1600, 1100),
    ("mon_contours", "hires_monumental_s5_7680x4800", 0.68, 0.58, 1400, 1000),
    ("mon_riders", "hires_monumental_s5_7680x4800", 0.83, 0.86, 1600, 1100),
    ("orn_spiral", "hires_ornamental_s3_7200x3086", 0.48, 0.45, 1600, 1100),
    ("orn_front_crest", "hires_ornamental_s3_7200x3086", 0.27, 0.74, 1600, 1100),
    ("tur_overlap", "hires_turbulent_s8_5760x3600", 0.80, 0.74, 1600, 1100),
    ("tur_crest", "hires_turbulent_s8_5760x3600", 0.47, 0.62, 1600, 1100),
    ("atm_quiet", "hires_atmospheric_s1_4800x7200", 0.5, 0.78, 1400, 1000),
]


def crop(stem, cx, cy, w, h, name):
    im = Image.open(os.path.join(SRC, stem + ".png"))
    W, H = im.size
    x0 = int(min(max(cx * W - w / 2, 0), W - w)); y0 = int(min(max(cy * H - h / 2, 0), H - h))
    out = os.path.join(DST, f"{name}_{stem.split('_')[-1]}_x{x0}_y{y0}.png")
    im.crop((x0, y0, x0 + w, y0 + h)).save(out, optimize=True)
    print(out)


if __name__ == "__main__":
    os.makedirs(DST, exist_ok=True)
    for name, stem, cx, cy, w, h in CROPS:
        if os.path.exists(os.path.join(SRC, stem + ".png")):
            crop(stem, cx, cy, w, h, name)
