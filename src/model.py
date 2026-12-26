"""Cross-Face and six comparisons, Ibrahim et al. (2020), §§II–IV."""

import collections
import collections.abc

import networkx as nx
import numpy as np

METHODS = (
    "CF",
    "Degree",
    "Betweenness",
    "Closeness",
    "Eigenvector",
    "K-shell",
    "Heatmap",
)


def context(g):
    """Eq. 8, diagonal added only here."""
    mat = nx.to_numpy_array(g, nodelist=sorted(g), dtype=bool, weight=None)
    np.fill_diagonal(mat, True)
    return mat


def derive(mat, subset):
    """Definitions 4–5. For opposite derivation pass the transpose."""
    return frozenset(np.flatnonzero(mat[list(subset)].all(axis=0)).tolist())


def closure(mat, subset):
    """Double derivation for the closure condition in Eqs. 9–10."""
    return derive(mat.T, derive(mat, subset))


def lattice(g):
    """Eqs. 1–3. Retain asymmetric concepts when determining covers."""
    # Concepts 0.7.11 imports a name moved to collections.abc in Python 3.10.
    legacy = not hasattr(collections, "MutableSet")
    if legacy:
        collections.MutableSet = collections.abc.MutableSet
    try:
        from concepts import Context
    finally:
        if legacy:
            del collections.MutableSet
    nodes = sorted(g)
    obj = {f"g{i}": u for i, u in enumerate(nodes)}
    prop = {f"m{i}": u for i, u in enumerate(nodes)}
    ctx = Context(list(obj), list(prop), context(g).tolist())

    def concept(c):
        return (
            frozenset(obj[x] for x in c.extent),
            frozenset(prop[x] for x in c.intent),
        )

    return {concept(c): [concept(d) for d in c.upper_neighbors] for c in ctx.lattice}


def extract(g, backend="fast"):
    """Propositions 1–2 and Eqs. 10–12. Return cliques, face bridges and rejected pairs."""
    cliques, bridges, rejected = set(), set(), set()
    if backend == "fca":
        for (extent, intent), covers in lattice(g).items():
            if extent != intent:
                continue
            if len(intent) > 2:
                cliques.add(intent)
            elif len(intent) == 2:
                common = intent
                for _, upper in covers:
                    common = common & (intent - upper)
                if (not common) != (len(covers) == 2):
                    raise AssertionError("Face and cover tests diverged")
                (bridges if len(covers) == 2 else rejected).add(intent)
    elif backend == "fast":
        for q in nx.find_cliques(g):
            if len(q) > 2:
                cliques.add(frozenset(q))
            elif len(q) == 2:
                valid = all(g.degree(u) > 1 for u in q)
                (bridges if valid else rejected).add(frozenset(q))
    else:
        raise ValueError(backend)
    return cliques, bridges, rejected


def cross_face(g, families):
    """Eq. 13, Algorithm 1 aggregated by membership. Missing terms contribute zero."""
    nodes = sorted(g)
    counts = []
    for family in families[:2]:
        hits = collections.Counter(v for group in family for v in group)
        counts.append(np.array([hits[v] for v in nodes], dtype=np.int64))
    a, b = map(len, families[:2])
    # Common denominator preserves mathematical ties across different hit counts.
    score = (counts[0] * max(b, 1) + counts[1] * max(a, 1)) / (max(a, 1) * max(b, 1))
    return score, *counts


def centrality(g, method, cfg):
    """Eqs. 4–7, 13–14. Return one score per sorted external ID."""
    nodes = sorted(g)
    n = len(g)
    if method == "CF":
        return cross_face(g, extract(g, cfg["backend"]))[0]
    if method == "Degree":
        values = dict(g.degree)
    elif method == "K-shell":
        values = nx.core_number(g)
    elif method == "Betweenness":
        values = {
            v: 2 * x for v, x in nx.betweenness_centrality(g, normalized=False).items()
        }
    elif method == "Eigenvector":
        values = nx.eigenvector_centrality(g, tol=cfg["tol"], max_iter=cfg["max_iter"])
    elif method in ("Closeness", "Heatmap"):
        far = {}
        reach = {}
        for v, d in nx.all_pairs_shortest_path_length(g):
            far[v] = sum(d.values())
            reach[v] = len(d) - 1
        if method == "Closeness":
            connected = nx.is_connected(g)
            values = {
                v: (1 if connected else reach[v] ** 2 / (n - 1)) / far[v]
                if far[v]
                else 0
                for v in nodes
            }
        else:
            values = {
                v: (far[v] * g.degree(v) - sum(far[w] for w in g[v])) / g.degree(v)
                if g.degree(v)
                else 0
                for v in nodes
            }
    else:
        raise ValueError(method)
    return np.array([values[v] for v in nodes], dtype=float)


def table4(g, cfg):
    """Table 4 display convention, separate from the raw scores."""
    n = len(g)
    scales = {
        "Degree": 1 / (n - 1),
        "Closeness": 100 * (n - 1),
        "Betweenness": 1 / ((n - 1) * (n - 2)),
        "Eigenvector": 1,
        "CF": 0.5,
    }
    return {m: centrality(g, m, cfg) * scale for m, scale in scales.items()}


def intent_audit(g):
    """Independent FCA enumeration via intersections of all subsets of context rows.

    Represent intents as integers. A closed intent is symmetric if its derivation
    equals itself. For pairs compute covers among proper closed subsets (Eqs. 2–3).
    """
    nodes = sorted(g)
    rows = [
        int.from_bytes(row, "little")
        for row in np.packbits(context(g), axis=1, bitorder="little")
    ]
    full = (1 << len(nodes)) - 1
    intents = {full}
    for row in set(rows):
        intents.update({row & q for q in intents})
    cliques, bridges, rejected = set(), set(), set()
    for q in intents:
        if q.bit_count() < 2:
            continue
        extent = full
        indices = []
        mask = q
        while mask:
            bit = mask & -mask
            i = bit.bit_length() - 1
            extent &= rows[i]
            if extent & q != q:
                break
            indices.append(i)
            mask ^= bit
        if extent != q:
            continue
        members = frozenset(nodes[i] for i in indices)
        if len(members) > 2:
            cliques.add(members)
        elif all(1 << i in intents for i in indices):
            bridges.add(members)
        else:
            rejected.add(members)
    return (cliques, bridges, rejected), len(intents)
