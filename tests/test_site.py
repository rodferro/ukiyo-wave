"""The gallery site (tools/site.py, 2026-12-13): the command printed under
each curated work reproduces it. The CLI's own option handling is used:
cli.main is run with compose.build and render.render stubbed out, so the
test builds each scene but renders nothing.

Run from the repository root:  python -m pytest -q tests
"""
import glob
import importlib.util
import json
import os
import shlex
import sys

import pytest
from PIL import Image

from ukiyo import cli, compose

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# loaded by path: "site" is also a standard-library module
_spec = importlib.util.spec_from_file_location("ukiyo_site", os.path.join(ROOT, "tools", "site.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

CURATED = sorted(glob.glob(os.path.join(ROOT, "docs", "img", "curated", "*.json")))


def cli_params(cmd, monkeypatch):
    """The params dict cli.main hands to compose.build for this command line."""
    seen = {}

    class Stop(Exception):
        pass

    def build(prm):
        seen["prm"] = dict(prm)
        raise Stop
    monkeypatch.setattr(compose, "build", build)
    argv = shlex.split(cmd)
    assert argv[:3] == ["python", "-m", "ukiyo.cli"]
    monkeypatch.setattr(sys, "argv", ["ukiyo.cli"] + argv[3:])
    with pytest.raises(Stop):
        cli.main()
    return seen["prm"]


def test_every_curated_image_has_params():
    assert len(CURATED) >= 17
    for f in CURATED:
        assert os.path.exists(f[:-5] + ".jpg")


@pytest.mark.parametrize("path", CURATED, ids=lambda p: os.path.basename(p)[:-5])
def test_caption_command_reproduces_the_params_json(path, monkeypatch):
    name = os.path.basename(path)[:-5]
    want = json.load(open(path))
    W, H = Image.open(path[:-5] + ".jpg").size
    cmd = S.command(name, want, W, H)
    build = compose.build
    prm = cli_params(cmd, monkeypatch)
    monkeypatch.setattr(compose, "build", build)
    sc = compose.build(prm)
    got = dict(sc.meta["params"], palette_resolved=sc.meta["palette"])
    lay = compose.layout_resolved(sc)
    if lay:
        got["layout_resolved"] = lay
    assert got == want
    assert abs(prm["aspect"] - want["aspect"]) < 1e-12


def test_readme_intro_is_the_artwork_paragraph():
    """The site's intro comes from the README. The image, tile and gallery-link
    blocks at the top and the note on how the site is built must be skipped
    (2026-12-27: dropping the "Gallery:" link from that note would otherwise
    have made it the intro)."""
    title, intro, tags = S.readme()
    assert title.startswith("Ukiyo Wave")
    assert intro.startswith("Everything in the images is constructed algorithmically")
    assert "github.io" not in intro and "tools/site.py" not in intro
    assert tags
