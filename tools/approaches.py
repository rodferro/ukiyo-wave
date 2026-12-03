"""Comparative proofs of the three experimental approaches (same brief)."""
import os, subprocess, sys
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "img", "approaches")
os.makedirs(OUT, exist_ok=True)
for s in ("approach_a_single.py", "approach_b_field.py", "approach_c_flow.py", "curvature_experiment.py"):
    subprocess.run([sys.executable, os.path.join(ROOT, "prototypes", s)], cwd=ROOT, check=True)
for seed in (1, 2):
    S = Image.new("RGB", (2 * 750 + 24, 3 * (470 + 26) + 8), (236, 230, 214))
    d = ImageDraw.Draw(S)
    for r, (a, name) in enumerate([("A", "A  spine & lip (Euler-spiral lip, offset thickness, carved foam)"),
                                   ("B", "B  implicit field (twirl-warped level sets, fbm foam)"),
                                   ("C", "C  vortex-advected material lines (marbling)")]):
        for c, m in enumerate(["silhouette", "flat"]):
            im = Image.open(os.path.join(ROOT, "out", f"approach{a}_{seed}_{m}.png")).resize((750, 470), Image.LANCZOS)
            S.paste(im, (8 + c * 758, 8 + r * 496))
        d.text((12, 8 + r * 496 + 474), name, fill=(40, 40, 40))
    S.save(os.path.join(OUT, f"approaches_seed{seed}.jpg"), quality=90)
    for a in "ABC":
        for m in ("silhouette", "flat"):
            Image.open(os.path.join(ROOT, "out", f"approach{a}_{seed}_{m}.png")).save(os.path.join(OUT, f"approach{a}_{seed}_{m}.jpg"), quality=90)
Image.open(os.path.join(ROOT, "out", "curvature_experiment.png")).save(os.path.join(OUT, "curvature_experiment.png"))
print("ok")
