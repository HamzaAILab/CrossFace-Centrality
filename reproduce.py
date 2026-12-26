"""One-command reproduction of the two experiments and the comparison report."""

import argparse
import logging
import shutil
from pathlib import Path

from src.dataset import config, fetch
from src.evaluate import evaluate
from src.report import report
from src.train import execute
from src.verify import audit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fetch", action="store_true", help="Retrieve and verify public datasets"
    )
    parser.add_argument("--out", type=Path, default=Path("runs"))
    parser.add_argument(
        "--trials", type=int, help="Override both trial counts for a quick check"
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    cfg = config()
    if args.trials is not None:
        cfg["trials"] = args.trials
    if args.fetch:
        for spec in cfg["datasets"].values():
            fetch(spec)
    names = list(cfg["datasets"])
    main_run = args.out / "results"
    other = args.out / "sensitivity"
    execute(dict(cfg, simulation="si"), main_run, names)
    audit(names, main_run)
    evaluate(main_run)
    execute(dict(cfg, simulation="sir"), other, names, stage="spread")
    for name in names:
        for file in ["scores.csv", "timings.csv", "graph.json"]:
            shutil.copyfile(main_run / name / file, other / name / file)
    evaluate(other)
    (args.out / "REPORT.md").write_text(report(main_run, other), encoding="utf8")


if __name__ == "__main__":
    main()
