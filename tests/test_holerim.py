"""hole_edge (docs/ASSESSMENT.md §16): a reopened foam hole is inked along
its lower edge only, tapering to nothing at both ends, instead of a closed
rim. The holes themselves (foam rings) are unchanged; no draws.

Run from the repository root:  python -m pytest -q tests
"""
import pytest
import shapely
from shapely.geometry import Polygon

from ukiyo import compose
from ukiyo.carve import _lower_edge_ink
from digest import op_digest


def build(seed, aspect, **kw):
    return compose.build(dict(composition="monumental", seed=seed, aspect=aspect, **kw))


@pytest.mark.parametrize("seed,aspect", [(5, 1.6), (9, 1.0), (7, 2 / 3)])
def test_hole_edge_changes_only_foam_ink(seed, aspect):
    """Only foam key (ink) ops change; foam fills, holes included, and
    every other op are identical."""
    a, b = build(seed, aspect, hole_edge=0), build(seed, aspect, hole_edge=1)
    ink = lambda o: o["tag"] == "foamkey"
    assert [op_digest(o) for o in a.ops if not ink(o)] == [op_digest(o) for o in b.ops if not ink(o)]


def test_curated_01_hole_has_no_closed_rim():
    """Curated 01 (monumental s5): its reopened hero hole keeps its shape,
    and ink lies along under half of its outline (the lower edge)."""
    for g, lo, hi in ((0, 0.9, 1.01), (1, 0.05, 0.6)):
        sc = build(5, 1.6, hole_edge=g)
        rim = 0.0017
        i, o = next((i, o) for i, o in enumerate(sc.ops) if o["k"] == "multi" and o["tag"] == "foam"
                    and any(0.48 < Polygon(r).centroid.x < 0.55 and 0.68 < Polygon(r).centroid.y < 0.74 for r in o["polys"][1:]))
        h = next(Polygon(r) for r in o["polys"][1:] if 0.48 < Polygon(r).centroid.x < 0.55)
        ink = shapely.unary_union([Polygon(q["polys"][0], q["polys"][1:]).buffer(0) for q in sc.ops[max(0, i - 6):i]
                                   if q["k"] == "multi" and q["tag"] == "foamkey" and q["depth"] == o["depth"]])
        b = h.buffer(-0.4 * rim).exterior
        f = sum(ink.contains(b.interpolate(t / 200, normalized=True)) for t in range(200)) / 200
        assert lo <= f < hi


def test_lower_edge_ink_tapers_and_lies_inside():
    h = Polygon([(0, 0), (4, -1), (8, 0), (6, 3), (2, 3)])
    e = _lower_edge_ink(h, 0.2)
    assert e is not None and h.buffer(1e-9).contains(e)
    assert e.bounds[3] < 1.5                          # along the lower edge, not the top
    for x in (0.05, 7.95):                            # thin at both ends
        assert e.intersection(shapely.box(x - 0.05, -2, x + 0.05, 4)).area < 0.004


def test_off_by_default_before_promotion():
    assert compose.resolve(dict(composition="monumental", water="v1")).get("hole_edge", 0) == 0
