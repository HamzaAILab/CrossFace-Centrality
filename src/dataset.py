"""Published networks, simple undirected projection and deterministic fixtures."""

import hashlib
from io import BytesIO
from itertools import combinations
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

import networkx as nx
import numpy as np
import yaml

ROOT = Path(__file__).resolve().parents[1]


def config(path=ROOT / "config.yaml"):
    return yaml.safe_load(Path(path).read_text(encoding="utf8"))


def fetch(spec):
    """Extract only the named member from the verified public archive."""
    with urlopen(
        Request(spec["url"], headers={"User-Agent": "CrossFace-Research/1.0"}),
        timeout=90,
    ) as response:
        raw = response.read()
    if hashlib.sha256(raw).hexdigest() != spec["sha256"]:
        raise ValueError(
            "Archive changed. Verify source and SHA256 before updating config."
        )
    path = ROOT / "data" / spec["file"]
    path.parent.mkdir(exist_ok=True)
    with ZipFile(BytesIO(raw)) as archive:
        path.write_bytes(archive.read(spec["file"]))


def load(spec):
    path = ROOT / "data" / spec["file"]
    graph = nx.Graph()
    directed = False
    if path.suffix == ".gml":
        raw = nx.read_gml(path, label=None)
        directed = raw.is_directed()
        graph.add_nodes_from(raw.nodes(data=True))
        edges = list(raw.edges())
    else:
        rows = [
            s.split()
            for s in path.read_text().splitlines()
            if s.strip() and not s.lstrip().startswith(("#", "%"))
        ]
        if path.suffix == ".mtx":
            n, cols, count = map(int, rows.pop(0))
            if cols != n or count != len(rows):
                raise ValueError("Invalid coordinate matrix")
            graph.add_nodes_from(range(1, n + 1))
        if path.suffix == ".net":
            n = int(rows[0][1])
            graph.add_nodes_from(range(1, n + 1))
            start = next(i for i, r in enumerate(rows) if r[0].lower() == "*edges")
            rows = rows[start + 1 :]
        if "nodes" in spec:
            graph.add_nodes_from(
                map(int, (ROOT / "data" / spec["nodes"]).read_text().split())
            )
        edges = [(int(r[0]), int(r[1])) for r in rows]
    loops = sum(a == b for a, b in edges)
    graph.add_edges_from((a, b) for a, b in edges if a != b)
    graph.graph.update(
        file_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        input_directed=directed,
        ignored_weights=True,
        loops=loops,
        duplicates=len(edges) - loops - graph.number_of_edges(),
    )
    actual = [len(graph), graph.number_of_edges()]
    if actual != spec["published"][:2]:
        raise ValueError(f"{path.name}: got {actual}, expected {spec['published'][:2]}")
    return graph


def toy(fig=1):
    graph = nx.Graph()
    if fig == 1:
        groups = [(1, 2, 5), (1, 4, 5), (6, 7, 8), (9, 10, 11, 12)]
        extra = [(2, 3), (3, 6), (4, 9), (6, 9), (7, 13)]
    elif fig == 5:
        groups = [(1, 2, 4), (2, 3, 4), (7, 8, 10), (8, 9, 10)]
        extra = [(1, 5), (3, 5), (5, 6), (6, 7), (6, 9)]
    else:
        raise ValueError(fig)
    for group in groups:
        graph.add_edges_from(combinations(group, 2))
    graph.add_edges_from(extra)
    return graph


def synthetic(n, m, seed=42):
    if not 0 <= m <= n * (n - 1) // 2:
        raise ValueError("Invalid edge count")
    return nx.gnm_random_graph(n, m, seed=seed)


def statistics(g):
    components = sorted(nx.connected_components(g), key=len, reverse=True)
    distances = [sum(d.values()) for _, d in nx.all_pairs_shortest_path_length(g)]
    pairs = sum(len(c) * (len(c) - 1) for c in components)
    local = nx.clustering(g)
    eligible = [v for i, v in local.items() if g.degree(i) > 1]
    return dict(
        n=len(g),
        m=g.number_of_edges(),
        degree=2 * g.number_of_edges() / len(g),
        clustering=np.mean(list(local.values())),
        clustering_eligible=np.mean(eligible) if eligible else 0,
        distance=sum(distances) / max(1, pairs),
        density=nx.density(g),
        largest_distance=nx.average_shortest_path_length(
            g.subgraph(components[0]).copy()
        ),
        components=len(components),
        largest=len(components[0]),
    )


if __name__ == "__main__":
    for name, spec in config()["datasets"].items():
        fetch(spec)
        print(name, load(spec).graph)
