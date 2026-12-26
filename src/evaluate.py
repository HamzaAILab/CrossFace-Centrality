"""Recreate figures and tables from measured outputs. See §IV and Eqs. 15–16."""

import argparse
import csv
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import kendalltau

from .dataset import ROOT, config, toy
from .model import METHODS, context, extract, lattice, table4
from .train import write

ORDER = [
    "CF",
    "Closeness",
    "Betweenness",
    "Degree",
    "K-shell",
    "Eigenvector",
    "Heatmap",
]
COLORS = dict(
    zip(
        ORDER,
        ["#164bd4", "#d52c35", "#af259d", "#202935", "#00a5b4", "#158240", "#c39200"],
    )
)


def read(path):
    with path.open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def agreement(x, y):
    """Eq. 15. Recover the signed pair count from tau-b and exact tie counts."""
    x, y = np.asarray(x), np.asarray(y)
    if x.shape != y.shape or x.ndim != 1 or not np.isfinite([x, y]).all():
        raise ValueError("Expected two aligned, finite vectors")

    def ties(a):
        counts = np.unique(a, return_counts=True, axis=0)[1]
        return int(sum(counts * (counts - 1) // 2))

    total = len(x) * (len(x) - 1) // 2
    tx, ty = ties(x), ties(y)
    comparable = total - tx - ty + ties(np.column_stack((x, y)))
    tb = kendalltau(x, y).statistic if comparable else float("nan")
    diff = round(tb * ((total - tx) * (total - ty)) ** 0.5) if comparable else 0
    return dict(
        tau=diff / total if total else float("nan"),
        tau_b=tb,
        concordant=(comparable + diff) // 2,
        discordant=(comparable - diff) // 2,
        tied=total - comparable,
        bound=1 - tx / total if total else float("nan"),
    )


def evaluate(root):
    cfg = config(root / "config.yaml")
    targets = {
        (r["dataset"], r["method"]): [int(x) for x in list(r.values())[2:]]
        for r in read(ROOT / "reference/table3.csv")
    }
    names = [
        s
        for s in [*cfg["datasets"], "Toy1", "Toy5"]
        if (root / s / "scores.csv").exists()
    ]
    if not names:
        raise FileNotFoundError("Run src.train first")
    ranks, metrics, times, stats = [], [], [], []
    if len(names) > 4:
        raise ValueError(
            "Use separate output directories for examples and experimental graphs"
        )
    for name in names:
        folder = root / name
        info = json.loads((folder / "graph.json").read_text())
        for key, expected in zip(
            ["n", "m", "degree", "clustering", "distance", "density"],
            cfg["datasets"].get(name, {}).get("published", [None] * 6),
        ):
            stats.append(
                dict(dataset=name, quantity=key, measured=info[key], published=expected)
            )
        data = read(folder / "scores.csv")
        ids = np.array([int(r["node"]) for r in data])
        runs = read(folder / "timings.csv")
        spread = {
            (float(r["beta"]), int(r["node"])): float(r["reach"])
            for r in read(folder / "spread.csv")
        }
        for m in METHODS:
            x = np.array([float(r[m]) for r in data])
            if m == "Heatmap" and cfg["heatmap_ascending"]:
                x = -x
            idx = np.argsort(-x, kind="stable")[:5]
            actual = ids[idx].tolist()
            published = targets.get((name, m), [])
            ties = ids[x == x[idx[-1]]].tolist()
            ranks.append(
                dict(
                    dataset=name,
                    method=m,
                    computed=str(actual),
                    published=str(published),
                    overlap=len(set(actual) & set(published)),
                    same_rank=sum(a == b for a, b in zip(actual, published)),
                    cutoff_ties=str(ties),
                )
            )
            for b in cfg["beta_percent"]:
                y = [spread[b / 100, v] for v in ids]
                result = agreement(x, y)
                metrics.append(
                    dict(
                        dataset=name,
                        method=m,
                        beta=b / 100,
                        **result,
                        reverse_tau=-result["tau"] if m == "Heatmap" else "",
                    )
                )
            rows = [r for r in runs if r["method"] == m]
            secs = np.array([float(r["seconds"]) for r in rows])
            times.append(
                dict(
                    dataset=name,
                    method=m,
                    seconds=secs.mean(),
                    sd=secs.std(),
                    xi=secs.mean() / len(ids),
                    scoring=np.mean([float(r["scoring"]) for r in rows]),
                )
            )
    for file, rows in [
        ("table2", stats),
        ("table3", ranks),
        ("figure3", metrics),
        ("figure4", times),
    ]:
        write(root / (file + ".csv"), rows)
    plots(root, names, metrics, times, cfg)
    examples(root, cfg)


def plots(root, names, metrics, times, cfg):
    for number in [3, 4]:
        fig, axes = plt.subplots(
            (len(names) + 1) // 2, 2, figsize=(12, 8), squeeze=False
        )
        for ax in axes.flat[len(names) :]:
            ax.set_visible(False)
        for ax, name in zip(axes.flat, names):
            ax.set_title(name, loc="left", weight="bold")
            ax.grid(axis="y", alpha=0.23)
            ax.set_axisbelow(True)
            ax.spines[["top", "right"]].set_visible(False)
            if number == 3:
                for m in ORDER:
                    points = [
                        r for r in metrics if r["dataset"] == name and r["method"] == m
                    ]
                    ax.plot(
                        [r["beta"] for r in points],
                        [r["tau"] for r in points],
                        color=COLORS[m],
                        label=m,
                        linewidth=2.6 if m == "CF" else 1.5,
                        ls={"CF": "-.", "Closeness": "--"}.get(m, "-"),
                        marker=".",
                    )
                ax.set(xlabel="Spreading probability β", ylabel="Kendall τ-a")
            else:
                vals = {r["method"]: r["xi"] for r in times if r["dataset"] == name}
                ax.bar(
                    ORDER, [vals[m] for m in ORDER], color=[COLORS[m] for m in ORDER]
                )
                ax.tick_params(axis="x", labelrotation=24, labelsize=8)
                ax.set(yscale="log", ylabel="Seconds per node · log scale")
        if number == 3:
            fig.legend(
                *axes.flat[0].get_legend_handles_labels(),
                loc="lower center",
                ncol=7,
                frameon=False,
            )
            title = f"Spreading agreement  |  {cfg['simulation'].upper()}, t = {cfg['steps']}, {cfg['trials']} trials per seed"
        else:
            title = "Mean runtime per node  |  complete centrality calculation"
        fig.suptitle(title, fontsize=17, weight="bold")
        fig.tight_layout(rect=[0, 0.06, 1, 0.97], pad=2)
        fig.savefig(root / f"figure{number}.png", dpi=160)
        plt.close(fig)


def examples(root, cfg):
    """Tables 1 and 4, graph and lattice examples from Figures 1, 2 and 5."""
    import networkx as nx

    g = toy()
    write(
        root / "table1.csv",
        (
            dict(node=i, **{str(j): int(a) for j, a in enumerate(row, 1)})
            for i, row in enumerate(context(g), 1)
        ),
    )
    values = table4(toy(5), cfg)
    write(
        root / "table4.csv",
        (dict(node=i + 1, **{m: v[i] for m, v in values.items()}) for i in range(10)),
    )
    pos = {
        1: (0, 1),
        2: (1, 2),
        3: (2, 1),
        4: (1, 0),
        5: (1, 1),
        6: (4, 1),
        7: (5, 2),
        8: (5, 0),
        9: (3, -0.3),
        10: (2, -1.2),
        11: (3, -2),
        12: (4, -1.2),
        13: (6, 1.5),
    }
    other = {
        1: (5, 1),
        2: (6, 1),
        3: (5, 0),
        4: (6, 0),
        5: (4, 0.5),
        6: (2, 0.5),
        7: (1, 1),
        8: (0, 1),
        9: (1, 0),
        10: (0, 0),
    }
    for num, h, p in [(1, g, pos), (2, g, pos), (5, toy(5), other)]:
        fig, ax = plt.subplots(figsize=(10, 5))
        _, bridges, rejected = extract(h)
        edges = [
            "#09828d"
            if frozenset(e) in bridges
            else "#bababa"
            if frozenset(e) in rejected
            else "#d6971e"
            for e in h.edges()
        ]
        nx.draw_networkx(
            h,
            p,
            ax=ax,
            node_color="#edf3fc",
            edgecolors="#254675",
            node_size=750,
            edge_color=edges if num == 2 else "#526882",
            width=2,
        )
        ax.set_axis_off()
        if num == 2:
            ax.set_title(
                "Teal · face bridge       Gold · clique       Gray · rejected pair"
            )
        fig.tight_layout()
        fig.savefig(root / f"figure{num}.png", dpi=130)
        plt.close(fig)
    lat = lattice(g)
    with (root / "lattice.dot").open("w") as f:
        print("digraph lattice { rankdir=BT; node [shape=box,style=filled];", file=f)
        keys = list(lat)
        for i, (a, b) in enumerate(keys):
            color = (
                "white"
                if a != b
                else "gold"
                if len(a) > 2
                else "cyan"
                if a in bridges
                else "palegreen"
            )
            label = " / ".join(",".join(map(str, sorted(s))) or "-" for s in [a, b])
            print(f'{i} [label="{label}",fillcolor="{color}"];', file=f)
            for upper in lat[a, b]:
                print(f"{i} -> {keys.index(upper)};", file=f)
        print("}", file=f)
    import shutil
    import subprocess

    if shutil.which("dot"):
        subprocess.run(
            [
                "dot",
                "-Tpng",
                str(root / "lattice.dot"),
                "-o",
                str(root / "lattice.png"),
            ],
            check=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, default=Path("results"))
    evaluate(parser.parse_args().out)
