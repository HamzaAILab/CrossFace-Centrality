"""Offline smoke and regression tests. Run directly or with pytest."""

import itertools
import tempfile
from pathlib import Path

import networkx as nx
import numpy as np

from src.dataset import config, synthetic, toy
from src.evaluate import agreement, evaluate, read
from src.model import (
    METHODS,
    centrality,
    closure,
    context,
    cross_face,
    derive,
    extract,
    intent_audit,
    lattice,
    table4,
)
from src.spread import spreading
from src.train import execute


def test_examples():
    g = toy()
    assert context(g).sum() == 51
    f = extract(g, "fca")
    assert list(map(len, f)) == [4, 4, 1] and f == extract(g)
    assert f[2] == {frozenset([7, 13])}
    np.testing.assert_array_equal(
        cross_face(g, f)[0], [0.5] * 5 + [0.75, 0.25, 0.25, 0.75, 0.25, 0.25, 0.25, 0]
    )
    h = toy(5)
    assert extract(h) == extract(h, "fca")
    t = table4(h, config())
    for i in range(10):
        cls = 2 if i + 1 in (5, 6) else (0 if i + 1 in (1, 3, 7, 9) else 1)
        for m, d, values in [
            ("Degree", 2, [0.33] * 3),
            ("Eigenvector", 2, [0.32] * 3),
            ("Closeness", 1, [42.9, 34.6, 52.9]),
            ("Betweenness", 3, [0.167, 0.009, 0.565]),
            ("CF", 3, [0.225, 0.25, 0.3]),
        ]:
            assert round(t[m][i], d) == values[cls]


def test_fca():
    for g in nx.graph_atlas_g():
        if not 1 <= len(g) <= 5:
            continue
        mat = context(g)
        assert extract(g) == extract(g, "fca")
        score = cross_face(g, extract(g))[0]
        assert np.all((score >= 0) & (score <= 2))
        closed = set()
        for mask in range(1 << len(g)):
            q = frozenset(i for i in g if mask >> i & 1)
            if closure(mat, q) == q:
                closed.add((q, derive(mat, q)))
        assert closed == set(lattice(g))
        assert intent_audit(g) == (extract(g), len(closed))


def test_metrics():
    for y, val in [([1, 2, 3], 1), ([3, 2, 1], -1), ([1, 1, 1], 0), ([1, 1, 2], 2 / 3)]:
        assert agreement([1, 2, 3], y)["tau"] == val
    rng = np.random.default_rng(42)
    for _ in range(30):
        x, y = rng.integers(0, 5, (2, 25))
        signs = [
            np.sign((x[i] - x[j]) * (y[i] - y[j]))
            for i, j in itertools.combinations(range(25), 2)
        ]
        r = agreement(x, y)
        assert (r["concordant"], r["discordant"]) == (signs.count(1), signs.count(-1))


def test_synthetic_shapes():
    cfg = config()
    for spec in cfg["datasets"].values():
        n, m = spec["published"][:2]
        g = synthetic(n, m)
        assert g.number_of_edges() == m and context(g).shape == (n, n)
        assert centrality(g, "CF", cfg).shape == (n,)


def test_smoke():
    cfg = dict(
        config(),
        trials=12,
        workers=2,
        beta_percent=[0, 5, 100],
        block=4,
        warmup=0,
        repeats=1,
    )
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp)
        for mode in ("si", "sir"):
            g = synthetic(28, 54)
            cfg["simulation"] = mode
            a = spreading(g, "sample", cfg, p)
            assert a.shape == (3, 28, 2) and np.all(a[0, :, 0] == 1)
            expected = [
                len(nx.single_source_shortest_path_length(g, i, cutoff=10))
                for i in sorted(g)
            ]
            np.testing.assert_array_equal(a[2, :, 0], expected)
            np.testing.assert_array_equal(a, spreading(g, "sample", cfg, p))
            np.testing.assert_array_equal(
                a, spreading(g, "sample", dict(cfg, workers=1, block=9), p / "new")
            )
            for method in METHODS:
                v = centrality(g, method, cfg)
                assert v.shape == (28,) and np.isfinite(v).all()
        execute(cfg, p, ["Toy1", "Toy5"])
        evaluate(p)
        assert len(read(p / "figure3.csv")) == 42
        assert len(read(p / "table3.csv")) == 14
        for i in range(1, 6):
            assert (p / f"figure{i}.png").stat().st_size > 1000


if __name__ == "__main__":
    import pytest

    raise SystemExit(pytest.main([__file__, "-q"]))
