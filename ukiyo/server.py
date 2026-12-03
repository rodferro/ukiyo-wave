"""Minimal local studio: python -m ukiyo.server  ->  http://localhost:8765

GET  /             the UI
POST /render       JSON params + {width,height,mode} -> PNG
"""
import io, json, os, time
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from PIL import Image
from . import compose, render, palettes

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")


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
            self._send(200, open(os.path.join(ROOT, "index.html"), "rb").read(), "text/html; charset=utf-8")
        elif self.path == "/meta":
            meta = dict(defaults=compose.DEFAULTS, compositions=compose.COMPOSITIONS,
                        palettes=["auto"] + sorted(palettes.PALETTES))
            self._send(200, json.dumps(meta).encode(), "application/json")
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path != "/render":
            return self._send(404, b"not found", "text/plain")
        n = int(self.headers.get("Content-Length", 0))
        req = json.loads(self.rfile.read(n) or b"{}")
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
        self._send(200, buf.getvalue(), "image/png", {
            "X-Timing": f"geometry {t1 - t0:.2f}s, raster {t2 - t1:.2f}s",
            "X-Palette": sc.meta["palette"],
            "X-Params": json.dumps(sc.meta["params"]),
        })


def main():
    port = int(os.environ.get("PORT", 8765))
    print(f"ukiyo studio on http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()


if __name__ == "__main__":
    main()
