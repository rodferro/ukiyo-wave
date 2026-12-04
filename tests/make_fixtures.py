"""Regenerate the scene-digest fixtures (same NumPy/platform backend only).

  python tests/make_fixtures.py v2      # tests/fixtures/v2_digests.json from this checkout
  # main_digests.json (water=v1) must be generated from the baseline revision
  # 436a4cf, never from a later branch: git worktree add /tmp/base 436a4cf, then
  # run this script there with the argument `main`.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
from ukiyo import compose
from digest import scene_digest

CASES = {"main": ["monumental:1", "monumental:5", "monumental:12", "turbulent:3", "turbulent:8"],
         "v2": ["monumental:1", "monumental:5", "monumental:12", "monumental:22", "turbulent:3", "turbulent:8",
                "ornamental:3", "atmospheric:1"]}

if __name__ == "__main__":
    which = sys.argv[1]
    rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=HERE).stdout.strip()
    out = dict(revision=rev, aspect=1.6, cases={})
    for key in CASES[which]:
        c, s = key.split(":")
        sc = compose.build(dict(composition=c, seed=int(s), aspect=1.6))
        out["cases"][key] = dict(all=scene_digest(sc), ops=len(sc.ops))
    json.dump(out, open(os.path.join(HERE, "fixtures", f"{which}_digests.json"), "w"), indent=1)
    print(which, rev, len(out["cases"]))
