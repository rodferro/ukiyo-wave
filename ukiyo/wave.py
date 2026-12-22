"""Approach A — 'spine & lip' construction of a single wave.

A wave is built in local units (crest height 1, crest at (0,1), travelling
towards -x) and only transformed into the canvas at emission time, so all
orientation-dependent reasoning (inside/outside, curl sense) is local.

  top     : back tail -> back slope (Bezier + low-frequency folds) -> crest
            -> lip (generalised Euler spiral, curvature ramps up, gravity droop)
  inner   : lip underside (offset by tapering thickness w) -> face spiral
            (tight cavity under the lip, relaxing into the trough) -> front tail
  body    : top + inner + closure below the canvas
"""
import numpy as np
from . import geom as G
from .rng import Noise1D

STEP = 0.004  # local sampling step (crest height = 1)

# Replay memo (speed only). Layout fits and placement checks rebuild the
# same waves many times on copies of a geometry stream. Within one build
# (compose.build opens it), replay_wave returns a pristine copy of a wave
# already built from the same generator state and parameters, and leaves the
# generator in the same state construction would. Real builds never use it.
_MEMO = None


class memo:
    """Context: a replay memo for the duration of one build (nests)."""

    def __enter__(self):
        global _MEMO
        self.prev = _MEMO
        if _MEMO is None:
            _MEMO = {}

    def __exit__(self, *exc):
        global _MEMO
        _MEMO = self.prev


def replay_wave(rng, p):
    """Wave(rng, p) for a replay: identical result and generator state,
    memoised on (generator state, parameters) while a memo is open."""
    import copy
    import pickle
    if _MEMO is None:
        return Wave(rng, p)
    key = (pickle.dumps(rng.bit_generator.state), pickle.dumps(sorted(p.items())))
    hit = _MEMO.get(key)
    if hit is None:
        w = Wave(rng, p)
        w.rng = None
        snap = copy.deepcopy(w)           # before any emission annotates the wave
        w.rng = rng
        _MEMO[key] = (snap, rng.bit_generator.state)
    else:
        snap, post = hit
        w = copy.deepcopy(snap)
        w.rng = rng
        rng.bit_generator.state = post
    w._memo_key = key
    return w


class Wave:
    def __init__(self, rng, p):
        self.p = dict(p)
        self.rng = rng
        self.breaking = p["lip_len"] > 0.05
        self.trough_mode = p.get("section", "flat") == "trough"
        if self.breaking and self.trough_mode:
            # sea-plane rule: the tip must end clearly above the sea surface
            # at the wave's own depth (compose passes it as sea_level, in
            # local units), not on it. Folded into min_tip so the tip solver
            # aims there from the start and the existing retry raises the tip.
            self.p["min_tip"] = max(self.p["min_tip"], self.p.get("sea_level", 0.0) + self.p.get("plane_clear", 0.3),
                                    # tip_view (v2-fixes): screen-space height on the way to the horizon
                                    self.p.get("view_min", -9.0))
        if self.breaking:
            self._solve_lip_length()
        state = rng.bit_generator.state
        self.fail = None
        for attempt in range(12):
            rng.bit_generator.state = state
            self._build()
            if not self.breaking or self._valid():
                self.fail = None
                break
            if self.lip[-1][1] < self.p["min_tip"]:
                self.fail = "tip_low"
                self.p["lip_len"] *= 0.9
                self.p["droop"] *= 0.8
            elif self.trough_mode and self._gap_ok is False:
                # tip too close to the face/trough below it: deepen the
                # trough and push the face forward
                self.fail = "gap"
                self.p["trough_depth"] = min(self.p.get("trough_depth", 0.0) + 0.04, 0.6)
                self.p["turn"] *= 0.95
                self.p["overshoot"] += 0.05
            else:
                self.fail = "shape"
                self.p["turn"] *= 0.93
                self.p["overshoot"] += 0.05
        self.attempts = attempt

    # ------------------------------------------------------------------ build
    def _build(self):
        p, rng = self.p, self.rng
        th0 = np.pi - p["lift"]                  # lip launch heading (up-left)
        d0 = np.array([np.cos(th0), np.sin(th0)])
        C = np.array([0.0, 1.0])
        bl, bf = p["back_len"], p["back_flat"]
        if self.trough_mode and self.breaking:
            # back rise (0 = flat run then a steep wall, as before; 1 = a
            # back that climbs diagonally into the crest). The tangent at the
            # foot stays horizontal, so the join with the tail is smooth.
            r = min(p.get("back_rise", 0.0), 1.0)
            kb = p.get("back_bend", 0.8)
            if p.get("back_max") is not None and r > 0:
                # frame cap: back_max is the local distance from the crest to
                # the frame edge behind the wave. Where the back crosses that
                # edge it may stand no higher than the flat back does there,
                # or just above the sea, so it never fills the frame corner.
                # Largest allowed rise <= r by bisection (no random draws).
                ex = p["back_max"]
                lim = max(self._back_y_at(ex, p["back_len"], p["back_flat"], C, d0),
                          p.get("sea_level", 0.0) + 0.15)
                yr = lambda rr: self._back_y_at(ex, p["back_len"] * (1 + 0.6 * rr), p["back_flat"] * (1 - kb * rr), C, d0)
                if yr(r) > lim:
                    lo, hi = 0.0, r
                    for _ in range(20):
                        mid = 0.5 * (lo + hi)
                        lo, hi = (mid, hi) if yr(mid) <= lim else (lo, mid)
                    r = lo
            # back_bend < 0.8 keeps part of the flat run, so the lengthened
            # back stays concave and steepens into the crest instead of
            # becoming a straight ramp (0.8 = the Step 2 ramp)
            bl, bf = bl * (1 + 0.6 * r), bf * (1 - kb * r)
            self.back_rise_eff = r
        B = np.array([bl, 0.0])
        back = G.bezier([B, B + [-bl * bf, 0.0],
                         C - d0 * p["shoulder"], C], 160)
        back = G.resample(back, STEP)
        # low-frequency folds on the back slope (secondary swells / ledges)
        nb = Noise1D(rng, 3, 0.8, 1.6, p["back_fold"])
        s = G.arclen(back)
        env = np.abs(np.sin(np.pi * s / s[-1])) ** 1.2
        back = back + G.lnormals(back) * (nb(s) * env)[:, None]
        tl = np.linspace(1, 0, 40)
        tail_r = np.stack([np.linspace(B[0] + p["back_tail"], B[0], 40),
                           -p.get("tail_drop", 0.0) * tl ** 2], 1)
        nt = Noise1D(rng, 4, 1.5, 1.0, 0.03)
        tail_r[:, 1] += nt(tail_r[:, 0]) * np.linspace(1, 0, 40)
        self.back = back

        if self.breaking:
            L, turn = p["lip_len"], p["turn"]
            eps, pw = p["ramp_eps"], p["ramp_pow"]
            el, ue = p["elbow"], p["elbow_at"]
            uu = np.linspace(0, 1, 400)
            prof = lambda u: eps + el * np.exp(-((u - ue) / 0.17) ** 2) + u ** pw
            norm = np.trapezoid(prof(uu), uu)
            nk = Noise1D(rng, 4, 3.0, 1.0, p["lip_wobble"])
            kap = lambda u: turn / L * prof(u) / norm * (1 + nk(u))
            n = max(40, int(L / STEP))
            lip, _ = G.spiral(C, th0, L, kap, n)
            u = np.linspace(0, 1, n)
            # gravity droop: the far lip sags under its own weight
            lip[:, 1] -= p["droop"] * L * u ** 2.2
            lip[:, 0] -= p["reach"] * L * np.sin(np.pi * u) * 0.5
            lip = G.smooth(lip, 2)
            k = np.abs(G.smooth(G.curvature(lip)[:, None].repeat(2, 1), 4)[:, 0])
            w = p["thick"] * (1 - u ** 2.2) ** p["thick_pow"] * (1 + 0.2 * np.exp(-((u - 0.18) / 0.15) ** 2))
            from scipy.ndimage import maximum_filter1d
            kraw = np.abs(G.curvature(lip))
            kmax = maximum_filter1d(np.maximum(k, kraw), size=max(5, n // 12))
            w = np.minimum(w, 0.7 / np.maximum(kmax, 1e-3))
            w = G.smooth(np.stack([w, w], 1), 6)[:, 0]
            w[-1] = 0.0
            nrm = G.lnormals(lip)
            inner_lip = lip + nrm * w[:, None]
            self.lip, self.lip_w, self.lip_n, self.lip_u = lip, w, nrm, u
            # face: continue from the underside at u_join, turning clockwise
            # join the face at the apex of the underside (smooth hollow roof)
            i0, i1 = int(0.04 * n), int(0.6 * n)
            j = i0 + int(np.argmax(inner_lip[i0:i1, 1]))
            j = max(j, int(0.08 * n))
            Q = inner_lip[j]
            tq = G.tangents(inner_lip)[j]
            phi = np.arctan2(-tq[1], -tq[0])
            face = self._face(Q, phi, p)
            inner = np.concatenate([inner_lip[j:][::-1], face[1:]])
            jn = len(inner_lip) - j
            if p.get("lip_join", 0):
                # scale: the lip's nominal thickness (w at the joint is often
                # clipped by the curvature there, which made the rounding too
                # small for the bend just before the joint)
                inner = self._round_join(inner, jn, float(p["thick"]))
            else:
                # relax the junction between lip underside and face (no fangs).
                # The window's ends stay pinned while its inside is pulled
                # toward the chord, which leaves a corner at each end (up to
                # ~75 deg at jn - 46); lip_join=1 replaces it.
                a0, a1 = max(1, jn - 45), min(len(inner) - 2, jn + 45)
                seg = inner[a0 - 1:a1 + 1].copy()
                for _ in range(60):
                    seg[1:-1] = 0.25 * seg[:-2] + 0.5 * seg[1:-1] + 0.25 * seg[2:]
                inner[a0 - 1:a1 + 1] = seg
            face = inner[jn:]
            top = np.concatenate([tail_r, back[1:], lip[1:]])
            self.join = j
        else:
            # non-breaking swell: rounded crest and a front slope
            Tf = np.array([-p["front_len"], 0.0])
            front = G.bezier([C, C + d0 * p["shoulder"] * 0.8,
                              Tf + [p["front_len"] * p["back_flat"], 0.0], Tf], 140)
            front = G.resample(front, STEP)
            top = np.concatenate([tail_r, back[1:], front[1:]])
            inner = front[::-1][:0]
            face = front
            self.lip = None
        T = face[-1]
        ft = np.stack([np.linspace(T[0], T[0] - p["front_tail"], 40), np.full(40, T[1])], 1)
        nf = Noise1D(rng, 4, 1.5, 1.0, 0.03)
        if self.trough_mode and self.breaking:
            # trough below the base: the surface in front of the face rises
            # smoothly (zero slope at the trough) back toward sea level, and
            # only then drops away like the flat model's tail
            tq = np.linspace(0, 1, 40)
            rise = np.clip(tq / 0.45, 0, 1)
            rise = rise * rise * (3 - 2 * rise)
            ft[:, 1] = T[1] * (1 - rise) + nf(ft[:, 0]) * tq ** 0.5 \
                - p.get("tail_drop", 0.0) * np.clip((tq - 0.35) / 0.65, 0, 1) ** 2
        else:
            ft[:, 1] = ft[:, 1] * np.linspace(1, 0, 40) + nf(ft[:, 0]) * np.linspace(0, 1, 40) ** 0.5 \
                - p.get("tail_drop", 0.0) * np.linspace(0, 1, 40) ** 2
        self.face = face
        self._chart = None
        if self.breaking:
            self.inner = np.concatenate([inner, ft[1:]])
            # matching points of the outer (top) and inner curves, as indices:
            # tail ends, back base <-> trough, crest <-> foot of the cavity
            # arc, underside apex (lip[j]) <-> its offset on the inner curve,
            # tip <-> tip. Only bookkeeping: nothing here draws random numbers.
            iC = len(tail_r) - 1 + len(back) - 1
            self._anchors = (
                [0, len(tail_r) - 1, iC, iC + j, len(top) - 1],
                [len(self.inner) - 1, jn + len(face) - 1, jn + self._arc_n - 2, jn - 1, 0])
        else:
            top = np.concatenate([top, ft[1:]])
            self.inner = None
        self.top = top
        ext = -p.get("below", 3.0)
        if self.breaking:
            ring = np.concatenate([top, self.inner,
                                   [[self.inner[-1, 0], ext], [top[0, 0], ext]]])
        else:
            ring = np.concatenate([top, [[top[-1, 0], ext], [top[0, 0], ext]]])
        self.body = ring
        self.crest = C
        self.trough = T

    def _back_y_at(self, x, bl, bf, C, d0):
        """Height of the (fold-free) back Bezier at local x; 0 beyond its foot."""
        B = np.array([bl, 0.0])
        bz = G.bezier([B, B + [-bl * bf, 0.0], C - d0 * self.p["shoulder"], C], 200)
        if x >= bl:
            return 0.0
        return float(np.interp(x, bz[::-1, 0], bz[::-1, 1]))

    @staticmethod
    def _round_join(inner, jn, wj, k_half=1.2, k_sig=0.3):
        """lip_join=1: round the joint where the lip underside meets the
        cavity arc. The inner curve is blended toward a Gaussian-smoothed
        copy of itself (sigma = k_sig x the lip thickness wj, in arc length) with a weight that is 1 near the joint and falls to 0
        with zero slope at k_half x wj on either side, so the result is
        tangent-continuous at the window ends (no pinned endpoints, unlike
        the old relaxation) and the tight bend of the underside offset just
        before the joint is rounded too. Everything scales with the lip
        thickness; the window never reaches the tip (at most half the
        underside); no random draws."""
        from scipy.ndimage import gaussian_filter1d
        s = G.arclen(inner)
        sj = s[jn - 1]
        half = min(k_half * wj, 0.5 * sj)
        if half <= 0:
            return inner
        step = s[-1] / (len(s) - 1)
        # smooth on a uniform arc-length resampling, then map back
        su = np.linspace(0, s[-1], len(s))
        U = np.stack([np.interp(su, s, inner[:, 0]), np.interp(su, s, inner[:, 1])], 1)
        # the smoothing width never exceeds a third of the window, so the
        # displacement faded out at the window edges stays small and smooth
        # (the window is capped on short undersides)
        sig = max(min(k_sig * wj, half / 3) / step, 1.0)
        Us = np.stack([gaussian_filter1d(U[:, 0], sig, mode="nearest"),
                       gaussian_filter1d(U[:, 1], sig, mode="nearest")], 1)
        Is = np.stack([np.interp(s, su, Us[:, 0]), np.interp(s, su, Us[:, 1])], 1)
        t = np.clip((np.abs(s - sj) / half - 0.5) / 0.5, 0, 1)      # 0 in the core, 1 at the window edge
        b = 1 - t * t * (3 - 2 * t)
        return inner + b[:, None] * (Is - inner)

    def _face(self, Q, phi, p):
        """Concave face, G1-continuous with the lip underside: a short
        clockwise arc (roof of the cavity) turns the inner surface downward,
        then a Bezier drops steeply and sweeps forward into a trough placed
        under/beyond the lip tip."""
        h_end = -np.pi / 2 - p["face_lean"]
        turn = (h_end - phi + np.pi) % (2 * np.pi) - np.pi   # shortest signed turn
        turn = min(turn, -0.05)
        rc = p["cavity_r"]
        La = abs(turn) * rc
        n = max(8, int(La / STEP))
        arc, _ = G.spiral(Q, phi, La, lambda u: np.full_like(u, turn / La), n)
        self._arc_n = n          # chart anchor bookkeeping only (no random draws)
        E = arc[-1]
        tip = self.lip[-1]
        Tx = min(E[0] - 0.25, tip[0] - p["overshoot"])
        T = np.array([Tx, 0.0])
        dE = np.array([np.cos(h_end), np.sin(h_end)])
        P1 = E + dE * p["cavity_drop"] * E[1]
        P2 = np.array([T[0] + (E[0] - T[0]) * p["face_sweep"], p["face_lift"]])
        f = G.bezier([E, P1, P2, T], 200)
        if self.trough_mode:
            # trough below the base: the face is built as in the flat model,
            # then its lower part is carried down *and forward* into the
            # trough (blend g: 0 above h0, 1 at the base, zero slope at both
            # ends), so the sweep continues into the hollow instead of
            # planting a foot. The upper face and cavity are unchanged and
            # the foot keeps its horizontal tangent.
            td = p.get("trough_depth", 0.0)
            h0 = 0.45 * E[1]
            g = np.clip((h0 - f[:, 1]) / h0, 0, 1)
            g = g * g * (3 - 2 * g)
            f = f + np.stack([-1.2 * td * g, -td * g], 1)
        return np.concatenate([arc, G.resample(f, STEP)[1:]])

    def _tip_y(self, L):
        p = self.p
        th0 = np.pi - p["lift"]
        eps, pw, el, ue = p["ramp_eps"], p["ramp_pow"], p["elbow"], p["elbow_at"]
        uu = np.linspace(0, 1, 400)
        prof = lambda u: eps + el * np.exp(-((u - ue) / 0.17) ** 2) + u ** pw
        norm = np.trapezoid(prof(uu), uu)
        lip, _ = G.spiral(np.array([0.0, 1.0]), th0, L, lambda u: p["turn"] / L * prof(u) / norm, 200)
        return lip[-1, 1] - p["droop"] * L

    def _tip(self, L, turn):
        p = self.p
        th0 = np.pi - p["lift"]
        eps, pw, el, ue = p["ramp_eps"], p["ramp_pow"], p["elbow"], p["elbow_at"]
        uu = np.linspace(0, 1, 400)
        prof = lambda u: eps + el * np.exp(-((u - ue) / 0.17) ** 2) + u ** pw
        norm = np.trapezoid(prof(uu), uu)
        lip, _ = G.spiral(np.array([0.0, 1.0]), th0, L, lambda u: turn / L * prof(u) / norm, 200)
        u = np.linspace(0, 1, 200)
        x = lip[-1, 0] - p["reach"] * L * np.sin(np.pi * u[-1]) * 0.5
        return x, lip[-1, 1] - p["droop"] * L

    def _len_for_height(self, turn, ty):
        lo, hi = 0.2, 3.0
        if self._tip(hi, turn)[1] >= ty:
            return hi
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            if self._tip(mid, turn)[1] >= ty:
                lo = mid
            else:
                hi = mid
        return lo

    def _solve_lip_length(self):
        """Solve (turn, length) so that the lip tip lands at a target point:
        `tip_x` in front of the crest and a little above `min_tip`. The
        curvature *profile* stays free (elbow, ramp), so the character of the
        curl is preserved while the overhang is guaranteed to hang in front."""
        p = self.p
        ty = p["min_tip"] + 0.08
        tx = -p.get("tip_x", 0.5)
        lo, hi = 1.6, 5.0       # more turn -> tip comes back (x increases)
        for _ in range(22):
            mid = 0.5 * (lo + hi)
            L = self._len_for_height(mid, ty)
            x, _ = self._tip(L, mid)
            if x < tx:
                lo = mid
            else:
                hi = mid
        p["turn"] = lo
        p["lip_len"] = self._len_for_height(lo, ty)

    def _valid(self):
        from shapely.geometry import Polygon
        self._gap_ok = None          # set before any early return (read by the retry loop)
        poly = Polygon(self.body)
        if not poly.is_valid:
            return False
        # keep a visible gap between the lip tip and the face
        from shapely.geometry import Point, LineString
        if self.lip[-1][1] < self.p["min_tip"]:
            return False
        if LineString(self.face).distance(Point(self.lip[-1])) <= 0.04:
            return False
        if self.trough_mode:
            self._gap_ok = self.tip_gap() >= self.p.get("lip_clear", 0.35)
            return self._gap_ok
        return True

    def tip_gap(self):
        """Vertical clearance from the lip tip down to the water surface
        beneath it (face, trough or front tail; the lip's own underside is
        excluded). inf if nothing lies below the tip."""
        tip = self.lip[-1]
        surf = self.inner[len(self.lip) - self.join:]       # face -> trough -> front tail
        x, y = surf[:, 0], surf[:, 1]
        a, b = x[:-1] - tip[0], x[1:] - tip[0]
        idx = np.where(a * b <= 0)[0]
        ys = []
        for i in idx:
            den = x[i + 1] - x[i]
            w = 0.0 if abs(den) < 1e-12 else (tip[0] - x[i]) / den
            yy = y[i] + w * (y[i + 1] - y[i])
            if yy < tip[1]:
                ys.append(yy)
        return float(tip[1] - max(ys)) if ys else float("inf")

    # ---------------------------------------------------------------- helpers
    def chart(self, bulge=0.1, base_cut=0.05, join=0.0):
        """Shared cross-section coordinates (u, v) of a breaking wave; see
        Chart. Built on demand from the final top/inner curves; consumes no
        random numbers, so it never changes the wave or later waves."""
        if not self.breaking:
            return None
        if self._chart is None or (self._chart.bulge, self._chart.base_cut, self._chart.join_req) != (bulge, base_cut, join):
            # join smoothing (experimental) can fold the chart right at the
            # underside corner when the corner is sharp; back off
            # deterministically (no random draws) until it is fold-free.
            # join = 0 is the unsmoothed chart, which never folds here.
            for f in ((1.0, 0.75, 0.5, 0.25, 0.0) if join > 0 else (0.0,)):
                ch = Chart(self.top, self.inner, *self._anchors, bulge=bulge, base_cut=base_cut, join=join * f)
                if f == 0.0 or ch.fold_report()["negative"] == 0:
                    break
            ch.join_req = join
            self._chart = ch
        return self._chart

    def top_depth(self):
        """Depth available beneath each top-curve sample, used to lay out the
        engraved contour family. Constant-ish on the back, w(u) in the lip."""
        top = self.top
        s = G.arclen(top)
        nb = len(top) - (len(self.lip) - 1 if self.lip is not None else 0)
        D = np.empty(len(top))
        w0 = self.p["thick"] if self.lip is not None else 0.35
        sc = s[nb - 1]
        D[:nb] = w0 * (1 + 1.1 * np.clip((sc - s[:nb]) / max(sc, 1e-6), 0, 1))
        if self.lip is not None:
            D[nb - 1:] = np.maximum(self.lip_w, 0)
        # remove the kink where the back depth meets the lip thickness
        k = 41
        Ds = np.convolve(np.pad(D, k // 2, mode="edge"), np.ones(k) / k, mode="valid")
        if self.lip is not None:
            n_l = len(self.lip)
            b = np.clip((np.arange(len(D)) - (len(D) - n_l * 0.6)) / (n_l * 0.3), 0, 1)
            Ds = Ds * (1 - b) + D * b                         # keep the taper to the tip
        return s, Ds, nb


JOIN_T, JOIN_P = 4.0, 4.0     # band round: pairing smoothing scale (x join) and v-exponent


class Chart:
    """Cross-section coordinates shared by a breaking wave's internal marks.

    u in [0,1] runs along the outer curve (`top`: back tail -> back -> crest
    -> lip -> tip) by normalised arc length. v in [0,1] runs across the water
    from the outer curve (v=0) to the inner curve (v=1: lip underside ->
    cavity -> face -> trough -> front tail, traversed from the front tail to
    the tip). The inner curve is paired with the outer one piecewise by
    normalised arc length between anchor points, so the two stay aligned
    through the curl:

        tail end <-> tail end, back base <-> trough, crest <-> foot of the
        cavity arc, underside apex <-> its lip point, tip <-> tip

    The chart is a ruled surface with a small bulge,

        flow(u, v) = O(u) + v'(u, v) (I(u) - O(u)),
        v' = v + bulge sin(pi u) sin(pi v),

    monotone in v for bulge < 1/pi. Iso-v lines all meet at the lip tip
    (where O = I), so marks drawn along them converge into the lip.

    join > 0 (experimental, band round): the inner curve has a corner where
    the lip underside meets the cavity arc, and a ruled surface carries a
    share v of that corner into every iso-v line (stepped bands under the
    lip). With join = sigma (local units of inner arc length) the inner
    target is blended from a Gaussian-smoothed copy Is of the inner curve
    to the true one, I_eff = Is + v^4 (I - Is): mid bands curve smoothly,
    the innermost still meet the real surface (v = 1 is unchanged).
    """

    def __init__(self, outer, inner, a_out, a_in, bulge=0.1, base_cut=0.05, join=0.0):
        assert 0 <= bulge < 1 / np.pi
        self.bulge, self.base_cut, self.join = bulge, base_cut, join
        self.join_req = join
        O = np.asarray(outer, float)
        rin = np.asarray(inner, float)[::-1]                  # front tail -> tip
        oT, oB, oC, oJ, oP = a_out
        iT_, iB_, iE_, iQ_, iP_ = [len(rin) - 1 - i for i in a_in]
        so, si = G.arclen(O), G.arclen(rin)
        # The face is paired with the back *by height* from the trough up to
        # the foot of the cavity arc, so rulings cross the water roughly
        # level instead of running along the face; the tails likewise (they
        # descend away from the wave). Through the cavity and the lip the
        # pairing is by arc length (the underside is an offset of the lip).
        yE = rin[iE_, 1]
        hull = np.maximum.accumulate(O[oB:oC + 1, 1])
        oE = oB + int(np.clip(np.searchsorted(hull, yE), 1, oC - oB))
        segs = [(oT, oB, iT_, iB_, "height"), (oB, oE, iB_, iE_, "height"),
                (oE, oJ, iE_, iQ_, "arc"), (oJ, oP, iQ_, iP_, "arc")]
        I = np.empty_like(O)
        T = np.empty(len(O))                                  # inner arc length paired with each outer sample
        for oa, ob, ia, ib, mode in segs:
            to = self._param(O[oa:ob + 1], so[oa:ob + 1], mode)
            ti = self._param(rin[ia:ib + 1], si[ia:ib + 1], mode)
            tgt = np.interp(to, ti, si[ia:ib + 1])
            T[oa:ob + 1] = tgt
            I[oa:ob + 1] = np.stack([np.interp(tgt, si, rin[:, 0]), np.interp(tgt, si, rin[:, 1])], 1)
        if join > 0 and JOIN_T > 0:
            # smooth the pairing itself: inner arc length as a function of
            # outer arc length has a jump in slope at every anchor (the rate
            # at which rulings sweep the cavity arc and the underside
            # differs), which bends every iso-v line at that ruling. A
            # Gaussian of a monotone function stays monotone; it is applied
            # from the face anchor E to the tip and released at both ends,
            # so the face pairing (by height) and the tip are unchanged.
            st = JOIN_T * join
            n = max(int(so[-1] / (st / 8)), 16)
            sg = np.linspace(0, so[-1], n)
            Tg = np.interp(sg, so, T)
            ds = sg[1] - sg[0]
            k = np.arange(-int(3 * st / ds), int(3 * st / ds) + 1) * ds
            g = np.exp(-0.5 * (k / st) ** 2); g /= g.sum()
            Ts = np.interp(so, sg, np.convolve(np.pad(Tg, len(k) // 2, mode="edge"), g, mode="valid"))
            m = np.clip((so - so[oE]) / (2 * st) + 0.5, 0, 1) * np.clip((so[-1] - so) / (3 * st), 0, 1)
            T = T + (Ts - T) * m
            I = np.stack([np.interp(T, si, rin[:, 0]), np.interp(T, si, rin[:, 1])], 1)
        self.O, self.I = O, I
        self.Is = I
        if join > 0:
            # Gaussian smoothing of the inner curve by arc length (uniform
            # resampling, edge padding), released to the true curve over
            # the last 3 sigma before the tip so O = Is = I there.
            n = max(int(si[-1] / (join / 8)), 16)
            sg = np.linspace(0, si[-1], n)
            R = np.stack([np.interp(sg, si, rin[:, 0]), np.interp(sg, si, rin[:, 1])], 1)
            ds = sg[1] - sg[0]
            k = np.arange(-int(3 * join / ds), int(3 * join / ds) + 1) * ds
            g = np.exp(-0.5 * (k / join) ** 2); g /= g.sum()
            pad = len(k) // 2
            Rs = np.stack([np.convolve(np.pad(R[:, j], pad, mode="edge"), g, mode="valid") for j in range(2)], 1)
            Is = np.stack([np.interp(T, sg, Rs[:, 0]), np.interp(T, sg, Rs[:, 1])], 1)
            rel = np.clip((si[-1] - T) / (3 * join), 0, 1)[:, None]
            self.Is = I + (Is - I) * rel
        self.u = so / so[-1]
        self.d = np.hypot(*(I - O).T)                         # span of the ruling at u
        self.anchors_u = self.u[[oT, oB, oE, oJ, oP]]
        self.uC = float(self.u[oC])                           # crest
        self.T, self.Lin = T, float(si[-1])                   # inner arc length (from the front tail) per outer sample
        # valid domain: from just above the back base to the tip. The tails
        # are the sea surface on either side, near-horizontal and parallel to
        # the base ruling, so the chart is degenerate there; so is the very
        # base, where the face meets the trough level with the back's foot
        # (the flat-base geometry of ASSESSMENT F1). Marks fade in at u0.
        yo = np.maximum.accumulate(O[oB:oE + 1, 1])
        h0 = yo[0] + base_cut * (yo[-1] - yo[0])
        self.i0 = oB + int(np.searchsorted(yo, h0))
        self.u0 = float(self.u[self.i0])

    @staticmethod
    def _param(P, s, mode):
        """Monotone parameter in [0,1] along a segment: normalised arc length,
        or normalised height (monotone hull, blended with a little arc
        length so it is strictly increasing)."""
        ta = (s - s[0]) / max(s[-1] - s[0], 1e-12)
        if mode == "arc":
            return ta
        y = P[:, 1] if P[-1, 1] >= P[0, 1] else -P[:, 1]
        h = np.maximum.accumulate(y)
        th = (h - h[0]) / max(h[-1] - h[0], 1e-12)
        return 0.9 * th + 0.1 * ta

    def _vb(self, u, v):
        return v + self.bulge * np.sin(np.pi * u) * np.sin(np.pi * v)

    def _ieff(self, I, Is, v):
        if self.join <= 0:
            return I
        w = np.clip(np.asarray(v, float), 0, 1)[..., None] ** JOIN_P
        return Is + w * (I - Is)

    def at(self, idx, v):
        """Chart points at outer-sample indices idx (u = self.u[idx])."""
        idx = np.asarray(idx)
        v = np.asarray(v, float)
        vb = self._vb(self.u[idx], v)[..., None]
        I = self._ieff(self.I[idx], self.Is[idx], v)
        return self.O[idx] + vb * (I - self.O[idx])

    def flow(self, u, v):
        """Chart points at arbitrary (u, v) (broadcast)."""
        u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float))
        ip = lambda A: np.stack([np.interp(u, self.u, A[:, 0]), np.interp(u, self.u, A[:, 1])], -1)
        O, I = ip(self.O), self._ieff(ip(self.I), ip(self.Is), v)
        return O + self._vb(u, v)[..., None] * (I - O)

    def depth(self, idx, v):
        """Distance from (u[idx], v) to the nearer of the two surfaces,
        measured along the ruling."""
        vb = self._vb(self.u[idx], np.asarray(v, float))
        return self.d[idx] * np.minimum(vb, 1 - vb)

    def fold_report(self, nu=600, nv=48, dmin=0.01):
        """Sign of the Jacobian det[dF/du, dF/dv] on a grid. Cells where the
        ruling is shorter than dmin (at the tip, where the chart pinches to a
        point by design) and the tails (u < u0) are excluded."""
        u = np.linspace(0, 1, nu)
        v = np.linspace(0, 1, nv)
        U, V = np.meshgrid(u, v, indexing="ij")
        F = self.flow(U, V)
        Fu = np.gradient(F, u, axis=0)
        Fv = np.gradient(F, v, axis=1)
        J = Fu[..., 0] * Fv[..., 1] - Fu[..., 1] * Fv[..., 0]
        keep = (np.interp(u, self.u, self.d) >= dmin) & (u >= self.u0)
        Jk = J[keep]
        med = np.median(np.abs(Jk))
        sgn = np.sign(np.median(Jk))
        rel = Jk * sgn / max(med, 1e-12)
        return dict(finite=bool(np.isfinite(F).all() and np.isfinite(J).all()),
                    sign=int(sgn), negative=int((rel < 0).sum()), cells=int(rel.size),
                    min_rel=float(rel.min()))


DEFAULTS = dict(
    back_len=1.7, back_flat=0.45, shoulder=0.55, back_fold=0.012, back_tail=1.5,
    lift=0.5, lip_len=1.3, turn=4.2, ramp_eps=0.1, ramp_pow=3.0, lip_wobble=0.06,
    elbow=1.2, elbow_at=0.4,
    droop=0.2, reach=0.15, thick=0.24, thick_pow=1.0, join=0.16,
    cavity_r=0.08, face_lean=0.1, cavity_drop=0.45, overshoot=0.15, face_sweep=0.55, face_lift=0.03,
    front_len=1.2, front_tail=1.5, below=3.0, min_tip=0.4,
)


def params(**kw):
    d = dict(DEFAULTS)
    d.update(kw)
    return d


def sample_breaker(rng, energy=0.6, style=0.3, curl=0.5, crest=0.5, chaos=0.4):
    """Draw a coherent set of lip/face parameters. High-level controls map to
    correlated low-level ranges rather than independent dice rolls."""
    j = lambda a, b: rng.uniform(a, b)
    c = chaos
    p = params(
        back_len=j(1.1, 2.2) * (1.15 - 0.3 * energy),
        back_flat=j(0.3, 0.6),
        shoulder=j(0.35, 0.7),
        back_fold=j(0.004, 0.02) * (0.5 + c),
        lift=j(0.12, 0.5) * (0.7 + 0.6 * crest),
        lip_len=j(0.75, 1.1) * (0.75 + 0.5 * crest),
        turn=j(2.4, 3.0) + 1.4 * curl * j(0.6, 1.2) + 0.5 * style,
        ramp_pow=j(2.0, 3.6) + 1.5 * style,
        ramp_eps=j(0.05, 0.25),
        elbow=j(0.4, 1.8) * (1.2 - 0.6 * style),
        elbow_at=j(0.2, 0.4),
        lip_wobble=j(0.03, 0.12) * (0.4 + c) * (1.2 - style),
        droop=j(0.05, 0.3) * (1.1 - 0.6 * style),
        reach=j(-0.05, 0.3),
        thick=j(0.18, 0.3),
        thick_pow=j(0.45, 0.9),
        join=j(0.14, 0.26),
        cavity_r=j(0.07, 0.2),
        face_lean=j(-0.25, 0.35),
        cavity_drop=j(0.3, 0.6),
        overshoot=j(0.0, 0.35),
        face_sweep=j(0.35, 0.75),
        face_lift=j(-0.02, 0.1),
        min_tip=j(0.22, 0.48) + 0.1 * style,
        tip_x=j(0.5, 0.85) * (0.8 + 0.5 * crest) * (1.15 - 0.3 * curl),
    )
    return p


def sample_swell(rng, energy=0.3):
    j = lambda a, b: rng.uniform(a, b)
    return params(lip_len=0, back_len=j(1.2, 2.6), front_len=j(1.0, 2.2),
                  lift=j(-0.15, 0.25), shoulder=j(0.3, 0.7), back_flat=j(0.3, 0.6),
                  back_fold=j(0.004, 0.015))


def sample_hero(rng, energy=0.7, style=0.3, curl=0.5, crest=0.7, chaos=0.4):
    """The dominant wave of a monumental composition: a guaranteed dramatic
    overhang, thick lip, concave back and deep hollow."""
    p = sample_breaker(rng, energy, style, curl, crest, chaos)
    j = lambda a, b: rng.uniform(a, b)
    p.update(
        back_len=j(1.0, 1.5), back_flat=j(0.5, 0.75), shoulder=j(0.5, 0.8),
        lip_len=j(0.9, 1.25) * (0.85 + 0.3 * crest), turn=j(2.9, 3.4) + 0.6 * curl + 0.3 * style,
        lift=j(0.3, 0.6), thick=j(0.26, 0.34), elbow=j(0.15, 0.7), elbow_at=j(0.25, 0.45),
        ramp_pow=j(3.0, 5.0), ramp_eps=j(0.05, 0.2),
        droop=j(0.05, 0.18), min_tip=j(0.3, 0.48), overshoot=j(0.05, 0.3),
        cavity_drop=j(0.35, 0.6), face_sweep=j(0.45, 0.75),
        tip_x=j(0.5, 0.8) * (0.85 + 0.3 * crest) * (1.1 - 0.25 * curl),
        face_lean=j(-0.35, 0.05),
    )
    return p
