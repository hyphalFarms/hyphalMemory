"""Run the local hyphalMemory experiment and export its audit trail."""

import argparse
import csv
from dataclasses import astuple, fields
from pathlib import Path

from analysis import Estimate, conclusion, summarize
from experiment import POST_LENGTH, run_block
from figure import comparison


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=256, help="number of balanced seed blocks")
    parser.add_argument("--start", type=int, default=0, help="first nonnegative seed")
    parser.add_argument("--budget", type=int, default=POST_LENGTH, help="unit edges after removal")
    parser.add_argument("--no-cue", action="store_true", help="disable the resource in all conditions")
    parser.add_argument("--out", type=Path, help="output folder (default: results or results-no-cue)")
    args = parser.parse_args()
    if args.seeds < 1 or args.start < 0 or args.budget < 0:
        parser.error("use at least one seed and nonnegative start and budget")
    if args.out is None:
        args.out = Path("results-no-cue" if args.no_cue else "results")
    return args


def main():
    args = arguments()
    cue = not args.no_cue
    example = {}
    blocks = [run_block(seed, args.budget, cue, example if seed == args.start else None)
              for seed in range(args.start, args.start + args.seeds)]
    estimates = summarize(blocks)
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "trials.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["cue", "budget", "seed", "trial", "side", "condition", "rotation_rad",
                         "new_length", "credited_length", "share", "heading"])
        for block in blocks:
            for r in block:
                writer.writerow([cue, args.budget, r.seed, r.trial, r.side, r.condition,
                                 r.rotation, *astuple(r.score)])
    with (args.out / "summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["cue", "budget", "first_seed", "total_blocks", *[f.name for f in fields(Estimate)]])
        for row in estimates:
            writer.writerow([cue, args.budget, args.start, args.seeds, *astuple(row)])
    svg = comparison(example, blocks[0], estimates, args.seeds, cue)
    (args.out / "comparison.svg").write_bytes(svg.encode("utf-8"))

    print(f"hyphalMemory | resource {'on during phase one' if cue else 'off throughout'}")
    print(f"{estimates[0].n_blocks}/{args.seeds} complete seed blocks | {args.budget} new units per network")
    print("Share of new length on the formerly rewarded side" if cue else "Share on the assigned side")
    for row in estimates[:5]:
        fmt = "+.2f" if "-" in row.comparison else ".2f"
        unit = " pp" if "-" in row.comparison else "%"
        value = "undefined" if row.mean is None else f"{100 * row.mean:{fmt}}{unit}"
        interval = ("unavailable" if row.low is None else
                    f"[{100 * row.low:{fmt}}, {100 * row.high:{fmt}}]{unit}")
        print(f"  {row.comparison:20s} {value:>10s}   95% CI {interval}")
    print(conclusion(estimates))
    print(f"Tables and figure in {args.out}")


if __name__ == "__main__":
    main()
