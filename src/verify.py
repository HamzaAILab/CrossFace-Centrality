"""Audit direct extraction against the complete Concepts lattice."""

import argparse
import json
from pathlib import Path

from .dataset import config, load
from .model import extract, intent_audit


def audit(names, out, legacy=False):
    cfg = config()
    for name in names:
        g = load(cfg["datasets"][name])
        reference, count = intent_audit(g)
        if legacy and extract(g, "fca") != reference:
            raise AssertionError("Concepts disagrees with closure enumeration")
        direct = extract(g)
        report = {
            "intent_count": count,
            "legacy": legacy,
            "dataset": name,
            "identical": reference == direct,
            "fca_counts": list(map(len, reference)),
            "fast_counts": list(map(len, direct)),
        }
        print(report, flush=True)
        (out / name).mkdir(parents=True, exist_ok=True)
        (out / name / "audit.json").write_text(json.dumps(report, indent=2))
        if not report["identical"]:
            raise AssertionError(name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--legacy", action="store_true")
    parser.add_argument("names", nargs="*")
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    audit(args.names or list(config()["datasets"]), args.out, args.legacy)
