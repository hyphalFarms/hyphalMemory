# hyphalMemory

**Computational biology** · Hyphal Farms · Dylan Todd

A resource disappears. Two growing networks now face the same surroundings, but only one retains a trace of where that resource used to be.

**Can the shape of a network preserve enough history to bias what grows next?**

## A test of directional memory

Give a model a temporary resource on one side of its starting point. Remove the resource and every external cue to its position. Make two copies of the network at that instant.

- Keep the first copy intact.
- Randomize the orientation of the second copy while preserving its internal structure and growth budget.
- Compare both with a fresh network that never encountered the resource.

Score only **new growth** after the resource disappears. Measure how much of that length falls on the formerly rewarded side. Repeat with the original direction reversed to expose any built-in bias.

## Interpretation

The first model gives each growing tip access to local geometry. Only the evaluator retains the previous resource coordinates. A persistent effect would show that the modeled structure can carry information about the past.

A published regrowth experiment motivates this question. The simulation tests one possible explanation and leaves the biological mechanism open.

## Project status

Design stage. This README defines the first milestone. No implementation or results have been released here yet.

## References

- [Fukasawa et al. · Ecological memory and relocation decisions in fungal mycelial networks](https://doi.org/10.1038/s41396-019-0536-3)
