"""Exercise the studio's actual HTTP handler, including the PNG response headers."""
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
import io
import json
from threading import Thread

from PIL import Image
import pytest

from tools import wallpaper
from ukiyo import compose, layouts, server


@pytest.fixture(scope="module")
def studio():
    with ThreadingHTTPServer(("127.0.0.1", 0), server.H) as httpd:
        thread = Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            yield httpd.server_address
        finally:
            httpd.shutdown()
            thread.join()


def request(studio, params=None):
    conn = HTTPConnection(*studio, timeout=60)
    try:
        if params is None:
            conn.request("GET", "/meta")
        else:
            conn.request("POST", "/render", json.dumps(params), {"Content-Type": "application/json"})
        response = conn.getresponse()
        data = response.read()
        assert response.status == 200, data[:200]
        return response.headers, data
    finally:
        conn.close()


def test_meta(studio):
    headers, data = request(studio)
    assert headers.get_content_type() == "application/json"
    m = json.loads(data)
    assert m["defaults"] == compose.DEFAULTS
    assert m["compositions"] == compose.COMPOSITIONS
    assert m["model_keys"] == {
        "monumental": ["water", "sea", "layout"],
        "turbulent": ["water", "storm"],
        "ornamental": ["water", "ornament", "ornament_dots"],
        "atmospheric": ["water"],
    }
    assert m["models"]["layout"] == ["auto", *layouts.ARCHETYPES]
    assert m["models"]["water"] == ["v1", *compose.WATER]
    for key in ("sea", "storm", "ornament"):
        assert {"v1", "v2"} <= set(m["models"][key])
    assert m["models"]["ornament_dots"] == [0, 1]
    assert m["devices"].keys() == wallpaper.PRESETS.keys()
    for name, device in m["devices"].items():
        preset = wallpaper.PRESETS[name]
        assert device["size"] == list(preset["size"])
        assert device["safe_area"] == wallpaper.safe_area_of(preset)


def test_meta_follows_registries(studio, monkeypatch):
    monkeypatch.setitem(compose.WATER, "future", {"sea": "new-sea", "storm": "v2", "ornament": "new-scroll"})
    monkeypatch.setattr(layouts, "ARCHETYPES", (*layouts.ARCHETYPES, "new-layout"))
    monkeypatch.setitem(wallpaper.PRESETS, "future", wallpaper.PRESETS["4k"])
    m = json.loads(request(studio)[1])
    assert "future" in m["models"]["water"]
    assert "new-sea" in m["models"]["sea"]
    assert "new-scroll" in m["models"]["ornament"]
    assert m["models"]["storm"].count("v2") == 1
    assert "new-layout" in m["models"]["layout"]
    assert m["devices"]["future"] == m["devices"]["4k"]


def replay(studio, width=160, height=160, **params):
    size = dict(width=width, height=height, mode="flat")
    headers, png = request(studio, dict(params, **size))
    assert headers.get_content_type() == "image/png"
    with Image.open(io.BytesIO(png)) as image:
        assert image.size == (size["width"], size["height"])
        image.verify()
    resolved = json.loads(headers["X-Params"])
    assert resolved == compose.resolve(dict(params, aspect=width / height))
    # A second request has no session. Replay exactly what came over the wire.
    again, png2 = request(studio, dict(resolved, **size))
    assert png == png2
    for key in ("X-Params", "X-Palette", "X-Layout", "X-Safe-Area"):
        assert headers.get(key) == again.get(key)
    return headers, resolved


@pytest.mark.parametrize("comp, switches", [
    ("atmospheric", {}),  # old file, all model choices omitted
    ("monumental", dict(water="v1")),
    ("monumental", dict(layout="classic", sea="v2")),
    ("monumental", dict(layout="close")),
    ("monumental", dict(layout="framed")),
    ("monumental", dict(water="v2", sea="v1", layout="far")),
    ("turbulent", dict(storm="v1")),
    ("turbulent", dict(storm="v2")),
    ("ornamental", dict(ornament="v1")),
])
def test_render_model_round_trip(studio, comp, switches):
    headers, resolved = replay(studio, composition=comp, seed=3, **switches)
    assert "X-Safe-Area" not in headers
    assert resolved["water"] == switches.get("water", compose.DEFAULT_WATER)
    for key, value in switches.items():
        assert resolved[key] == value
    if comp == "monumental":
        assert headers["X-Layout"] == switches.get("layout", "classic")
    else:
        assert "X-Layout" not in headers


@pytest.mark.parametrize("dots", [0, 1])
def test_crest_dots_round_trip(studio, dots):
    # Portrait 21 has space for the five dots. Explicit ornament wins over water.
    _, resolved = replay(studio, width=160, height=256, composition="ornamental", seed=21,
                         water="v1", ornament="v2", ornament_dots=dots)
    assert resolved["ornament"] == "v2" and resolved["ornament_dots"] == dots


@pytest.mark.parametrize("device,seed,path,clear", [
    ("ipad-pro-13", 17, ["classic", "framed"], True),
    ("ipad-pro-13", 5, ["close", "classic", "framed"], True),
    ("ipad-pro-11", 13, ["close", "classic", "framed"], False),
])
def test_render_retry_round_trip(studio, device, seed, path, clear):
    area = json.loads(request(studio)[1])["devices"][device]["safe_area"]
    headers, resolved = replay(studio, composition="monumental", seed=seed, safe_area=area)
    report = json.loads(headers["X-Safe-Area"])
    assert resolved["layout"] == "auto" and resolved["safe_area"] == report["safe_area"] == area
    assert report["all_clear"] is clear
    retry = report["layout_retry"]
    assert [retry["auto"], *(s["layout"] for s in retry["steps"])] == path
    assert [s["cleared"] for s in retry["steps"]] == [False] * (len(path) - 2) + [clear]
    assert headers["X-Layout"] == (path[-1] if clear else path[0])


def test_unsupported_area_is_not_clear(studio):
    area = wallpaper.safe_area_of(wallpaper.PRESETS["iphone-pro"])
    headers, _ = replay(studio, composition="turbulent", seed=3, storm="v1", safe_area=area)
    report = json.loads(headers["X-Safe-Area"])
    assert report["all_clear"] is None and report["placement"] == "unsupported"
