"""Two-phase experiment and scoring. Only this module handles the resource."""

from cmath import phase, rect
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from math import fsum, tau
from random import Random

from growth import Node, Segment, Tree, regrow, rotate, segments, steps, tangent

ARMS = 8
PRE_LENGTH = 176
POST_LENGTH = 288
CONDITIONS = ("preserved", "rotated", "fresh")


@dataclass(frozen=True)
class Trial:
    index: int
    start_seed: int
    pre_seed: int
    post_seed: int
    rotation: float


def block(seed: int) -> Iterator[tuple[Trial, int]]:
    """Assign a balanced pair of labels to two independently drawn noise schedules."""
    rng = Random(seed)
    trials = [Trial(i, rng.getrandbits(64), rng.getrandbits(64), rng.getrandbits(64),
                    rng.random() * tau) for i in range(2)]
    first = rng.choice((-1, 1))
    yield trials[0], first
    yield trials[1], -first


def prepare(trial: Trial, resource: complex | None) -> Tree:
    """Grow a new network. The temporary vector field exists only in this call."""
    rng = Random(trial.start_seed)
    angle = rng.random() * tau
    start = (Node(-1, 0j),) + tuple(
        Node(0, rect(1, angle + tau * i / ARMS)) for i in range(ARMS)
    )
    nodes = list(start)
    for tip, turn in steps(start, trial.pre_seed, PRE_LENGTH - ARMS):
        here = nodes[tip].xy
        direction = tangent(nodes, tip)
        if resource is not None and resource != here:
            offset = resource - here
            direction += 0.11 * offset / abs(offset)
        nodes.append(Node(tip, here + rect(1, phase(direction) + turn)))
    return tuple(nodes)


def on_side(a: float, b: float) -> float:
    """Fraction of an edge with signed endpoint coordinates a, b on the positive side."""
    if a == b == 0:
        return 0.5
    if min(a, b) >= 0:
        return 1.0
    if max(a, b) <= 0:
        return 0.0
    return max(a, b) / abs(b - a)


@dataclass(frozen=True)
class Score:
    length: float
    credited: float
    share: float | None
    heading: float | None


@dataclass(frozen=True)
class Evaluator:
    target: complex

    def score(self, edges: Iterable[Segment]) -> Score:
        if self.target.real == 0:
            raise ValueError("the scoring side must be left or right")
        sign = 1 if self.target.real > 0 else -1
        lengths, credits, projections = [], [], []
        for start, end in edges:
            length = abs(end - start)
            lengths.append(length)
            credits.append(length * on_side(sign * start.real, sign * end.real))
            projections.append(sign * (end - start).real)
        total, credited = fsum(lengths), fsum(credits)
        if not total:
            return Score(0, 0, None, None)
        return Score(total, credited, credited / total, fsum(projections) / total)


def conditions(trial: Trial, judge: Evaluator, cue: bool) -> dict[str, Tree]:
    exposed = prepare(trial, judge.target if cue else None)
    fresh = prepare(trial, None)
    return {"preserved": exposed, "rotated": rotate(exposed, trial.rotation), "fresh": fresh}


@dataclass(frozen=True)
class Outcome:
    seed: int
    trial: int
    side: str
    condition: str
    rotation: float
    score: Score


def run_block(seed: int, budget: int = POST_LENGTH, cue: bool = True,
              example: dict[str, Tree] | None = None) -> list[Outcome]:
    rows = []
    for trial, side in block(seed):
        judge = Evaluator(complex(side * 24, 0))
        inputs = conditions(trial, judge, cue)
        for name, tree in inputs.items():
            grown = regrow(tree, trial.post_seed, budget)
            score = judge.score(segments(grown, len(tree)))
            if example is not None and side == 1:
                example[name] = grown
            rows.append(Outcome(seed, trial.index, "right" if side == 1 else "left",
                                name, trial.rotation if name == "rotated" else 0.0, score))
    return rows
