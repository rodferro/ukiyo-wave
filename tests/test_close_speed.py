"""close-speed (2026-12-22): the layout=close fit got faster through exact
memos only, so its output must not change.

- replay_wave: a memo hit is the same wave, and leaves the generator in the
  same state, as constructing it;
- _mass_only emission: the body + foam mass the fit reads is byte-identical
  to a full emission's;
- close scenes match digests recorded on main (ddece69) before the change.
"""
import copy
import json
import os

import numpy as np
import pytest

from ukiyo import compose, layouts as L, rng as R, wave as W, waveart as WA
from ukiyo.scene import Scene
from digest import scene_digest

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = json.load(open(os.path.join(HERE, "fixtures", "close_digests.json")))


def test_replay_wave_hit_is_identical():
    bp = W.sample_hero(R.stream(3, "x"), energy=0.6, style=0.3, curl=0.5, crest=0.6, chaos=0.4)
    bp["tail_drop"] = 0.5
    r0 = R.stream(3, "mon", "geometry")
    ref_rng = copy.deepcopy(r0)
    ref = W.Wave(ref_rng, dict(bp))
    with W.memo():
        a_rng, b_rng = copy.deepcopy(r0), copy.deepcopy(r0)
        a = W.replay_wave(a_rng, dict(bp))          # miss: constructed
        b = W.replay_wave(b_rng, dict(bp))          # hit: copied
    for w, g in ((a, a_rng), (b, b_rng)):
        assert g.bit_generator.state == ref_rng.bit_generator.state
        for attr in ("body", "lip", "top", "inner", "face"):
            assert np.array_equal(getattr(w, attr), getattr(ref, attr)), attr
        assert w.p == ref.p and w.rng is g
    assert b is not a and b.body is not a.body      # a copy, not the same object
    assert W._MEMO is None                          # closed after the build


def test_mass_only_emission_matches_full(monkeypatch):
    real = WA.emit_wave
    seen = []

    def emit(sc, wv, pl, st, rng, tagz=0.0):
        if st.get("_mass_only"):
            full, mo = Scene(sc.aspect, sc.palette), Scene(sc.aspect, sc.palette)
            real(full, copy.deepcopy(wv), pl, {k: v for k, v in st.items() if k != "_mass_only"},
                 copy.deepcopy(rng), tagz)
            real(mo, copy.deepcopy(wv), pl, st, copy.deepcopy(rng), tagz)
            seen.append(L._mass(full).wkb == L._mass(mo).wkb)
        return real(sc, wv, pl, st, rng, tagz)
    monkeypatch.setattr(L.WA, "emit_wave", emit)
    compose.build(dict(composition="monumental", seed=1, aspect=1.6, layout="close"))
    assert seen and all(seen)


@pytest.mark.parametrize("key", sorted(FIX["cases"]))
def test_close_digests_unchanged(key):
    lay, seed, aspect = key.split(":")
    sc = compose.build(dict(composition="monumental", seed=int(seed), aspect=float(aspect), layout=lay))
    assert scene_digest(sc) == FIX["cases"][key]
