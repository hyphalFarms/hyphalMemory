# hyphalMemory

Test whether traces of past resource locations can influence future growth in a simulated mycelial network.

**Hyphal Farms · Dylan Todd · Computational biology · v0.1.0**

**Can shape alone preserve a directional bias?** Yes, under the local growth rule tested here. After the resource disappeared, **72.44%** of new length landed on the formerly rewarded side. Randomly rotating the same geometry reduced that share to **50.23%**. Without a resource in either phase, the advantage disappeared.

## Run locally

Use Python 3.10 or newer. The standard library is enough. From the extracted `hyphalMemory` folder, run these commands. On Windows, `py -3` also works in place of `python`.

```sh
python run.py
python run.py --no-cue
python -m unittest -v
```

Open `results/comparison.svg` in a browser. Each run writes a figure, a ten-row `summary.csv` and a per-network `trials.csv`. The no-cue run uses `results-no-cue/`. Rerunning replaces those three files in the selected folder. To change the seed range, growth budget or destination, try `python run.py --start 256 --seeds 64 --budget 144 --out short-run`.

## What happened

![The first right-side trial and aggregate new-length shares for preserved, rotated and fresh networks](example/comparison.svg)

The panels show one trial, selected by seed order. The estimates below cover **256 seed blocks**, each with one left trial and one right trial. All 1,536 networks added 288 units after removal.

| Geometry | Formerly left | Formerly right | Mean share | 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Preserved | 71.71% | 73.18% | **72.44%** | 71.47% to 73.41% |
| Rotated | 50.65% | 49.81% | 50.23% | 48.50% to 51.96% |
| Fresh | 48.53% | 51.07% | 49.80% | 48.78% to 50.81% |

The paired difference was **+22.21 percentage points** versus rotated (95% interval +20.33 to +24.30) and **+22.65 points** versus fresh (+21.86 to +23.47). Differences use unrounded trial scores.

**Negative control.** With `--no-cue`, the assigned side has no resource history. There was **no clear advantage** over rotation (+0.29 points, −1.19 to +1.79). Preserved and fresh both scored 49.80%. They match exactly by design because they now use identical rules and draws.

[Summary](example/summary.csv) · [All trials](example/trials.csv) · [No-cue summary](example/no-cue-summary.csv)

## What crosses the phase boundary

1. **Exposure.** Start eight evenly spaced unit edges at a random orientation on an unbounded plane. Grow to 176 units in total. Before each noisy turn, add 0.11 times the unit vector toward the temporary resource at `(−24, 0)` or `(24, 0)` to the incoming unit tangent. Use the direction of that sum. An unexposed tree omits this term.
2. **Removal.** Keep only immutable pairs of parent index and position. The field, random generator, tip list and temporary directions go out of scope. Only the evaluator retains the previous target. The second phase receives a tree, an independent random seed and a length budget.
3. **Regrowth.** Rebuild the tips from connectivity. Each new direction starts from the vector between the parent and the tip. The same local noise and branching rules run in both phases. Each round visits tips in shuffled order. A turn is uniform within ±22°. With probability 0.075 the tip forks at equal offsets of 23° to 39° on either side of the turn, provided two units remain. Every new edge costs one unit. Crossing paths do not fuse.

The **preserved** tree stays in place. The **rotated** tree is a rigid copy turned about the origin by a uniform angle in [0°, 360°). The scoring axis stays fixed. The **fresh** tree grows separately to the same length over the same rounds, with no resource. All three share the same branch schedule and post-removal noise. In this model the rotated continuation therefore also rotates rigidly, a useful check for hidden directional cues.

## How to read the scores

The primary score is the fraction of **new Euclidean length** in the rewarded half-plane. An edge crossing `x = 0` contributes on both sides in proportion to its length there. An edge on the line splits equally. An endpoint on the line has zero length. If total new length is zero, both scores are undefined. CSV cells stay blank and that whole block drops out of paired estimates. The report shows how many blocks remain.

![Hand-worked crossing of a five-unit diagonal followed by two vertical units](docs/crossing.svg)

The path from `(−1, 0)` to `(2, 4)` to `(2, 6)` crosses at `(0, 4/3)`. Its first edge spends one third of its five units on the left. The right score is `(10/3 + 2) / 7 = 16/21`. The left score is `5/21`. Reversing the path keeps those fractions and flips the heading sign.

- **Shape persistence** means the existing network retains asymmetric positions and orientations. Even an edge pointing left can lie entirely on the right.
- **Directional response** asks which way the new edges point. The secondary measure, `heading`, sums signed horizontal displacements toward the former side and divides by total new length. It ranges from −1 to +1. Means were **+0.370** preserved, **+0.005** rotated and **+0.001** fresh. Both position and heading carried a bias here.
- **Cognition** would be a much stronger claim. Continuing along existing edges explicitly favors persistence. This simulation shows a sufficient geometric mechanism under that assumption. It cannot establish learning, target recognition or a biological mechanism.

## Pairing, uncertainty and checks

For each seed from 0 through 255, generate two independent sets of random draws, then randomly assign one to each side. Within a trial, all three conditions use matched draws. Compute differences within trials and average the two sides per seed. The 95% intervals use the 2.5th and 97.5th percentiles of 2,000 bootstrap resamples of whole seed blocks, with bootstrap seed 7301. With fewer than two complete blocks, the program leaves the intervals blank. Intervals describe simulation variability under these settings.

The console reports an advantage only when the preserved interval clears 50% and both paired difference intervals clear zero. The same rule in reverse flags lower growth on the scored side. An inconclusive result leaves the size of any effect open.

The tests change the evaluator label while holding geometry fixed, reconstruct growth from coordinates and parent indices, rotate every edge, check the drawing above and replay the exports. The bundled run used Python 3.12.16. The tests also passed on 3.13.5. Exact replay is intended for the same Python version and settings.

## Research context

[Fukasawa, Savoury and Boddy (2020), *The ISME Journal* 14, 380–388](https://doi.org/10.1038/s41396-019-0536-3) observed greater regrowth on the previously bait-facing side after transferring wood inocula to fresh soil. They measured coverage and discussed several explanations, including uneven distribution within the wood. Here the simulated tree stays intact and the endpoint is new length. This is a conceptual experiment. No biological data were fitted or reproduced.
