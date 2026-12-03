"""A Scene is an ordered list of resolution-independent drawing operations.
Each op carries a semantic tag so that proof renders can include or restyle
layers (silhouette / foam / flat / finished)."""
import numpy as np


class Scene:
    def __init__(self, aspect, palette):
        self.aspect = aspect
        self.palette = palette
        self.ops = []
        self.meta = {}

    def fill(self, pts, color, tag, alpha=1.0, layer="color", depth=0.0):
        if pts is None or len(pts) < 3:
            return
        self.ops.append(dict(k="fill", pts=np.asarray(pts, float), c=color, tag=tag,
                             a=alpha, layer=layer, depth=depth))

    def multi(self, polys, color, tag, alpha=1.0, layer="color", depth=0.0):
        """Several rings filled as one path (even-odd), e.g. polygons with holes."""
        polys = [np.asarray(p, float) for p in polys if p is not None and len(p) >= 3]
        if polys:
            self.ops.append(dict(k="multi", polys=polys, c=color, tag=tag, a=alpha,
                                 layer=layer, depth=depth))

    def grad(self, pts, p0, p1, stops, tag, layer="color", depth=0.0):
        """Linear gradient fill (bokashi). stops: [(t, color, alpha)]."""
        if pts is None or len(pts) < 3:
            return
        self.ops.append(dict(k="grad", pts=np.asarray(pts, float), p0=p0, p1=p1,
                             stops=stops, tag=tag, layer=layer, depth=depth))

    def dots(self, centers, radii, color, tag, alpha=1.0, layer="color", depth=0.0):
        if len(centers):
            self.ops.append(dict(k="dots", xy=np.asarray(centers, float),
                                 r=np.asarray(radii, float), c=color, tag=tag, a=alpha,
                                 layer=layer, depth=depth))

    def stats(self):
        n = 0
        for o in self.ops:
            if o["k"] in ("fill", "grad"):
                n += len(o["pts"])
            elif o["k"] == "multi":
                n += sum(len(p) for p in o["polys"])
            else:
                n += len(o["xy"])
        return dict(ops=len(self.ops), points=n)
