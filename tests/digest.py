"""Stable digests of a Scene's drawing operations, for regression fixtures.

Coordinates are rounded to 1e-7 canvas units before hashing; the digests are
still only expected to match on the same NumPy/platform backend.
"""
import hashlib
import json
import numpy as np


def op_digest(o):
    h = hashlib.sha1()
    h.update(json.dumps([o["k"], o["tag"], o["layer"], str(o.get("c")), round(float(o.get("a", 1.0)), 6),
                         round(float(o.get("depth", 0.0)), 6)]).encode())
    if o["k"] in ("fill", "grad"):
        arrs = [o["pts"]]
    elif o["k"] == "multi":
        arrs = o["polys"]
    else:
        arrs = [o["xy"], o["r"]]
    for a in arrs:
        h.update(np.round(np.asarray(a, float), 7).tobytes())
    if o["k"] == "grad":
        h.update(json.dumps([o["p0"], o["p1"], [[t, str(c), al] for t, c, al in o["stops"]]],
                            default=float).encode())
    return h.hexdigest()


def scene_digest(sc, skip_tags=()):
    h = hashlib.sha1()
    for o in sc.ops:
        if o["tag"] in skip_tags:
            continue
        h.update(op_digest(o).encode())
    return h.hexdigest()
