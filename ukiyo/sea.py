"""Sky, atmosphere and the field of swells (rows receding to the horizon)."""
import numpy as np
from . import geom as G
from . import foam as F
from .rng import Noise1D
from .waveart import mix, _emit_foam


class _Id:
    S = 1.0

    def __call__(self, P):
        return np.asarray(P, float)


IDENT = _Id()


def sky(sc, rng, A, yh, pal, top_band=True, flat=False):
    rect = np.array([[-0.01, yh - 0.02], [A + 0.01, yh - 0.02], [A + 0.01, 1.01], [-0.01, 1.01]])
    if flat:
        sc.fill(rect, pal["sky_bot"], "sky")
        return
    sc.grad(rect, (0, yh), (0, 1), [(0, pal["sky_bot"], 1), (0.55, mix(pal["sky_bot"], pal["sky_top"], 0.35), 1),
                                    (1, pal["sky_top"], 1)], "sky")
    if top_band:  # ichimonji bokashi: a dark band wiped along the top edge
        h = rng.uniform(0.07, 0.14)
        sc.grad(np.array([[-0.01, 1 - h], [A + 0.01, 1 - h], [A + 0.01, 1.01], [-0.01, 1.01]]),
                (0, 1 - h), (0, 1), [(0, pal["sky_top"], 0), (1, pal["sky_top"], 0.85)], "sky")


def mist_band(sc, rng, x0, x1, y, h, pal, color="mist", alpha=0.92, tag="sky"):
    """Kasumi: a horizontal cloud band with stepped, rounded ends."""
    n = 120
    xs = np.linspace(x0, x1, n)
    nt = Noise1D(rng, 3, 1.0 / max(x1 - x0, 0.1), 1.0, h * 0.35)
    nb = Noise1D(rng, 3, 1.0 / max(x1 - x0, 0.1), 1.0, h * 0.25)
    t = (xs - x0) / (x1 - x0)
    end = np.sqrt(np.clip(1 - (2 * t - 1) ** 8, 0, 1))
    top = np.stack([xs, y + h * 0.5 * end + nt(xs) * end], 1)
    bot = np.stack([xs, y - h * 0.5 * end + nb(xs) * end], 1)
    sc.fill(np.concatenate([top, bot[::-1]]), color, tag, alpha=alpha)


def disk(sc, c, r, color, tag="sky", halo=None, pal=None):
    i0 = len(sc.ops)
    if halo:
        for k in range(8, 0, -1):
            sc.fill(G.ellipse(c, r * (1 + 0.25 * k), r * (1 + 0.25 * k), 0, 96), halo, tag, alpha=0.05)
    sc.fill(G.ellipse(c, r, r, 0, 160), color, tag)
    sc.meta.setdefault("disks", []).append(((float(c[0]), float(c[1])), float(r)))   # for sun_clear
    sc.meta.setdefault("disk_ops", []).append(list(range(i0, len(sc.ops))))         # for sun_hero


def land(sc, rng, x0, x1, yh, h, pal, fade=0.6, peaks=2):
    """A distant headland / island silhouette sitting on the horizon."""
    xs = np.linspace(x0, x1, 200)
    t = (xs - x0) / (x1 - x0)
    prof = np.zeros_like(xs)
    for _ in range(peaks):
        c = rng.uniform(0.2, 0.8)
        wdt = rng.uniform(0.15, 0.4)
        prof = np.maximum(prof, rng.uniform(0.5, 1.0) * np.exp(-((t - c) / wdt) ** 2))
    nz = Noise1D(rng, 5, 4.0, 1.2, 0.08)
    prof = np.clip(prof * (1 + nz(t)) * np.sin(np.pi * t) ** 0.4, 0, None)
    ridge = np.stack([xs, yh + h * prof], 1)
    poly = np.concatenate([ridge, [[x1, yh - 0.005], [x0, yh - 0.005]]])
    col = mix(pal["land"], pal["mist"], fade)
    sc.fill(poly, col, "sky")
    # a bokashi foot where the land meets the haze
    sc.grad(poly, (0, yh), (0, yh + h * 0.6), [(0, pal["mist"], 0.7), (1, pal["mist"], 0.0)], "sky")


def crest_line(rng, A, y, amp, lam, sharp, chaos, margin=0.15):
    """Trochoidal swell line with modulated wavelength/amplitude."""
    span = A + 2 * margin
    na = int(span / lam * 2 * np.pi * 14) + 50
    a = np.linspace(0, span / lam * 2 * np.pi, na)
    nph = Noise1D(rng, 3, 0.15, 1.0, 1.2 * (0.3 + chaos))
    a = a + nph(a)
    k = sharp
    x = -margin + lam / (2 * np.pi) * (np.linspace(0, span / lam * 2 * np.pi, na) - k * np.sin(a))
    na_ = Noise1D(rng, 3, 0.4 / max(lam, 1e-3) / 6, 1.0, 0.45)
    am = amp * np.clip(1 + na_(x), 0.25, 1.6)
    yy = y + am * 0.5 * (np.cos(a) + 1) * 0.5 + am * 0.5 * (np.cos(a) - 1) * 0.5
    line = np.stack([x, yy], 1)
    return line, a, am


def swell_row(sc, rng, A, y, amp, lam, depth, st, pal, sharp=0.6, foam=0.0, ripple=0.5, band=None,
              key=True, tag="swell"):
    line, a, am = crest_line(rng, A, y, amp, lam, sharp, st["chaos"])
    # ripples, key line and crest caps use a private generator taken with one
    # fixed draw, so engraving/foam settings never shift later rows or waves
    rng = np.random.default_rng(int(rng.integers(2 ** 62)))
    fade = depth * st.get("aerial", 0.7)
    deep = mix(pal["deep"], pal["mist"], fade)
    mid = mix(pal["mid"], pal["mist"], fade)
    light = mix(pal["light"], pal["mist"], fade * 0.8)
    band = band or amp * 3
    poly = np.concatenate([line, [[A + 0.2, y - 2.0], [-0.2, y - 2.0]]])
    sc.grad(poly, (0, y + amp * 0.5), (0, y - band), [(0, deep, 1), (0.6, mid, 1), (1, mix(mid, light, 0.5), 1)],
            tag, depth=depth)
    lw = st["lw"] * (1 - 0.55 * depth)
    # engraved ripples below the crest: broken strokes following the swell shape
    nrip = int(ripple * (3 + 6 * st["engraving"]))
    nrm = G.lnormals(line)
    nrm = np.where(nrm[:, 1:2] > 0, -nrm, nrm)
    s = G.arclen(line)
    for kk in range(nrip):
        off = band * (0.12 + 0.75 * (kk + rng.uniform(0.2, 0.8)) / max(nrip, 1))
        pos = rng.uniform(0, 0.05)
        dens = Noise1D(rng, 3, 1.2, 1.0, 1.0)
        while pos < s[-1]:
            ln = rng.uniform(0.02, 0.12) * (0.4 + amp * 15) ** 0.3
            if dens(pos) < -0.15:          # quiet stretch: skip
                pos += ln + rng.uniform(0.02, 0.15)
                continue
            i0, i1 = np.searchsorted(s, pos), np.searchsorted(s, pos + ln)
            if i1 - i0 > 3:
                seg = line[i0:i1]
                flat = 1 - np.clip(off / band, 0, 0.85)        # deeper ripples are flatter
                c = np.stack([seg[:, 0], y + (seg[:, 1] - y) * flat - off], 1)
                t = np.linspace(0, 1, len(c))
                w = st["stripe"] * (1 - 0.6 * depth) * rng.uniform(0.25, 0.8) * G.taper(t, 0.3, 0.4)
                sc.fill(G.ribbon(G.smooth(c, 3), w), light, "contour", alpha=0.8, depth=depth)
            pos += ln + rng.uniform(0.01, 0.12)
    if key:
        hgt = (line[:, 1] - (y - amp * 0.5)) / max(amp, 1e-6)
        nk = Noise1D(rng, 5, 2.0 / max(lam, 1e-3), 1.0, 0.9)
        wk = lw * (0.25 + 0.6 * np.clip(hgt, 0, 1)) * np.clip(0.6 + nk(line[:, 0]), 0, 1.4)
        sc.fill(G.ribbon(line, np.maximum(wk, 0)), pal["ink"], "key", layer="key", depth=depth)
    if foam > 0:
        fs = F.FoamSet()
        tt = G.tangents(line)
        th = np.arctan2(tt[:, 1], tt[:, 0])
        up = -nrm                                  # points out of the water
        crest_idx = np.where((np.cos(a[1:-1]) > np.cos(a[:-2])) & (np.cos(a[1:-1]) >= np.cos(a[2:])))[0] + 1
        minw = st["minw"]
        rim = st["rim"] * (1 - 0.5 * depth)
        for i in crest_idx:
            if rng.uniform() > foam:
                continue
            dirn = 1 if rng.uniform() < st.get("dir_bias", 0.5) else -1
            h = am[i] * rng.uniform(0.08, 0.2) * (0.5 + foam)      # cap thickness
            if h < minw * 2:
                continue
            span = am[i] * rng.uniform(1.5, 4.0) * (0.6 + foam)
            # the cap lies on the crest and spills down the front (travel side)
            c0, c1 = s[i] - span * (0.25 if dirn > 0 else 0.75), s[i] + span * (0.75 if dirn > 0 else 0.25)
            sel = np.where((s >= c0) & (s <= c1))[0]
            if len(sel) < 5:
                continue
            t = (s[sel] - c0) / (c1 - c0)
            tf = t if dirn < 0 else 1 - t                         # 0 at back, 1 at front edge
            prof = h * np.sin(np.pi * np.clip(tf, 0, 1) ** 0.8) ** 0.7
            nz = Noise1D(rng, 7, 3.0 / max(span, 1e-3), 0.7, 0.6)
            prof = prof * np.clip(1 + nz(s[sel]), 0.15, 1.8)
            P = line[sel]
            cap = np.concatenate([P + up[sel] * rim * 0.3, (P - up[sel] * prof[:, None])[::-1]])
            capk = np.concatenate([P + up[sel] * rim * 1.3, (P - up[sel] * (prof[:, None] + rim))[::-1]])
            fs.add(cap, capk)
            # grooves: thin water channels cut back into the cap
            for _ in range(rng.poisson(2 + 3 * foam)):
                q0 = rng.uniform(0.0, 0.8)
                q1 = min(1.0, q0 + rng.uniform(0.1, 0.35))
                gi = sel[int(q0 * (len(sel) - 1)):int(q1 * (len(sel) - 1))]
                if len(gi) < 4:
                    continue
                tg = np.linspace(0, 1, len(gi))
                pg = np.interp(gi, sel, prof) * rng.uniform(0.35, 0.8)
                cg = line[gi] - up[gi] * pg[:, None]
                wg = np.interp(gi, sel, prof) * rng.uniform(0.12, 0.25) * np.sin(np.pi * tg) ** 0.8
                fs.holes.append((G.ribbon(cg, wg + rim * np.sin(np.pi * tg)), G.ribbon(cg, wg)))
            if depth > 0.6:
                continue
            # small fingers hanging forward from the front of the cap
            nfing = rng.poisson(1 + 3 * foam * (1 - depth))
            for _ in range(nfing):
                q = rng.uniform(0.55, 1.0)
                j = sel[int((q if dirn < 0 else 1 - q) * (len(sel) - 1))]
                w = max(h * rng.uniform(0.35, 0.7), minw * 2)
                beta = rng.uniform(0.3, 0.9)
                hd, sense = (th[j] + np.pi - beta, 1.0) if dirn > 0 else (th[j] + beta, -1.0)
                F.claw(rng, fs, line[j] - up[j] * w * 0.3, hd, w * rng.uniform(2.0, 4.0), w,
                       rng.uniform(1.2, 2.4), 1, 2, rim, minw, sense, st["chaos"])
        fpal = dict(pal, deep=deep, foam=mix(pal["foam"], pal["mist"], fade * 0.5), ink=mix(pal["ink"], pal["mist"], fade * 0.6))
        _emit_foam(sc, fs, IDENT, fpal, depth)
    return line


def sea_rows(sc, rng, A, yh, y_end, n, amp0, st, pal, foam=0.0, sharp=(0.4, 0.8), ripple=0.6,
             lam_scale=1.0, depth_range=(1.0, 0.0), callback=None):
    """Rows from the horizon (far) to y_end (near). `callback(depth)` is
    invoked between rows so that waves can be interleaved at the right depth."""
    rows = []
    for k in range(n):
        t = (k + 1) / n
        y = yh - (yh - y_end) * t ** 1.35
        depth = depth_range[0] + (depth_range[1] - depth_range[0]) * t
        sp = (yh - y_end) * (t ** 1.35 - ((k) / n) ** 1.35)
        amp = amp0 * (0.08 + 0.92 * t ** 1.6) + sp * 0.2
        lam = (0.06 + 0.5 * t ** 1.3) * lam_scale * rng.uniform(0.8, 1.25)
        rows.append((y, amp, lam, depth, sp))
    plane = np.array([[-0.1, yh], [A + 0.1, yh], [A + 0.1, y_end - 0.5], [-0.1, y_end - 0.5]])
    fade = st.get("aerial", 0.7)
    sc.grad(plane, (0, yh), (0, y_end), [(0, mix(pal["mid"], pal["mist"], fade), 1),
                                         (1, pal["mid"], 1)], "sea", depth=1.0)
    for (y, amp, lam, depth, sp) in rows:
        if callback:
            callback(depth)
        swell_row(sc, rng, A, y, amp, lam, depth, st, pal, sharp=rng.uniform(*sharp) * (1 - 0.6 * depth),
                  foam=foam * np.clip((0.75 - depth) / 0.4, 0, 1), ripple=ripple, band=max(sp * 2.2, amp * 2.5))
    if callback:
        callback(-1)
    return rows


def rain(sc, rng, A, pal, density=0.5, angle=1.35, color="ink", alpha=0.35):
    n = int(400 * A * density)
    d = np.array([np.cos(angle), -np.sin(angle)])
    for _ in range(n):
        p = np.array([rng.uniform(-0.2, A + 0.2), rng.uniform(0, 1.2)])
        L = rng.uniform(0.05, 0.3)
        c = np.stack([p, p + d * L])
        c = G.resample(c, n=8)
        w = rng.uniform(0.0004, 0.0011) * G.taper(np.linspace(0, 1, 8), 0.3, 0.3)
        sc.fill(G.ribbon(c, w), color, "deco", alpha=alpha)


def reflection(sc, rng, cx, yh, y_end, width, pal, color="accent", alpha=0.85):
    """Broken horizontal dashes beneath a low moon/sun, widening toward the viewer."""
    y = yh - 0.005
    while y > y_end:
        t = (yh - y) / (yh - y_end)
        gap = 0.004 + 0.02 * t ** 1.3
        h = 0.0015 + 0.004 * t
        wdt = width * (0.3 + 1.4 * t) * rng.uniform(0.5, 1.1)
        x = cx - wdt / 2
        while x < cx + wdt / 2:
            L = rng.uniform(0.01, 0.06) * (0.4 + t)
            c = np.array([[x, y], [x + L, y + rng.normal(0, h * 0.2)]])
            c = G.resample(c, n=10)
            w = h * G.taper(np.linspace(0, 1, 10), 0.3, 0.3) * rng.uniform(0.5, 1.2)
            sc.fill(G.ribbon(c, w), color, "deco", alpha=alpha * (1 - 0.5 * t))
            x += L + rng.uniform(0.002, 0.03) * (0.4 + t)
        y -= gap
