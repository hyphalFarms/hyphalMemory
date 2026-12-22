"""Hand checks, counterfactuals and invariants for the two growth phases."""

import unittest
from cmath import rect
from math import fsum
from unittest.mock import patch

from experiment import (CONDITIONS, PRE_LENGTH, Evaluator, Score, block,
                        conditions, prepare, run_block)
from growth import Node, regrow, segments


class ScoreTests(unittest.TestCase):
    def test_oblique_crossing_and_unequal_lengths(self):
        # The diagonal crosses x=0 one third of the way along its 5 units.
        # The remaining 10/3 units plus all 2 vertical units count on the right.
        edges = [(-1, 2 + 4j), (2 + 4j, 2 + 6j)]
        right = Evaluator(24).score(edges)
        self.assertEqual(right.length, 7)
        self.assertAlmostEqual(right.share, 16 / 21)
        self.assertAlmostEqual(right.heading, 3 / 7)
        self.assertAlmostEqual(Evaluator(-24).score(edges).share, 5 / 21)
        reverse = Evaluator(24).score((b, a) for a, b in edges)
        self.assertAlmostEqual(reverse.share, right.share)
        self.assertAlmostEqual(reverse.heading, -right.heading)

    def test_axis_and_touching_endpoints(self):
        judge = Evaluator(24)
        self.assertEqual(judge.score([(0j, 4j)]).share, 0.5)
        self.assertEqual(judge.score([(-2, 0)]).share, 0)
        self.assertEqual(judge.score([(0, 2)]).share, 1)
        self.assertEqual(judge.score([(3, 1)]), Score(2, 2, 1, -1))

    def test_no_growth_has_no_score(self):
        for edges in ([], [(1j, 1j)]):
            self.assertEqual(Evaluator(24).score(edges), Score(0, 0, None, None))
        for row in run_block(2, budget=0):
            self.assertEqual(row.score, Score(0, 0, None, None))


class GrowthTests(unittest.TestCase):
    def setUp(self):
        self.trial, _ = next(block(7))
        self.inputs = conditions(self.trial, Evaluator(24), cue=True)

    def test_matched_controls_and_rigid_rotation(self):
        source, rotated, fresh = (self.inputs[k] for k in CONDITIONS)
        self.assertNotEqual(source, fresh)
        self.assertEqual(fresh, prepare(self.trial, None))
        for tree in self.inputs.values():
            self.assertAlmostEqual(fsum(abs(b - a) for a, b in segments(tree)), PRE_LENGTH)
            self.assertEqual([n.parent for n in tree], [n.parent for n in source])
        # Rigidly rotating before phase two must also rotate every new edge.
        original = regrow(source, self.trial.post_seed, 93)
        turned = regrow(rotated, self.trial.post_seed, 93)
        self.assertEqual(len(original), len(turned))
        factor = rect(1, self.trial.rotation)
        for a, b in zip(original, turned):
            self.assertEqual(a.parent, b.parent)
            self.assertAlmostEqual(abs(a.xy * factor - b.xy), 0, places=10)

    def test_replay_from_geometry_alone(self):
        tree = self.inputs["preserved"]
        expected = regrow(tree, 31, 41)
        # Simulate a new exposure in the other direction, then restore only edges.
        prepare(self.trial, -24)
        restored = tuple(Node(parent, xy) for parent, xy in tree)
        self.assertEqual(regrow(restored, 31, 41), expected)
        self.assertNotEqual(regrow(restored, 32, 41), expected)
        self.assertEqual(expected[:len(tree)], tree)

    def test_local_tangent_at_the_same_tip(self):
        # End at (1, 1) from the west or the south, with identical noise.
        def first_step(parent):
            tree = (Node(-1, 0j), Node(0, parent), Node(1, 1 + 1j))
            return regrow(tree, 9, 1)[-1].xy - tree[-1].xy

        east, north = first_step(1j), first_step(1)
        self.assertAlmostEqual(abs(east), 1)
        self.assertAlmostEqual(abs(north - 1j * east), 0)

    def test_swap_evaluator_with_geometry_held_fixed(self):
        def replay(side):
            grown = []

            def capture(tree, seed, budget):
                grown.append(regrow(tree, seed, budget))
                return grown[-1]

            with patch("experiment.block", return_value=[(self.trial, side)]), \
                    patch("experiment.conditions", return_value=self.inputs), \
                    patch("experiment.regrow", side_effect=capture):
                rows = run_block(7)
            return grown, [row.score for row in rows]

        right_trees, right = replay(1)
        left_trees, left = replay(-1)
        self.assertEqual(right_trees, left_trees)
        for r, l in zip(right, left):
            self.assertAlmostEqual(r.share + l.share, 1)
            self.assertAlmostEqual(r.heading, -l.heading)

    def test_balanced_pairs_and_post_only_budget(self):
        examples = {}
        rows = run_block(8, budget=37, example=examples)
        self.assertEqual(rows, run_block(8, budget=37))
        self.assertEqual(len(rows), 6)
        for side in ("left", "right"):
            group = [row for row in rows if row.side == side]
            self.assertCountEqual([r.condition for r in group], CONDITIONS)
            self.assertEqual(len({r.trial for r in group}), 1)
            for row in group:
                self.assertAlmostEqual(row.score.length, 37)
                if side == "right":
                    tree = examples[row.condition]
                    self.assertEqual(len(tree), 1 + PRE_LENGTH + 37)
                    self.assertEqual(row.score, Evaluator(24).score(segments(tree, len(tree) - 37)))

    def test_no_cue_removes_exposure_difference(self):
        for seed in range(5):
            scores = {(r.side, r.condition): r.score for r in run_block(seed, cue=False)}
            for side in ("left", "right"):
                self.assertEqual(scores[side, "preserved"], scores[side, "fresh"])
