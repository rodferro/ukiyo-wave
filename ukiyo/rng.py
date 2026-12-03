"""Deterministic randomness: every element draws from its own keyed stream so
that changing one part of a composition never reshuffles the rest."""
import zlib
import numpy as np


def stream(seed, *key):
    h = [zlib.crc32(str(k).encode()) for k in key]
    return np.random.default_rng(np.random.SeedSequence([int(seed) & 0xFFFFFFFF] + h))


class Noise1D:
    """Band-limited 1D noise as a sum of random sinusoids (1/f^beta spectrum).
    Evaluated analytically, so it is independent of sampling density."""

    def __init__(self, rng, octaves=6, base=1.0, beta=1.2, amp=1.0):
        f = base * (2.0 ** np.arange(octaves)) * rng.uniform(0.8, 1.25, octaves)
        a = f ** (-beta)
        a = amp * a / a.sum()
        self.f, self.a = f, a
        self.ph = rng.uniform(0, 2 * np.pi, octaves)

    def __call__(self, t):
        t = np.asarray(t, float)[..., None]
        return (self.a * np.sin(2 * np.pi * self.f * t + self.ph)).sum(-1)
