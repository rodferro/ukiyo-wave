"""Minimal local studio: python -m ukiyo.server  ->  http://localhost:8765

GET  /             the UI
GET  /meta         studio controls and wallpaper presets
POST /render       JSON params + {width,height,mode} -> PNG and scene headers
"""
import io, json, os, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from PIL import Image
from . import compose, layouts, render, palettes
from tools import wallpaper
from tools.site import CAPTION_MODELS

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")


def metadata():
    # v1 is the implicit baseline, with no entry in WATER. Each later
    # preset can advance the component versions independently.
    model_keys = dict(CAPTION_MODELS)
    model_keys["monumental"] += ("layout",)
    model_keys["ornamental"] += ("ornament_dots",)
    models = {"water": ["v1", *compose.WATER]}
    for switches in CAPTION_MODELS.values():
        for key in switches:
            if key not in models:
                versions = [p[key] for p in compose.WATER.values() if key in p]
                models[key] = list(dict.fromkeys(["v1", *versions]))
    models["layout"] = ["auto", *layouts.ARCHETYPES]
    models["ornament_dots"] = [0, 1]  # numeric on/off flag, not a version
    devices = {name: dict(size=p["size"], display=p["display"], safe_area=wallpaper.safe_area_of(p))
               for name, p in wallpaper.PRESETS.items()}
    return dict(defaults=compose.DEFAULTS, compositions=compose.COMPOSITIONS,
                palettes=["auto"] + sorted(palettes.PALETTES), models=models, model_keys=model_keys, devices=devices)


class H(BaseHTTPRequestHandler):
    def log_message(self, fmt, *a):
        pass

    def _send(self, code, body, ctype, extra=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            with open(os.path.join(ROOT, "index.html"), "rb") as page:
                self._send(200, page.read(), "text/html; charset=utf-8")
        elif self.path == "/meta":
            self._send(200, json.dumps(metadata()).encode(), "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path != "/render":
            return self._send(404, b"not found", "text/plain")
        try:
            self._render()
        except (ValueError, TypeError, KeyError) as exc:
            self._send(400, str(exc).encode(), "text/plain; charset=utf-8")

    def _render(self):
        n = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(n) or b"{}")
        if not isinstance(req, dict):
            raise ValueError("Expected a JSON object")
        W = max(64, min(int(req.pop("width", 1200)), 16000))
        Hh = max(64, min(int(req.pop("height", 750)), 16000))
        mode = req.pop("mode", "finished")
        req["aspect"] = W / Hh
        t0 = time.time()
        sc = compose.build(req)
        t1 = time.time()
        img = render.render(sc, W, Hh, mode, seed=int(sc.meta["params"]["seed"]), finish_opts=sc.meta["params"]["finish"])
        t2 = time.time()
        buf = io.BytesIO()
        Image.fromarray(img).save(buf, "PNG")
        headers = {
            "X-Timing": f"geometry {t1 - t0:.2f}s, raster {t2 - t1:.2f}s",
            "X-Palette": sc.meta["palette"],
            "X-Params": json.dumps(sc.meta["params"]),
        }
        layout = compose.layout_resolved(sc)
        if layout:
            headers["X-Layout"] = layout
        if "safe_area" in sc.meta:
            headers["X-Safe-Area"] = json.dumps(sc.meta["safe_area"], separators=(",", ":"))
        self._send(200, buf.getvalue(), "image/png", headers)


def main():
    port = int(os.environ.get("PORT", 8765))
    print(f"ukiyo studio on http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()


if __name__ == "__main__":
    main()
