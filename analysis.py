"""Summaries with the seed block, never the individual edge, as sampling unit."""

from dataclasses import dataclass
from random import Random
from statistics import fmean, quantiles

from experiment import CONDITIONS, Outcome

RESAMPLES = 2000
BOOTSTRAP_SEED = 7301
COMPARISONS = (*CONDITIONS, "preserved-rotated", "preserved-fresh")


@dataclass(frozen=True)
class Estimate:
    metric: str
    comparison: str
    n_blocks: int
    left_mean: float | None
    right_mean: float | None
    mean: float | None
    low: float | None
    high: float | None


def contrasts(values: list[float]) -> list[float]:
    preserved, rotated, fresh = values
    return [*values, preserved - rotated, preserved - fresh]


def bootstrap(matrix: list[list[float]]) -> list[tuple[float | None, float | None]]:
    """Resample entire rows so contrasts, controls and both labels stay together."""
    columns = len(COMPARISONS) * 2
    if len(matrix) < 2:
        return [(None, None)] * columns
    rng = Random(BOOTSTRAP_SEED)
    distributions = [[] for _ in range(columns)]
    for _ in range(RESAMPLES):
        sample = rng.choices(matrix, k=len(matrix))
        for dist, values in zip(distributions, zip(*sample)):
            dist.append(fmean(values))
    intervals = []
    for dist in distributions:
        cuts = quantiles(dist, n=40, method="inclusive")
        intervals.append((cuts[0], cuts[-1]))
    return intervals


def summarize(blocks: list[list[Outcome]]) -> list[Estimate]:
    """Use only complete blocks for all estimates. Compute differences before averaging."""
    sides = {"left": [], "right": []}
    matrix = []
    for block in blocks:
        scores = {(r.side, r.condition): r.score for r in block}
        if len(block) != 6 or len(scores) != 6 or len({r.seed for r in block}) != 1:
            raise ValueError("expected one left and one right trial with all three conditions per seed")
        if any(s.share is None or s.heading is None for s in scores.values()):
            continue
        for side, rows in sides.items():
            ordered = [scores[side, name] for name in CONDITIONS]
            rows.append(contrasts([s.share for s in ordered]) + contrasts([s.heading for s in ordered]))
        matrix.append([(a + b) / 2 for a, b in zip(sides["left"][-1], sides["right"][-1])])

    intervals = bootstrap(matrix)
    results = []
    for metric in ("share", "heading"):
        for comparison in COMPARISONS:
            i = len(results)
            means = [fmean(row[i] for row in rows) if rows else None
                     for rows in (sides["left"], sides["right"], matrix)]
            results.append(Estimate(metric, comparison, len(matrix), *means, *intervals[i]))
    return results


def conclusion(estimates: list[Estimate]) -> str:
    """Describe the primary endpoint only, requiring agreement against both controls."""
    kept, _, _, rotation, fresh = estimates[:5]
    if not kept.n_blocks:
        return "No complete pairs with new length. The score is undefined."
    if kept.low is None:
        return "One complete seed block. Uncertainty is unavailable."
    if kept.low > 0.5 and rotation.low > 0 and fresh.low > 0:
        return "The preserved share exceeds 50% and both controls."
    if kept.high < 0.5 and rotation.high < 0 and fresh.high < 0:
        return "The preserved share falls below 50% and both controls."
    return "No clear excess over 50% and both controls."
