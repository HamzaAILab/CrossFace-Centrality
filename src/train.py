"""Execute deterministic centralities and checkpointed stochastic experiments."""

import argparse
import csv
import json
import logging
import os
import platform
import sys
from importlib.metadata import version
from pathlib import Path
from time import perf_counter

import yaml

from .dataset import ROOT, config, load, statistics, toy
from .model import METHODS, centrality, cross_face, extract
from .spread import spreading


def write(path, rows):
    rows = list(rows)
    with path.open("w", newline="", encoding="utf8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def benchmark(g, cfg, folder):
    scores = {}
    times = []
    for method in METHODS:
        logging.info("%s: %s", folder.name, method)
        for rep in range(-cfg["warmup"], cfg["repeats"]):
            start = perf_counter()
            if method == "CF":
                families = extract(g, cfg["backend"])
                split = perf_counter()
                score, cliques, bridges = cross_face(g, families)
            else:
                split = start
                score = centrality(g, method, cfg)
            stop = perf_counter()
            if rep >= 0:
                times.append(
                    dict(
                        method=method,
                        rep=rep + 1,
                        seconds=stop - start,
                        per_node=(stop - start) / len(g),
                        extraction=split - start,
                        scoring=stop - split,
                    )
                )
        scores[method] = score
    write(folder / "timings.csv", times)
    write(
        folder / "scores.csv",
        (
            dict(
                node=v,
                cliques=cliques[i],
                bridges=bridges[i],
                **{m: vals[i] for m, vals in scores.items()},
            )
            for i, v in enumerate(sorted(g))
        ),
    )
    return dict(zip(("cliques", "bridges", "rejected"), map(len, families)))


def execute(cfg, root, names, stage="all"):
    if cfg["warmup"] < 0 or cfg["repeats"] < 1 or cfg["steps"] < 0 or cfg["block"] < 1:
        raise ValueError("Invalid benchmark or simulation settings")
    root.mkdir(parents=True, exist_ok=True)
    (root / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    cpu = platform.processor() or platform.machine()
    if Path("/proc/cpuinfo").exists():
        cpu = next(
            (
                line.split(":", 1)[1].strip()
                for line in Path("/proc/cpuinfo").read_text().splitlines()
                if line.startswith("model name")
            ),
            cpu,
        )
    env = dict(
        system=platform.platform(),
        cpu=cpu,
        logical_cpus=os.cpu_count(),
        python=sys.version,
        libraries={
            p: version(p)
            for p in ("numpy", "scipy", "networkx", "numba", "concepts", "matplotlib")
        },
    )
    (root / "environment.json").write_text(json.dumps(env, indent=2))
    for name in names:
        g = (
            toy(int(name[-1]))
            if name in ("Toy1", "Toy5")
            else load(cfg["datasets"][name])
        )
        folder = root / name
        folder.mkdir(exist_ok=True)
        if stage in ("all", "scores"):
            info = dict(g.graph, **statistics(g), **benchmark(g, cfg, folder))
            (folder / "graph.json").write_text(json.dumps(info, indent=2))
        if stage in ("all", "spread"):
            values = spreading(g, name, cfg, folder)
            write(
                folder / "spread.csv",
                (
                    dict(
                        beta=b / 100, node=v, reach=values[k, i, 0], se=values[k, i, 1]
                    )
                    for k, b in enumerate(cfg["beta_percent"])
                    for i, v in enumerate(sorted(g))
                ),
            )


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=ROOT / "config.yaml")
    parser.add_argument("--out", type=Path, default=Path("results"))
    parser.add_argument("--stage", choices=["all", "scores", "spread"], default="all")
    parser.add_argument("--networks", nargs="+")
    parser.add_argument("--trials", type=int)
    parser.add_argument("--simulation", choices=["si", "sir"])
    args = parser.parse_args()
    cfg = config(args.config)
    for key in ("trials", "simulation"):
        if getattr(args, key) is not None:
            cfg[key] = getattr(args, key)
    execute(cfg, args.out, args.networks or list(cfg["datasets"]), args.stage)
