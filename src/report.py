"""Summarize two measured runs alongside published targets from Tables 2–3."""

import argparse
from pathlib import Path

import numpy as np

from .dataset import config
from .evaluate import read
from .model import METHODS


def report(main, alternative):
    cfg = config(main / "config.yaml")
    alt = config(alternative / "config.yaml")
    for key in (
        "steps",
        "seed",
        "beta_percent",
        "trials",
        "datasets",
        "heatmap_ascending",
        "backend",
    ):
        if cfg[key] != alt[key]:
            raise ValueError(f"Configurations differ on {key}")
    if (cfg["simulation"], alt["simulation"]) != ("si", "sir"):
        raise ValueError("Expected SI then SIR")
    lines = [
        "# Cross-Face | Reproduction report",
        "",
        "Source: Ibrahim, Missaoui and Vaillancourt, [IEEE Access 8 (2020), 206901–206913](https://doi.org/10.1109/ACCESS.2020.3038306), §§III–IV. Results below are new measurements. Published rankings are transcribed from Table 3.",
        "",
        "## Graph and ranking checks",
        "",
        "| Graph | Nodes | Edges | Maximal cliques above size 2 | Face bridges | Published CF | Computed CF |",
        "|---|---:|---:|---:|---:|---|---|",
    ]
    import json

    ranks = read(main / "table3.csv")
    for name in cfg["datasets"]:
        graph = json.loads((main / name / "graph.json").read_text())
        r = next(r for r in ranks if r["dataset"] == name and r["method"] == "CF")
        lines.append(
            f"| {name} | {graph['n']} | {graph['m']} | {graph['cliques']} | {graph['bridges']} | {r['published']} | {r['computed']} |"
        )
    lines += [
        "",
        "### Exact top-five comparisons",
        "",
        "| Method | Matching ordered lists | Mean common nodes out of five |",
        "|---|---:|---:|",
    ]
    for m in METHODS:
        rows = [r for r in ranks if r["method"] == m]
        lines.append(
            f"| {m} | {sum(r['same_rank'] == '5' for r in rows)} / {len(rows)} | {np.mean([int(r['overlap']) for r in rows]):.2f} |"
        )
    lines += [
        "",
        "The top-five check uses ascending numeric IDs to break ties. The cutoff tie sets are recorded in table3.csv. A different tie order may affect k-shell comparisons. Changing the spreading simulation cannot change deterministic centralities.",
        "",
        "## Experiment I · Mean Kendall τ-a across spreading probabilities",
        "",
        f"Each source node starts {cfg['trials']:,} trials at each of {len(cfg['beta_percent'])} probabilities for each model. Each trial lasts at most {cfg['steps']} steps. SI permits repeated attempts. SIR permits transmission for one step before recovery. Both measure cumulative reach. The mean below is a descriptive summary of the newly computed curves.",
        "",
        "| Graph | Model | " + " | ".join(METHODS) + " |",
        "|---|---|" + "---:|" * len(METHODS),
    ]
    for name in cfg["datasets"]:
        for folder, label in [(main, "SI"), (alternative, "SIR")]:
            points = read(folder / "figure3.csv")
            means = [
                np.mean(
                    [
                        float(r["tau"])
                        for r in points
                        if r["dataset"] == name and r["method"] == m
                    ]
                )
                for m in METHODS
            ]
            lines.append(
                f"| {name} | {label} | " + " | ".join(f"{v:.3f}" for v in means) + " |"
            )
    lines += [
        "",
        "### Check against Figure 3",
        "",
        "Equation (15) divides by all unordered pairs. A tie in either vector contributes zero. Even perfect ordering of all untied pairs cannot exceed the fraction of pairs untied in the centrality vector. This bound is independent of transmission dynamics.",
        "",
        "| Dataset | Maximum possible CF τ-a | Measured peak SI | Measured peak SIR |",
        "|---|---:|---:|---:|",
    ]
    for name in cfg["datasets"]:

        def cf(folder, name=name):
            return [
                r
                for r in read(folder / "figure3.csv")
                if r["dataset"] == name and r["method"] == "CF"
            ]

        lines.append(
            f"| {name} | {float(cf(main)[0]['bound']):.4f} | "
            + " | ".join(
                f"{max(float(r['tau']) for r in cf(d)):.4f}"
                for d in [main, alternative]
            )
            + " |"
        )
    if list(cfg["datasets"]) == ["Email", "Netscience", "USAir97", "Jazz"]:
        lines += [
            "",
            "On Netscience the published Cross-Face curve reaches approximately 0.91 (Figure 3b). The reconstructed scores and the all-pairs denominator in Equation (15) cannot produce that value. A different ranking or tie convention could change the comparison. The tau_b column is diagnostic only.",
        ]
    lines += [
        "",
        "## Experiment II · Runtime",
        "",
        "The figure4.csv files contain total seconds, standard deviation across runs, mean seconds per node and scoring time. The same deterministic timing measurements apply to both simulation models. See individual timings.csv files for extraction costs. These machine-dependent results use the direct graph backend and include extraction. They cannot establish the original hardware speed ratios.",
        "",
        "## Interpretation",
        "",
        "Agreement between independent implementations tests the mathematical reconstruction. It does not prove the identity of the lost program or the original files. The article supplies no trial-level outputs or exact arrays for Figures 3–4. Check the per-network scores, ties, source hashes and simulation conventions before using any result as a replication claim.",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--main", type=Path, default=Path("results"))
    parser.add_argument("--alternative", type=Path, default=Path("sensitivity"))
    args = parser.parse_args()
    (args.main / "REPORT.md").write_text(
        report(args.main, args.alternative), encoding="utf8"
    )
