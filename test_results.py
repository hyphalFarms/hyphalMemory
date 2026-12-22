"""Tests for the paired analysis and exported files."""

import csv
from dataclasses import replace
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from xml.etree import ElementTree

from analysis import conclusion, summarize
from experiment import CONDITIONS, Outcome, Score, run_block


def fixture(seed, base):
    """The preserved share always beats rotated by 1/8, even as shares vary by seed."""
    block = []
    for trial, side in enumerate(("left", "right")):
        share = base + trial / 8
        for name, value in zip(CONDITIONS, (share, share - 1/8, 0.5)):
            block.append(Outcome(seed, trial, side, name, 0, Score(1, value, value, 0)))
    return block


class AnalysisTests(unittest.TestCase):
    def test_resampling_keeps_paired_differences_intact(self):
        blocks = [fixture(0, 0.25), fixture(1, 0.75)]
        rows = summarize(blocks)
        kept, contrast = rows[0], rows[3]
        self.assertEqual((kept.left_mean, kept.right_mean), (0.5, 0.625))
        self.assertEqual((kept.mean, kept.low, kept.high), (0.5625, 0.3125, 0.8125))
        self.assertEqual((contrast.mean, contrast.low, contrast.high), (0.125,) * 3)
        self.assertEqual(rows, summarize([block[::-1] for block in blocks]))

    def test_drop_whole_block_if_one_score_is_missing(self):
        partial = fixture(0, 0.25)
        partial[1] = replace(partial[1], score=Score(0, 0, None, None))
        rows = summarize([partial, fixture(1, 0.75)])
        self.assertTrue(all(r.n_blocks == 1 and r.low is None and r.high is None for r in rows))
        self.assertEqual(rows[0].mean, 0.8125)

    def test_no_cue_null_is_reported(self):
        rows = summarize([run_block(seed, cue=False) for seed in range(8)])
        self.assertEqual((rows[4].mean, rows[4].low, rows[4].high), (0, 0, 0))
        self.assertIn("No clear", conclusion(rows))


class CommandTests(unittest.TestCase):
    def execute(self, *options):
        with TemporaryDirectory() as folder:
            result = subprocess.run([sys.executable, str(Path(__file__).with_name("run.py")),
                                     *options], cwd=folder, capture_output=True, text=True, check=True)
            data = {f.name: f.read_bytes() for f in Path(folder).rglob("*") if f.is_file()}
            self.assertEqual(set(data), {"trials.csv", "summary.csv", "comparison.svg"})
            ElementTree.fromstring(data["comparison.svg"])
            return data, result.stdout

    def test_replay_all_exports(self):
        args = ["--start", "63", "--seeds", "3", "--budget", "47"]
        files, stdout = self.execute(*args)
        self.assertEqual((files, stdout), self.execute(*args))
        raw = list(csv.DictReader(files["trials.csv"].decode().splitlines()))
        self.assertEqual(len(raw), 18)
        self.assertEqual({row["seed"] for row in raw}, {"63", "64", "65"})
        for row in raw:
            self.assertAlmostEqual(float(row["new_length"]), 47)

    def test_zero_budget_exports_blank_scores(self):
        files, stdout = self.execute("--seeds", "2", "--budget", "0", "--no-cue")
        self.assertIn("undefined", stdout)
        for row in csv.DictReader(files["trials.csv"].decode().splitlines()):
            self.assertEqual((row["share"], row["heading"]), ("", ""))
        for row in csv.DictReader(files["summary.csv"].decode().splitlines()):
            self.assertEqual((row["n_blocks"], row["mean"], row["low"], row["high"]), ("0", "", "", ""))
