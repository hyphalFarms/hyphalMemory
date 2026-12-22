"""Cue-free growth on an unbounded plane. A complex number represents x + i*y."""

from cmath import phase, rect
from collections.abc import Iterator, Sequence
from math import radians
from random import Random
from typing import NamedTuple


class Node(NamedTuple):
    parent: int  # index into the tree, -1 only for the root
    xy: complex


Tree = tuple[Node, ...]
Segment = tuple[complex, complex]


def segments(tree: Tree, start: int = 1) -> Iterator[Segment]:
    """Yield directed edges, beginning at the first included child index."""
    for node in tree[start:]:
        yield tree[node.parent].xy, node.xy


def rotate(tree: Tree, angle: float) -> Tree:
    rotation = rect(1, angle)
    return tuple(Node(n.parent, n.xy * rotation) for n in tree)


def tangent(nodes: Sequence[Node], tip: int) -> complex:
    node = nodes[tip]
    delta = node.xy - nodes[node.parent].xy
    return delta / abs(delta)


def steps(tree: Tree, seed: int, budget: int) -> Iterator[tuple[int, float]]:
    """Visit each tip once per round. Yield the parent and local turn for each unit edge."""
    if budget < 0:
        raise ValueError("budget must be nonnegative")
    rng = Random(seed)
    parents = {n.parent for n in tree}
    tips = [i for i in range(1, len(tree)) if i not in parents]
    child = len(tree)
    stop = child + budget
    while tips and child < stop:
        rng.shuffle(tips)
        children = []
        for tip in tips:
            turn = radians(rng.uniform(-22, 22))
            angles = (turn,)
            if stop - child >= 2 and rng.random() < 0.075:
                fork = radians(rng.uniform(23, 39))
                angles = (turn - fork, turn + fork)
            for angle in angles:
                yield tip, angle
                children.append(child)
                child += 1
            if child == stop:
                return
        tips = children


def regrow(tree: Tree, seed: int, budget: int) -> Tree:
    """Reconstruct every direction from the current edge. No phase-one state is read."""
    nodes = list(tree)
    for tip, turn in steps(tree, seed, budget):
        angle = phase(tangent(nodes, tip)) + turn
        nodes.append(Node(tip, nodes[tip].xy + rect(1, angle)))
    return tuple(nodes)
